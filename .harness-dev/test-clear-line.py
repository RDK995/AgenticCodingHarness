#!/usr/bin/env python3
"""Tests that each owner-run skill's closing message tells the owner to /clear before the next step."""

import re
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def skill(name):
    return (ROOT / "skills" / name / "SKILL.md").read_text()


def section(text, heading):
    """Text from the '## <heading>' line to the next '## ' heading or the end."""
    match = re.search(r"(?m)^## " + re.escape(heading) + r"\n(.*?)(?=^## |\Z)", text, re.S)
    assert match, "no '## %s' section" % heading
    return match.group(1)


def design_step_13(text):
    match = re.search(r"(?ms)^13\. .*?(?=^## )", text)
    assert match, "no step 13"
    return match.group(0)


class ClearLine(unittest.TestCase):
    def test_roast_requirements(self):
        closing = section(skill("roast-requirements"), "Closing message")
        self.assertIn("/clear", closing)
        self.assertIn("/harness:plan", closing)

    def test_plan(self):
        closing = section(skill("plan"), "Closing message")
        self.assertIn("/clear", closing)
        self.assertIn("/harness:implement", closing)
        self.assertIn("answer", closing)
        self.assertIn("full-suite question", closing)
        self.assertIn("answers that question first", closing)
        self.assertLess(closing.index("answers that question first"), closing.index("Only after that answer"))
        self.assertIn("`/clear`", closing[closing.index("Only after that answer"):])
        self.assertIn("`/harness:plan` again", closing)

    def test_design(self):
        step = design_step_13(skill("design"))
        direct = step.split("started by the owner directly", 1)[1]
        roast = step.split("started from roast-requirements", 1)[1].split("started by the owner directly", 1)[0]
        self.assertIn("/clear", direct)
        self.assertIn("/harness:roast-requirements", direct)
        self.assertIn("requirement text", direct)
        self.assertNotIn("/clear", roast)

    def test_combine_features(self):
        closing = section(skill("combine-features"), "Closing message")
        self.assertIn("/clear", closing)
        self.assertIn("/harness:implement", closing)
        self.assertIn("next step", closing)
        self.assertIn("`/harness:combine-features` again", closing)

    def test_full_suite(self):
        closing = section(skill("full-suite"), "Closing message")
        self.assertIn("/clear", closing)
        self.assertIn("/harness:implement", closing)
        self.assertIn("step 7", closing)
        self.assertIn("answers that question first", closing)
        self.assertLess(closing.index("answers that question first"), closing.index("Only after that answer"))
        self.assertIn("`/clear`", closing[closing.index("Only after that answer"):])


if __name__ == "__main__":
    unittest.main()
