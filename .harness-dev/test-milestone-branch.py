#!/usr/bin/env python3
"""Tests for scripts/milestone-branch.py (M15): which branch a milestone works on.
Run: python3 .harness-dev/test-milestone-branch.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "milestone-branch.py"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def commit(cwd, name):
    (Path(cwd) / name).write_text(name)
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "-m", name)
    return git(cwd, "rev-parse", "HEAD").strip()


class Fixture:
    """Main checkout `proj` on `main` with one commit; worktrees beside it or in `proj.features`."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.parent = Path(self.tmp.name).resolve()
        self.proj = self.parent / "proj"
        self.proj.mkdir()
        git(self.proj, "init", "-q", "-b", "main")
        git(self.proj, "config", "user.name", "T")
        git(self.proj, "config", "user.email", "t@example.com")
        commit(self.proj, "app.py")

    def feature(self, name="squad"):
        path = self.parent / "proj.features" / name
        path.parent.mkdir(exist_ok=True)
        git(self.proj, "worktree", "add", "-q", "-b", f"feature/{name}", str(path))
        return path

    def outside(self, name="spare"):
        path = self.parent / name
        git(self.proj, "worktree", "add", "-q", "-b", name, str(path))
        return path

    def run(self, cwd, mid="M1", slug="demo"):
        return subprocess.run([sys.executable, str(SCRIPT), mid, slug], cwd=cwd,
                              capture_output=True, text=True)

    def refs(self):
        return git(self.proj, "for-each-ref", "refs/heads")

    def snapshot(self, wt):
        sym = subprocess.run(["git", "symbolic-ref", "-q", "HEAD"], cwd=wt, capture_output=True, text=True)
        return (self.refs(), git(self.proj, "worktree", "list", "--porcelain"),
                git(wt, "rev-parse", "HEAD"), sym.stdout, git(wt, "status", "--porcelain"))


class TestBranchChoice(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def test_feature_branch_kept(self):
        wt = self.fx.feature()
        before = self.fx.refs()
        r = self.fx.run(wt)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "feature/squad"), r.stderr)
        self.assertEqual(self.fx.refs(), before)
        sha = commit(wt, "work.txt")
        self.assertEqual(git(wt, "rev-parse", "feature/squad").strip(), sha)
        self.assertEqual(git(wt, "branch", "--list", "m[0-9]*").strip(), "")

    def test_combine_branch_kept(self):
        git(self.fx.proj, "checkout", "-q", "-b", "combine/a+b")
        before = self.fx.refs()
        r = self.fx.run(self.fx.proj)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "combine/a+b"), r.stderr)
        self.assertEqual(self.fx.refs(), before)

    def test_main_checkout_creates_branch(self):
        r = self.fx.run(self.fx.proj)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "m1-demo"), r.stderr)
        self.assertEqual(git(self.fx.proj, "branch", "--show-current").strip(), "m1-demo")

    def test_lowercases_milestone_id(self):
        r = self.fx.run(self.fx.proj, "M6a", "x")
        self.assertEqual(r.stdout.strip(), "m6a-x")

    def test_existing_branch_fails(self):
        git(self.fx.proj, "branch", "m1-demo")
        r = self.fx.run(self.fx.proj)
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue(r.stderr.strip())

    def test_non_feature_worktree_creates_branch(self):
        wt = self.fx.outside()
        r = self.fx.run(wt)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "m1-demo"), r.stderr)
        self.assertEqual(git(wt, "branch", "--show-current").strip(), "m1-demo")

    def test_usage_error(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "M1"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("usage", r.stderr.lower())

    def assert_stops(self, wt, *needles):
        before = self.fx.snapshot(wt)
        r = self.fx.run(wt)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1, r.stdout)
        for n in needles:
            self.assertIn(n, r.stdout)
        self.assertIn("/harness:combine-features", r.stdout)
        self.assertEqual(self.fx.snapshot(wt), before)

    def test_ahead_branch_stops(self):
        wt = self.fx.feature()
        git(wt, "checkout", "-q", "-b", "m2-numbers")
        commit(wt, "one.txt")
        commit(wt, "two.txt")
        self.assert_stops(wt, "m2-numbers", "2 behind")

    def test_diverged_branch_stops(self):
        wt = self.fx.feature()
        git(wt, "checkout", "-q", "-b", "other")
        commit(wt, "other.txt")
        git(wt, "checkout", "-q", "feature/squad")
        commit(wt, "feat.txt")
        git(wt, "checkout", "-q", "other")
        self.assert_stops(wt, "other", "diverged")

    def test_detached_head_stops(self):
        wt = self.fx.feature()
        commit(wt, "one.txt")
        git(wt, "checkout", "-q", "--detach", "HEAD")
        commit(wt, "two.txt")
        self.assert_stops(wt, "detached HEAD", "1 behind")

    def test_missing_feature_branch_stops(self):
        wt = self.fx.feature()
        git(wt, "checkout", "-q", "-b", "other")
        git(self.fx.proj, "branch", "-D", "feature/squad")
        refs_before = self.fx.refs()
        r = self.fx.run(wt)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1, r.stdout)
        self.assertIn("does not exist", r.stdout)
        self.assertNotIn("/harness:combine-features", r.stdout)
        self.assertEqual(self.fx.refs(), refs_before)


AGENT = Path(__file__).resolve().parent.parent / "agents" / "orchestrator.md"
SKILL = Path(__file__).resolve().parent.parent / "skills" / "implement" / "SKILL.md"


def norm(text):
    return " ".join(text.split())


def section(text, heading):
    start = text.index(heading)
    nxt = text.find("\n## ", start + len(heading))
    return text[start:] if nxt < 0 else text[start:nxt]


class TestOrchestratorText(unittest.TestCase):
    """FR36-FR39, AC14, AC15, AC17: the orchestrator's first-phase branch rule."""

    def setUp(self):
        raw = AGENT.read_text()
        self.raw = raw
        self.whole = norm(raw)
        self.git = norm(section(raw, "## Git discipline in the target repository"))

    def test_runs_script_before_any_task(self):
        self.assertIn("milestone-branch.py", self.git)
        self.assertIn("before any task", self.git)

    def test_feature_and_combined_branch_create_no_milestone_branch(self):
        for phrase in ("feature/<name>", "combine/<...>", "no `m<n>-<slug>` branch is created", "<sha> on"):
            self.assertIn(phrase, self.git)

    def test_elsewhere_creates_milestone_branch(self):
        self.assertIn("Elsewhere", self.git)
        self.assertIn("git checkout -b m<n>-<slug>", self.git)

    def test_stop_writes_nothing_and_returns_sentence(self):
        for phrase in ("no Baseline", "no branch", "no commit", "STOPPED", "verbatim"):
            self.assertIn(phrase, self.git)

    def test_existing_rules_kept(self):
        for phrase in ("A milestone gets one branch.", "Never push", "Never merge", "rebase",
                       "delete", "Never rewrite history"):
            self.assertIn(phrase, self.whole)

    def test_line_cap(self):
        self.assertLessEqual(len(self.raw.splitlines()), 720)


class TestImplementSkillText(unittest.TestCase):
    """FR36-FR39, AC14, AC15, AC17: the implement skill's matching text."""

    def setUp(self):
        raw = SKILL.read_text()
        self.whole = norm(raw)
        self.closing = norm(section(raw, "## Closing the milestone branch"))

    def test_closing_section_names_branches(self):
        for phrase in ("feature/<name>", "combine/<...>", "m<n>-<slug>", "no `m<n>-<slug>` branch"):
            self.assertIn(phrase, self.closing)

    def test_closing_section_keeps_own_branch_elsewhere(self):
        self.assertIn("Elsewhere the milestone keeps its own `m<n>-<slug>` branch", self.closing)
        self.assertIn("Do not merge the branch, delete it, or push it", self.closing)

    def test_stopped_is_reported_to_owner(self):
        self.assertIn("IF STOPPED", self.whole)
        self.assertIn("Report the orchestrator's sentence to the owner as it is and STOP", self.whole)

    def test_section_order(self):
        a = self.whole.index("## Finalising a passing milestone")
        b = self.whole.index("## Closing the milestone branch")
        self.assertLess(a, b)


if __name__ == "__main__":
    unittest.main()
