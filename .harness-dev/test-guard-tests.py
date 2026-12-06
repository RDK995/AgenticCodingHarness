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


class GuardTestsTemplate(unittest.TestCase):
    """M2-AC3."""

    TEMPLATE = "skills/implement/references/guard-tests-template.md"

    @classmethod
    def setUpClass(cls):
        path = ROOT / cls.TEMPLATE
        cls.exists = path.is_file()
        cls.text = " ".join(path.read_text().split()) if cls.exists else ""

    def test_template_exists(self):
        self.assertTrue(self.exists, f"missing {self.TEMPLATE}")

    def test_names_project_file_and_owner_may_edit(self):
        self.assertIn("`.harness/guard-tests.md`", self.text)
        self.assertIn("owner may edit", self.text)

    def test_entry_carries_reason_field(self):
        self.assertIn("reason:", self.text)

    def test_names_pin_kinds(self):
        self.assertIn("list", self.text)
        self.assertIn("shape", self.text)
        self.assertIn("registry", self.text)


if __name__ == "__main__":
    unittest.main()
