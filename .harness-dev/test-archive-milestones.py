#!/usr/bin/env python3
"""Black-box tests for scripts/archive-milestones.py."""

import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "scripts" / "archive-milestones.py"
CHECK = ROOT / "scripts" / "check-state.py"
SKILL = ROOT / "skills" / "implement" / "SKILL.md"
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


def long_stub(mid, title, status, after="", more_follows=True):
    text = (
        f"## {mid} — {title}\n\nStatus: {status}\n\n"
        f"### Outcome\n\nShipped {mid} → done, with — dashes.\n\n"
        f"Detail: `.harness/archive/{mid}.md`\n{after}"
    )
    return text + ("\n" if more_follows else "")


def outcome_block(mid):
    return f"### Outcome\n\nShipped {mid} → done, with — dashes.\n"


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
        completed = subprocess.run(
            [sys.executable, str(ARCHIVE), "--root", str(self.root)],
            text=True,
            capture_output=True,
            check=False,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        self.assertEqual(
            (self.root / ".harness" / "state.json").read_bytes(), self.state_bytes
        )
        return completed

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

    def test_stub_is_followed_by_the_full_last_settled_section(self):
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
    # M11-AC3: shrink longer stubs, copy a missing Outcome, wc -l, no-loss refusal.

    def write_archive(self, mid, content):
        (self.root / ".harness" / "archive").mkdir(exist_ok=True)
        self.archive_path(mid).write_bytes(content.encode())

    def snapshot(self):
        files = {}
        for path in sorted((self.root / ".harness").rglob("*")):
            if path.is_file():
                files[str(path)] = path.read_bytes()
        return files

    def test_outcome_present_shrinks_stub_archive_unchanged(self):
        self.setup([
            ("M1", "DONE", long_stub("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
        ])
        archived = "## M1 — One\n\nStatus: DONE\n\n" + outcome_block("M1") + "\nmore\n"
        self.write_archive("M1", archived)
        done = self.run_archive()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.archive_path("M1").read_bytes(), archived.encode())
        self.assertEqual(
            self.milestones_text(), PREAMBLE + stub("M1", "One", "DONE") + self.original_slice("M2")
        )
        self.assertIn("shrank stub M1", done.stdout)
        self.assertNotIn("copied Outcome", done.stdout)
        self.assertEqual(self.run_check().returncode, 0)

    def test_outcome_missing_is_copied_then_stub_shrunk(self):
        self.setup([
            ("M1", "DONE", long_stub("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
        ])
        old = "## M1 — One\n\nStatus: DONE\n"
        self.write_archive("M1", old)
        done = self.run_archive()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(
            self.archive_path("M1").read_bytes().decode(), old + "\n" + outcome_block("M1")
        )
        self.assertEqual(
            self.milestones_text(), PREAMBLE + stub("M1", "One", "DONE") + self.original_slice("M2")
        )
        self.assertIn("copied Outcome of M1 into .harness/archive/M1.md", done.stdout)
        # No-loss: every removed non-blank line is in the archive.
        archive_lines = set(self.archive_path("M1").read_text().splitlines())
        new_lines = set(self.milestones_text().splitlines())
        for line in long_stub("M1", "One", "DONE").splitlines():
            if line.strip() and line not in new_lines:
                self.assertIn(line, archive_lines)
        self.assertEqual(self.run_check().returncode, 0)

    def test_missing_archive_file_is_created_with_the_block(self):
        self.setup([
            ("M1", "DONE", long_stub("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
        ])
        done = self.run_archive()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.archive_path("M1").read_bytes().decode(), outcome_block("M1"))

    def test_last_settled_longer_stub_is_left_unchanged(self):
        self.setup([
            ("M1", "DONE", stub("M1", "One", "DONE")),
            ("M2", "DONE", long_stub("M2", "Two", "DONE")),
            ("M3", "TODO", section("M3", "Three", "TODO")),
        ])
        before = self.snapshot()
        done = self.run_archive()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_three_line_stub_left_unchanged_and_idempotent_after_shrink(self):
        self.setup([
            ("M1", "DONE", long_stub("M1", "One", "DONE")),
            ("M2", "DONE", stub("M2", "Two", "DONE")),
            ("M3", "DONE", section("M3", "Three", "DONE")),
        ])
        self.write_archive("M1", outcome_block("M1"))
        self.write_archive("M2", "x\n")
        self.assertEqual(self.run_archive().returncode, 0)
        after = self.snapshot()
        second = self.run_archive()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertIn("nothing to archive", second.stdout)
        self.assertEqual(self.snapshot(), after)
        self.assertEqual(self.archive_path("M2").read_bytes(), b"x\n")

    def test_link_into_a_features_archive_counts_as_archived_and_is_left_alone(self):
        filed = "Detail: `.harness/archive/features/lines/archive/{}.md`"
        text = (PREAMBLE + stub("M1", "One", "DONE") + long_stub("M2", "Two", "DONE") + section("M3", "Three", "DONE"))
        for mid in ("M1", "M2"):
            text = text.replace(f"Detail: `.harness/archive/{mid}.md`", filed.format(mid))
        path = self.root / ".harness" / "milestones.md"
        path.write_text(text)
        old = self.root / ".harness" / "archive" / "M1.md"
        old.parent.mkdir()
        old.write_text("main's older copy\n")
        r = subprocess.run([sys.executable, str(ARCHIVE), "--root", str(self.root)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(path.read_text(), text)
        self.assertEqual(old.read_text(), "main's older copy\n")

    def test_wc_counts_are_printed(self):
        self.setup([
            ("M1", "DONE", long_stub("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
            ("M3", "DONE", section("M3", "Three", "DONE")),
        ])
        self.write_archive("M1", "## M1 — One\n")
        before = self.original.count("\n")
        done = self.run_archive()
        self.assertEqual(done.returncode, 0, done.stderr)
        after = self.milestones_text().count("\n")
        self.assertIn(f".harness/milestones.md: {before} -> {after} lines (wc -l)", done.stdout)
        for mid in ("M1", "M2"):
            count = self.archive_path(mid).read_bytes().decode().count("\n")
            self.assertIn(f".harness/archive/{mid}.md: {count} lines (wc -l)", done.stdout)
        self.assertNotIn(".harness/archive/M3.md", done.stdout)

    def test_wc_counts_printed_on_noop(self):
        self.setup([
            ("M1", "DONE", stub("M1", "One", "DONE")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
        ])
        done = self.run_archive()
        count = self.original.count("\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(f".harness/milestones.md: {count} -> {count} lines (wc -l)", done.stdout)
        self.assertNotIn(".harness/archive/", done.stdout.replace("milestones", ""))

    def test_line_that_would_be_lost_refuses_and_changes_nothing(self):
        self.setup([
            ("M1", "DONE", long_stub("M1", "One", "DONE", after="Note: merged early\n")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
            ("M3", "DONE", section("M3", "Three", "DONE")),
            ("M4", "TODO", section("M4", "Four", "TODO")),
        ])
        self.write_archive("M1", outcome_block("M1"))
        before = self.snapshot()
        done = self.run_archive()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("M1", done.stderr)
        self.assertIn("Note: merged early", done.stderr)
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.archive_path("M2").exists())

    def test_extra_line_present_in_archive_is_accepted(self):
        self.setup([
            ("M1", "DONE", long_stub("M1", "One", "DONE", after="Note: merged early\n")),
            ("M2", "DONE", section("M2", "Two", "DONE")),
        ])
        archived = outcome_block("M1") + "\nNote: merged early\n"
        self.write_archive("M1", archived)
        self.assertEqual(self.run_archive().returncode, 0)
        self.assertEqual(self.archive_path("M1").read_bytes(), archived.encode())
        self.assertEqual(
            self.milestones_text(), PREAMBLE + stub("M1", "One", "DONE") + self.original_slice("M2")
        )

    # M12-AC1/AC2: the command comes from the implement skill's DONE step.

    def skill_command(self):
        text = SKILL.read_text()
        start = text.index("## Finalising a passing milestone")
        end = text.index("\n## ", start + 1)
        final = text[start:end]
        commands = [
            c for c in re.findall(r"`([^`]*archive-milestones\.py[^`]*)`", final)
            if c.startswith("python3 ")
        ]
        self.assertEqual(len(commands), 1, commands)
        command = commands[0]
        at = final.index(command)
        self.assertGreater(at, final.index("Set the milestone to `DONE`"))
        self.assertLess(at, final.index("check-state.py", at - 1))
        closing = text.index("## Closing the milestone branch")
        self.assertLess(start + at, closing + text[closing:].index("M<n> DONE"))
        argv = shlex.split(command.replace("${CLAUDE_PLUGIN_ROOT}", str(ROOT)))
        argv[0] = sys.executable
        return argv

    def run_skill_command(self):
        return subprocess.run(
            self.skill_command(), cwd=self.root, text=True, capture_output=True,
            check=False, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )

    def check_done_step(self, m2_status):
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", m2_status, section("M2", "Two", m2_status)),
            ("M3", "TODO", section("M3", "Three", "TODO")),
            ("M4", "BLOCKED", section("M4", "Four", "BLOCKED")),
        ])
        self.assertEqual(self.run_check().returncode, 0)
        done = self.run_skill_command()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(
            self.archive_path("M1").read_bytes(), self.original_slice("M1").encode()
        )
        self.assertEqual(
            self.milestones_text(),
            PREAMBLE + stub("M1", "One", "DONE") + self.original_slice("M2")
            + self.original_slice("M3") + self.original_slice("M4"),
        )
        for mid in ("M2", "M3", "M4"):
            self.assertFalse(self.archive_path(mid).exists())
        check = self.run_check()
        self.assertEqual(check.returncode, 0, check.stderr)

    def test_m12_ac1_done_step_archives_previous_settled(self):
        self.check_done_step("DONE")

    def test_m12_ac1_done_step_with_deferred_milestone(self):
        self.check_done_step("DEFERRED")

    def test_m12_ac2_first_settled_milestone_archives_nothing(self):
        self.setup([
            ("M1", "DONE", section("M1", "One", "DONE")),
            ("M2", "TODO", section("M2", "Two", "TODO")),
        ])
        done = self.run_skill_command()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.milestones_text(), self.original)
        archive_dir = self.root / ".harness" / "archive"
        self.assertTrue(not archive_dir.exists() or not any(archive_dir.iterdir()))


class ArchivingRuleTextTests(unittest.TestCase):
    """M12-AC3: the template, orchestrator and navigator state the settle-time rule."""

    TEMPLATE = ROOT / "skills" / "implement" / "references" / "milestones-template.md"
    ORCH = ROOT / "agents" / "orchestrator.md"
    NAV = ROOT / "agents" / "navigator.md"
    README = ROOT / "README.md"

    def template_section(self):
        text = self.TEMPLATE.read_text()
        start = text.index("## Archiving settled milestones")
        end = re.search(r"\n## (?!M\d)", text[start + 1:])
        return text[start:start + 1 + end.start()] if end else text[start:]

    def check_rule(self, text):
        for needle in ("archive-milestones.py", "most recently settled", "BLOCKED",
                       "active", "Detail:", ".harness/archive/"):
            self.assertIn(needle, text)
        flat = " ".join(text.split()).lower()
        self.assertIn("settling archives the previously settled", flat)

    def test_template_states_rule(self):
        sec = self.template_section()
        self.check_rule(sec)
        self.assertNotIn("### Outcome", sec)
        self.assertIn("closed short of `DONE` (recorded in the milestone) runs the same command",
                      " ".join(sec.split()))

    def test_orchestrator_states_rule(self):
        text = self.ORCH.read_text()
        self.check_rule(text)
        self.assertLessEqual(len(text.splitlines()), 720)

    def test_no_size_threshold_anywhere(self):
        for path in (self.TEMPLATE, self.ORCH, self.NAV, self.README, *sorted((ROOT / "docs" / "guides").glob("*.md"))):
            text = path.read_text()
            for bad in ("400 lines", "~400", "archiving is due", "archiving due"):
                self.assertNotIn(bad, text, f"{path.name}: {bad}")


if __name__ == "__main__":
    unittest.main()
