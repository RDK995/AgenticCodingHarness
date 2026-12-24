#!/usr/bin/env python3
"""Static tests for the page-to-test map template."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return " ".join((ROOT / name).read_text().split())


class PageTestsTemplate(unittest.TestCase):
    """M3-AC3."""

    TEMPLATE = "skills/implement/references/page-tests-template.md"

    @classmethod
    def setUpClass(cls):
        path = ROOT / cls.TEMPLATE
        cls.exists = path.is_file()
        cls.text = " ".join(path.read_text().split()) if cls.exists else ""

    def test_template_exists(self):
        self.assertTrue(self.exists, f"missing {self.TEMPLATE}")

    def test_names_project_file_and_owner_may_edit(self):
        self.assertIn("`.harness/page-tests.md`", self.text)
        self.assertIn("owner may edit", self.text)

    def test_seeded_by_scanning_browser_tests_for_pages(self):
        self.assertIn("seeds it by scanning the browser tests", self.text)
        self.assertIn("for the pages they visit", self.text)

    def test_updated_when_task_adds_or_changes_browser_test(self):
        self.assertIn("updates it whenever a task adds or changes a browser test", self.text)

    def test_entry_carries_page_and_browser_test_files(self):
        self.assertIn("- <page: route or screen name>", self.text)
        self.assertIn("files: <the page's own files or directories>", self.text)
        self.assertIn("tests: <browser test files>", self.text)

    def test_has_pages_section(self):
        self.assertIn("## Pages", self.text)
        self.assertIn("- None yet.", self.text)


class PageRulesInRoleAgents(unittest.TestCase):
    """M3-AC1, M3-AC2."""

    FILES = ["agents/worker.md", "agents/verifier.md", "agents/reviewer.md"]
    PHRASES = [
        "pages whose own files changed",
        "uses a changed shared part",
        "shows data from changed server, engine or rules code",
        "browser test file the diff adds or changes always runs",
        "no page is affected, no browser tests run",
        "`.harness/page-tests.md`",
        "together with import search",
    ]

    def test_each_file_states_page_rules(self):
        for name in self.FILES:
            text = read(name)
            for phrase in self.PHRASES:
                with self.subTest(file=name, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_reviewer_states_it_in_the_report(self):
        text = read("agents/reviewer.md")
        self.assertIn("no page affected — no browser tests run", text)
        self.assertIn("say so in the report", text)


class PageRulesForOrchestrator(unittest.TestCase):
    """M3-AC1, M3-AC2."""

    ORCH = [
        "pages whose own files changed",
        "uses a changed shared part",
        "shows data from changed server, engine or rules code",
        "browser test file the diff adds or changes always runs",
        "no page is affected, no browser tests run",
        "`.harness/page-tests.md`",
        "together with import search",
        "Whenever a task adds or changes a browser test",
        "`references/planning.md`",
    ]
    PLANNING = [
        "`.harness/page-tests.md`",
        "page-tests-template.md",
        "scanning the project's browser",
        "pages they visit",
        "carry on",
    ]

    def test_orchestrator_states_rules_and_map_update(self):
        text = read("agents/orchestrator.md")
        for phrase in self.ORCH:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertIn("seed", text)

    def test_planning_seeds_the_map(self):
        text = read("skills/implement/references/planning.md")
        for phrase in self.PLANNING:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
