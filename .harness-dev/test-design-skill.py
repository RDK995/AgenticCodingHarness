#!/usr/bin/env python3
"""Tests for skills/design/SKILL.md (text rules for the design-options skill)."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "design" / "SKILL.md"


def skill_text():
    return SKILL.read_text()


class SkillText(unittest.TestCase):
    def test_frontmatter_and_entry_point(self):
        text = skill_text()
        self.assertTrue(text.startswith("---\nname: design\n"))
        self.assertRegex(text, r"(?m)^description: .+")
        description = next(l for l in text.splitlines() if l.startswith("description: "))
        self.assertIn("three options", description)
        self.assertIn("current theme", description)
        self.assertIn("/harness:design", text)

    def test_input_theme_and_three_options(self):
        text = skill_text()
        self.assertIn("argument", text)
        self.assertIn("If none was given, ask the owner for it", text)
        self.assertIn(".harness/design/README.md", text)
        self.assertIn("## Theme", text)
        self.assertIn("exactly three options", text)
        self.assertIn("A, B and C", text)
        self.assertIn("materially different", text)
        self.assertIn("named and described in one line", text)
        self.assertIn("Use realistic sample content, and mark it as sample on the drawing", text)
        self.assertIn("honours the theme's shared rules", text)
        self.assertIn("main width", text)
        self.assertIn("390 px", text)
        self.assertIn("one drawing per option", text)

    def test_no_recorded_theme(self):
        text = skill_text()
        self.assertIn("derive the theme from the project's existing styles", text)
        self.assertIn("creating the file if it is missing", text)
        self.assertIn("ask the owner to confirm it before drawing any option", text)
        self.assertIn("before drawing any option", text)
        self.assertIn("no UI", text)
        self.assertIn("three distinct overall themes", text)
        self.assertIn("write the chosen one to `## Theme`", text)

    def test_presentation(self):
        text = skill_text()
        self.assertIn("side by side", text)
        self.assertIn("private claude.ai design canvas", text)
        self.assertIn("always save the source files under `.harness/design/<short-name>/`, whether or not the canvas worked", text)
        self.assertIn("single local HTML page", text)
        self.assertIn("showing the three options side by side", text)
        self.assertIn("give the owner its path", text)
        self.assertIn("do not stop for this alone", text)

    def test_revise_loop(self):
        text = skill_text()
        self.assertIn("pick one option", text)
        self.assertIn("change one", text)
        self.assertIn("mix parts of two or more", text)
        self.assertIn("three new options", text)
        self.assertIn("no limit", text)
        self.assertIn("until the owner picks", text)

    def test_stack_agnostic_and_scope(self):
        text = skill_text()
        self.assertIn("are examples only", text)
        self.assertIn("Do not assume a stack", text)
        self.assertNotIn("CHOSEN", text)


if __name__ == "__main__":
    unittest.main()
