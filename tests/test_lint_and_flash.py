"""Unit tests for clause-scoped risky wording lint and Flash budget checks."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, rel_path: str):
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lint_language = load_module("lint_language", "scripts/lint_language.py")
validate_flash = load_module("validate_flash_skill", "scripts/validate_flash_skill.py")


class LanguageLintClauseScopeTests(unittest.TestCase):
    def test_catches_risky_terms_after_conditional_negation(self) -> None:
        line = "如果不采用该方案，所有人必然面临彻底解决不了的崩溃。"
        terms = {term for term, _ in lint_language.lint_line_content(line)}
        self.assertIn("所有人", terms)
        self.assertIn("必然", terms)
        self.assertIn("彻底解决", terms)

    def test_catches_risky_terms_in_separate_semicolon_clause(self) -> None:
        line = "这套架构本质上都是唯一正解；不要轻易改动。"
        terms = {term for term, _ in lint_language.lint_line_content(line)}
        self.assertIn("本质上都是", terms)
        self.assertIn("唯一", terms)

    def test_allows_prohibition_governing_subordinate_clause(self) -> None:
        line = "不能因为当前实现有效，就认定它是唯一方案。"
        self.assertEqual(lint_language.lint_line_content(line), [])

    def test_allows_quoted_meta_examples(self) -> None:
        line = "删除如“绝对、完美、所有人、唯一”等夸张标签。"
        self.assertEqual(lint_language.lint_line_content(line), [])

    def test_allows_local_negation_and_inspection(self) -> None:
        self.assertEqual(lint_language.lint_line_content("主从复制并非唯一路径，也不必然降低延迟。"), [])
        self.assertEqual(lint_language.lint_line_content("检查是否存在唯一瓶颈。"), [])


class FlashSkillValidationTests(unittest.TestCase):
    def test_flash_skill_and_cases_pass(self) -> None:
        lines = validate_flash.validate_flash_skill_files()
        self.assertLessEqual(lines, validate_flash.MAX_FLASH_LINES)
        cases = validate_flash.validate_flash_cases()
        self.assertGreaterEqual(cases, 6)


if __name__ == "__main__":
    unittest.main()
