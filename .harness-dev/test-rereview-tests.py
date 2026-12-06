#!/usr/bin/env python3
"""Static tests for the second-or-later review cycle's test set in the reviewer."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return " ".join((ROOT / name).read_text().split())


class SecondCycleTestSetInReviewer(unittest.TestCase):
    """M4-AC1, M4-AC2."""

    PHRASES = [
        "A second or later review cycle does not run the whole suite",
        "the build and type checks",
        "the unit tests related to the files the `<Pre-correction>..HEAD` diff changes",
        "every test that failed in the previous cycle",
        "`Failed last cycle:`",
        "browser tests by the page rule applied to the correction diff",
        "the whole unit suite only when the correction touches shared test set-up, fixtures or test config",
        "say why",
    ]

    @classmethod
    def setUpClass(cls):
        cls.text = read("agents/reviewer.md")

    def test_phrases_present(self):
        for phrase in self.PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)

    def test_old_narrowed_cycle_whole_suite_wording_absent(self):
        self.assertNotIn("including a narrowed cycle-2 review", self.text)


if __name__ == "__main__":
    unittest.main()
