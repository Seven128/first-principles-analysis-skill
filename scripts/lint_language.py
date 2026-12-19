#!/usr/bin/env python3
"""Warn about risky absolute or inflated wording in runtime skill documents."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCAN_PATHS = [
    ROOT / "SKILL.md",
    ROOT / "skills/first-principles-analysis-flash/SKILL.md",
    ROOT / "README.md",
    ROOT / "references/core",
    ROOT / "references/writing",
    ROOT / "references/subjects",
    ROOT / "references/conclusions",
]

RISKY = {
    "绝对": "确认是否真的具有无例外范围",
    "完美": "改成可验证的具体结果",
    "降维": "改成实际减少了什么成本或复杂度",
    "跃迁": "改成具体状态变化",
    "物理": "仅在确实讨论物理层或确定性执行边界时使用",
    "所有人": "检查全称命题和反例",
    "任何情况": "说明适用范围",
    "必然": "检查是否只是高概率或条件性结果",
    "唯一": "检查是否存在替代实现或解释",
    "本质上都是": "检查是否过度归纳",
    "彻底解决": "说明残余风险与边界",
}

ALLOWED_PHYSICAL_PHRASES = (
    "物理层",
    "物理规律",
    "物理环境",
    "物理约束",
    "物理限制",
    "物理段落",
    "物理隔离",
    "物理和计算限制",
    "生物、物理",
    "生态、物理",
)

EXEMPT_HEADINGS = (
    "禁止事项",
    "不能直接假设",
    "常见误用",
    "常见错误",
    "控制绝对化语言",
    "高风险",
)

LOCAL_QUALIFIERS = (
    "不",
    "非",
    "无",
    "未",
    "勿",
    "莫",
    "避免",
    "谨慎",
    "禁止",
    "严禁",
    "防止",
    "警惕",
    "误用",
    "误当",
    "误写",
    "是否",
    "能否",
    "检查",
    "核查",
    "确认",
    "判断",
    "区分",
)

MATRIX_GOVERNORS = (
    "不得",
    "不能",
    "禁止",
    "严禁",
    "避免",
    "防止",
    "切勿",
    "不要",
    "不把",
    "不将",
    "不因",
    "不为",
    "不让",
    "不默认",
    "不假设",
    "谨慎",
    "警惕",
    "检查",
    "区分",
)

CONDITIONAL_PREFIXES = ("如果", "若", "假如", "当", "一旦", "即使", "虽然", "尽管")

QUOTED_SPAN_RE = re.compile(r"“[^”]*”|‘[^’]*’|\"[^\"]*\"|`[^`]*`")
SENTENCE_SPLIT_RE = re.compile(r"[。！？；|]")
SUBCLAUSE_SPLIT_RE = re.compile(r"[，：]")


def iter_files() -> list[Path]:
    result: list[Path] = []
    for path in SCAN_PATHS:
        if path.is_file():
            result.append(path)
        elif path.is_dir():
            result.extend(sorted(path.glob("*.md")))
    return result


def mask_quoted_spans(text: str) -> str:
    return QUOTED_SPAN_RE.sub(lambda m: "□" * len(m.group(0)), text)


def is_governed_by_prior_prohibition(prior_subclauses: list[str]) -> bool:
    for sub in prior_subclauses:
        clean = sub.lstrip("-*0123456789.、 \t>")
        if any(clean.startswith(prefix) for prefix in CONDITIONAL_PREFIXES):
            # A negation inside a conditional/concessive antecedent ("如果不...") does not negate the main clause.
            continue
        if any(gov in clean for gov in MATRIX_GOVERNORS):
            return True
    return False


def lint_line_content(line: str) -> list[tuple[str, str]]:
    """Return (term, advice) findings for a single non-exempt markdown line."""
    findings: list[tuple[str, str]] = []
    masked_line = mask_quoted_spans(line)

    for sentence in SENTENCE_SPLIT_RE.split(masked_line):
        if not sentence.strip():
            continue
        subclauses = SUBCLAUSE_SPLIT_RE.split(sentence)
        for idx, subclause in enumerate(subclauses):
            for term, advice in RISKY.items():
                if term not in subclause:
                    continue
                if term == "物理":
                    # Check whether every occurrence in this subclause belongs to an allowed compound.
                    scrubbed = subclause
                    for phrase in ALLOWED_PHYSICAL_PHRASES:
                        scrubbed = scrubbed.replace(phrase, "")
                    if "物理" not in scrubbed:
                        continue
                pos = subclause.find(term)
                prefix = subclause[:pos]
                if any(marker in prefix for marker in LOCAL_QUALIFIERS):
                    continue
                if is_governed_by_prior_prohibition(subclauses[:idx]):
                    continue
                findings.append((term, advice))
    return findings


def lint_file(path: Path) -> list[str]:
    warnings: list[str] = []
    in_fence = False
    exempt_section = False

    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped.startswith("## ") or stripped.startswith("# "):
            exempt_section = any(name in stripped for name in EXEMPT_HEADINGS)
        if exempt_section:
            continue

        for term, advice in lint_line_content(line):
            warnings.append(
                f"{path.relative_to(ROOT)}:{line_no}: found {term!r}; {advice}: {stripped}"
            )
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--strict", action="store_true", help="Return non-zero when warnings exist")
    args = parser.parse_args()

    warnings: list[str] = []
    for path in iter_files():
        warnings.extend(lint_file(path))

    if warnings:
        print("Language lint warnings:")
        for warning in warnings:
            print(f"- {warning}")
        return 1 if args.strict else 0

    print(f"OK: no risky unqualified wording in {len(iter_files())} runtime documents")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
