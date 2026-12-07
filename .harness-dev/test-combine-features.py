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

    def combine_branches(self):
        return git(self.proj, "branch", "--list", "combine/*").split()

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
        self.refused(make(self), ["a"], 2)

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
    def test_code_conflict_is_refused(self):
        fx = make(self, conflict=True)
        r = fx.run("a", "b")
        self.assertEqual(r.returncode, 1)
        self.assertIn("app.py", r.stderr)
        self.assertFalse((fx.proj / ".git" / "MERGE_HEAD").exists())
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")


if __name__ == "__main__":
    unittest.main()
