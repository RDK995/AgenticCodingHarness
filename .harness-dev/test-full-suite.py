#!/usr/bin/env python3
"""Black-box tests for scripts/full-suite.py (full browser suite runner and report)."""

import ast
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "full-suite.py"

PASS_CMD = "echo ok-output; exit 0"
FAIL_CMD = (
    "echo 'FAILED tests/test_login.py::test_logs_in - AssertionError'; "
    "echo '  1) [chromium] › cart.spec.ts:4:3 › adds item'; exit 3"
)


def run(tmp, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", tmp, *args],
        capture_output=True, text=True,
    )


def reports(tmp):
    return sorted((Path(tmp) / ".harness" / "full-suite").glob("*.md"))


def write_settings(tmp, data):
    d = Path(tmp) / ".harness"
    d.mkdir(parents=True, exist_ok=True)
    (d / "settings.json").write_text(json.dumps(data))


class FullSuiteTests(unittest.TestCase):
    def test_passing_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run(tmp, "--command", PASS_CMD)
            self.assertEqual(r.returncode, 0, r.stderr)
            found = reports(tmp)
            self.assertEqual(len(found), 1)
            self.assertRegex(found[0].name, r"^\d{8}T\d{6}Z(-\d+)?\.md$")
            text = found[0].read_text()
            self.assertIn("- Command: `" + PASS_CMD + "`", text)
            self.assertIn("- Started: ", text)
            self.assertIn("- Duration: ", text)
            self.assertIn("- Exit status: 0", text)
            m = re.search(r"^- Log: (.+)$", text, re.M)
            self.assertIsNotNone(m)
            log = Path(tmp) / m.group(1).strip()
            self.assertTrue(log.is_file())
            self.assertIn("ok-output", log.read_text())
            self.assertIn("ok-output", r.stdout)

    def test_failing_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run(tmp, "--command", FAIL_CMD)
            self.assertNotEqual(r.returncode, 0)
            text = reports(tmp)[0].read_text()
            self.assertIn("- Exit status: 3", text)
            self.assertIn("- Result: FAIL", text)
            section = text.split("## Failing tests", 1)[1]
            self.assertIn("- tests/test_login.py::test_logs_in\n", section)
            self.assertIn("- [chromium] › cart.spec.ts:4:3 › adds item", section)

    def test_missing_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run(tmp)
            self.assertEqual(r.returncode, 2)
            self.assertIn("full_suite_command", r.stderr)
            self.assertIn("--command", r.stderr)
            self.assertEqual(reports(tmp), [])
        with tempfile.TemporaryDirectory() as tmp:
            write_settings(tmp, {"other": 1})
            r = run(tmp)
            self.assertEqual(r.returncode, 2)
            self.assertIn("full_suite_command", r.stderr)
            self.assertEqual(reports(tmp), [])

    def test_settings_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_settings(tmp, {"full_suite_command": "echo from-settings"})
            r = run(tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            found = reports(tmp)
            self.assertEqual(len(found), 1)
            self.assertIn("echo from-settings", found[0].read_text())
            self.assertIn("from-settings", found[0].with_suffix(".log").read_text())

    def test_command_flag_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_settings(tmp, {"full_suite_command": "echo from-settings"})
            r = run(tmp, "--command", "echo from-flag")
            self.assertEqual(r.returncode, 0, r.stderr)
            found = reports(tmp)
            text = found[0].read_text()
            self.assertIn("- Command: `echo from-flag`", text)
            log = found[0].with_suffix(".log").read_text()
            self.assertIn("from-flag", log)
            self.assertNotIn("from-settings", log)

    def test_standard_library_only(self):
        tree = ast.parse(SCRIPT.read_text())
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names.add(node.module.split(".")[0])
        names.discard("__future__")
        self.assertTrue(names)
        for n in names:
            self.assertIn(n, sys.stdlib_module_names)


class ReadmePipelineTests(unittest.TestCase):
    HEADING = "## Running the full browser suite"

    def section(self):
        text = (ROOT / "docs/guides/testing.md").read_text()
        self.assertIn(self.HEADING, text)
        body = text.split(self.HEADING, 1)[1]
        return body.split("\n## ", 1)[0]

    def test_readme_has_section(self):
        text = (ROOT / "docs/guides/testing.md").read_text()
        self.assertIn(self.HEADING, text)
        self.assertIn("scripts/full-suite.py", text)
        self.assertIn("full_suite_command", text)

    def test_readme_states_failure_fails_pipeline(self):
        text = (ROOT / "docs/guides/testing.md").read_text()
        self.assertIn("A failing suite exits non-zero, so it fails the pipeline.", text)

    def test_section_has_fenced_example_calling_script(self):
        body = self.section()
        blocks = re.findall(r"```.*?```", body, re.DOTALL)
        self.assertTrue(blocks, "section has no fenced code block")
        self.assertTrue(
            any("scripts/full-suite.py" in b for b in blocks),
            "no fenced code block mentions scripts/full-suite.py",
        )


if __name__ == "__main__":
    unittest.main()
