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


if __name__ == "__main__":
    unittest.main()
