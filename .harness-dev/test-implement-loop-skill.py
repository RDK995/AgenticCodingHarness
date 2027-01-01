#!/usr/bin/env python3
"""Static checks for the /harness:implement-loop skill file."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "implement-loop" / "SKILL.md"
README = ROOT / "docs/guides/features.md"

COMMANDS = [
    'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/implement-loop.py" start',
    'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/implement-loop.py" status',
    'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/implement-loop.py" stop',
]

USAGE_LIMIT_FACTS = [
    "12 hours",
    "2 minutes",
    "by itself",
    "one notification",
    "reset time",
    "waiting for the usage limit to reset",
    "`status`",
    "`stop`",
    "ends the wait",
    "stops as before",
]


def usage_limit_paragraphs(text):
    """Return the paragraphs that mention the usage limit, with line wraps collapsed."""
    paragraphs = [p for p in text.split("\n\n") if "usage limit" in p]
    return " ".join(" ".join(paragraphs).split())


class ImplementLoopSkillTests(unittest.TestCase):
    def test_skill_file_exists(self):
        self.assertTrue(SKILL.is_file(), f"missing {SKILL}")

    def test_frontmatter_has_name_and_description(self):
        text = SKILL.read_text(encoding="utf-8")
        parts = text.split("---\n", 2)
        self.assertGreaterEqual(len(parts), 3, "frontmatter must be delimited by --- lines")
        self.assertEqual(parts[0], "", "file must start with the --- frontmatter line")
        fields = {}
        for line in parts[1].splitlines():
            if ":" in line:
                key, _, value = line.partition(":")
                fields[key.strip()] = value.strip()
        self.assertEqual(fields.get("name"), "implement-loop")
        self.assertTrue(fields.get("description"), "description must be non-empty")

    def test_body_contains_each_driver_command(self):
        body = SKILL.read_text(encoding="utf-8").split("---\n", 2)[2]
        for command in COMMANDS:
            self.assertIn(command, body)

    def test_skill_describes_usage_limit_wait(self):
        section = usage_limit_paragraphs(SKILL.read_text(encoding="utf-8"))
        self.assertTrue(section, "SKILL.md must describe the usage limit wait")
        for fact in USAGE_LIMIT_FACTS:
            self.assertIn(fact, section, f"usage limit wait text must mention {fact!r}")

    def test_readme_describes_usage_limit_wait(self):
        section = usage_limit_paragraphs(README.read_text(encoding="utf-8"))
        self.assertTrue(section, "README.md must describe the usage limit wait")
        for fact in USAGE_LIMIT_FACTS:
            self.assertIn(fact, section, f"usage limit wait text must mention {fact!r}")


if __name__ == "__main__":
    unittest.main()
