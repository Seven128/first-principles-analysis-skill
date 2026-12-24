#!/usr/bin/env python3
"""Validate the standalone Flash lightweight skill and its regression suite."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
FLASH_SKILL_PATH = ROOT / "skills/first-principles-analysis-flash/SKILL.md"
FLASH_OPENAI_YAML = ROOT / "skills/first-principles-analysis-flash/agents/openai.yaml"
MAIN_SKILL_PATH = ROOT / "SKILL.md"
FLASH_CASES_PATH = ROOT / "evals/flash-regression-cases.json"

MAX_FLASH_LINES = 240

EXPECTED_DIMENSIONS = {
    "problem_definition",
    "route_choice",
    "subject_reasoning",
    "causal_chain",
    "alternative_explanations",
    "evidence_discipline",
    "neutrality",
    "flexibility",
    "actionability_or_explanatory_value",
    "language",
}

REQUIRED_FLASH_SECTIONS = (
    "## 一、动笔前先在脑子里按四步把树推完",
    "## 二、写给人看时的四条铁律",
    "## 三、一屏怎么摆最清楚",
    "## 四、发出去前花 5 秒扫一眼",
)

REQUIRED_FLASH_CONCEPTS = (
    "分清事实与猜测，找准真问题",
    "没它之前怎么干",
    "把整条链路拆成互不重叠的几段",
    "名词剥壳推进",
    "随时回头核对初衷",
    "有工具先查实算清",
    "路径内组合条件",
    "并发双因",
    "对面的人会怎么钻空子或还手",
    "严禁生造“浓缩黑话词”",
    "先说大白话动作，最后顺手贴术语名牌",
    "零悬空名词",
    "最小一圈怎么跑通",
    "上层常识两句带过，外行卡壳的细节替人拆到底",
    "中性陈述视角",
    "用一步扣一步的连贯句子顺着说",
    "first-principles-analysis",
)

FORBIDDEN_FLASH_JARGON = (
    "胜负手",
    "最高杠杆",
    "正交切分",
    "非对称破局支点",
    "认知增量做非对称压缩",
)

REQUIRED_CASE_IDS = {
    "flash-saas-feasibility-folds-truisms-hits-crux",
    "flash-incident-orthogonal-pruning",
    "flash-deadlock-asymmetric-breaker",
    "flash-incentive-retaliation-goodhart",
    "flash-false-premise-rebuttal",
    "flash-mechanism-essence-without-ceremony",
    "flash-agentic-grounding-and-direct-prose",
    "flash-depackage-nouns-leaf-relay-and-root-goal-guard",
    "flash-learn-technology-plain-action-before-jargon",
    "flash-complex-system-minimal-loop-and-zero-dangling-nouns",
}


def fail(message: str) -> None:
    raise ValueError(message)


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        fail("Flash SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        fail("Flash SKILL.md frontmatter is not closed")
    values: dict[str, str] = {}
    for raw_line in text[4:end].splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.+)$", line)
        if match:
            key, val = match.groups()
            values[key] = val.strip().strip("\"'")
    return values


def validate_flash_skill_files() -> int:
    if not FLASH_SKILL_PATH.is_file():
        fail(f"Missing Flash skill file: {FLASH_SKILL_PATH.relative_to(ROOT)}")
    if not FLASH_OPENAI_YAML.is_file():
        fail(f"Missing Flash agent config: {FLASH_OPENAI_YAML.relative_to(ROOT)}")

    text = FLASH_SKILL_PATH.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) > MAX_FLASH_LINES:
        fail(
            f"Flash SKILL.md exceeds zero-bloat line budget ({len(lines)} > {MAX_FLASH_LINES} lines); "
            "keep Flash compact so single-pass attention stays sharp"
        )

    meta = parse_frontmatter(text)
    if meta.get("name") != "first-principles-analysis-flash":
        fail(f"Flash SKILL.md name must be 'first-principles-analysis-flash', got {meta.get('name')!r}")
    if not meta.get("description"):
        fail("Flash SKILL.md requires a non-empty description")

    # Ensure Flash remains zero-hop self-contained (must not force cascading references/ reads).
    cascading_refs = re.findall(r"`(references/[^`]+\.md)`", text)
    if cascading_refs:
        fail(
            "Flash SKILL.md must remain self-contained without mandatory references/ hops; "
            f"found: {', '.join(sorted(set(cascading_refs)))}"
        )

    missing_sections = [sec for sec in REQUIRED_FLASH_SECTIONS if sec not in text]
    if missing_sections:
        fail("Flash SKILL.md missing required sections: " + ", ".join(missing_sections))

    missing_concepts = [c for c in REQUIRED_FLASH_CONCEPTS if c not in text]
    if missing_concepts:
        fail("Flash SKILL.md missing required causal/plain-language concepts: " + ", ".join(missing_concepts))

    unquoted_text = re.sub(r"“[^”]*”|\"[^\"]*\"|`[^`]*`", "", text)
    leaked_jargon = [term for term in FORBIDDEN_FLASH_JARGON if term in unquoted_text]
    if leaked_jargon:
        fail("Flash SKILL.md must not contain contagious consulting jargon: " + ", ".join(leaked_jargon))

    yaml_text = FLASH_OPENAI_YAML.read_text(encoding="utf-8")
    for token in ("display_name:", "short_description:", "$first-principles-analysis-flash"):
        if token not in yaml_text:
            fail(f"Flash openai.yaml missing {token}")

    main_skill = MAIN_SKILL_PATH.read_text(encoding="utf-8")
    for phrase in ("轻量关键报告", "两阶段注意力隔离", "死枝短路剪枝", "first-principles-analysis-flash"):
        if phrase not in main_skill:
            fail(f"Main SKILL.md missing two-stage / Flash routing integration: {phrase}")

    return len(lines)


def validate_flash_cases() -> int:
    if not FLASH_CASES_PATH.is_file():
        fail(f"Missing Flash regression suite: {FLASH_CASES_PATH.relative_to(ROOT)}")
    data: Any = json.loads(FLASH_CASES_PATH.read_text(encoding="utf-8"))
    if data.get("version") != 1:
        fail("flash-regression-cases.json version must be 1")
    if data.get("rubric") != "evals/rubric.md":
        fail("flash-regression-cases.json must reference evals/rubric.md")

    dims = data.get("rubric_dimensions")
    if not isinstance(dims, list) or set(dims) != EXPECTED_DIMENSIONS or len(dims) != len(set(dims)):
        fail("flash-regression-cases.json rubric_dimensions mismatch")

    invariants = data.get("global_invariants")
    if not isinstance(invariants, list) or len(invariants) < 6:
        fail("flash-regression-cases.json requires at least 6 global_invariants")

    cases = data.get("cases")
    if not isinstance(cases, list) or len(cases) < len(REQUIRED_CASE_IDS):
        fail("flash-regression-cases.json does not contain enough cases")

    ids: set[str] = set()
    for case in cases:
        if not isinstance(case, dict):
            fail("Each Flash regression case must be an object")
        cid = case.get("id")
        if not isinstance(cid, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", cid):
            fail(f"Invalid Flash case id: {cid!r}")
        if cid in ids:
            fail(f"Duplicate Flash case id: {cid}")
        ids.add(cid)
        for field in ("type", "prompt"):
            if not isinstance(case.get(field), str) or not case[field].strip():
                fail(f"Flash case {cid} requires non-empty {field}")
        for field in ("focus", "rubric_dimensions", "must", "must_not"):
            val = case.get(field)
            if not isinstance(val, list) or not val or not all(isinstance(x, str) and x.strip() for x in val):
                fail(f"Flash case {cid} field {field} must be a non-empty string list")
        unknown = set(case["rubric_dimensions"]) - EXPECTED_DIMENSIONS
        if unknown:
            fail(f"Flash case {cid} unknown rubric dimensions: {sorted(unknown)}")

    missing = sorted(REQUIRED_CASE_IDS - ids)
    if missing:
        fail("Missing required Flash regression cases: " + ", ".join(missing))
    return len(cases)


def main() -> int:
    try:
        line_count = validate_flash_skill_files()
        case_count = validate_flash_cases()
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"OK: skill=first-principles-analysis-flash ({line_count}/{MAX_FLASH_LINES} lines, zero external hops)")
    print(f"OK: verified {case_count} Flash regression cases and main-skill routing bridge")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
