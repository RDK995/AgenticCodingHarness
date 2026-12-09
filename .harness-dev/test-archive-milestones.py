#!/usr/bin/env python3
"""Black-box tests for scripts/archive-milestones.py."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "scripts" / "archive-milestones.py"
CHECK = ROOT / "scripts" / "check-state.py"
PREAMBLE = "# Milestones\n\nIntro — kept as written.\n\n"


def section(mid, title, status, extra="", trailing="\n"):
    return (
        f"## {mid} — {title}\n\nStatus: {status}\n\n"
        f"### Outcome\n\nDid the thing → done, with — dashes.\n\n"
        f"### Acceptance Criteria\n\n- [x] {mid}-AC1 works\n\n"
        f"### Evidence\n\n- ran tests{extra}\n{trailing}"
    )


def stub(mid, title, status, more_follows=True):
    text = (
        f"## {mid} — {title}\n\nStatus: {status}\n\n"
        f"Detail: `.harness/archive/{mid}.md`\n"
    )
    return text + ("\n" if more_follows else "")


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / ".harness").mkdir()

    def setup(self, sections):
        """sections: list of (id, status, text). Writes fixture files."""
        self.sections = sections
        self.original = PREAMBLE + "".join(text for _, _, text in sections)
        milestones = {
            mid: {"status": status, "review_cycles": 0}
            for mid, status, _ in sections
        }
        state = {
            "schema_version": 1,
            "current_milestone": None,
            "requirements": {"FR1": sections[0][0]},
            "milestones": milestones,
        }
        self.state_bytes = json.dumps(state).encode()
        (self.root / ".harness" / "state.json").write_bytes(self.state_bytes)
        (self.root / ".harness" / "requirements.md").write_text(
            "# Requirements\n\n## Functional Requirements\n\n- [FR1] Thing\n\n"
            "## Acceptance Criteria\n"
        )
        self.milestones_path().write_bytes(self.original.encode())

    def milestones_path(self):
        return self.root / ".harness" / "milestones.md"

    def milestones_text(self):
        return self.milestones_path().read_bytes().decode()

    def archive_path(self, mid):
        return self.root / ".harness" / "archive" / f"{mid}.md"

    def run_archive(self):
        return subprocess.run(
            [sys.executable, str(ARCHIVE), "--root", str(self.root)],
            text=True,
            capture_output=True,
            check=False,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )

    def run_check(self):
        h = self.root / ".harness"
        return subprocess.run(
            [
                sys.executable, str(CHECK), str(h / "state.json"),
                "--milestones", str(h / "milestones.md"),
                "--requirements", str(h / "requirements.md"),
            ],
            text=True, capture_output=True, check=False,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )

    def original_slice(self, mid):
        """Slice a section out of the original text by heading position."""
        starts = [(m.start(), m.group(1)) for m in re.finditer(r"(?m)^## (M\S+) —", self.original)]
        for i, (start, found) in enumerate(starts):
            if found == mid:
                end = starts[i + 1][0] if i + 1 < len(starts) else len(self.original)
                return self.original[start:end]
        raise KeyError(mid)

    def assert_archived(self, mid, title, status, more_follows=True):
        self.assertEqual(
            self.archive_path(mid).read_bytes().decode(), self.original_slice(mid)
        )
        self.assertIn(stub(mid, title, status, more_follows), self.milestones_text())

    def assert_untouched(self, mid):
        self.assertIn(self.original_slice(mid), self.milestones_text())
        self.assertFalse(self.archive_path(mid).exists())

    def test_ac1_archives_all_but_last_settled(self):
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE", trailing="\n\n")),
            ("M3", "DONE", section("M3", "Three", "DONE")),
            ("M4", "DONE", section("M4", "Four", "DONE")),
            ("M5", "IN_PROGRESS", section("M5", "Five", "IN_PROGRESS")),
        ])
        self.assertEqual(self.run_check().returncode, 0)
        done = self.run_archive()
        self.assertEqual(done.returncode, 0, done.stderr)
        for mid, title in (("M1", "One"), ("M2", "Two"), ("M3", "Three")):
            self.assert_archived(mid, title, "DONE")
        expected = (
            PREAMBLE
            + stub("M1", "One", "DONE") + stub("M2", "Two", "DONE")
            + stub("M3", "Three", "DONE")
            + self.original_slice("M4") + self.original_slice("M5")
        )
        self.assertEqual(self.milestones_text(), expected)
        self.assertFalse(self.archive_path("M4").exists())
        self.assertFalse(self.archive_path("M5").exists())
        check = self.run_check()
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertEqual((self.root / ".harness" / "state.json").read_bytes(), self.state_bytes)

    def test_ac2_blocked_active_deferred_split_and_combined(self):
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", "BLOCKED", section("M2", "Two", "BLOCKED")),
            ("M3", "DEFERRED", section("M3", "Three", "DEFERRED")),
            ("M6a", "DONE", section("M6a", "Part a", "DONE")),
            ("M6b", "DONE", section("M6b", "Part b", "DONE")),
            ("M7", "DONE", section("M7", "Built on feature/auth", "DONE")),
            ("M8", "DEFERRED", section("M8", "Eight", "DEFERRED")),
            ("M9", "BLOCKED", section("M9", "Nine", "BLOCKED")),
            ("M10", "TODO", section("M10", "Ten", "TODO")),
        ])
        self.assertEqual(self.run_check().returncode, 0)
        done = self.run_archive()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_archived("M1", "One", "DONE")
        self.assert_archived("M3", "Three", "DEFERRED")
        self.assert_archived("M6a", "Part a", "DONE")
        self.assert_archived("M6b", "Part b", "DONE")
        self.assert_archived("M7", "Built on feature/auth", "DONE")
        for mid in ("M2", "M8", "M9", "M10"):
            self.assert_untouched(mid)
        self.assertEqual(self.run_check().returncode, 0)
        self.assertEqual((self.root / ".harness" / "state.json").read_bytes(), self.state_bytes)

    def test_deferred_last_settled_stays_full_predecessor_archived(self):
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", "DEFERRED", section("M2", "Two", "DEFERRED")),
            ("M3", "IN_PROGRESS", section("M3", "Three", "IN_PROGRESS")),
        ])
        self.assertEqual(self.run_archive().returncode, 0)
        self.assert_archived("M1", "One", "DONE")
        self.assert_untouched("M2")
        self.assert_untouched("M3")

    def test_last_section_that_is_archived_has_no_trailing_blank(self):
        # Settled sections after the most recent settled one do not exist, so a
        # last-in-file stub only occurs via a non-settled tail; check the plain case.
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
        ])
        self.assertEqual(self.run_archive().returncode, 0)
        self.assertEqual(
            self.milestones_text(),
            PREAMBLE + stub("M1", "One", "DONE") + self.original_slice("M2"),
        )

    def test_idempotent(self):
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
            ("M3", "DONE", section("M3", "Three", "DONE")),
            ("M4", "TODO", section("M4", "Four", "TODO")),
        ])
        self.assertEqual(self.run_archive().returncode, 0)
        after = self.milestones_text()
        archive = self.archive_path("M1").read_bytes()
        second = self.run_archive()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("nothing to archive", second.stdout)
        self.assertEqual(self.milestones_text(), after)
        self.assertEqual(self.archive_path("M1").read_bytes(), archive)

    def test_existing_archive_with_different_bytes_refuses(self):
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
            ("M3", "DONE", section("M3", "Three", "DONE")),
        ])
        (self.root / ".harness" / "archive").mkdir()
        self.archive_path("M2").write_bytes(b"different\n")
        completed = self.run_archive()
        self.assertNotEqual(completed.returncode, 0)
        self.assertTrue(completed.stderr.strip())
        self.assertEqual(self.milestones_text(), self.original)
        self.assertEqual(self.archive_path("M2").read_bytes(), b"different\n")
        self.assertFalse(self.archive_path("M1").exists())

    def test_existing_archive_with_same_bytes_is_accepted(self):
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
        ])
        (self.root / ".harness" / "archive").mkdir()
        self.archive_path("M1").write_bytes(self.original_slice("M1").encode())
        self.assertEqual(self.run_archive().returncode, 0)
        self.assert_archived("M1", "One", "DONE")


if __name__ == "__main__":
    unittest.main()
