#!/usr/bin/env python3
"""Tests for scripts/held-requirements.py (M26). Run: python3 .harness-dev/test-held-requirements.py"""
import hashlib
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "held-requirements.py"
HOLD = ".harness/next-requirements.md"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def load_loop():
    spec = importlib.util.spec_from_file_location("implement_loop", ROOT / "scripts" / "implement-loop.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def milestones(*pairs):
    return "# Milestones\n\n" + "".join(f"## {name} — title\n\nStatus: {status}\n\n" for name, status in pairs)


REQUIREMENTS = """# Requirements

## Goal

x

## Functional Requirements

- [FR1] one
- [FR2] two

## Acceptance Criteria

- AC1 (FR1): a
- **AC3** (FR2): b
- M9-AC12: milestone criterion, not counted

## Open Questions

None
"""

HOLDING = """# Next requirements

## Functional Requirements

- [FR7] later
- [FR8] later still

## Acceptance Criteria

- AC11 (FR7): c
"""


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.proj = Path(self.tmp.name).resolve() / "proj"
        self.proj.mkdir()
        git(self.proj, "init", "-q", "-b", "main")
        git(self.proj, "config", "user.name", "T")
        git(self.proj, "config", "user.email", "t@example.com")
        write(self.proj / "app.py", "x\n")
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "first")

    def run_script(self, command, project=None):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--project", str(project or self.proj), command],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def start_driver(self, project):
        process = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)", "implement-loop", "_driver"])
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        write(project / ".harness" / "loop" / "driver.pid", f"{process.pid}\n")
        return process.pid


class Status(Case):
    def test_todo_milestone(self):
        write(self.proj / ".harness/milestones.md", milestones(("M1", "DONE"), ("M2", "TODO")))
        out = self.run_script("status")
        self.assertTrue(out.startswith("unfinished: "), out)
        self.assertIn("M2 is TODO", out)
        self.assertNotIn("M1", out)

    def test_blocked_milestone(self):
        write(self.proj / ".harness/milestones.md", milestones(("M1", "BLOCKED")))
        out = self.run_script("status")
        self.assertTrue(out.startswith("unfinished: "), out)
        self.assertIn("M1 is BLOCKED", out)

    def test_split_milestone(self):
        write(self.proj / ".harness/milestones.md", milestones(("M6", "DONE"), ("M6a", "TODO")))
        self.assertEqual(self.run_script("status"), "unfinished: M6a is TODO")

    def test_all_done(self):
        write(self.proj / ".harness/milestones.md", milestones(("M1", "DONE"), ("M2", "DONE")))
        self.assertEqual(self.run_script("status"), "finished")

    def test_no_milestones_file(self):
        self.assertEqual(self.run_script("status"), "finished")

    def test_live_driver(self):
        write(self.proj / ".harness/milestones.md", milestones(("M1", "DONE")))
        pid = self.start_driver(self.proj)
        out = self.run_script("status")
        self.assertTrue(out.startswith("unfinished: "), out)
        self.assertIn(f"an implement loop is running (pid {pid})", out)

    def test_reasons_joined(self):
        write(self.proj / ".harness/milestones.md", milestones(("M1", "TODO"), ("M2", "BLOCKED")))
        pid = self.start_driver(self.proj)
        out = self.run_script("status")
        self.assertEqual(
            out, f"unfinished: M1 is TODO; M2 is BLOCKED; an implement loop is running (pid {pid})")

    def test_stale_pid_is_finished_and_left_in_place(self):
        write(self.proj / ".harness/milestones.md", milestones(("M1", "DONE")))
        dead = subprocess.Popen([sys.executable, "-c", "pass"])
        dead.wait()
        pid_file = self.proj / ".harness/loop/driver.pid"
        write(pid_file, f"{dead.pid}\n")
        self.assertEqual(self.run_script("status"), "finished")
        self.assertTrue(pid_file.exists())

    def test_inside_linked_worktree(self):
        write(self.proj / ".harness/milestones.md", milestones(("M1", "DONE")))
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "plan")
        linked = self.proj.parent / "feature"
        git(self.proj, "worktree", "add", "-q", "-b", "feature", str(linked))
        write(linked / ".harness/milestones.md", milestones(("M1", "DONE"), ("M2", "TODO")))
        out = self.run_script("status", linked)
        self.assertTrue(out.startswith("unfinished: "), out)
        self.assertIn("M2 is TODO", out)
        self.assertEqual(self.run_script("status"), "finished")


class NextIds(Case):
    def test_without_holding_file(self):
        write(self.proj / ".harness/requirements.md", REQUIREMENTS)
        self.assertEqual(self.run_script("next-ids"), "FR3 AC4")

    def test_with_higher_holding_file(self):
        write(self.proj / ".harness/requirements.md", REQUIREMENTS)
        write(self.proj / HOLD, HOLDING)
        self.assertEqual(self.run_script("next-ids"), "FR9 AC12")

    def test_no_ids_anywhere(self):
        self.assertEqual(self.run_script("next-ids"), "FR1 AC1")

    def test_milestone_criterion_ids_ignored(self):
        write(self.proj / ".harness/requirements.md", REQUIREMENTS + "\n- M9-AC40: later\n")
        self.assertEqual(self.run_script("next-ids"), "FR3 AC4")


class KeepOut(Case):
    def fixture(self):
        write(self.proj / ".harness/requirements.md", REQUIREMENTS)
        write(self.proj / ".harness/milestones.md", milestones(("M1", "TODO")))
        write(self.proj / ".harness/state.json", '{"requirements": {"FR1": "M1", "FR2": "M1"}}\n')
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "plan")

    def hashes(self):
        return [hashlib.sha256((self.proj / ".harness" / name).read_bytes()).hexdigest()
                for name in ("requirements.md", "milestones.md", "state.json")]

    def test_keep_out_and_loop_ignores(self):
        self.fixture()
        before = self.hashes()
        write(self.proj / HOLD, HOLDING)
        first = self.run_script("keep-out")
        second = self.run_script("keep-out")
        self.assertIn("added", first)
        self.assertIn("already present", second)
        exclude = (self.proj / ".git/info/exclude").read_text().splitlines()
        self.assertEqual(exclude.count("/" + HOLD), 1)
        self.assertEqual(self.hashes(), before)
        self.assertIsNone(load_loop().check_documents(self.proj))
        git(self.proj, "add", ".harness")
        self.assertNotIn(HOLD, git(self.proj, "diff", "--cached", "--name-only").splitlines())
        self.assertFalse((self.proj / ".gitignore").exists())

    def test_applies_in_linked_worktree(self):
        self.fixture()
        self.run_script("keep-out")
        linked = self.proj.parent / "feature"
        git(self.proj, "worktree", "add", "-q", "-b", "feature", str(linked))
        write(linked / HOLD, HOLDING)
        git(linked, "add", ".harness")
        self.assertNotIn(HOLD, git(linked, "diff", "--cached", "--name-only").splitlines())

    def test_not_a_git_repository(self):
        with tempfile.TemporaryDirectory() as plain:
            out = self.run_script("keep-out", Path(plain))
        self.assertIn("not inside a git repository", out)


class Isolation(unittest.TestCase):
    def test_loop_side_files_never_name_the_holding_file(self):
        paths = [ROOT / "scripts" / "implement-loop.py"]
        for folder in ("agents", "skills/implement", "skills/implement-loop"):
            paths += [p for p in (ROOT / folder).rglob("*") if p.is_file()]
        self.assertTrue(paths)
        named = [str(p) for p in paths if "next-requirements.md" in p.read_text(errors="ignore")]
        self.assertEqual(named, [])


if __name__ == "__main__":
    unittest.main()
