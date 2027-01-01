#!/usr/bin/env python3
"""Text tests for the README section on new work while earlier work is unfinished (M28-AC5, FR70, AC30)."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
HEADING = "## New work while earlier work is unfinished"
NEXT_HEADING = "## Running loops in parallel"


def read(name):
    return " ".join((ROOT / name).read_text().split())


def sentences(text):
    return re.split(r"(?<=\.)\s+", text)


class HeldReadmeSection(unittest.TestCase):
    """M28-AC5: README describes the holding file and when new work gets its own copy."""

    @classmethod
    def setUpClass(cls):
        text = read("docs/guides/features.md")
        start = text.find(HEADING)
        end = text.find(NEXT_HEADING, start + 1) if start != -1 else -1
        features = text.find("## Features")
        cls.found = start != -1 and end != -1 and features != -1 and features < start < end
        cls.section = text[start:end] if cls.found else ""

    def assertSentence(self, *phrases):
        matches = [s for s in sentences(self.section.lower()) if all(p.lower() in s for p in phrases)]
        self.assertTrue(matches, f"no sentence in the section contains all of: {phrases}")

    def test_section_sits_between_features_and_parallel_loops(self):
        self.assertTrue(self.found, "missing '## New work while earlier work is unfinished' between '## Features' and '## Running loops in parallel'")

    def test_names_the_holding_file(self):
        self.assertIn(".harness/next-requirements.md", self.section)

    def test_defines_unfinished_work(self):
        self.assertSentence("unfinished", "DONE", "BLOCKED", "milestone")
        self.assertSentence("unfinished", "implement loop", "running")

    def test_roasting_writes_holding_file_when_unfinished(self):
        self.assertSentence("roast-requirements", "writes", ".harness/next-requirements.md", "unfinished")
        self.assertSentence("roast-requirements", "instead of", ".harness/requirements.md")

    def test_roasting_commits_nothing_and_adds_to_same_file(self):
        self.assertSentence("roast-requirements", "commits nothing")
        self.assertSentence("roasting again", "same file")

    def test_loop_ignores_and_never_commits_holding_file(self):
        self.assertSentence("implement loop", "ignores", ".harness/next-requirements.md")
        self.assertSentence("implement loop", "never commits", ".harness/next-requirements.md")

    def test_plan_gives_own_copy_from_main_while_unfinished(self):
        self.assertSentence("/harness:plan", "unfinished", "own copy", "feature worktree", "main branch")
        self.assertSentence("own copy", "even for a single feature")

    def test_plan_shows_features_and_answers_yes_adjust_no(self):
        self.assertSentence("/harness:plan", "shows the features first")
        self.assertSentence("yes", "creates them", "removes the holding file")
        self.assertSentence("adjust", "shows them again")
        self.assertSentence("no", "creates nothing", "keeps the file")

    def test_unfinished_dependency_offers_own_copy_anyway_or_wait(self):
        self.assertSentence("only an unfinished milestone delivers", "own copy anyway", "wait")

    def test_plan_folds_holding_file_once_nothing_unfinished(self):
        self.assertSentence("/harness:plan", "once nothing is unfinished", "folds", ".harness/requirements.md", "removes the file")
        self.assertSentence("folds", "single feature", "current checkout")


if __name__ == "__main__":
    unittest.main()
