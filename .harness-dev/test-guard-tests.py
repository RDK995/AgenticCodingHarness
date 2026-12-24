#!/usr/bin/env python3
"""Static tests for related and guard tests in worker and verifier validation."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    base = ROOT / "skills" / "implement" if name.startswith("references/") else ROOT / "agents"
    return " ".join((base / name).read_text().split())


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


class GuardTestRulesForOrchestrator(unittest.TestCase):
    """M2-AC2."""

    @classmethod
    def setUpClass(cls):
        cls.planning = read("references/planning.md")
        cls.fix = read("references/fix-cycle.md")
        cls.orch = read("orchestrator.md")

    def test_seed_rule_in_planning(self):
        t = self.planning
        self.assertIn("`.harness/guard-tests.md`", t)
        self.assertIn("guard-tests-template.md", t)
        self.assertIn("missing or empty", t)
        self.assertIn("pin an exact list, shape or registry", t)
        self.assertIn("scan finds nothing", t)
        self.assertIn("never blocks planning", t)

    def test_grow_rule_in_fix_cycle(self):
        t = self.fix
        self.assertIn("`.harness/guard-tests.md`", t)
        self.assertIn("existing test outside the task's files", t)
        self.assertIn("with the finding as its reason", t)

    def test_allow_rule_in_orchestrator(self):
        t = self.orch
        self.assertIn("pins an area the task adds to", t)
        self.assertIn("under the packet's `Files Allowed To Change`", t)
        self.assertIn("reason in its `Constraints`", t)
        self.assertIn("references/planning.md", t)
        self.assertIn("references/fix-cycle.md", t)

    def test_verifier_judgement_bullet(self):
        t = self.orch
        self.assertIn("`Command` include the packet's `Tests`", t)
        self.assertIn("related tests and covering guard tests", t)
        self.assertIn("never the whole suite", t)


if __name__ == "__main__":
    unittest.main()
