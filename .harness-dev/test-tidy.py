#!/usr/bin/env python3
"""Tests for scripts/tidy.py (M13): the listing mode. Run: python3 .harness-dev/test-tidy.py"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "tidy.py"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


class Fixture:
    """A main checkout `proj` with one commit; `add` creates linked worktrees beside it."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.parent = Path(self.tmp.name).resolve()
        self.proj = self.parent / "proj"
        self.proj.mkdir()
        git(self.proj, "init", "-q", "-b", "main")
        git(self.proj, "config", "user.name", "T")
        git(self.proj, "config", "user.email", "t@example.com")
        write(self.proj / "app.py", "print('hi')\n")
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "first")
        self.worktrees = {}

    def add(self, name, branch=None):
        """A linked worktree at the main checkout's HEAD: on `branch`, or detached when None."""
        path = self.parent / name
        if branch:
            git(self.proj, "worktree", "add", "-q", "-b", branch, str(path))
        else:
            git(self.proj, "worktree", "add", "-q", "--detach", str(path))
        self.worktrees[name] = path
        return path

    def fake_loop(self, test, path):
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)",
                                  "implement-loop", "_driver"])
        test.addCleanup(lambda: (child.kill(), child.wait()))
        write(path / ".harness" / "loop" / "driver.pid", f"{child.pid}\n")

    def snapshot(self):
        """Everything a listing must leave alone."""
        status = {str(p): git(p, "status", "--porcelain", "-uall")
                  for p in [self.proj, *self.worktrees.values()] if p.exists()}
        return (git(self.proj, "worktree", "list", "--porcelain"),
                git(self.proj, "for-each-ref", "refs/heads"), status)

    def run(self, root=None):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root or self.proj)],
                              capture_output=True, text=True)

    def lines_for(self, out):
        """{worktree name: its output line}; fails when a worktree is not named exactly once."""
        found = {}
        for name, path in self.worktrees.items():
            hits = [line for line in out.splitlines() if str(path) in line]
            assert len(hits) == 1, f"{name} named {len(hits)} times in:\n{out}"
            found[name] = hits[0]
        return found


class ListingTests(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def build_ac1(self):
        fx = self.fx
        fx.add("feat", "feature/a")
        fx.add("detached")
        write(fx.add("changed") / "app.py", "print('changed')\n")
        write(fx.add("untracked") / "new.txt", "x\n")
        write(fx.add("looponly") / ".harness" / "loop" / "log.txt", "x\n")
        fx.fake_loop(self, fx.add("running"))
        git(fx.proj, "worktree", "lock", str(fx.add("locked")))
        ahead = fx.add("ahead", "feature/ahead")
        write(ahead / "more.py", "1\n")
        git(ahead, "add", "-A")
        git(ahead, "commit", "-q", "-m", "ahead")

    def test_ac1_listing(self):
        self.build_ac1()
        result = self.fx.run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(str(self.fx.proj) + " ", result.stdout + " ")
        self.assertEqual(len(result.stdout.strip().splitlines()), len(self.fx.worktrees))
        lines = self.fx.lines_for(result.stdout)
        self.assertIn("feature/a", lines["feat"])
        self.assertIn("no branch", lines["detached"])
        self.assertIn("feature/ahead", lines["ahead"])
        removable = {n for n, line in lines.items() if "removable" in line and "kept" not in line}
        self.assertEqual(removable, {"feat", "detached", "looponly"})
        for name in set(lines) - removable:
            self.assertIn("kept: ", lines[name], name)
        self.assertIn("not in main", lines["ahead"])
        self.assertIn("uncommitted", lines["changed"])
        self.assertIn("untracked", lines["untracked"])
        self.assertIn("loop is running", lines["running"])
        self.assertIn("locked", lines["locked"])

    def test_ac2_changes_nothing(self):
        self.build_ac1()
        before = self.fx.snapshot()
        self.assertEqual(self.fx.run().returncode, 0)
        self.assertEqual(self.fx.snapshot(), before)

    def test_ac2_missing_folder_listed_and_not_pruned(self):
        gone = self.fx.add("gone", "feature/gone")
        self.fx.add("kept")
        shutil.rmtree(gone)
        result = self.fx.run()
        self.assertEqual(result.returncode, 0, result.stderr)
        line = self.fx.lines_for(result.stdout)["gone"]
        self.assertIn("missing", line)
        self.assertNotIn("removable", line.replace("not removable", ""))
        self.assertIn(str(gone), git(self.fx.proj, "worktree", "list", "--porcelain"))

    def test_ac2_run_from_linked_worktree_keeps_it(self):
        here = self.fx.add("here", "feature/here")
        self.fx.add("other")
        result = self.fx.run(root=here)
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = self.fx.lines_for(result.stdout)
        self.assertIn("kept: ", lines["here"])
        self.assertIn("removable", lines["other"])
        self.assertNotIn("kept", lines["other"])

    def test_ac2_no_linked_worktrees(self):
        result = self.fx.run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no spare copies", result.stdout)


if __name__ == "__main__":
    unittest.main()
