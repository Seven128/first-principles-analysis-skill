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
    "## 一、内部强制四步因果树演算",
    "## 二、输出层的三大“去赘述”裁剪铁律",
    "## 三、一屏交付结构",
    "## 四、输出前 5 秒快检与升级边界",
)

REQUIRED_FLASH_CONCEPTS = (
    "剥离输入与定根",
    "核心主干拆解",
    "主动查证验算与死枝短路剪枝",
    "能查能算绝不空转假设",
    "胜负手活叶子反证",
    "路径内组合必要条件",
    "并发冗余双因",
    "策略性对手动态反制",
    "双向自锁闭环",
    "正交切分",
    "常识传导直接跳步折叠",
    "句子级低负担直白表达",
    "结论句直接给具体判断",
    "最高杠杆下一步",
    "first-principles-analysis",
)

REQUIRED_CASE_IDS = {
    "flash-saas-feasibility-folds-truisms-hits-crux",
    "flash-incident-orthogonal-pruning",
    "flash-deadlock-asymmetric-breaker",
    "flash-incentive-retaliation-goodhart",
    "flash-false-premise-rebuttal",
    "flash-mechanism-essence-without-ceremony",
    "flash-agentic-grounding-and-direct-prose",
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
        fail("Flash SKILL.md missing required causal/pruning concepts: " + ", ".join(missing_concepts))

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
