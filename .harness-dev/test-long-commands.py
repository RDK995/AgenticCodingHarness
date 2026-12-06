#!/usr/bin/env python3
"""Static tests for the long-command timeout rule in worker, verifier, reviewer."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return " ".join((ROOT / "agents" / name).read_text().split())


class LongCommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {n: read(n) for n in ("worker.md", "verifier.md", "reviewer.md")}

    def test_rule_present_in_each_agent(self):
        for name, text in self.files.items():
            with self.subTest(name):
                self.assertIn("BASH_MAX_TIMEOUT_MS", text)
                self.assertIn("600000 ms when unset", text)
                self.assertIn("one blocking foreground call", text)
                self.assertIn("`timeout` that covers", text)
                self.assertIn("serial shards", text)
                self.assertIn("fixed sleeps", text)
                self.assertIn("repeated polling", text)
                self.assertIn("pieces that each fit", text)
                self.assertIn("each run as one blocking call", text)

    def test_fixed_ten_minute_rule_retired(self):
        for name in ("worker.md", "verifier.md"):
            self.assertNotIn("explicit timeout of 600000", self.files[name])


if __name__ == "__main__":
    unittest.main()
