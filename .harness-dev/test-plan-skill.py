#!/usr/bin/env python3
"""Static tests for the owner-run /harness:plan skill and implement no longer planning."""

from pathlib import Path
import re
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

    def test_refuses_on_open_questions(self):
        self.assertIn("IF Open Questions != None", self.text)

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

    def test_missing_milestones_stops_and_points_to_plan(self):
        start_marker = "Read .harness/milestones.md"
        end_marker = "IF present:"
        start = self.text.find(start_marker)
        end = self.text.find(end_marker)
        self.assertNotEqual(start, -1, "missing 'Read .harness/milestones.md'")
        self.assertNotEqual(end, -1, "missing 'IF present:'")
        self.assertLess(start, end)
        branch = self.text[start:end]
        self.assertIn("IF missing:", branch)
        self.assertIn("STOP", branch)
        self.assertIn("run /harness:plan first", branch)

    def test_unowned_requirement_stops_and_points_to_plan(self):
        start = self.text.find("IF present:")
        self.assertNotEqual(start, -1, "missing 'IF present:'")
        branch = self.text[start:start + 600]
        self.assertIn("requirements missing milestone ownership", branch)
        self.assertIn("STOP", branch)
        self.assertIn("run /harness:plan first", branch)


class LoopAndOrchestratorOwnerRun(unittest.TestCase):
    """M1-AC2 (part): planning is owner-run through /harness:plan."""

    def test_loop_skill_says_planning_is_owner_run(self):
        text = read("skills/implement-loop/SKILL.md")
        self.assertIn("/harness:plan", text)
        self.assertIn("owner-run", text)

    def test_orchestrator_says_planning_is_owner_run(self):
        raw = (ROOT / "agents/orchestrator.md").read_text()
        text = read("agents/orchestrator.md")
        self.assertIn("/harness:plan", text)
        self.assertIn("owner-run", text)
        self.assertLessEqual(len(raw.splitlines()), 720)


class RoastClosingMessage(unittest.TestCase):
    """M1-AC4 / FR1: roasting offers no feature step and ends by pointing to /harness:plan."""

    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / "skills/roast-requirements/SKILL.md").read_text()
        cls.text = read("skills/roast-requirements/SKILL.md")

    def test_offers_no_feature_marking_step(self):
        for line in self.raw.splitlines():
            with self.subTest(line=line):
                self.assertFalse("feature" in line and "mark" in line.lower())

    def test_keeps_existing_questions_and_gate(self):
        for sentence in [
            "## Step 3 — Ask only what matters",
            "## Requirements Gate",
            "Open Questions != None",
            "Minor technical decisions the human wasn't asked about do not block this gate.",
        ]:
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, self.raw)

    def test_closing_message_is_last_and_points_to_plan(self):
        headings = [m.start() for m in re.finditer(r"(?m)^## ", self.raw)]
        self.assertTrue(headings)
        last_section = self.raw[headings[-1]:]
        self.assertIn("/harness:plan", last_section)


class FeatureSplitYes(unittest.TestCase):
    """M2-AC4."""

    @classmethod
    def setUpClass(cls):
        text = read("skills/plan/SKILL.md")
        marker = "After the owner's yes to a feature split"
        cls.found = marker in text
        cls.section = text[text.find(marker):] if cls.found else ""

    def test_section_heading_is_found(self):
        self.assertTrue(self.found, "missing 'After the owner's yes to a feature split'")

    def test_steps_appear_in_order(self):
        steps = [
            "scripts/start-features.py",
            "inside its worktree",
            "harness:orchestrator",
            "full-browser-suite question",
            "scripts/check-state.py",
            "Commit the plan on `feature/<name>`",
        ]
        position = -1
        for step in steps:
            with self.subTest(step=step):
                index = self.section.find(step)
                self.assertNotEqual(index, -1, f"missing {step!r} after the heading")
                self.assertGreater(index, position, f"{step!r} is out of order")
                position = index

    def test_gated_on_explicit_yes_and_creates_nothing_on_refusal(self):
        self.assertIn("explicit yes", self.section)
        self.assertIn("nothing was created", self.section)


class PlanningReferenceOwnerRun(unittest.TestCase):
    """Part of M1-AC2: the planning reference names /harness:plan as the stop."""

    def test_planning_hand_back_names_plan_skill(self):
        text = read("agents/references/planning.md")
        self.assertIn("/harness:plan", text)
        self.assertNotIn("the loop and the implement skill both stop on", text)


if __name__ == "__main__":
    unittest.main()
