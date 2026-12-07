#!/usr/bin/env python3
"""Black-box tests for scripts/combine-features.py (combine feature branches)."""

import importlib.util
import json
import os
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
        for p in ("milestones.md", "state.json"):
            self.assertFalse((fx.proj / ".harness" / p).exists(), p)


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
        before = fx.snapshot()
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        self.assertEqual(fx.combine_branches(), ["combine/a+b"])
        self.assertEqual(fx.snapshot(), before)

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
    def test_combined_requirements_name_features_and_order(self):
        fx = make(self)
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 0, r.stderr)
        text = git(fx.proj, "show", "combine/a+b:.harness/requirements.md")
        self.assertIn("combine/a+b", text)
        self.assertIn("a, b", text)
        ids, errors = functional_requirement_ids(text)
        self.assertEqual(ids, {"FR1"})
        self.assertEqual(errors, [])
        self.assertIn("merged in this order: a, b.", text)
        self.assertIn(
            "- [FR1] Every combined feature's acceptance-criteria tests pass together on `combine/a+b`: a, b.",
            text.splitlines(),
        )
        self.assertIn("filed under `.harness/archive/features/<name>/`.", text)
        for name in ("a", "b"):
            own = git(fx.proj, "show", f"combine/a+b:.harness/archive/features/{name}/requirements.md")
            self.assertNotEqual(text, own)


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


if __name__ == "__main__":
    unittest.main()
