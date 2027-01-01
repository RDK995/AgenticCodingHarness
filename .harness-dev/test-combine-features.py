#!/usr/bin/env python3
"""Black-box tests for scripts/combine-features.py (combine feature branches)."""

import importlib.util
import json
import os
import re
from collections import Counter
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "combine-features.py"
START = ROOT / "scripts" / "start-features.py"
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_ids import functional_requirement_ids  # noqa: E402

REQUIREMENTS = """# Requirements

## Goal
Build the thing.

## Functional Requirements

### Alpha group
- [FR1] First requirement.

### Beta group
- [FR2] Second requirement.

## Acceptance Criteria
- AC1 (FR1): alpha works
- AC2 (FR2): beta works

## Constraints
- Keep it small.
"""

MAIN_GUARD = "- `tests/test_main.py` — covers: main — reason: main"

GUARD_TESTS = f"""# Guard tests

## Tests

{MAIN_GUARD}
"""

PAGE_TESTS = """# Page tests

## Pages

- None yet.
"""

# Entries each feature adds to the two list files. `shared` is identical in both
# features; `test_a.py` is named by both with different covers text.
FEATURE_LISTS = {
    "a": {"guard": ["- `tests/test_a.py` — covers: a only — reason: a",
                    "- `tests/test_shared.py` — covers: shared — reason: X"],
          "page": ["- `/status` — covers: a view"]},
    "b": {"guard": ["- `tests/test_shared.py` — covers: shared — reason: X",
                    "- `tests/test_a.py` — covers: b view — reason: b"],
          "page": ["- `/status` — covers: b view"]},
}

SPLIT = {"features": [
    {"name": "a", "requirements": ["FR1"], "criteria": ["AC1"], "why": "a"},
    {"name": "b", "requirements": ["FR2"], "criteria": ["AC2"], "why": "b"},
]}

FILED = ["requirements.md", "milestones.md", "state.json", "evidence/x.log", "tasks/x.md", "reviews/x.md"]


def git(cwd, *args, check=True):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=check).stdout


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


class Fixture:
    """A project split into features `a` and `b`, each with committed work, and main moved on.

    With `conflict=True` both features edit line 1 of `app.py` instead of their own file.
    """

    def __init__(self, conflict=False):
        self.tmp = tempfile.TemporaryDirectory()
        self.parent = Path(self.tmp.name)
        self.proj = self.parent / "proj"
        self.proj.mkdir()
        git(self.proj, "init", "-q", "-b", "main")
        git(self.proj, "config", "user.name", "T")
        git(self.proj, "config", "user.email", "t@example.com")
        write(self.proj / ".harness" / "requirements.md", REQUIREMENTS)
        write(self.proj / ".harness" / "guard-tests.md", GUARD_TESTS)
        write(self.proj / ".harness" / "page-tests.md", PAGE_TESTS)
        write(self.proj / "app.py", "line one\nline two\n")
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "base")
        split = self.parent / "split.json"
        split.write_text(json.dumps(SPLIT))
        subprocess.run([sys.executable, str(START), str(split), "--root", str(self.proj)],
                       capture_output=True, text=True, check=True)
        self.features_dir = self.parent / "proj.features"
        self.split_head = git(self.proj, "rev-parse", "HEAD").strip()
        for name in ("a", "b"):
            self.work(name, conflict)
        write(self.proj / "main_new.py", "main moved on\n")
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "main moves on")
        self.main_new = git(self.proj, "rev-parse", "HEAD").strip()

    def work(self, name, conflict):
        wt = self.features_dir / name
        if conflict:
            write(wt / "app.py", f"changed by {name}\nline two\n")
        else:
            write(wt / f"code_{name}.py", f"code of {name}\n")
        h = wt / ".harness"
        write(h / "milestones.md", f"milestones of {name}\n")
        write(h / "state.json", f'{{"feature": "{name}"}}\n')
        write(h / "evidence" / "x.log", f"evidence of {name}\n")
        write(h / "tasks" / "x.md", f"task of {name}\n")
        write(h / "reviews" / "x.md", f"review of {name}\n")
        lists = FEATURE_LISTS[name]
        write(h / "guard-tests.md", "# Guard tests\n\n## Tests\n\n" + "\n".join(lists["guard"]) + "\n")
        write(h / "page-tests.md", "# Page tests\n\n## Pages\n\n" + "\n".join(lists["page"]) + "\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", f"{name} work")

    def add_empty_feature(self, name):
        git(self.proj, "worktree", "add", "-q", "-b", f"feature/{name}",
            str(self.features_dir / name), self.split_head)

    def run(self, *names):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.proj), *names],
                              capture_output=True, text=True)

    def snapshot(self):
        return (git(self.proj, "rev-parse", "HEAD"), git(self.proj, "branch", "--show-current"),
                git(self.proj, "status", "--porcelain"))

    def full_snapshot(self):
        """Everything a listing or refusal must leave alone: branches, worktrees, HEADs, status."""
        trees = [self.proj] + sorted(p for p in self.features_dir.iterdir() if p.is_dir())
        return (git(self.proj, "branch", "--list", "--format=%(refname) %(objectname)"),
                git(self.proj, "worktree", "list", "--porcelain"),
                [(str(t), git(t, "rev-parse", "HEAD"), git(t, "status", "--porcelain", "-uall"))
                 for t in trees])

    def set_milestones(self, name, statuses):
        wt = self.features_dir / name
        state = {"feature": name, "milestones": {m: {"status": s} for m, s in statuses.items()}}
        write(wt / ".harness" / "state.json", json.dumps(state) + "\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", f"{name} milestones")

    def fake_loop(self, test, name):
        """Make a loop look like it is running in feature `name`'s worktree."""
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)",
                                  "implement-loop", "_driver"])
        test.addCleanup(lambda: (child.kill(), child.wait()))
        write(self.features_dir / name / ".harness" / "loop" / "driver.pid", f"{child.pid}\n")

    def combine_branches(self):
        return git(self.proj, "branch", "--list", "--format=%(refname:short)", "combine/*").split()

    def close(self):
        self.tmp.cleanup()


def make(test, **kw):
    fx = Fixture(**kw)
    test.addCleanup(fx.close)
    return fx


class TestAC1(unittest.TestCase):
    def test_creates_branch_and_merges_in_order(self):
        fx = make(self)
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "combine/a+b\n")
        self.assertEqual(git(fx.proj, "branch", "--show-current").strip(), "combine/a+b")
        revs = git(fx.proj, "rev-list", "--first-parent", "--reverse", f"{fx.main_new}..combine/a+b").split()
        self.assertEqual(len(revs), 3)
        merge_a, merge_b, record = revs
        parents = lambda c: git(fx.proj, "rev-list", "--parents", "-n", "1", c).split()[1:]
        tip = lambda n: git(fx.proj, "rev-parse", f"feature/{n}").strip()
        self.assertEqual(parents(merge_a), [fx.main_new, tip("a")])
        self.assertEqual(parents(merge_b), [merge_a, tip("b")])
        self.assertEqual(parents(record), [merge_b])
        for f in ("main_new.py", "code_a.py", "code_b.py"):
            self.assertTrue((fx.proj / f).exists(), f)


class TestAC2(unittest.TestCase):
    def test_state_filed_and_clean(self):
        fx = make(self)
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        for name in ("a", "b"):
            for p in FILED:
                want = subprocess.run(["git", "show", f"feature/{name}:.harness/{p}"], cwd=fx.proj,
                                      capture_output=True, check=True).stdout
                got = (fx.proj / ".harness" / "archive" / "features" / name / p).read_bytes()
                self.assertEqual(got, want, f"{name}/{p}")
        for path in (fx.proj / ".harness").rglob("*"):
            if path.is_file():
                for line in path.read_text().splitlines():
                    self.assertFalse(line.startswith(("<<<<<<<", ">>>>>>>")) or line == "=======", str(path))
        self.assertFalse((fx.proj / ".git" / "MERGE_HEAD").exists())
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertIn("- None.", (fx.proj / ".harness" / "combine.md").read_text().split("## Conflicts")[1])
        # the combined plan holds one Built-on milestone per feature, never the features' own plans
        state = json.loads((fx.proj / ".harness" / "state.json").read_text())
        self.assertEqual(sorted(m["built_on"] for m in state["milestones"].values()), ["feature/a", "feature/b"])
        self.assertNotIn("milestones of", (fx.proj / ".harness" / "milestones.md").read_text())


class TestAC5(unittest.TestCase):
    def test_feature_without_commits_is_a_recorded_no_op(self):
        fx = make(self)
        fx.add_empty_feature("c")
        r = fx.run("a", "c")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "combine/a+c\n")
        revs = git(fx.proj, "rev-list", "--first-parent", "--reverse", f"{fx.main_new}..combine/a+c").split()
        self.assertEqual(len(revs), 2)
        self.assertEqual(len(git(fx.proj, "rev-list", "--parents", "-n", "1", revs[0]).split()), 3)
        self.assertEqual(len(git(fx.proj, "rev-list", "--parents", "-n", "1", revs[1]).split()), 2)
        combine = (fx.proj / ".harness" / "combine.md").read_text()
        line = next(l for l in combine.splitlines() if l.startswith("- `feature/c`"))
        self.assertIn("no-op", line)
        self.assertFalse((fx.proj / ".harness" / "archive" / "features" / "c").exists())
        self.assertTrue((fx.proj / ".harness" / "archive" / "features" / "a" / "milestones.md").exists())


class TestRefusals(unittest.TestCase):
    def refused(self, fx, names, code):
        before = fx.snapshot()
        r = fx.run(*names)
        self.assertEqual(r.returncode, code)
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        self.assertEqual(fx.combine_branches(), [])
        self.assertEqual(fx.snapshot(), before)

    def test_fewer_than_two_names(self):
        self.refused(make(self), ["a"], 1)

    def test_unknown_feature(self):
        self.refused(make(self), ["a", "nope"], 1)

    def test_combined_branch_exists(self):
        fx = make(self)
        git(fx.proj, "branch", "combine/a+b")
        before = fx.full_snapshot()
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 6)
        self.assertEqual(r.stdout, "")
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        self.assertTrue(r.stderr.startswith("exists: "), r.stderr)
        for text in ("combine/a+b", "--update", "--fresh", "combine/a+b-2"):
            self.assertIn(text, r.stderr)
        self.assertEqual(fx.combine_branches(), ["combine/a+b"])
        self.assertEqual(fx.full_snapshot(), before)
        self.assertEqual(fx.snapshot()[1], "main\n")

    def test_exists_message_names_next_free_number(self):
        fx = make(self)
        for b in ("combine/a+b", "combine/a+b-2"):
            git(fx.proj, "branch", b)
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 6)
        self.assertIn("combine/a+b-3", r.stderr)

    def test_earlier_refusals_come_before_exists(self):
        fx = make(self)
        git(fx.proj, "branch", "combine/a+b")
        write(fx.proj / "scratch.txt", "x\n")
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 1)
        self.assertIn("main checkout", r.stderr)

    def test_archive_already_exists(self):
        fx = make(self)
        write(fx.proj / ".harness" / "archive" / "features" / "a" / "old.md", "old\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "old archive")
        self.refused(fx, ["a", "b"], 1)

    def refused_naming(self, fx, names, feature):
        before = fx.full_snapshot()
        r = fx.run(*names)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        self.assertTrue(r.stderr.startswith("refused: "), r.stderr)
        if feature:
            self.assertIn(f"feature {feature} ", r.stderr)
        self.assertEqual(fx.combine_branches(), [])
        self.assertEqual(fx.full_snapshot(), before)
        return r

    def test_fewer_than_two_names_says_so(self):
        fx = make(self)
        r = fx.run("a")
        self.assertIn("at least two", r.stderr)
        r = fx.run()
        self.assertEqual(r.returncode, 0)

    def test_unknown_feature_names_it(self):
        r = self.refused_naming(make(self), ["a", "nope"], "nope")
        self.assertIn("feature/nope", r.stderr)

    def test_branch_without_worktree(self):
        fx = make(self)
        git(fx.proj, "worktree", "remove", "--force", str(fx.features_dir / "b"))
        r = self.refused_naming(fx, ["a", "b"], "b")
        self.assertIn("no worktree", r.stderr)

    def test_loop_running(self):
        fx = make(self)
        fx.fake_loop(self, "b")
        r = self.refused_naming(fx, ["a", "b"], "b")
        self.assertIn("loop running", r.stderr)

    def test_dirty_feature_worktree(self):
        fx = make(self)
        write(fx.features_dir / "a" / "stray.txt", "stray\n")
        r = self.refused_naming(fx, ["a", "b"], "a")
        self.assertIn("uncommitted", r.stderr)

    def test_modified_tracked_file_in_feature_worktree(self):
        fx = make(self)
        write(fx.features_dir / "b" / "code_b.py", "edited\n")
        self.refused_naming(fx, ["a", "b"], "b")

    def test_loop_state_only_does_not_refuse(self):
        fx = make(self)
        write(fx.features_dir / "a" / ".harness" / "loop" / "notes.txt", "x\n")
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(fx.combine_branches(), ["combine/a+b"])

    def test_dirty_main_checkout(self):
        fx = make(self)
        write(fx.proj / "scratch.txt", "x\n")
        r = self.refused_naming(fx, ["a", "b"], None)
        self.assertIn("main checkout", r.stderr)


class TestUnfinished(unittest.TestCase):
    def test_not_done_milestones_need_the_owner_yes(self):
        fx = make(self)
        fx.set_milestones("a", {"M1": "DONE", "M2": "IN_PROGRESS", "M3": "TODO"})
        before = fx.full_snapshot()
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 3)
        self.assertIn("feature a has milestones not DONE: M2 (IN_PROGRESS), M3 (TODO).", r.stderr)
        self.assertNotIn("M1", r.stderr)
        self.assertIn("--yes", r.stderr)
        self.assertEqual(fx.combine_branches(), [])
        self.assertEqual(fx.full_snapshot(), before)

    def test_yes_continues(self):
        fx = make(self)
        fx.set_milestones("a", {"M1": "DONE", "M2": "TODO"})
        r = fx.run("a", "b", "--yes")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(fx.combine_branches(), ["combine/a+b"])

    def test_all_done_needs_no_yes(self):
        fx = make(self)
        fx.set_milestones("a", {"M1": "DONE"})
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)


class TestListing(unittest.TestCase):
    def test_lists_every_feature_and_changes_nothing(self):
        fx = make(self)
        fx.set_milestones("a", {"M1": "DONE", "M2": "TODO"})
        fx.fake_loop(self, "b")
        pid_file = fx.features_dir / "b" / ".harness" / "loop" / "driver.pid"
        before = fx.full_snapshot()
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.strip().splitlines()
        self.assertEqual(len(lines), 2, r.stdout)
        a, b = lines
        for line, name, count, loop in ((a, "a", "1/2", "no loop"), (b, "b", "0/0", "loop running")):
            self.assertIn(name, line.split())
            self.assertIn(str(fx.features_dir.resolve() / name), line)
            self.assertIn(f"feature/{name}", line)
            self.assertIn(f"{count} milestones DONE", line)
            self.assertTrue(line.endswith(loop), line)
        self.assertNotIn("no loop", b)
        self.assertTrue(pid_file.exists())
        self.assertEqual(fx.full_snapshot(), before)
        self.assertEqual(fx.combine_branches(), [])

    def test_stale_pid_file_is_left_alone(self):
        fx = make(self)
        pid_file = fx.features_dir / "a" / ".harness" / "loop" / "driver.pid"
        write(pid_file, "999999\n")
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(pid_file.exists())

    def test_no_features(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        proj = Path(tmp.name) / "proj"
        proj.mkdir()
        git(proj, "init", "-q", "-b", "main")
        r = subprocess.run([sys.executable, str(SCRIPT), "--root", str(proj)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1)
        self.assertIn("no feature", r.stdout)


class TestLeftBehindListing(unittest.TestCase):
    def commit(self, wt, name):
        write(wt / f"{name}.txt", f"{name}\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", name)

    def build(self):
        fx = make(self)
        plain = fx.run().stdout.splitlines()
        for name in "cde":
            fx.add_empty_feature(name)
        c, d, e = (fx.features_dir / n for n in "cde")
        git(c, "checkout", "-q", "-b", "m1-x")
        for i in range(3):
            self.commit(c, f"c{i}")
        self.commit(d, "d-feature")
        git(d, "checkout", "-q", "-b", "m1-y", "HEAD~1")
        self.commit(d, "d-other")
        git(e, "checkout", "-q", "--detach")
        self.commit(e, "e0")
        self.commit(e, "e1")
        return fx, plain

    def test_lists_left_behind_worktrees_and_changes_nothing(self):
        fx, plain = self.build()
        before = fx.full_snapshot()
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(lines[:2], plain)
        self.assertEqual(len(lines), 5, r.stdout)
        by = {line.split()[0]: line for line in lines}
        self.assertIn("on m1-x, feature/c 3 behind", by["c"])
        self.assertIn("on m1-y, feature/d has diverged", by["d"])
        self.assertIn("on detached HEAD, feature/e 2 behind", by["e"])
        for name in "cde":
            self.assertIn(str(fx.features_dir.resolve() / name), by[name])
            self.assertIn("0/0 milestones DONE", by[name])
            self.assertTrue(by[name].endswith("no loop"), by[name])
        self.assertEqual(fx.full_snapshot(), before)

    def test_only_left_behind_worktrees_is_not_empty(self):
        fx, _ = self.build()
        for name in "ab":
            git(fx.features_dir / name, "checkout", "-q", "--detach")
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("no feature worktrees", r.stdout)


class TestCatchUp(unittest.TestCase):
    """FR41/FR42: a left-behind feature is caught up only on --catch-up, only when safe."""

    def commit(self, wt, name):
        write(wt / f"{name}.txt", f"{name}\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", name)

    def build(self, diverged=False):
        fx = make(self)
        fx.add_empty_feature("c")
        c = fx.features_dir / "c"
        if diverged:
            self.commit(c, "c-own")
            git(c, "checkout", "-q", "-b", "m1-x", "HEAD~1")
        else:
            git(c, "checkout", "-q", "-b", "m1-x")
        for i in range(3):
            self.commit(c, f"c{i}")
        return fx, c

    def assert_refused(self, fx, r, *words):
        self.assertEqual(r.returncode, 1, r.stderr)
        lines = r.stderr.splitlines()
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertTrue(lines[0].startswith("refused:"), r.stderr)
        for word in words:
            self.assertIn(word, lines[0])
        self.assertEqual(fx.combine_branches(), [])
        self.assertFalse((fx.proj / ".harness" / "archive" / "features").exists())

    def test_no_catch_up_refuses(self):
        fx, _ = self.build()
        before = fx.full_snapshot()
        r = fx.run("a", "c")
        self.assert_refused(fx, r, "c", "m1-x", "caught up")
        self.assertEqual(fx.full_snapshot(), before)

    def test_catch_up_refused_when_diverged(self):
        fx, _ = self.build(diverged=True)
        before = fx.full_snapshot()
        r = fx.run("a", "c", "--catch-up")
        self.assert_refused(fx, r, "c", "diverged")
        self.assertEqual(fx.full_snapshot(), before)

    def test_catch_up_refused_when_dirty(self):
        fx, c = self.build()
        write(c / "loose.txt", "uncommitted\n")
        before = fx.full_snapshot()
        r = fx.run("a", "c", "--catch-up")
        self.assert_refused(fx, r, "c", "uncommitted changes")
        self.assertEqual(fx.full_snapshot(), before)

    def test_catch_up_refused_when_loop_running(self):
        fx, _ = self.build()
        fx.fake_loop(self, "c")
        before = fx.full_snapshot()
        r = fx.run("a", "c", "--catch-up")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(len(r.stderr.splitlines()), 1, r.stderr)
        self.assertRegex(r.stderr, r"c.*loop (is )?running|loop (is )?running.*c")
        self.assertTrue(r.stderr.startswith("refused:"))
        self.assertEqual(fx.combine_branches(), [])
        self.assertEqual(fx.full_snapshot(), before)

    def test_catch_up_fast_forwards_and_combines(self):
        fx, c = self.build()
        tip = git(c, "rev-parse", "m1-x").strip()
        r = fx.run("a", "c", "--catch-up")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("combine/a+c", r.stdout)
        self.assertEqual(git(fx.proj, "rev-parse", "feature/c").strip(), tip)
        self.assertEqual(git(c, "branch", "--show-current").strip(), "feature/c")
        self.assertEqual(git(fx.proj, "rev-parse", "m1-x").strip(), tip)
        for n in "ac":
            git(fx.proj, "merge-base", "--is-ancestor", f"feature/{n}", "combine/a+c")

    def test_later_refusal_moves_nothing(self):
        fx, c = self.build()
        write(fx.proj / "loose.txt", "main is dirty\n")
        before = fx.full_snapshot()
        r = fx.run("a", "c", "--catch-up")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(fx.combine_branches(), [])
        self.assertEqual(fx.full_snapshot(), before)
        self.assertEqual(git(c, "branch", "--show-current").strip(), "m1-x")


class TestNoFeatureProject(unittest.TestCase):
    """M10-AC2: a project with no feature worktrees behaves as it does today (FR18)."""

    def build_repo(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        proj = Path(tmp.name) / "proj"
        proj.mkdir()
        git(proj, "init", "-q", "-b", "main")
        git(proj, "config", "user.name", "T")
        git(proj, "config", "user.email", "t@example.com")
        write(proj / "app.py", "print('hi')\n")
        write(proj / ".harness" / "requirements.md", REQUIREMENTS)
        git(proj, "add", "-A")
        git(proj, "commit", "-q", "-m", "base")
        return proj

    @staticmethod
    def tree(proj):
        """Every path under the repo except .git/, with file bytes; directories recorded by name."""
        out = []
        for p in sorted(proj.rglob("*")):
            rel = p.relative_to(proj)
            if rel.parts[0] == ".git":
                continue
            out.append((str(rel), p.read_bytes() if p.is_file() else None))
        return out

    def state(self, proj):
        return (git(proj, "branch", "--list"),
                git(proj, "rev-parse", "HEAD"),
                git(proj, "status", "--porcelain"),
                git(proj, "worktree", "list", "--porcelain"),
                self.tree(proj),
                sorted(os.listdir(proj.parent)))

    def test_listing_without_features_changes_nothing(self):
        proj = self.build_repo()
        before = self.state(proj)
        r = subprocess.run([sys.executable, str(SCRIPT), "--root", str(proj)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(len(lines), 1, r.stdout)
        self.assertIn("no feature", lines[0])
        self.assertEqual(self.state(proj), before)

    def test_plan_skill_no_split_creates_nothing(self):
        text = " ".join((ROOT / "skills/plan/SKILL.md").read_text().split())
        start = text.find("## Deciding on a feature split")
        end = text.find("## After the owner's yes to a feature split")
        self.assertNotEqual(start, -1)
        self.assertGreater(end, start)
        section = text[start:end]
        self.assertIn("as one piece in the current checkout", section)
        self.assertIn("On **no**, or when there is no split, planning happens in the "
                      "current checkout and creates no branch or worktree.", section)

    def test_everyday_skills_and_agents_do_not_require_features(self):
        # M15: a milestone in a feature worktree commits to feature/<name>; these two files name that branch.
        MAY_NAME_FEATURE_BRANCH = {"skills/implement/SKILL.md", "agents/orchestrator.md"}
        files = [
            "skills/implement/SKILL.md",
            "skills/implement-loop/SKILL.md",
            "skills/full-suite/SKILL.md",
            "agents/orchestrator.md",
            "agents/worker.md",
            "agents/verifier.md",
            "agents/reviewer.md",
        ]
        for rel in files:
            with self.subTest(file=rel):
                path = ROOT / rel
                if not path.exists():
                    self.skipTest(f"{rel} does not exist in this checkout")
                text = path.read_text()
                if rel not in MAY_NAME_FEATURE_BRANCH:
                    self.assertNotIn("feature/", text)
                self.assertNotIn(".features/", text)


def load_script():
    spec = importlib.util.spec_from_file_location("combine_features", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestAC3(unittest.TestCase):
    def test_lists_hold_union_without_duplicates(self):
        fx = make(self)
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        guard = git(fx.proj, "show", "combine/a+b:.harness/guard-tests.md")
        entries = [l for l in guard.splitlines() if l.startswith("- ")]
        self.assertEqual(entries.count(MAIN_GUARD), 1)
        self.assertEqual(entries.count("- `tests/test_a.py` — covers: a only — reason: a"), 1)
        self.assertEqual(entries.count("- `tests/test_a.py` — covers: b view — reason: b"), 1)
        self.assertEqual(entries.count("- `tests/test_shared.py` — covers: shared — reason: X"), 1)
        self.assertFalse(any(l.startswith("- None yet") for l in guard.splitlines()))
        for line, count in Counter(l for l in guard.splitlines() if l.strip()).items():
            self.assertEqual(count, 1, line)

        page = git(fx.proj, "show", "combine/a+b:.harness/page-tests.md")
        self.assertIn("- `/status` — covers: a view", page.splitlines())
        self.assertIn("- `/status` — covers: b view", page.splitlines())
        self.assertFalse(any(l.startswith("- None yet") for l in page.splitlines()))


class TestMergeList(unittest.TestCase):
    def setUp(self):
        self.merge_list = load_script().merge_list

    def test_both_absent_is_absent(self):
        self.assertIsNone(self.merge_list(None, None))

    def test_one_present_is_returned_unchanged(self):
        self.assertEqual(self.merge_list(None, "x\n"), "x\n")
        self.assertEqual(self.merge_list("y\n", None), "y\n")

    def test_placeholder_is_replaced_by_entries(self):
        ours = "# T\n\n## Tests\n\n- None yet.\n"
        theirs = "# T\n\n## Tests\n\n- `t` — covers: x\n"
        result = self.merge_list(ours, theirs)
        self.assertEqual(result, "# T\n\n## Tests\n\n- `t` — covers: x\n")
        self.assertNotIn("None yet", result)

    def test_two_placeholders_give_one_placeholder(self):
        ours = "# T\n\n## Tests\n\n- None yet.\n"
        self.assertEqual(self.merge_list(ours, ours), ours)


class TestAC4(unittest.TestCase):
    def test_combined_requirements_are_the_whole_split_document(self):
        """The split filed all of main's document under the archive; the combined branch
        gets that whole document back, and the combine's goal goes in combine.md."""
        fx = make(self)
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(git(fx.proj, "show", "combine/a+b:.harness/requirements.md"), REQUIREMENTS)
        record = git(fx.proj, "show", "combine/a+b:.harness/combine.md")
        self.assertIn("## Goal", record)
        self.assertIn("acceptance-criteria tests pass together on `combine/a+b`: a, b.", record)
        for name in ("a", "b"):
            own = git(fx.proj, "show", f"combine/a+b:.harness/archive/features/{name}/requirements.md")
            self.assertNotEqual(REQUIREMENTS, own)

    def test_main_requirements_document_is_kept_byte_for_byte(self):
        """Fives, 9 Dec 2026: main's full document (FR1-FR280) was replaced by the combine's own."""
        fx = make(self)
        full = REQUIREMENTS + "\n" + "".join(f"- [FR{n}] Requirement {n}.\n" for n in range(3, 281))
        write(fx.proj / ".harness" / "requirements.md", full)
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "main keeps its requirements")
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(git(fx.proj, "show", "combine/a+b:.harness/requirements.md"), full)
        write(fx.features_dir / "a" / "more_a.py", "more\n")
        git(fx.features_dir / "a", "add", "-A")
        git(fx.features_dir / "a", "commit", "-q", "-m", "a more")
        r = fx.run("--update", "a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(git(fx.proj, "show", "combine/a+b:.harness/requirements.md"), full)


class TestCodeConflict(unittest.TestCase):
    def stopped(self):
        fx = make(self, conflict=True)
        r = fx.run("a", "b")
        return fx, r

    def merge_head(self, fx):
        return (fx.proj / ".git" / "MERGE_HEAD").exists()

    def record(self, fx, by="skill", file="app.py", **over):
        fields = {"--file": file, "--ours": "ours text", "--theirs": "theirs text",
                  "--resolution": "kept both", "--decided-by": by}
        fields.update(over)
        args = [x for kv in fields.items() for x in kv]
        return fx.run("--record-conflict", *args)

    def settle(self, fx):
        write(fx.proj / "app.py", "changed by a and b\nline two\n")
        git(fx.proj, "add", "app.py")

    def test_stops_on_conflict_with_merge_in_progress(self):
        fx, r = self.stopped()
        self.assertEqual(r.returncode, 4, r.stderr)
        self.assertIn("conflict: app.py", r.stderr.splitlines())
        self.assertIn("--record-conflict", r.stderr)
        self.assertIn("--continue", r.stderr)
        self.assertIn("--abort", r.stderr)
        self.assertTrue(self.merge_head(fx))
        self.assertEqual(subprocess.run(["git", "merge-base", "--is-ancestor", "feature/a", "HEAD"],
                                        cwd=fx.proj).returncode, 0)
        self.assertEqual(subprocess.run(["git", "merge-base", "--is-ancestor", "feature/b", "HEAD"],
                                        cwd=fx.proj).returncode, 1)
        self.assertEqual(git(fx.proj, "branch", "--show-current").strip(), "combine/a+b")
        self.assertFalse((fx.proj / ".harness" / "combine.md").exists())

    def test_record_conflict_appends_entries(self):
        fx, r = self.stopped()
        r1 = self.record(fx, "skill")
        self.assertEqual(r1.returncode, 0, r1.stderr)
        r2 = self.record(fx, "owner", file="other.py", **{"--resolution": "took theirs"})
        self.assertEqual(r2.returncode, 0, r2.stderr)
        text = (fx.proj / ".harness" / "combine.md").read_text()
        self.assertIn("## Conflicts", text)
        self.assertIn("- `app.py` (merging `feature/b`) \u2014 ours: ours text; theirs: theirs text; "
                      "resolved: kept both; decided by: skill", text.splitlines())
        self.assertIn("- `other.py` (merging `feature/b`) \u2014 ours: ours text; theirs: theirs text; "
                      "resolved: took theirs; decided by: owner", text.splitlines())
        self.assertNotIn("- None.", text)
        self.assertIn("combine.md", git(fx.proj, "diff", "--cached", "--name-only"))

    def test_record_conflict_refusals(self):
        fx, r = self.stopped()
        bad = self.record(fx, "bob")
        self.assertEqual(bad.returncode, 1)
        self.assertTrue(bad.stderr.startswith("refused:"))
        empty = self.record(fx, "skill", **{"--theirs": ""})
        self.assertEqual(empty.returncode, 1)
        self.assertTrue(empty.stderr.startswith("refused:"))
        self.assertFalse((fx.proj / ".harness" / "combine.md").exists())
        fx2 = make(self)
        none = self.record(fx2)
        self.assertEqual(none.returncode, 1)
        self.assertTrue(none.stderr.startswith("refused:"))
        self.assertEqual(len(none.stderr.splitlines()), 1)

    def test_continue_finishes_the_combine(self):
        fx, r = self.stopped()
        self.settle(fx)
        self.assertEqual(self.record(fx).returncode, 0)
        c = fx.run("--continue")
        self.assertEqual(c.returncode, 0, c.stderr)
        self.assertEqual(c.stdout, "combine/a+b\n")
        self.assertFalse(self.merge_head(fx))
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        text = git(fx.proj, "show", "combine/a+b:.harness/combine.md")
        self.assertIn("- `app.py` (merging `feature/b`)", text)
        self.assertIn("decided by: skill", text)
        self.assertNotIn("- None.", text)
        self.assertRegex(text, r"- `feature/a` \u2014 merged [0-9a-f]{40}")
        self.assertRegex(text, r"- `feature/b` \u2014 merged [0-9a-f]{40}")
        self.assertEqual(git(fx.proj, "show", "combine/a+b:app.py"), "changed by a and b\nline two\n")

    def test_continue_refuses_while_unresolved_or_unrecorded(self):
        fx, r = self.stopped()
        c = fx.run("--continue")
        self.assertEqual(c.returncode, 1)
        self.assertTrue(c.stderr.startswith("refused:"))
        self.assertTrue(self.merge_head(fx))
        self.settle(fx)
        c = fx.run("--continue")
        self.assertEqual(c.returncode, 1)
        self.assertIn("app.py", c.stderr)
        self.assertTrue(self.merge_head(fx))
        # resolved in the file but still holding markers
        self.assertEqual(self.record(fx).returncode, 0)
        write(fx.proj / "app.py", "<<<<<<< ours\nx\n=======\ny\n>>>>>>> theirs\n")
        git(fx.proj, "add", "app.py")
        c = fx.run("--continue")
        self.assertEqual(c.returncode, 1)
        self.assertTrue(self.merge_head(fx))

    def test_abort_leaves_nothing_half_merged(self):
        fx, r = self.stopped()
        head = git(fx.proj, "rev-parse", "HEAD")
        a = fx.run("--abort")
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertFalse(self.merge_head(fx))
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertEqual(git(fx.proj, "rev-parse", "HEAD"), head)
        self.assertEqual(subprocess.run(["git", "merge-base", "--is-ancestor", "feature/a", "HEAD"],
                                        cwd=fx.proj).returncode, 0)
        self.assertEqual(subprocess.run(["git", "merge-base", "--is-ancestor", "feature/b", "HEAD"],
                                        cwd=fx.proj).returncode, 1)
        self.assertEqual(git(fx.proj, "branch", "--show-current").strip(), "combine/a+b")
        self.assertEqual(git(fx.proj, "rev-parse", "main"), fx.main_new + "\n")
        again = fx.run("--abort")
        self.assertEqual(again.returncode, 0)


class TestConflictText(unittest.TestCase):
    """FR10, FR11, M6-AC1/AC2/AC3: the skill text settles conflicts, records them and aborts cleanly."""

    def body(self):
        text = (ROOT / "skills/combine-features/SKILL.md").read_text()
        front, sep, body = text[len("---\n"):].partition("\n---\n")
        self.assertTrue(sep, "frontmatter has no closing ---")
        return body

    def test_skill_defines_mechanical_and_real_conflicts(self):
        body = self.body()
        self.assertNotIn("does not settle conflicts yet", body)
        self.assertIn("Exit 4:", body)
        self.assertIn("mechanical conflict", body)
        self.assertIn("without asking", body)
        self.assertIn("same list", body)
        self.assertIn("imports to the same file", body)
        self.assertIn("real conflict", body)
        self.assertIn("in plain words", body)
        self.assertIn("what each feature wanted", body)
        self.assertIn("what each choice would mean", body)
        self.assertIn("options with a recommendation", body)
        self.assertIn("the owner's choice", body)

    def test_skill_forbids_deleting_tests_in_conflicts(self):
        body = self.body()
        self.assertIn("including one inside a test file", body)
        self.assertIn("deleting or weakening a test or an assertion", body)
        self.assertIn("explicit approval", body)
        self.assertIn("Never edit, delete or weaken a test to make a combine go through.", body)

    def test_skill_requires_recording_every_conflict(self):
        body = self.body()
        self.assertIn("--record-conflict", body)
        self.assertIn("every conflict", body)
        self.assertIn("--decided-by skill", body)
        self.assertIn("--decided-by owner", body)
        self.assertIn("--continue", body)

    def test_skill_explains_abort_leaves_nothing_half_merged(self):
        body = self.body()
        self.assertIn("--abort", body)
        self.assertIn("nothing is half-merged", body)


class TestOwnerOnlyText(unittest.TestCase):
    """FR6, FR8(e), M5-AC3/AC4: the skill, loop and orchestrator text keep the combine owner-only."""

    def test_skill_is_owner_run_and_asks_before_unfinished(self):
        text = (ROOT / "skills/combine-features/SKILL.md").read_text()
        self.assertTrue(text.startswith("---\n"))
        front, sep, body = text[len("---\n"):].partition("\n---\n")
        self.assertTrue(sep, "frontmatter has no closing ---")
        self.assertIn("name: combine-features", front)
        description = [l for l in front.splitlines() if l.startswith("description:")]
        self.assertTrue(description and description[0][len("description:"):].strip())
        self.assertIn("Run this only when the owner invokes `/harness:combine-features` themselves.", body)
        self.assertIn("The implement loop and the orchestrator never run it.", body)
        self.assertIn("--yes", body)
        self.assertIn("explicit yes", body)
        self.assertIn("Exit 3:", body)
        self.assertIn("with no arguments", body)

    def test_implement_loop_skill_says_loop_never_combines(self):
        text = (ROOT / "skills/implement-loop/SKILL.md").read_text()
        self.assertIn("never runs `/harness:combine-features`", text)

    def test_result_instruction_says_never_combine(self):
        spec = importlib.util.spec_from_file_location("implement_loop", ROOT / "scripts" / "implement-loop.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertIn("never run /harness:combine-features", module.RESULT_INSTRUCTION)

    def test_orchestrator_never_invokes_combine(self):
        text = (ROOT / "agents/orchestrator.md").read_text()
        self.assertIn("Never invoke `/harness:combine-features` either.", " ".join(text.split()))
        self.assertLessEqual(len(text.splitlines()), 720)


class TestRerunText(unittest.TestCase):
    """FR16, FR17, M8-AC1/AC3: exit 6 asks the owner to update or start fresh; the skill never merges, pushes, opens a pull request or deletes/moves branches and worktrees."""

    FORBIDDEN = ["git merge", "git push", "gh pr", "git branch -d", "git branch -D", "git branch -m",
                 "git worktree remove", "git worktree move", "git checkout", "git switch"]

    def body(self):
        text = (ROOT / "skills/combine-features/SKILL.md").read_text()
        front, sep, body = text[len("---\n"):].partition("\n---\n")
        self.assertTrue(sep, "frontmatter has no closing ---")
        return body

    def rerun_step(self):
        body = self.body()
        self.assertIn("\n9. ", body, "no step 9 for exit 6")
        start = body.index("\n9. ")
        end = body.find("\n10. ", start)
        return body[start:] if end == -1 else body[start:end]

    def test_exit_6_step_reruns_with_update_or_fresh(self):
        self.assertIn("Exit 6", self.body())
        step = self.rerun_step()
        self.assertIn("Exit 6", step)
        self.assertIn("--update", step)
        self.assertIn("--fresh", step)

    def test_step_asks_owner_to_update_or_start_fresh(self):
        step = self.rerun_step().lower()
        self.assertIn("ask", step)
        self.assertIn("update", step)
        self.assertIn("start fresh", step)
        self.assertIn("explicit choice", step)

    def test_start_fresh_renames_and_deletes_nothing(self):
        step = self.rerun_step()
        self.assertIn("nothing is renamed or deleted", step)
        self.assertIn("stop and change nothing", step)

    def test_fresh_refused_on_combined_branch_asks_owner_to_switch_back(self):
        step = self.rerun_step()
        self.assertIn("main branch", step)
        self.assertIn("yourself", step)

    def test_never_list_is_one_sentence(self):
        sentences = [" ".join(s.split()) for s in self.body().replace("\n", " ").split(". ")]
        self.assertTrue(any(("Never" in s or "never" in s) and "push" in s
                            and "pull request" in s and "main" in s for s in sentences),
                        "no never-list sentence naming main, push and pull request")

    def test_forbidden_commands_absent_from_body(self):
        body = self.body()
        for cmd in self.FORBIDDEN:
            self.assertNotIn(cmd, body, cmd)


class TestCatchUpText(unittest.TestCase):
    """FR40, FR41, FR42, FR43, M16-AC4: the skill and README describe the left-behind marker, the catch-up and its one exception."""

    def body(self):
        text = (ROOT / "skills/combine-features/SKILL.md").read_text()
        front, sep, body = text[len("---\n"):].partition("\n---\n")
        self.assertTrue(sep, "frontmatter has no closing ---")
        return " ".join(body.split())

    def readme(self):
        return " ".join((ROOT / "docs/guides/features.md").read_text().split())

    def test_skill_marks_feature_not_on_its_branch(self):
        body = self.body().lower()
        self.assertIn("not on its `feature/<name>` branch", body)
        self.assertIn("behind", body)
        self.assertIn("diverged", body)

    def test_skill_asks_owner_before_catch_up(self):
        body = self.body().lower()
        self.assertIn("refused:", body)
        self.assertIn("ask", body)
        self.assertIn("catch the branch up", body)

    def test_skill_catches_up_only_on_explicit_yes(self):
        body = self.body()
        self.assertIn("`--catch-up`", body)
        self.assertIn("explicit yes", body)
        self.assertIn("on anything else, stop and change nothing", body.lower())

    def test_skill_says_catch_up_is_one_exception(self):
        body = self.body().lower()
        self.assertIn("one exception", body)
        self.assertIn("never moving a feature branch", body)

    def test_skill_stops_on_diverged_loop_or_changes(self):
        body = self.body().lower()
        self.assertIn("diverged", body)
        self.assertIn("loop is running", body)
        self.assertIn("uncommitted changes", body)
        self.assertIn("say so to the owner in plain words and stop", body)

    def test_readme_milestones_commit_to_feature_or_combined_branch(self):
        text = self.readme()
        self.assertIn("commits straight to `feature/<name>`", text)
        self.assertIn("combined branch", text)

    def test_readme_wrong_branch_stops_build_and_can_be_caught_up(self):
        text = self.readme()
        self.assertIn("wrong branch", text)
        self.assertIn("can catch it up on your yes", text)

    def test_readme_states_one_exception(self):
        text = self.readme()
        self.assertIn("one exception", text)
        self.assertIn("never moving a feature branch", text)

    def test_readme_refuses_on_diverged_loop_or_changes(self):
        text = self.readme()
        self.assertIn("have diverged", text)
        self.assertIn("loop is running there", text)


class TestCombineTestText(unittest.TestCase):
    """M7-AC2/AC3/AC4: the skill asks about the full suite before testing, stops on a failure and reports a pass."""

    def body(self):
        text = (ROOT / "skills/combine-features/SKILL.md").read_text()
        front, sep, body = text[len("---\n"):].partition("\n---\n")
        self.assertTrue(sep, "frontmatter has no closing ---")
        return body

    def test_full_suite_is_asked_before_the_test_run(self):
        body = self.body()
        self.assertIn("--test", body)
        self.assertIn("--full-suite", body)
        self.assertIn("whole browser suite", body)
        self.assertIn("explicit yes", body)
        self.assertIn("scripts/full-suite.py", body)
        self.assertLess(body.index("whole browser suite"), body.index('combine-features.py" --test'))

    def test_failure_adds_fix_milestone_and_stops(self):
        body = self.body()
        self.assertIn("Exit 5", body)
        self.assertIn("fix milestone", body)
        self.assertIn("the feature (or main)", body)
        self.assertIn("/harness:implement", body)
        self.assertIn("/harness:implement-loop", body)
        self.assertIn("on the combined branch to fix it", body)
        self.assertIn("Do not fix failing tests yourself", body)

    def test_pass_reports_ready_for_owner_testing(self):
        body = self.body()
        self.assertIn("ready for the owner's testing", body)
        self.assertIn(".harness/combine.md", body)
        self.assertIn(".harness/evidence/combine-tests/", body)
        self.assertIn("committed on the combined branch", body)


class TestConflictFixture(unittest.TestCase):
    """M6-AC4 fixture: the builder's repository stops the combine on the list and on the function."""

    BUILD = ROOT / ".harness-dev" / "fixtures" / "combine-conflicts" / "build.py"

    def build(self, dest):
        return subprocess.run([sys.executable, str(self.BUILD), str(dest)], capture_output=True, text=True)

    def test_combine_stops_on_list_and_function_only(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dest = Path(tmp.name) / "fixture"
        r = self.build(dest)
        self.assertEqual(r.returncode, 0, r.stderr)
        proj = Path(r.stdout.strip())
        self.assertEqual(proj, dest / "proj")
        self.assertTrue((dest / "proj.features" / "a").is_dir())
        self.assertTrue((dest / "proj.features" / "b").is_dir())

        c = subprocess.run([sys.executable, str(SCRIPT), "--root", str(proj), "a", "b"],
                           capture_output=True, text=True)
        self.assertEqual(c.returncode, 4, c.stderr)
        conflicts = sorted(l[len("conflict: "):] for l in c.stderr.splitlines() if l.startswith("conflict: "))
        self.assertEqual(conflicts, ["shop/fees.py", "shop/methods.py"])
        methods = (proj / "shop" / "methods.py").read_text()
        fees = (proj / "shop" / "fees.py").read_text()
        self.assertIn("card", methods)
        self.assertIn("voucher", methods)
        self.assertIn("2 // 100", fees)
        self.assertIn("5 // 100", fees)

    def test_second_build_into_same_destination_refuses(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dest = Path(tmp.name) / "fixture"
        self.assertEqual(self.build(dest).returncode, 0)
        r = self.build(dest)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)


FIX_OUTCOME = "The combined features' tests pass together"
CHECK_STATE = ROOT / "scripts" / "check-state.py"

MIN_STATE = {
    "schema_version": 1, "current_milestone": None, "requirements": {"FR1": "M1"},
    "milestones": {"M1": {
        "outcome": "Earlier work", "status": "DONE", "review_cycles": 0, "review_override": None,
        "baseline": {"commit": "", "branch": ""}, "as_built": {"artifact": None, "result": "N/A"},
        "criteria": [{"id": "M1-AC1", "status": "PASS", "text": "works", "evidence": []}],
        "tasks": [], "reviews": [], "findings": [], "validation": [], "follow_ups": []}},
}

MIN_MILESTONES = """# Milestones

## M1 — Earlier work

Status: DONE

### Outcome
Earlier work

### Acceptance Criteria
- [x] M1-AC1: works

### Follow-ups
"""

RAN = "import os; open(os.environ['RAN_LOG'], 'a').write({what!r} + '\\n')"


class CombinedFixture:
    """A finished combine of features a and b: each adds a test file and a code file.

    `fail` names the features whose test file fails; `prior` puts a valid state.json and
    milestones.md (one DONE milestone) on main before the features start.
    """

    def __init__(self, settings=None, fail=(), prior=False, pytest_style=(), rename=False):
        self.tmp = tempfile.TemporaryDirectory()
        self.proj = Path(self.tmp.name) / "proj"
        self.proj.mkdir()
        self.ran_log = Path(self.tmp.name) / "ran.log"
        p = self.proj
        git(p, "init", "-q", "-b", "main")
        git(p, "config", "user.name", "T")
        git(p, "config", "user.email", "t@example.com")
        self.settings = settings or {}
        write(p / ".harness" / "settings.json", json.dumps(self.settings))
        write(p / ".harness" / "guard-tests.md", "# Guard tests\n\n## Tests\n\n"
              "- `tests/test_guard.py::test_x` — covers: main — reason: main\n"
              "- `tests/test_gone.py` — covers: nothing — reason: file absent\n")
        write(p / "tests" / "test_guard.py", RAN.format(what="tests/test_guard.py") + "\n")
        if rename:
            write(p / "tests" / "test_old.py", RAN.format(what="tests/test_old.py") + "\n")
        if prior:
            write(p / ".harness" / "state.json", json.dumps(MIN_STATE, indent=2) + "\n")
            write(p / ".harness" / "milestones.md", MIN_MILESTONES)
        git(p, "add", "-A")
        git(p, "commit", "-q", "-m", "base")
        self.base = git(p, "rev-parse", "HEAD").strip()
        for name in ("a", "b"):
            git(p, "checkout", "-q", "-b", f"feature/{name}", self.base)
            body = "raise SystemExit(1)\n" if name in fail else ""
            if name in pytest_style:
                write(p / "tests" / f"test_{name}.py", "def test_x():\n    assert False\n")
            else:
                write(p / "tests" / f"test_{name}.py",
                      RAN.format(what=f"tests/test_{name}.py") + f"\nprint('test {name}')\n" + body)
            if rename and name == "b":
                git(p, "mv", "tests/test_old.py", "tests/test_renamed.py")  # a pure rename (R100)
            write(p / f"code_{name}.py", f"code of {name}\n")
            git(p, "add", "-A")
            git(p, "commit", "-q", "-m", f"{name} work")
            git(p, "checkout", "-q", "main")
        git(p, "checkout", "-q", "-b", "combine/a+b")
        for name in ("a", "b"):
            git(p, "merge", "-q", "--no-ff", "-m", f"combine: merge feature/{name}", f"feature/{name}")
        write(p / ".harness" / "combine.md", f"# Combine: a+b\n\nBranch: `combine/a+b`\n"
              f"Base: {self.base} (main checkout HEAD when the combine started)\nOrder: a, b\n\n"
              "## Conflicts\n\n- None.\n")
        git(p, "add", "-A")
        git(p, "commit", "-q", "-m", "combine: record a+b")

    def run(self, *args):
        env = dict(os.environ, RAN_LOG=str(self.ran_log))
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.proj), *args],
                              capture_output=True, text=True, env=env)

    def ran(self):
        return self.ran_log.read_text().split() if self.ran_log.exists() else []

    def results(self):
        return (self.proj / ".harness" / "evidence" / "combine-tests" / "results.md").read_text()

    def check_state(self):
        h = self.proj / ".harness"
        req = ["--requirements", str(h / "requirements.md")] if (h / "requirements.md").exists() else []
        return subprocess.run([sys.executable, str(CHECK_STATE), str(h / "state.json"),
                               "--milestones", str(h / "milestones.md"), *req],
                              capture_output=True, text=True)

    def state(self):
        return json.loads((self.proj / ".harness" / "state.json").read_text())

    def close(self):
        self.tmp.cleanup()


def make_combined(test, **kw):
    fx = CombinedFixture(**kw)
    test.addCleanup(fx.close)
    return fx


class TestTestStepRuns(unittest.TestCase):
    """M7-AC1 (script half): every check runs once and is recorded."""

    def test_feature_tests_guard_and_build_run_and_are_recorded(self):
        fx = make_combined(self, settings={
            "build_command": RAN_CMD("build")})
        r = fx.run("--test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(fx.ran()), ["build", "tests/test_a.py", "tests/test_b.py", "tests/test_guard.py"])
        results = fx.results()
        for what in ("tests/test_a.py", "tests/test_b.py", "tests/test_guard.py", "build"):
            self.assertEqual(sum(1 for l in results.splitlines() if what in l and l.startswith("- ")) >= 1, True, what)
        self.assertNotIn("code_a.py", results)
        self.assertNotIn("test_gone", results)
        self.assertIn("type check: not configured", results)
        self.assertIn("feature a", results)
        self.assertIn("feature b", results)
        self.assertIn("origin: main", results)
        logs = [l.split("log: ")[1].strip("`") for l in results.splitlines() if "log: " in l]
        self.assertEqual(len(logs), 4)
        for log in logs:
            self.assertTrue((fx.proj / log).is_file(), log)
        self.assertTrue(all("exit 0" in l for l in results.splitlines() if "log: " in l))
        self.assertIn("test a", (fx.proj / next(l for l in logs if "test-a" in l)).read_text())

    def test_typecheck_runs_when_configured(self):
        fx = make_combined(self, settings={"typecheck_command": RAN_CMD("types")})
        self.assertEqual(fx.run("--test").returncode, 0)
        self.assertIn("types", fx.ran())
        self.assertNotIn("build", fx.ran())
        self.assertIn("build check: not configured", fx.results())


def RAN_CMD(what):
    return f"python3 -c \"import os; open(os.environ['RAN_LOG'], 'a').write('{what}\\n')\""


class TestTestStepFullSuite(unittest.TestCase):
    """M7-AC2 (script half): the whole browser suite only on the owner's yes."""

    def setUp(self):
        self.fx = make_combined(self, settings={"full_suite_command": RAN_CMD("suite")})

    def test_without_flag_never_runs_full_suite(self):
        r = self.fx.run("--test")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("suite", self.fx.ran())
        self.assertFalse((self.fx.proj / ".harness" / "full-suite").exists())
        self.assertIn("not run (no owner yes)", (self.fx.proj / ".harness" / "combine.md").read_text())

    def test_flag_runs_and_records_full_suite(self):
        r = self.fx.run("--test", "--full-suite")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("suite", self.fx.ran())
        self.assertIn("full browser suite", self.fx.results())
        self.assertTrue(list((self.fx.proj / ".harness" / "full-suite").glob("*.md")))
        self.assertIn("run (owner said yes)", (self.fx.proj / ".harness" / "combine.md").read_text())
        self.assertEqual(git(self.fx.proj, "status", "--porcelain"), "")
        self.assertIn(".harness/full-suite/", git(self.fx.proj, "show", "--stat", "--format=", "HEAD"))

    def test_flag_without_test_is_an_error(self):
        r = self.fx.run("--full-suite")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.fx.proj / ".harness" / "full-suite").exists())


class TestTestStepFailure(unittest.TestCase):
    """M7-AC3 (script half): one fix milestone, both files, valid, committed."""

    def fix_ids(self, fx):
        return [k for k, v in fx.state()["milestones"].items() if v["outcome"] == FIX_OUTCOME]

    def test_failure_adds_one_fix_milestone(self):
        fx = make_combined(self, fail=("b",))
        r = fx.run("--test")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(lines[0], "fix milestone: M1")
        self.assertEqual(lines[1:], ["failing: `tests/test_b.py` passes (from feature `b`)"])
        self.assertEqual(self.fix_ids(fx), ["M1"])
        state = fx.state()
        self.assertEqual(state["current_milestone"], "M1")
        self.assertEqual(state["requirements"], {})  # a fix milestone owns no requirement
        crit = state["milestones"]["M1"]["criteria"]
        self.assertEqual(crit, [{"id": "M1-AC1", "status": "PENDING",
                                 "text": "`tests/test_b.py` passes (from feature `b`)", "evidence": []}])
        md = (fx.proj / ".harness" / "milestones.md").read_text()
        self.assertEqual(md.count("— The combined features' tests pass together"), 1)
        self.assertIn("- [ ] M1-AC1: `tests/test_b.py` passes (from feature `b`)", md)
        self.assertIn("failures are listed in `.harness/evidence/combine-tests/results.md`.", md)
        c = fx.check_state()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertEqual(git(fx.proj, "log", "-1", "--format=%s").strip(),
                         "combine: tests fail on combine/a+b; fix milestone M1")
        text = (fx.proj / ".harness" / "combine.md").read_text()
        self.assertIn("## Tests", text)
        self.assertIn("FAIL", text.split("## Tests")[1])
        self.assertIn("M1", text.split("## Tests")[1])

    def test_rerun_updates_the_same_todo_milestone(self):
        fx = make_combined(self, fail=("b",))
        self.assertEqual(fx.run("--test").returncode, 5)
        write(fx.proj / "tests" / "test_a.py", "raise SystemExit(1)\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "break a too")
        r = fx.run("--test")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        self.assertEqual(self.fix_ids(fx), ["M1"])
        self.assertEqual([c["text"] for c in fx.state()["milestones"]["M1"]["criteria"]],
                         ["`tests/test_a.py` passes (from feature `a`)", "`tests/test_b.py` passes (from feature `b`)"])
        md = (fx.proj / ".harness" / "milestones.md").read_text()
        self.assertEqual(md.count("— The combined features' tests pass together"), 1)
        self.assertEqual(md.count("M1-AC"), 2)
        self.assertEqual(fx.check_state().returncode, 0)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")

    def test_rerun_refused_while_fix_milestone_open(self):
        fx = make_combined(self, fail=("b",))
        self.assertEqual(fx.run("--test").returncode, 5)
        for status in ("IN_PROGRESS", "REVIEW", "BLOCKED"):
            state = fx.state()
            state["milestones"]["M1"]["status"] = status
            write(fx.proj / ".harness" / "state.json", json.dumps(state, indent=2) + "\n")
            git(fx.proj, "add", "-A")
            git(fx.proj, "commit", "-q", "-m", status)
            before = git(fx.proj, "rev-parse", "HEAD")
            r = fx.run("--test")
            self.assertEqual(r.returncode, 1, status)
            self.assertTrue(r.stderr.startswith("refused: "), r.stderr)
            self.assertEqual(git(fx.proj, "rev-parse", "HEAD"), before)

    def test_placement_with_existing_done_milestone(self):
        fx = make_combined(self, fail=("a",), prior=True)
        c = fx.check_state()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        r = fx.run("--test")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        self.assertEqual(r.stdout.splitlines()[0], "fix milestone: M2")
        state = fx.state()
        self.assertEqual(list(state["milestones"]), ["M1", "M2"])
        self.assertEqual(state["milestones"]["M1"]["status"], "DONE")
        self.assertEqual(state["current_milestone"], "M2")
        self.assertEqual(state["requirements"], {"FR1": "M1"})  # existing entries are never rewritten
        md = (fx.proj / ".harness" / "milestones.md").read_text()
        self.assertLess(md.index("## M1 "), md.index("## M2 "))
        self.assertIn("M2-AC1: `tests/test_a.py` passes (from feature `a`)", md)
        c = fx.check_state()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")

    def test_build_failure_and_both_features_and_main(self):
        fx = make_combined(self, settings={"build_command": "exit 3"}, fail=("a", "b"))
        write(fx.proj / "tests" / "test_guard.py", "raise SystemExit(1)\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "guard breaks")
        r = fx.run("--test")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        failing = [l for l in r.stdout.splitlines() if l.startswith("failing: ")]
        self.assertEqual(failing, ["failing: `exit 3` passes (build check)"])  # no test runs on a failed build
        fx = make_combined(self, fail=("a", "b"))
        write(fx.proj / "tests" / "test_guard.py", "raise SystemExit(1)\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "guard breaks")
        r = fx.run("--test")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        self.assertEqual([l for l in r.stdout.splitlines() if l.startswith("failing: ")], [
            "failing: `tests/test_a.py` passes (from feature `a`)",
            "failing: `tests/test_b.py` passes (from feature `b`)",
            "failing: `tests/test_guard.py` passes (from main)"])
        self.assertEqual(fx.check_state().returncode, 0)


class TestTestStepPass(unittest.TestCase):
    """M7-AC4 (script half): ready, recorded, committed, clean."""

    def test_all_pass_is_ready_and_committed(self):
        fx = make_combined(self)
        r = fx.run("--test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip(), "ready: combine/a+b")
        text = (fx.proj / ".harness" / "combine.md").read_text()
        self.assertEqual(text.count("## Tests"), 1)
        self.assertIn("PASS", text.split("## Tests")[1])
        self.assertIn(".harness/evidence/combine-tests/results.md", text)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertEqual(git(fx.proj, "log", "-1", "--format=%s").strip(), "combine: tests pass on combine/a+b")
        show = git(fx.proj, "show", "--stat", "--format=", "HEAD")
        self.assertIn(".harness/combine.md", show)
        self.assertIn(".harness/evidence/combine-tests/results.md", show)
        self.assertFalse((fx.proj / ".harness" / "milestones.md").exists())

    def test_rerun_replaces_tests_section(self):
        fx = make_combined(self)
        self.assertEqual(fx.run("--test").returncode, 0)
        self.assertEqual(fx.run("--test").returncode, 0)
        self.assertEqual((fx.proj / ".harness" / "combine.md").read_text().count("## Tests"), 1)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")


class TestTestStepRefusals(unittest.TestCase):
    def refused(self, fx, args=("--test",)):
        before = (git(fx.proj, "rev-parse", "HEAD"), git(fx.proj, "status", "--porcelain"))
        r = fx.run(*args)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "")
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        self.assertTrue(r.stderr.startswith("refused: "), r.stderr)
        self.assertEqual((git(fx.proj, "rev-parse", "HEAD"), git(fx.proj, "status", "--porcelain")), before)
        self.assertFalse((fx.proj / ".harness" / "evidence").exists())
        self.assertEqual(fx.ran(), [])

    def test_not_a_combine_branch(self):
        fx = make_combined(self)
        git(fx.proj, "checkout", "-q", "main")
        self.refused(fx)

    def test_dirty_tree(self):
        fx = make_combined(self)
        write(fx.proj / "stray.txt", "x\n")
        self.refused(fx)

    def test_merge_in_progress(self):
        fx = make_combined(self)
        git(fx.proj, "checkout", "-q", "-b", "side", "main")
        write(fx.proj / "code_a.py", "side\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "side")
        git(fx.proj, "checkout", "-q", "combine/a+b")
        git(fx.proj, "merge", "--no-commit", "--no-ff", "side", check=False)
        self.assertTrue(git(fx.proj, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).strip())
        r = fx.run("--test")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.startswith("refused: "), r.stderr)
        self.assertEqual(fx.ran(), [])

    def test_no_base_line(self):
        fx = make_combined(self)
        (fx.proj / ".harness" / "combine.md").unlink()
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "drop record")
        self.refused(fx)
        write(fx.proj / ".harness" / "combine.md", "# Combine\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "no base")
        self.refused(fx)

    def test_names_with_test_are_exclusive(self):
        fx = make_combined(self)
        r = fx.run("--test", "a", "b")
        self.assertNotEqual(r.returncode, 0)


class TestFresh(unittest.TestCase):
    """M8-AC1 / M8-AC3 (script halves): --fresh starts combine/<names>-<n>; nothing existing moves."""

    def combined_on_main(self, **kw):
        fx = make(self, **kw)
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        git(fx.proj, "checkout", "-q", "main")
        return fx

    def test_fresh_creates_suffix_2_then_3(self):
        fx = self.combined_on_main()
        old = git(fx.proj, "rev-parse", "combine/a+b")
        r = fx.run("--fresh", "a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "combine/a+b-2\n")
        self.assertEqual(git(fx.proj, "branch", "--show-current").strip(), "combine/a+b-2")
        self.assertEqual(git(fx.proj, "rev-parse", "combine/a+b"), old)
        revs = git(fx.proj, "rev-list", "--first-parent", "--reverse", f"main..combine/a+b-2").split()
        self.assertEqual(len(revs), 3)
        parents = lambda c: git(fx.proj, "rev-list", "--parents", "-n", "1", c).split()[1:]
        self.assertEqual(parents(revs[0])[0], git(fx.proj, "rev-parse", "main").strip())
        for f in ("main_new.py", "code_a.py", "code_b.py"):
            self.assertTrue((fx.proj / f).exists(), f)
        combine = (fx.proj / ".harness" / "combine.md").read_text()
        self.assertIn("Branch: `combine/a+b-2`", combine)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        git(fx.proj, "checkout", "-q", "main")
        r = fx.run("--fresh", "a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "combine/a+b-3\n")
        self.assertEqual(sorted(fx.combine_branches()), ["combine/a+b", "combine/a+b-2", "combine/a+b-3"])
        self.assertEqual(git(fx.proj, "rev-parse", "combine/a+b"), old)

    def test_fresh_skips_taken_numbers(self):
        fx = self.combined_on_main()
        git(fx.proj, "branch", "combine/a+b-2")
        r = fx.run("--fresh", "a", "b")
        self.assertEqual(r.stdout, "combine/a+b-3\n", r.stderr)

    def test_fresh_without_existing_branch_refuses(self):
        fx = make(self)
        before = fx.full_snapshot()
        r = fx.run("--fresh", "a", "b")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.startswith("refused: "), r.stderr)
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        self.assertEqual(fx.combine_branches(), [])
        self.assertEqual(fx.full_snapshot(), before)

    def test_fresh_on_a_combine_branch_refuses(self):
        fx = make(self)
        self.assertEqual(fx.run("a", "b").returncode, 0)
        before = fx.full_snapshot()
        r = fx.run("--fresh", "a", "b")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.startswith("refused: "), r.stderr)
        self.assertIn("main", r.stderr)
        self.assertEqual(fx.combine_branches(), ["combine/a+b"])
        self.assertEqual(fx.full_snapshot(), before)

    def test_fresh_needs_names(self):
        fx = make(self)
        self.assertNotEqual(fx.run("--fresh").returncode, 0)
        self.assertNotEqual(fx.run("--fresh", "--abort").returncode, 0)

    def test_nothing_existing_moves(self):
        fx = make(self)
        refs = lambda: dict(l.split(" ", 1)[::-1] for l in git(
            fx.proj, "for-each-ref", "--format=%(objectname) %(refname)", "refs/heads/main",
            "refs/heads/feature/", "refs/heads/combine/").splitlines())
        trees = lambda: [(t.name, git(t, "rev-parse", "HEAD"), git(t, "status", "--porcelain", "-uall"))
                         for t in sorted(p for p in fx.features_dir.iterdir() if p.is_dir())]
        # the main checkout's own entry moves with its branch; every feature worktree's must not
        wt = lambda: [e for e in git(fx.proj, "worktree", "list", "--porcelain").split("\n\n")
                      if "/proj.features/" in e]
        main0, trees0, wt0 = refs(), trees(), wt()
        self.assertEqual(fx.run("a", "b").returncode, 0)
        git(fx.proj, "checkout", "-q", "main")
        after_first = refs()
        self.assertEqual(fx.run("--fresh", "a", "b").returncode, 0)
        after_fresh = refs()
        for before, after in ((main0, after_first), (after_first, after_fresh)):
            for ref, sha in before.items():
                self.assertEqual(after.get(ref), sha, ref)
        self.assertEqual(trees(), trees0)
        self.assertEqual(wt(), wt0)
        self.assertEqual(sorted(k for k in after_fresh if "combine/" in k),
                         ["refs/heads/combine/a+b", "refs/heads/combine/a+b-2"])


class TestUpdate(unittest.TestCase):
    """M8-AC2 (script half): --update merges each feature's newer commits into the existing branch."""

    RECORD = ["--record-conflict", "--file", "app.py", "--ours", "o", "--theirs", "t",
              "--resolution", "both", "--decided-by", "skill"]

    def combined(self, **kw):
        fx = make(self, **kw)
        r = fx.run("a", "b")
        if kw.get("conflict"):
            self.assertEqual(r.returncode, 4, r.stderr)
            write(fx.proj / "app.py", "changed by a and b\nline two\n")
            git(fx.proj, "add", "app.py")
            self.assertEqual(fx.run(*self.RECORD).returncode, 0)
            r = fx.run("--continue")
        self.assertEqual(r.returncode, 0, r.stderr)
        return fx

    def commit_to(self, fx, name, path="code_new.py", text="new work\n"):
        wt = fx.features_dir / name
        write(wt / path, text)
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", f"{name} newer")
        return git(wt, "rev-parse", "HEAD").strip()

    def refs(self, fx):
        return git(fx.proj, "for-each-ref", "--format=%(objectname) %(refname)",
                   "refs/heads/main", "refs/heads/feature/")

    def is_ancestor(self, fx, ref, of):
        return subprocess.run(["git", "merge-base", "--is-ancestor", ref, of], cwd=fx.proj).returncode == 0

    def base_line(self, text):
        return [l for l in text.splitlines() if l.startswith("Base: ")]

    def check_update(self, from_main):
        fx = self.combined()
        before = git(fx.proj, "show", "combine/a+b:.harness/combine.md")
        tip = self.commit_to(fx, "a")
        if from_main:
            git(fx.proj, "checkout", "-q", "main")
        refs = self.refs(fx)
        r = fx.run("a", "b", "--update")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "combine/a+b\n")
        self.assertEqual(git(fx.proj, "show", "combine/a+b:code_new.py"), "new work\n")
        self.assertTrue(self.is_ancestor(fx, tip, "combine/a+b"))
        text = git(fx.proj, "show", "combine/a+b:.harness/combine.md")
        self.assertEqual(text.count("## Updates"), 1)
        updates = text.split("## Updates")[1]
        self.assertIn(f"- `feature/a` \u2014 merged {tip}", updates.splitlines())
        self.assertIn("- `feature/b` \u2014 no newer commits", updates.splitlines())
        self.assertNotIn("## Updates", before)
        self.assertEqual(self.base_line(text), self.base_line(before))
        self.assertIn(f"- `feature/a` \u2014 merged {tip}", text.split("## Merges")[1].splitlines())
        self.assertEqual(self.refs(fx), refs)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertEqual(fx.combine_branches(), ["combine/a+b"])

    def test_new_commit_arrives_and_is_recorded_from_the_combined_branch(self):
        self.check_update(False)

    def test_new_commit_arrives_and_is_recorded_from_main(self):
        self.check_update(True)

    def test_second_update_appends_and_keeps_conflicts(self):
        fx = self.combined(conflict=True)
        self.commit_to(fx, "a", "x1.py")
        self.assertEqual(fx.run("a", "b", "--update").returncode, 0)
        tip = self.commit_to(fx, "b", "x2.py")
        r = fx.run("a", "b", "--update")
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (fx.proj / ".harness" / "combine.md").read_text()
        self.assertEqual(text.count("## Updates"), 1)
        self.assertEqual(text.count("### Update 1"), 1)
        self.assertEqual(text.count("### Update 2"), 1)
        self.assertIn(f"- `feature/b` \u2014 merged {tip}", text.split("### Update 2")[1].splitlines())
        self.assertIn("- `feature/a` \u2014 no newer commits", text.split("### Update 2")[1].splitlines())
        self.assertIn("- `app.py` (merging `feature/b`)", text)

    def test_first_combine_and_fresh_write_no_updates_section(self):
        fx = self.combined()
        self.assertNotIn("## Updates", (fx.proj / ".harness" / "combine.md").read_text())
        git(fx.proj, "checkout", "-q", "main")
        self.assertEqual(fx.run("--fresh", "a", "b").returncode, 0)
        self.assertNotIn("## Updates", (fx.proj / ".harness" / "combine.md").read_text())

    def test_without_existing_branch_refuses(self):
        fx = make(self)
        before = fx.full_snapshot()
        r = fx.run("a", "b", "--update")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.startswith("refused: "), r.stderr)
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        self.assertEqual(fx.combine_branches(), [])
        self.assertEqual(fx.full_snapshot(), before)

    def test_update_and_fresh_together_is_an_error(self):
        fx = self.combined()
        self.assertNotEqual(fx.run("a", "b", "--update", "--fresh").returncode, 0)
        self.assertNotEqual(fx.run("--update").returncode, 0)
        self.assertNotEqual(fx.run("--update", "--abort").returncode, 0)

    def test_targets_the_highest_numbered_branch(self):
        fx = self.combined()
        git(fx.proj, "checkout", "-q", "main")
        self.assertEqual(fx.run("--fresh", "a", "b").returncode, 0)
        git(fx.proj, "checkout", "-q", "main")
        old = git(fx.proj, "rev-parse", "combine/a+b")
        self.commit_to(fx, "a")
        r = fx.run("a", "b", "--update")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "combine/a+b-2\n")
        self.assertEqual(git(fx.proj, "rev-parse", "combine/a+b"), old)
        self.assertEqual(git(fx.proj, "branch", "--show-current").strip(), "combine/a+b-2")
        self.assertEqual(git(fx.proj, "show", "combine/a+b-2:code_new.py"), "new work\n")
        self.assertIn("## Updates", git(fx.proj, "show", "combine/a+b-2:.harness/combine.md"))

    def test_unfinished_milestones_still_need_yes(self):
        fx = self.combined()
        fx.set_milestones("a", {"M1": "IN_PROGRESS"})
        before = fx.full_snapshot()
        r = fx.run("a", "b", "--update")
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertEqual(fx.full_snapshot(), before)
        self.assertEqual(fx.run("a", "b", "--update", "--yes").returncode, 0)

    def test_dirty_main_checkout_refuses(self):
        fx = self.combined()
        write(fx.proj / "stray.txt", "x\n")
        r = fx.run("a", "b", "--update")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.startswith("refused: "), r.stderr)

    def test_conflict_stops_then_record_and_continue_finish_the_update(self):
        fx = self.combined(conflict=True)
        self.commit_to(fx, "b", "app.py", "changed by b again\nline two\n")
        r = fx.run("a", "b", "--update")
        self.assertEqual(r.returncode, 4, r.stderr)
        self.assertIn("conflict: app.py", r.stderr.splitlines())
        self.assertTrue((fx.proj / ".git" / "MERGE_HEAD").exists())
        write(fx.proj / "app.py", "changed by a and b again\nline two\n")
        git(fx.proj, "add", "app.py")
        self.assertEqual(fx.run(*self.RECORD).returncode, 0)
        c = fx.run("--continue")
        self.assertEqual(c.returncode, 0, c.stderr)
        self.assertEqual(c.stdout, "combine/a+b\n")
        text = git(fx.proj, "show", "combine/a+b:.harness/combine.md")
        updates = text.split("## Updates")[1]
        tip = git(fx.proj, "rev-parse", "feature/b").strip()
        self.assertIn(f"- `feature/b` \u2014 merged {tip}", updates.splitlines())
        self.assertIn("- `feature/a` \u2014 no newer commits", updates.splitlines())
        self.assertEqual(text.count("- `app.py` (merging `feature/b`)"), 2)
        self.assertEqual(len(self.base_line(text)), 1)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertEqual(git(fx.proj, "show", "combine/a+b:app.py"), "changed by a and b again\nline two\n")

    def test_conflict_abort_leaves_branch_as_it_was(self):
        fx = self.combined(conflict=True)
        old = git(fx.proj, "rev-parse", "combine/a+b")
        self.commit_to(fx, "b", "app.py", "changed by b again\nline two\n")
        self.assertEqual(fx.run("a", "b", "--update").returncode, 4)
        self.assertEqual(fx.run("--abort").returncode, 0)
        self.assertFalse((fx.proj / ".git" / "MERGE_HEAD").exists())
        self.assertEqual(git(fx.proj, "rev-parse", "combine/a+b"), old)

    def test_test_step_runs_on_the_updated_branch(self):
        fx = make_combined(self)
        self.assertEqual(fx.run("--test").returncode, 0)
        wt = fx.proj.parent / "wt-a"
        git(fx.proj, "worktree", "add", "-q", str(wt), "feature/a")
        write(wt / "tests" / "test_a2.py", RAN.format(what="tests/test_a2.py") + "\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", "a newer")
        # the fixture branches have no worktrees of their own; give b one too
        wtb = fx.proj.parent / "wt-b"
        git(fx.proj, "worktree", "add", "-q", str(wtb), "feature/b")
        r = fx.run("a", "b", "--update")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "combine/a+b\n")
        fx.ran_log.unlink(missing_ok=True)
        t = fx.run("--test")
        self.assertEqual(t.returncode, 0, t.stdout + t.stderr)
        self.assertIn("ready: combine/a+b", t.stdout)
        self.assertIn("tests/test_a2.py", fx.ran())
        text = (fx.proj / ".harness" / "combine.md").read_text()
        self.assertEqual(text.count("## Tests"), 1)
        self.assertEqual(text.count("## Updates"), 1)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")


class TestNoForbiddenCommands(unittest.TestCase):
    """M8-AC3 (script half): the script cannot push, delete, move or merge into main."""

    def test_source_has_none_of_the_forbidden_commands(self):
        source = SCRIPT.read_text()
        for bad in ('"push"', '"gh"', "gh pr", "git push", '"branch", "-d"', '"branch", "-D"',
                    '"branch", "-m"', '"branch", "-M"', "update-ref", '"worktree", "remove"',
                    '"worktree", "move"'):
            self.assertNotIn(bad, source)

    def test_merge_feature_refuses_with_main_checked_out(self):
        fx = make(self)
        module = load_script()
        before = git(fx.proj, "rev-parse", "main")
        with self.assertRaises(module.Refused):
            module.merge_feature(fx.proj, "a")
        self.assertEqual(git(fx.proj, "rev-parse", "main"), before)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertEqual(git(fx.proj, "branch", "--show-current"), "main\n")


class TestSuffixedBranch(unittest.TestCase):
    """--continue, --abort, --record-conflict and --test work on combine/<names>-<n>."""

    def stopped_fresh(self):
        fx = make(self, conflict=True)
        write_settle = lambda: (write(fx.proj / "app.py", "changed by a and b\nline two\n"),
                                git(fx.proj, "add", "app.py"))
        record = ["--record-conflict", "--file", "app.py", "--ours", "o", "--theirs", "t",
                  "--resolution", "both", "--decided-by", "skill"]
        self.assertEqual(fx.run("a", "b").returncode, 4)
        write_settle()
        self.assertEqual(fx.run(*record).returncode, 0)
        self.assertEqual(fx.run("--continue").returncode, 0)
        git(fx.proj, "checkout", "-q", "main")
        r = fx.run("--fresh", "a", "b")
        self.assertEqual(r.returncode, 4, r.stderr)
        self.assertEqual(git(fx.proj, "branch", "--show-current").strip(), "combine/a+b-2")
        return fx, write_settle, record

    def test_record_and_continue_finish_on_suffixed_branch(self):
        fx, settle, record = self.stopped_fresh()
        settle()
        r = fx.run(*record)
        self.assertEqual(r.returncode, 0, r.stderr)
        c = fx.run("--continue")
        self.assertEqual(c.returncode, 0, c.stderr)
        self.assertEqual(c.stdout, "combine/a+b-2\n")
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        text = git(fx.proj, "show", "combine/a+b-2:.harness/combine.md")
        self.assertIn("Branch: `combine/a+b-2`", text)
        self.assertRegex(text, r"- `feature/a` \u2014 merged [0-9a-f]{40}")
        self.assertRegex(text, r"- `feature/b` \u2014 merged [0-9a-f]{40}")
        self.assertEqual(sorted(fx.combine_branches()), ["combine/a+b", "combine/a+b-2"])

    def test_abort_on_suffixed_branch(self):
        fx, _, _ = self.stopped_fresh()
        a = fx.run("--abort")
        self.assertEqual(a.returncode, 0, a.stderr)
        self.assertIn("combine/a+b-2", a.stdout)
        self.assertFalse((fx.proj / ".git" / "MERGE_HEAD").exists())
        self.assertEqual(git(fx.proj, "branch", "--show-current").strip(), "combine/a+b-2")

    def test_names_of_a_suffixed_branch(self):
        module = load_script()
        fx = make(self)
        git(fx.proj, "branch", "combine/a+b")
        self.assertEqual(module.combine_names(fx.proj, "combine/a+b-2"), ["a", "b"])
        self.assertEqual(module.combine_names(fx.proj, "combine/a+b"), ["a", "b"])
        self.assertEqual(module.combine_names(fx.proj, "combine/x-2"), ["x-2"])

    def test_test_step_on_suffixed_branch(self):
        fx = make_combined(self)
        git(fx.proj, "checkout", "-q", "-b", "combine/a+b-2")
        r = fx.run("--test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ready: combine/a+b-2", r.stdout)
        self.assertEqual(sorted(fx.ran()), ["tests/test_a.py", "tests/test_b.py", "tests/test_guard.py"])


class TestReviewFindings(unittest.TestCase):
    """PR #34 review findings on combining and testing."""

    def test_main_archive_is_kept_when_a_feature_writes_there(self):
        fx = make(self)
        archive = ".harness/archive/feature-split/requirements.md"
        before = git(fx.proj, "show", f"main:{archive}")
        wt = fx.features_dir / "a"
        write(wt / archive, "feature a's subset\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", "a writes into the archive")
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((fx.proj / archive).read_text(), before)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")

    def test_pytest_style_file_without_runner_is_not_ready(self):
        fx = make_combined(self, pytest_style=("a",))
        r = fx.run("--test")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        self.assertIn("failing: `tests/test_a.py` passes (from feature `a`)", r.stdout.splitlines())
        self.assertNotIn("ready:", r.stdout)
        self.assertIn("not run:", fx.results())

    def test_pytest_style_file_runs_with_configured_runner(self):
        fx = make_combined(self, pytest_style=("a",), settings={"test_file_command": RAN_CMD("runner")})
        r = fx.run("--test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("not run:", fx.results())

    def test_renamed_test_file_is_run(self):
        fx = make_combined(self, rename=True)
        r = fx.run("--test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("tests/test_old.py", fx.ran())  # the moved file still logs its old name
        self.assertIn("tests/test_renamed.py", fx.results())


PLAN_REQUIREMENTS = """# Requirements

## Goal
Build the next thing.

## Functional Requirements

Shared intro for every requirement.

### Earlier work
Source: the first batch.

- [FR1] First requirement.
- [FR2] Second requirement.

### Lineup
From the owner, 3 Dec: these go together.

- [FR3] Third requirement
  continues here.
- [FR4] Fourth requirement.

Note: keep the lineup short.

## Acceptance Criteria

- AC1 (FR1–FR2): old batch works
- AC2 (FR3): alpha works
- AC3 (FR4): beta works

## Constraints
- Keep it small.
"""


class PlanFixture:
    """Main has a plan owning FR1-FR2; a split gives FR3/AC2 to alpha and FR4/AC3 to beta,
    so main keeps its document minus those lines (the Fives shape)."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.parent = Path(self.tmp.name)
        self.proj = self.parent / "proj"
        self.proj.mkdir()
        p = self.proj
        git(p, "init", "-q", "-b", "main")
        git(p, "config", "user.name", "T")
        git(p, "config", "user.email", "t@example.com")
        write(p / ".harness" / "requirements.md", PLAN_REQUIREMENTS)
        main_state = json.loads(json.dumps(MIN_STATE))
        main_state["requirements"] = {"FR1": "M1", "FR2": "M1"}
        main_state["milestones"]["M1"]["outcome"] = "Earlier work — £50m → squad"
        write(p / ".harness" / "state.json", json.dumps(main_state, indent=2, ensure_ascii=False) + "\n")
        write(p / ".harness" / "milestones.md", MIN_MILESTONES)
        git(p, "add", "-A")
        git(p, "commit", "-q", "-m", "base")
        split = self.parent / "split.json"
        split.write_text(json.dumps({"features": [
            {"name": "alpha", "requirements": ["FR3"], "criteria": ["AC2"], "why": "a"},
            {"name": "beta", "requirements": ["FR4"], "criteria": ["AC3"], "why": "b"}]}))
        subprocess.run([sys.executable, str(START), str(split), "--root", str(p)],
                       capture_output=True, text=True, check=True)
        self.features_dir = self.parent / "proj.features"
        for name, fr in (("alpha", "FR3"), ("beta", "FR4")):
            # both features number their only milestone M3a, as features planned apart do
            self.set_plan(name, {"M3a": "DONE"}, {fr: "M3a"})
            self.commit(self.features_dir / name, f"code_{name}.py", f"code of {name}\n")

    def set_plan(self, name, statuses, requirements):
        wt = self.features_dir / name
        state = {"schema_version": 1, "current_milestone": None, "requirements": requirements,
                 "milestones": {m: {"status": st, "outcome": f"{name} work"} for m, st in statuses.items()}}
        self.commit(wt, ".harness/state.json", json.dumps(state, indent=2) + "\n")

    def check_state(self):
        h = self.proj / ".harness"
        return subprocess.run([sys.executable, str(CHECK_STATE), str(h / "state.json"),
                               "--milestones", str(h / "milestones.md"),
                               "--requirements", str(h / "requirements.md")],
                              capture_output=True, text=True)

    def state(self):
        return json.loads((self.proj / ".harness" / "state.json").read_text())

    def commit(self, tree, path, text):
        write(tree / path, text)
        git(tree, "add", "-A")
        git(tree, "commit", "-q", "-m", f"edit {path}")

    def edit_requirements(self, tree, *pairs):
        path = tree / ".harness" / "requirements.md"
        text = path.read_text()
        for old, new in pairs:
            assert old in text, old
            text = text.replace(old, new)
        self.commit(tree, ".harness/requirements.md", text)

    def run(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.proj), *args],
                              capture_output=True, text=True)

    def combined(self):
        return git(self.proj, "show", "combine/alpha+beta:.harness/requirements.md")


class TestRequirementsMerge(unittest.TestCase):
    """Fives, 9 Dec 2026: the combine replaced main's FR1-FR280 with a 17-line stub. It
    must keep main's document and merge each feature's requirement changes into it."""

    def fixture(self):
        fx = PlanFixture()
        self.addCleanup(fx.tmp.cleanup)
        return fx

    def test_untouched_features_give_back_the_document_before_the_split(self):
        fx = self.fixture()
        self.assertNotEqual((fx.proj / ".harness" / "requirements.md").read_text(), PLAN_REQUIREMENTS)
        r = fx.run("alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(fx.combined(), PLAN_REQUIREMENTS)
        self.assertNotIn("pass together", fx.combined())

    def test_feature_changes_are_merged_in_place(self):
        fx = self.fixture()
        fx.edit_requirements(fx.features_dir / "alpha",
                             ("- [FR3] Third requirement\n  continues here.\n",
                              "- [FR3] Third requirement, changed.\n- [FR5] Fifth requirement.\n"),
                             ("- AC2 (FR3): alpha works\n", "- AC2 (FR3): alpha works\n- AC4 (FR5): fifth works\n"))
        r = fx.run("alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        want = PLAN_REQUIREMENTS.replace(
            "- [FR3] Third requirement\n  continues here.\n", "- [FR3] Third requirement, changed.\n").replace(
            "- [FR4] Fourth requirement.\n", "- [FR4] Fourth requirement.\n- [FR5] Fifth requirement.\n").replace(
            "- AC3 (FR4): beta works\n", "- AC3 (FR4): beta works\n- AC4 (FR5): fifth works\n")
        self.assertEqual(fx.combined(), want)

    def test_update_brings_in_later_requirement_changes(self):
        fx = self.fixture()
        self.assertEqual(fx.run("alpha", "beta").returncode, 0)
        git(fx.proj, "checkout", "-q", "main")
        fx.edit_requirements(fx.features_dir / "beta", ("- [FR4] Fourth requirement.\n", "- [FR4] Fourth, later.\n"))
        r = fx.run("--update", "alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(fx.combined(), PLAN_REQUIREMENTS.replace("- [FR4] Fourth requirement.\n",
                                                                  "- [FR4] Fourth, later.\n"))

    def test_both_sides_changing_one_section_is_a_conflict(self):
        fx = self.fixture()
        fx.edit_requirements(fx.proj, ("- Keep it small.\n", "- Keep it tiny.\n"))
        fx.edit_requirements(fx.features_dir / "alpha", ("- Keep it small.\n", "- Keep it short.\n"))
        r = fx.run("alpha", "beta")
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertIn("conflict: .harness/requirements.md", r.stderr)
        path = fx.proj / ".harness" / "requirements.md"
        text = path.read_text()
        self.assertIn("<<<<<<< combined branch\n- Keep it tiny.\n=======\n- Keep it short.\n>>>>>>> feature/alpha\n", text)
        path.write_text(re.sub(r"(?s)<<<<<<<.*?>>>>>>> feature/alpha\n", "- Keep it tiny and short.\n", text))
        r = fx.run("--record-conflict", "--file", ".harness/requirements.md", "--ours", "tiny",
                   "--theirs", "short", "--resolution", "both", "--decided-by", "owner")
        self.assertEqual(r.returncode, 0, r.stderr)
        r = fx.run("--continue")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("not staged", r.stderr)
        git(fx.proj, "add", ".harness/requirements.md")
        r = fx.run("--continue")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        want = PLAN_REQUIREMENTS.replace("- Keep it small.\n", "- Keep it tiny and short.\n")
        self.assertEqual(fx.combined(), want)


class TestCombinedPlan(unittest.TestCase):
    """Fives, 9 Dec 2026: the line-up show and squad stats were built and combined, but
    their plans were only filed in the archive, so the plan check saw them as unplanned."""

    def fixture(self):
        fx = PlanFixture()
        self.addCleanup(fx.tmp.cleanup)
        return fx

    def built(self, fx):
        return {m["built_on"]: (mid, m["status"]) for mid, m in fx.state()["milestones"].items()
                if m.get("built_on")}

    def test_combined_plan_owns_every_requirement(self):
        fx = self.fixture()
        r = fx.run("alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c = fx.check_state()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        built = self.built(fx)
        (a, a_status), (b, b_status) = built["feature/alpha"], built["feature/beta"]
        self.assertEqual((a_status, b_status), ("DONE", "DONE"))
        self.assertNotEqual(a, b)
        self.assertFalse({a, b} & {"M1", "M3", "M3a"})  # fresh ids, past the features' own M3a
        self.assertEqual(fx.state()["requirements"], {"FR1": "M1", "FR2": "M1", "FR3": a, "FR4": b})
        md = (fx.proj / ".harness" / "milestones.md").read_text()
        self.assertIn(f"## {a} — Built on feature/alpha", md)
        self.assertIn(".harness/archive/features/alpha/", md)
        # the rest of state.json keeps its characters as written (no \u escapes rewriting it)
        self.assertIn("Earlier work — £50m → squad", (fx.proj / ".harness" / "state.json").read_text())
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")

    def test_feature_combined_unfinished_is_deferred(self):
        fx = self.fixture()
        fx.set_plan("alpha", {"M3a": "DONE", "M3b": "IN_PROGRESS"}, {"FR3": "M3a"})
        r = fx.run("--yes", "alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.built(fx)["feature/alpha"][1], "DEFERRED")
        self.assertEqual(fx.check_state().returncode, 0)

    def test_adopt_plans_repairs_an_old_combine(self):
        fx = self.fixture()
        self.assertEqual(fx.run("alpha", "beta").returncode, 0)
        # what an older combine left: main's plan only, the features' plans in the archive
        for f in ("state.json", "milestones.md"):
            write(fx.proj / ".harness" / f, git(fx.proj, "show", f"main:.harness/{f}"))
        git(fx.proj, "commit", "-q", "-am", "old combine")
        self.assertIn("missing milestone ownership", fx.check_state().stdout + fx.check_state().stderr)
        r = fx.run("--adopt-plans")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(l.split(":")[0] for l in r.stdout.splitlines()), ["feature/alpha", "feature/beta"])
        c = fx.check_state()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        before = git(fx.proj, "rev-parse", "HEAD")
        self.assertEqual(fx.run("--adopt-plans").returncode, 0)  # nothing new: no commit
        self.assertEqual(git(fx.proj, "rev-parse", "HEAD"), before)


class TestRulesSurviveTheCombine(unittest.TestCase):
    """Fives, 24 Dec 2026: FR343's acceptance criteria were labelled `- FR343:` like the
    requirement itself, so the combine took the criteria for the requirement and dropped
    the requirement, its constraints and its decisions without a word."""

    HELD = """# Requirements

## Goal
Seed the cups.

## Functional Requirements

- [FR7] **Seeded cups.**
  (1) Top seeds get byes.

## Acceptance Criteria

- FR7:
  **AC1** byes go to seeds 1 and 2.

## Constraints
- Keep it small.
- No clock in the draw.

## Edge Cases
- A cup of two is just a final.

## Open Questions

None
"""

    def fixture(self):
        fx = PlanFixture()
        self.addCleanup(fx.tmp.cleanup)
        write(fx.proj / ".harness" / "next-requirements.md", self.HELD)
        split = fx.parent / "held.json"
        split.write_text(json.dumps({"features": [
            {"name": "cups", "requirements": ["FR7"], "criteria": ["FR7"], "why": "c"}]}))
        subprocess.run([sys.executable, str(START), "--held", str(split), "--root", str(fx.proj)],
                       capture_output=True, text=True, check=True)
        fx.set_plan("cups", {"M9": "DONE"}, {"FR7": "M9"})
        return fx

    def test_requirement_and_criteria_with_one_label_both_arrive(self):
        fx = self.fixture()
        r = fx.run("alpha", "beta", "cups")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = (fx.proj / ".harness" / "requirements.md").read_text()
        rules, criteria = text.split("## Acceptance Criteria")
        self.assertIn("- [FR7] **Seeded cups.**\n  (1) Top seeds get byes.\n", rules)
        self.assertIn("- FR7:\n  **AC1** byes go to seeds 1 and 2.\n", criteria)
        self.assertEqual(text.count("- [FR7]"), 1)
        c = fx.check_state()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)

    def test_held_feature_brings_its_other_sections_once(self):
        fx = self.fixture()
        self.assertEqual(fx.run("alpha", "beta", "cups").returncode, 0)
        path = fx.proj / ".harness" / "requirements.md"
        text = path.read_text()
        self.assertIn("## Constraints\n- Keep it small.\n\n### From feature/cups\n\n- No clock in the draw.\n", text)
        self.assertIn("- A cup of two is just a final.", text)
        self.assertEqual(text.count("- Keep it small."), 1)
        self.assertNotIn("Seed the cups.", text)
        fx.commit(fx.features_dir / "cups", "later.py", "later\n")
        r = fx.run("--update", "alpha", "beta", "cups")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(path.read_text(), text)

    def test_changed_requirement_with_shared_label_is_merged(self):
        fx = self.fixture()
        self.assertEqual(fx.run("alpha", "beta", "cups").returncode, 0)
        fx.edit_requirements(fx.features_dir / "cups", ("Top seeds get byes.", "Top four seeds get byes."))
        r = fx.run("--update", "alpha", "beta", "cups")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = (fx.proj / ".harness" / "requirements.md").read_text()
        self.assertIn("- [FR7] **Seeded cups.**\n  (1) Top four seeds get byes.\n", text)
        self.assertIn("- FR7:\n  **AC1** byes go to seeds 1 and 2.\n", text)


class TestFinishedWorkStaysFinished(unittest.TestCase):
    """Fives, 24 Dec 2026: M324-M329 were planned in the main checkout, then built on their
    own branch from that plan. The combine kept main's TODO copies of the DONE milestones."""

    def fixture(self, status="DONE", split_it=False):
        fx = PlanFixture()
        self.addCleanup(fx.tmp.cleanup)
        h = fx.proj / ".harness"
        state = fx.state()
        todo = {"outcome": "Lines are solid", "status": "TODO", "review_cycles": 0, "criteria":
                [{"id": "M2-AC1", "status": "PENDING", "text": "solid", "evidence": []}]}
        state["milestones"]["M2"] = todo
        state["current_milestone"] = "M2"
        write(h / "state.json", json.dumps(state, indent=2) + "\n")
        section = "\n## M2 — Lines are solid\n\nStatus: TODO\n\n### Review\n"
        write(h / "milestones.md", MIN_MILESTONES + section)
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "plan M2")
        wt = fx.features_dir / "lines"
        git(fx.proj, "worktree", "add", "-q", "-b", "feature/lines", str(wt), "HEAD")
        done = json.loads(json.dumps(todo))
        done.update(status=status, review_cycles=1, reviews=[
            {"tier": "Mid", "diff_range": "a..b", "reason_code": "X", "artifact": ".harness/reviews/M2-cycle1.md"}])
        done["criteria"][0]["status"] = "PASS" if status == "DONE" else "PENDING"
        if split_it:
            del state["milestones"]["M2"]
            state["milestones"]["M2a"] = done
        else:
            state["milestones"]["M2"] = done
        state["current_milestone"] = None
        mid = "M2a" if split_it else "M2"
        write(wt / ".harness" / "state.json", json.dumps(state, indent=2) + "\n")
        write(wt / ".harness" / "milestones.md", MIN_MILESTONES + f"\n## {mid} — Lines are solid\n\n"
              f"Status: {status}\n\n### Review\n.harness/reviews/M2-cycle1.md\n")
        write(wt / ".harness" / "reviews" / "M2-cycle1.md", "findings\n")
        write(wt / "lines.py", "solid\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", "M2 DONE")
        return fx

    def test_done_record_replaces_the_todo_copy(self):
        fx = self.fixture()
        r = fx.run("alpha", "lines")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        state = fx.state()
        m2 = state["milestones"]["M2"]
        self.assertEqual((m2["status"], m2["review_cycles"]), ("DONE", 1))
        self.assertNotEqual(state["current_milestone"], "M2")
        moved = ".harness/archive/features/lines/reviews/M2-cycle1.md"
        self.assertEqual(m2["reviews"][0]["artifact"], moved)
        md = (fx.proj / ".harness" / "milestones.md").read_text()
        self.assertEqual(md.count("## M2 — "), 1)
        self.assertIn(f"Status: DONE\n\n### Review\n{moved}\n", md)
        c = fx.check_state()
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)

    def test_restored_record_links_to_the_features_file_when_main_has_that_name(self):
        fx = self.fixture()
        fx.commit(fx.proj, ".harness/reviews/M2-cycle1.md", "main's old review\n")
        r = fx.run("alpha", "lines")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        artifact = fx.state()["milestones"]["M2"]["reviews"][0]["artifact"]
        self.assertEqual((fx.proj / artifact).read_text(), "findings\n")
        self.assertIn(f"### Review\n{artifact}\n", (fx.proj / ".harness" / "milestones.md").read_text())
        self.assertEqual((fx.proj / ".harness/reviews/M2-cycle1.md").read_text(), "main's old review\n")

    def test_same_number_for_other_work_is_left_alone(self):
        fx = self.fixture()
        fx.set_plan("alpha", {"M2": "DONE"}, {"FR3": "M2"})  # alpha's own M2, another outcome
        r = fx.run("alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(fx.state()["milestones"]["M2"]["status"], "TODO")

    def test_done_on_the_combined_branch_is_never_undone(self):
        fx = self.fixture(status="TODO")
        state = fx.state()
        state["milestones"]["M2"]["status"] = "DONE"
        state["milestones"]["M2"]["criteria"][0]["status"] = "PASS"
        state["current_milestone"] = None
        write(fx.proj / ".harness" / "state.json", json.dumps(state, indent=2) + "\n")
        md = fx.proj / ".harness" / "milestones.md"
        fx.commit(fx.proj, ".harness/milestones.md", md.read_text().replace("Status: TODO", "Status: DONE"))
        r = fx.run("--yes", "alpha", "lines")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(fx.state()["milestones"]["M2"]["status"], "DONE")

    def test_milestone_the_feature_split_is_reported(self):
        fx = self.fixture(split_it=True)
        r = fx.run("alpha", "lines")
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertIn("plan: M2 is TODO here but feature/lines replaced it", r.stderr)


class TestArchivedMilestonesDoNotClash(unittest.TestCase):
    """Fives, 24 Dec 2026: archiving a finished milestone was refused after a combine. A
    feature's own archived M330 held the number the combined plan had given to another
    milestone, and a parked milestone was archived on the feature but still full in main."""

    def fixture(self):
        fx = PlanFixture()
        self.addCleanup(fx.tmp.cleanup)
        return fx

    def archive_on(self, fx, name, mid, text):
        wt = fx.features_dir / name
        write(wt / ".harness" / "archive" / f"{mid}.md", text)
        fx.commit(wt, ".harness/milestones.md", f"## {mid} — {name} work\n\nStatus: DONE\n\n"
                  f"Detail: `.harness/archive/{mid}.md`\n")

    def archive_run(self, fx):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "archive-milestones.py"),
                               "--root", str(fx.proj)], capture_output=True, text=True)

    def test_each_features_archived_milestones_stay_with_the_feature(self):
        fx = self.fixture()
        for name in ("alpha", "beta"):  # both number their only milestone M3a
            self.archive_on(fx, name, "M3a", f"## M3a — {name} work\n\nStatus: DONE\n\nfull text of {name}\n")
        r = fx.run("alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        archive = fx.proj / ".harness" / "archive"
        self.assertFalse((archive / "M3a.md").exists())
        for name in ("alpha", "beta"):
            filed = f"features/{name}/archive/M3a.md"
            self.assertIn(f"full text of {name}\n", (archive / filed).read_text())
            self.assertIn(f"Detail: `.harness/archive/{filed}`",
                          (archive / "features" / name / "milestones.md").read_text())
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")

    def test_later_change_to_an_archived_milestone_arrives_on_update(self):
        fx = self.fixture()
        self.archive_on(fx, "alpha", "M3a", "## M3a — alpha work\n\nfirst\n")
        self.assertEqual(fx.run("alpha", "beta").returncode, 0)
        fx.commit(fx.features_dir / "alpha", ".harness/archive/M3a.md", "## M3a — alpha work\n\nsecond\n")
        r = fx.run("--update", "alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        archive = fx.proj / ".harness" / "archive"
        self.assertFalse((archive / "M3a.md").exists())
        self.assertIn("second", (archive / "features" / "alpha" / "archive" / "M3a.md").read_text())

    def shared(self, status_there):
        """M2 is full in main's plan and archived on feature/lines."""
        fx = self.fixture()
        h = fx.proj / ".harness"
        state = fx.state()
        entry = {"outcome": "Face lift", "status": "DEFERRED" if status_there == "DEFERRED" else "TODO",
                 "review_cycles": 0, "criteria": []}
        state["milestones"]["M2"] = entry
        write(h / "state.json", json.dumps(state, indent=2) + "\n")
        full = f"## M2 — Face lift\n\nStatus: {entry['status']}\n\n### Outcome\nLift.\n"
        write(h / "milestones.md", MIN_MILESTONES.rstrip("\n") + "\n\n" + full)
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "plan M2")
        wt = fx.features_dir / "lines"
        git(fx.proj, "worktree", "add", "-q", "-b", "feature/lines", str(wt), "HEAD")
        entry["status"] = status_there
        write(wt / ".harness" / "state.json", json.dumps(state, indent=2) + "\n")
        write(wt / ".harness" / "archive" / "M2.md", full.replace("TODO", "DONE") + "\n\n")  # one blank line more than main's
        write(wt / ".harness" / "milestones.md", MIN_MILESTONES.rstrip("\n") + "\n\n## M2 — Face lift\n\n"
              f"Status: {status_there}\n\nDetail: `.harness/archive/M2.md`\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", "archive M2")
        return fx

    def test_parked_milestone_archived_on_the_feature_can_still_be_archived(self):
        fx = self.shared("DEFERRED")
        r = fx.run("--yes", "alpha", "lines")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("### Outcome\nLift.", (fx.proj / ".harness" / "milestones.md").read_text())
        r = self.archive_run(fx)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Lift.", (fx.proj / ".harness" / "archive" / "M2.md").read_text())

    def test_finished_shared_milestone_keeps_its_archive_file(self):
        fx = self.shared("DONE")
        r = fx.run("--yes", "alpha", "lines")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Status: DONE\n\nDetail: `.harness/archive/M2.md`",
                      (fx.proj / ".harness" / "milestones.md").read_text())
        self.assertIn("Lift.", (fx.proj / ".harness" / "archive" / "M2.md").read_text())
        self.assertEqual(self.archive_run(fx).returncode, 0)

    def main_archives_m2(self, fx, status):
        """Main has archived its own copy of M2, so both sides have .harness/archive/M2.md."""
        h = fx.proj / ".harness"
        state = fx.state()
        state["milestones"]["M2"]["status"] = status
        write(h / "state.json", json.dumps(state, indent=2) + "\n")
        write(h / "archive" / "M2.md", f"## M2 — Face lift\n\nStatus: {status}\n\nmain's text\n")
        fx.commit(fx.proj, ".harness/milestones.md", MIN_MILESTONES.rstrip("\n") + "\n\n## M2 — Face lift\n\n"
                  f"Status: {status}\n\nDetail: `.harness/archive/M2.md`\n")

    def detail_after_combine(self, main_status):
        fx = self.shared("DONE")
        self.main_archives_m2(fx, main_status)
        r = fx.run("--yes", "alpha", "lines")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertIn("main's text", (fx.proj / ".harness" / "archive" / "M2.md").read_text())
        md = (fx.proj / ".harness" / "milestones.md").read_text()
        detail = md.split("## M2 — ")[1].split("Detail: `")[1].split("`")[0]
        r = self.archive_run(fx)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"Detail: `{detail}`", (fx.proj / ".harness" / "milestones.md").read_text())
        return (fx.proj / detail).read_text()

    def test_restored_milestone_links_to_the_features_archive_not_mains_old_one(self):
        text = self.detail_after_combine("DEFERRED")
        self.assertIn("Status: DONE", text)
        self.assertIn("Lift.", text)

    def test_milestone_main_finished_itself_keeps_its_own_archive_link(self):
        self.assertIn("main's text", self.detail_after_combine("DONE"))


class TestPlanCheckAfterCombine(unittest.TestCase):
    """The combine checks its own result, so a broken plan is not left for the next run."""

    def fixture(self):
        fx = PlanFixture()
        self.addCleanup(fx.tmp.cleanup)
        return fx

    def break_plan(self, fx):
        # the feature's plan maps a requirement its document does not have
        fx.set_plan("alpha", {"M3a": "DONE"}, {"FR3": "M3a", "FR99": "M3a"})

    def test_new_plan_problem_stops_the_combine_and_the_test_step(self):
        fx = self.fixture()
        self.break_plan(fx)
        r = fx.run("alpha", "beta")
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertIn("plan: state maps requirements absent from document: FR99", r.stderr)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertIn("combine: record alpha+beta", git(fx.proj, "log", "-1", "--format=%s"))
        r = fx.run("--test")
        self.assertEqual(r.returncode, 7, r.stdout + r.stderr)
        self.assertFalse((fx.proj / ".harness" / "evidence" / "combine-tests").exists())
        state = fx.state()
        del state["requirements"]["FR99"]
        fx.commit(fx.proj, ".harness/state.json", json.dumps(state, indent=2) + "\n")
        self.assertNotEqual(fx.run("--test").returncode, 7)

    def test_problem_main_already_had_does_not_stop_it(self):
        fx = self.fixture()
        fx.edit_requirements(fx.proj, ("- [FR2] Second requirement.\n",
                                       "- [FR2] Second requirement.\n- [FR50] Agreed, not planned yet.\n"))
        self.assertEqual(fx.check_state().returncode, 1)
        r = fx.run("alpha", "beta")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class TestTypeScriptProject(unittest.TestCase):
    """Fives, 9 Dec 2026: --test on a TypeScript project ran .ts files with python3,
    reused M209, clobbered the requirements map and tested against a stale build."""

    def add_ts(self, fx, files=("src/a.test.ts",)):
        for f in files:
            write(fx.proj / f, "it('x', () => {})\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "ts tests")

    def refused(self, fx, needle):
        before = git(fx.proj, "rev-parse", "HEAD")
        r = fx.run("--test")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(r.stderr.startswith("refused: "), r.stderr)
        self.assertIn(needle, r.stderr)
        self.assertEqual(fx.ran(), [])
        self.assertFalse((fx.proj / ".harness" / "evidence").exists())
        self.assertEqual(git(fx.proj, "rev-parse", "HEAD"), before)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        return r

    def test_ts_file_without_command_is_refused_before_anything_runs(self):
        fx = make_combined(self)
        self.add_ts(fx, ["tests/test_guard.test.ts"])
        guard = fx.proj / ".harness" / "guard-tests.md"
        write(guard, guard.read_text() + "- `tests/test_guard.test.ts` — covers: ts — reason: ts\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "ts guard")
        self.refused(fx, '"test_file_commands"')

    def test_globs_pick_commands_and_files_are_batched_per_command(self):
        fx = make_combined(self, settings={"test_file_commands": [
            {"glob": "e2e/**/*.spec.ts", "command": RAN_CMD("playwright") + " {file}"},
            {"glob": "**/*.test.ts*", "command": RAN_CMD("vitest") + " {file}"},
            {"glob": "tests/*.py", "command": RAN_CMD("pytest") + " {file}"}]})
        guard = fx.proj / ".harness" / "guard-tests.md"
        write(guard, guard.read_text() + "- `src/a.test.ts` — covers: a — reason: a\n"
              "- `src/deep/b.test.tsx` — covers: b — reason: b\n- `e2e/flows/c.spec.ts` — covers: c — reason: c\n")
        self.add_ts(fx, ["src/a.test.ts", "src/deep/b.test.tsx", "e2e/flows/c.spec.ts"])
        r = fx.run("--test")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sorted(fx.ran()), ["playwright", "pytest", "vitest"])  # one process per command
        results = fx.results()
        vitest = [l for l in results.splitlines() if "vitest" in l]
        self.assertEqual(len(vitest), 1, results)
        self.assertIn("src/a.test.ts src/deep/b.test.tsx", vitest[0])
        self.assertNotIn("c.spec.ts", vitest[0])
        pytest_rows = [l for l in results.splitlines() if "pytest" in l]
        self.assertEqual(len(pytest_rows), 1, results)
        for f in ("tests/test_a.py", "tests/test_b.py", "tests/test_guard.py"):
            self.assertIn(f, pytest_rows[0])

    def test_build_script_without_build_command_is_refused(self):
        fx = make_combined(self)
        write(fx.proj / "apps" / "web" / "package.json", json.dumps({"scripts": {"build": "vite build"}}))
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "web")
        self.refused(fx, '"build_command"')

    def test_build_runs_before_tests_and_a_failed_build_stops_them(self):
        fx = make_combined(self, settings={"build_command": RAN_CMD("build")})
        self.assertEqual(fx.run("--test").returncode, 0)
        self.assertEqual(fx.ran()[0], "build")
        fx = make_combined(self, settings={"build_command": "exit 3"})
        r = fx.run("--test")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        self.assertEqual(fx.ran(), [])
        self.assertEqual([l for l in r.stdout.splitlines() if l.startswith("failing: ")],
                         ["failing: `exit 3` passes (build check)"])
        self.assertIn("not run: the build check failed", fx.results())

    def test_same_runner_error_everywhere_commits_nothing(self):
        fx = make_combined(self)
        for name in ("a", "b"):
            write(fx.proj / "tests" / f"test_{name}.py", "const x: number = 1\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "not python")
        before = git(fx.proj, "rev-parse", "HEAD")
        r = fx.run("--test")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("test command misconfigured", r.stderr)
        self.assertIn("SyntaxError", r.stderr)
        self.assertEqual(git(fx.proj, "rev-parse", "HEAD"), before)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        self.assertFalse((fx.proj / ".harness" / "milestones.md").exists())

    def test_fix_id_skips_archived_feature_ids(self):
        fx = make_combined(self, fail=("b",), prior=True)
        archived = fx.proj / ".harness" / "archive" / "features" / "lineup-show"
        write(archived / "state.json", json.dumps({"milestones": {"M2a": {}, "M2b": {}}}))
        write(archived / "milestones.md", "# Milestones\n\n## M3 — Later\n\nStatus: DONE\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "archive")
        r = fx.run("--test")
        self.assertEqual(r.returncode, 5, r.stdout + r.stderr)
        self.assertEqual(r.stdout.splitlines()[0], "fix milestone: M4")

    def test_fix_id_is_not_a_prefix_of_an_existing_id(self):
        fx = make_combined(self, fail=("b",), prior=True)
        write(fx.proj / ".harness" / "archive" / "features" / "x" / "state.json",
              json.dumps({"milestones": {"M2a": {}}}))
        mod = load_script()
        mod_ids = mod.known_milestone_ids(fx.proj, ["a", "b"])
        self.assertIn("M2a", mod_ids)
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "archive")
        r = fx.run("--test")
        self.assertEqual(r.stdout.splitlines()[0], "fix milestone: M3", r.stdout + r.stderr)

    def test_existing_requirements_entries_survive(self):
        fx = make_combined(self, fail=("b",), prior=True)
        state = fx.state()
        state["requirements"] = {"FR1": "M1", "FR7": "M1", "FR9": "M1"}
        write(fx.proj / ".harness" / "state.json", json.dumps(state, indent=2) + "\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "more requirements")
        self.assertEqual(fx.run("--test").returncode, 5)
        self.assertEqual(fx.state()["requirements"], {"FR1": "M1", "FR7": "M1", "FR9": "M1"})


if __name__ == "__main__":
    unittest.main()
