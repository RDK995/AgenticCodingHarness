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


if __name__ == "__main__":
    unittest.main()
