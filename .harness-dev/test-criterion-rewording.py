#!/usr/bin/env python3
"""Static tests for planning's criterion checks and the five rewording limits."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
BLOCKING = "### Blocking a milestone before any task is routed"


def read(name):
    return " ".join((ROOT / name).read_text().split())


class PlanningChecksEveryCriterion(unittest.TestCase):
    """M6-AC1."""

    HEADING = "### Every criterion checked before the plan is written"
    PHRASES = [
        HEADING,
        "names how it is tested (a test, a command or a recorded check)",
        "reachable in the project as it stands or after the milestone's own work",
        "against every other criterion in the plan",
        "reworded before the plan is written",
        "five rewording limits",
        "Blocking a milestone before any task is routed",
        "planning question for the owner",
    ]

    @classmethod
    def setUpClass(cls):
        cls.text = read("skills/implement/references/milestone-generation.md")

    def test_phrases_present(self):
        for phrase in self.PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)

    def test_heading_inside_generating_milestones(self):
        start = self.text.index("## Generating milestones")
        end = self.text.find(" ## ", start + 1)
        end = len(self.text) if end == -1 else end
        self.assertGreater(self.text.index(self.HEADING), start)
        self.assertLess(self.text.index(self.HEADING), end)


class OrchestratorRewordsWithinFiveLimits(unittest.TestCase):
    """M6-AC2."""

    PHRASES = [
        "A criterion you can safely reword is not a blocker.",
        "contradictory, unreachable or untestable",
        "at pick-up or mid-build",
        "without setting the milestone `BLOCKED`",
        "only if all five rewording limits hold",
        "the requirement's intent is unchanged",
        "no number or threshold is loosened",
        "no check is dropped",
        "it touches nothing about security, authentication, money or privacy",
        "it does not contradict `.harness/requirements.md`",
        "Otherwise the existing escalation rules apply unchanged.",
    ]

    @classmethod
    def setUpClass(cls):
        cls.text = read("agents/orchestrator.md")

    def test_phrases_present(self):
        for phrase in self.PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)

    def test_phrases_inside_blocking_section(self):
        start = self.text.index(BLOCKING)
        end = self.text.index(" ## ", start + 1)
        for phrase in self.PHRASES:
            with self.subTest(phrase=phrase):
                pos = self.text.index(phrase)
                self.assertGreater(pos, start)
                self.assertLess(pos, end)

    def test_existing_blocking_rules_kept(self):
        for phrase in (
            "Demonstrate the blocker, do not assert it.",
            "a suspicion is delegated like anything else",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)


class FixCycleUsesTheSameLimits(unittest.TestCase):
    """M6-AC3."""

    PHRASES = [
        "same five rewording limits",
        "Blocking a milestone before any task is routed",
        "existing escalation rules apply unchanged",
    ]

    def test_phrases_present(self):
        text = read("skills/implement/references/fix-cycle.md")
        for phrase in self.PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_orchestrator_heading_still_exists(self):
        self.assertIn(BLOCKING, read("agents/orchestrator.md"))


if __name__ == "__main__":
    unittest.main()
