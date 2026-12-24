#!/usr/bin/env python3
"""Static tests for the owner's per-batch full browser suite line in the reviewer."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return " ".join((ROOT / name).read_text().split())


class ReviewerRunsFullSuiteOnlyOnOwnersLine(unittest.TestCase):
    """M5-AC2, M5-AC3."""

    PHRASES = [
        "Full suite: runs here (end of batch) — owner chose on <date>",
        "full_suite_command",
        "scripts/full-suite.py",
        "Without that line, never run the whole browser suite",
        "Browser (end-to-end) tests run page by page",
        "never decide either on your own judgement",
        "A second or later review cycle never runs the full browser suite",
    ]

    FORBIDDEN = [
        "per_batch",
        "on_request",
        "Deferred suite:",
        "Full suite: requested by the human",
        "Impact:",
    ]

    @classmethod
    def setUpClass(cls):
        cls.text = read("agents/reviewer.md")

    def test_phrases_present(self):
        for phrase in self.PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)

    def test_retired_strings_absent(self):
        for phrase in self.FORBIDDEN:
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, self.text)


class PlanningAsksOwnerOncePerBatch(unittest.TestCase):
    """M5-AC1."""

    PHRASES = {
        "skills/implement/references/milestone-generation.md": [
            "### Full browser suite: ask once per batch",
            "planning hand-back",
            "Full suite: runs here (end of batch) — owner chose on <date>",
            "first line of that milestone's `### Validation`",
            "Only an explicit yes",
            "means no full run",
            "full_suite_command",
            "scripts/full-suite.py",
        ],
        "skills/plan/SKILL.md": [
            "per-batch full-browser-suite question",
            "Full suite: runs here (end of batch) — owner chose on <date>",
            "explicit yes",
            "no full run",
        ],
    }

    def test_phrases_present(self):
        for name, phrases in self.PHRASES.items():
            text = read(name)
            for phrase in phrases:
                with self.subTest(file=name, phrase=phrase):
                    self.assertIn(phrase, text)


class RetiredSuiteSettingsGone(unittest.TestCase):
    """M5-AC3."""

    FORBIDDEN = [
        "per_batch",
        "on_request",
        "Deferred suite:",
        "Full suite: requested by the human",
        '"full_suite":',
    ]

    def test_no_retired_string_under_agents_or_skills(self):
        for top in ("agents", "skills"):
            for path in sorted((ROOT / top).rglob("*")):
                if not path.is_file():
                    continue
                try:
                    text = path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    continue
                for forbidden in self.FORBIDDEN:
                    with self.subTest(file=str(path.relative_to(ROOT)), string=forbidden):
                        self.assertNotIn(forbidden, text)

    def test_orchestrator_and_reviewer_phrases(self):
        orchestrator = read("agents/orchestrator.md")
        self.assertIn("Never write a `Full suite:` line yourself", orchestrator)
        self.assertIn("Full browser suite: ask once per batch", orchestrator)
        self.assertIn(
            "except on the owner's per-batch line", read("agents/reviewer.md")
        )

    def test_full_suite_command_documented(self):
        for name in ("skills/implement/references/milestone-generation.md", "agents/reviewer.md"):
            text = read(name)
            for phrase in ("full_suite_command", "scripts/full-suite.py"):
                with self.subTest(file=name, phrase=phrase):
                    self.assertIn(phrase, text)


class PlanStopsAtPlanningBoundary(unittest.TestCase):
    """The owner's answer must be able to reach the batch's first review."""

    def test_stops_before_implementing_after_planning(self):
        text = read("skills/plan/SKILL.md")
        planning = text[text.index("invoke harness:orchestrator to do reconnaissance"):]
        self.assertIn("STOP at the planning boundary", planning)
        self.assertIn("do not implement", planning)
        self.assertIn("record any yes before the owner runs it", planning)


class AddingABatchAsksAndStops(unittest.TestCase):
    """A batch added to an existing plan gets the same question and stop."""

    def test_skill_routes_unowned_requirements_to_a_batch(self):
        text = read("skills/plan/SKILL.md")
        self.assertIn("requirements missing milestone ownership", text)
        self.assertIn("for a missing plan below, from BLOCKED through the planning-boundary STOP", text)

    def test_planning_and_orchestrator_describe_adding_a_batch(self):
        planning = read("skills/implement/references/milestone-generation.md")
        self.assertIn("### Adding a batch", planning)
        self.assertIn("Existing milestones are not renumbered, rewritten or reordered", planning)
        self.assertIn("the return ends with the full browser suite question", planning)
        self.assertIn('"Adding a batch"', read("agents/orchestrator.md"))


if __name__ == "__main__":
    unittest.main()
