#!/usr/bin/env python3
"""Static tests for the owner-run /harness:plan skill and implement no longer planning."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return " ".join((ROOT / name).read_text().split())


class PlanSkill(unittest.TestCase):
    """M1-AC3."""

    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / "skills/plan/SKILL.md").read_text()
        cls.text = read("skills/plan/SKILL.md")

    def test_frontmatter(self):
        lines = self.raw.splitlines()
        self.assertEqual(lines[0], "---")
        end = lines.index("---", 1)
        front = lines[1:end]
        self.assertIn("name: plan", front)
        self.assertTrue(any(l.startswith("description: ") for l in front))

    def test_phrases_present(self):
        for phrase in [
            "Open Questions",
            "harness:orchestrator",
            "generate milestones",
            "references/planning.md",
            "Adding a batch",
            "requirements missing milestone ownership",
            "per-batch full-browser-suite question",
            "Full suite: runs here (end of batch) — owner chose on <date>",
            "explicit yes",
            "no full run",
            "scripts/check-state.py",
            "STOP at the planning boundary",
            "do not implement",
            "/harness:implement",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)

    def test_nothing_to_plan_when_all_owned(self):
        self.assertIn("nothing to plan", self.text)

    def test_stops_after_planning(self):
        self.assertTrue(
            self.text.rstrip().endswith("STOP.")
            or "do not run `/harness:implement`" in self.text
        )


class ImplementNoLongerPlans(unittest.TestCase):
    """Part of M1-AC2."""

    @classmethod
    def setUpClass(cls):
        cls.text = read("skills/implement/SKILL.md")

    def test_does_not_invoke_orchestrator_to_plan(self):
        for phrase in [
            "invoke harness:orchestrator to do reconnaissance and generate milestones",
            "Invoke harness:orchestrator to generate milestones",
            "plans milestones",
            "STOP at the planning boundary",
        ]:
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, self.text)

    def test_stops_and_points_to_plan(self):
        self.assertIn("requirements missing milestone ownership", self.text)
        self.assertIn("/harness:plan", self.text)
        self.assertIn("run /harness:plan first", self.text)


if __name__ == "__main__":
    unittest.main()
