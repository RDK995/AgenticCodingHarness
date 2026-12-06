#!/usr/bin/env python3
"""Static tests for related and guard tests in worker and verifier validation."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return " ".join((ROOT / "agents" / name).read_text().split())


class RelatedAndGuardTestsInWorkerAndVerifier(unittest.TestCase):
    """M2-AC1."""

    @classmethod
    def setUpClass(cls):
        cls.files = {n: read(n) for n in ("worker.md", "verifier.md")}

    def test_runs_packet_tests_related_tests_and_guard_tests(self):
        for name, text in self.files.items():
            with self.subTest(name):
                self.assertIn("packet's `Tests`", text)
                self.assertIn("tests related to the files", text)
                self.assertIn("`vitest related`", text)
                self.assertIn("`jest --findRelatedTests`", text)
                self.assertIn("test files that import a changed file", text)
                self.assertIn("`.harness/guard-tests.md`", text)
                self.assertIn("guard test", text)
                self.assertIn("covers a changed area", text)


if __name__ == "__main__":
    unittest.main()
