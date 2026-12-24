#!/usr/bin/env python3
"""Black-box tests for `scripts/start-features.py --held` (features from the holding file)."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "start-features.py"
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_ids import functional_requirement_ids  # noqa: E402

HOLDING = ".harness/next-requirements.md"

EARLIER = """# Requirements

## Goal
The earlier thing.

## Functional Requirements
- [FR1] Earlier requirement.

## Acceptance Criteria
- AC1 (FR1): earlier works
"""

BATCH = """# Requirements

## Goal
The next thing.

## Functional Requirements
- [FR7] Seventh requirement
  continues here.
- [FR8] Eighth requirement.

## Acceptance Criteria
- AC11 (FR7): seventh works
- AC12 (FR8): eighth works

## Constraints
- Keep it small.
"""

ONE = {"features": [
    {"name": "solo", "requirements": ["FR7", "FR8"], "criteria": ["AC11", "AC12"], "why": "a"},
]}

TWO = {"features": [
    {"name": "alpha", "requirements": ["FR7"], "criteria": ["AC11"], "why": "a"},
    {"name": "beta", "requirements": ["FR8"], "criteria": ["AC12"], "why": "b"},
]}

EARLIER_STATE = {
    "milestones.md": "## M1 - earlier\nStatus: DONE\n",
    "state.json": '{"requirements": {"FR1": "M1"}}\n',
    "tasks/x.md": "task\n",
}


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def criteria_ids(text):
    return set(re.findall(r"(?m)^- (AC\d+)\b", text))


class Fixture:
    """`main` holds an earlier batch; the checkout is on `m1-work`, ahead of main,
    with a milestone TODO and an untracked holding file."""

    def __init__(self, harness_on_main=True, main="main"):
        self.tmp = tempfile.TemporaryDirectory()
        self.parent = Path(self.tmp.name).resolve()
        self.proj = self.parent / "proj"
        self.proj.mkdir()
        git(self.proj, "init", "-q", "-b", main)
        git(self.proj, "config", "user.name", "T")
        git(self.proj, "config", "user.email", "t@example.com")
        h = self.proj / ".harness"
        write(self.proj / "code.txt", "code\n")
        if harness_on_main:
            write(h / "requirements.md", EARLIER)
            for name, text in EARLIER_STATE.items():
                write(h / name, text)
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "base")
        self.base = git(self.proj, "rev-parse", "HEAD").strip()
        git(self.proj, "checkout", "-q", "-b", "m1-work")
        write(h / "milestones.md", "## M2 - work\nStatus: TODO\n")
        write(h / "requirements.md", EARLIER + "\n## Decisions / Clarifications\n- D1: on the branch.\n")
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "work")
        self.head = git(self.proj, "rev-parse", "HEAD").strip()
        self.holding = self.proj / HOLDING
        write(self.holding, BATCH)
        self.features_dir = self.parent / "proj.features"

    def run(self, data=ONE, root=None, held=True):
        split = self.parent / "split.json"
        split.write_text(json.dumps(data))
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(split), "--root", str(root or self.proj)]
            + (["--held"] if held else []),
            capture_output=True, text=True,
        )

    def close(self):
        self.tmp.cleanup()


def show(fx, branch, path):
    return git(fx.proj, "show", f"{branch}:{path}")


def tree(fx, branch):
    return git(fx.proj, "ls-tree", "-r", "--name-only", branch).split()


def checkout_state(path):
    """HEAD, branch, porcelain lines and the hash of every tracked file."""
    files = git(path, "ls-files", "-z").split("\0")
    hashes = {f: hashlib.sha256((path / f).read_bytes()).hexdigest() for f in files if f}
    return (git(path, "rev-parse", "HEAD"), git(path, "rev-parse", "--abbrev-ref", "HEAD"),
            set(git(path, "status", "--porcelain").splitlines()), hashes)


class Base(unittest.TestCase):
    def fixture(self, **kwargs):
        fx = Fixture(**kwargs)
        self.addCleanup(fx.close)
        return fx

    def started(self, fx, data=ONE, **kwargs):
        r = fx.run(data, **kwargs)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines(),
                         [f"feature/{f['name']} {fx.features_dir / f['name']}" for f in data["features"]])
        return r

    def check_feature(self, fx, feature, base=None):
        """Branched from `base`, holding exactly its ids, with a clean worktree."""
        base = base or fx.base
        branch = f"feature/{feature['name']}"
        wt = fx.features_dir / feature["name"]
        first = git(fx.proj, "rev-list", "--reverse", f"{base}..{branch}").split()[0]
        self.assertEqual(git(fx.proj, "rev-parse", f"{first}^@").split(), [base])
        self.assertNotIn(fx.head, git(fx.proj, "rev-list", branch).split())
        text = (wt / ".harness" / "requirements.md").read_text()
        self.assertEqual(show(fx, branch, ".harness/requirements.md"), text)
        self.assertEqual(functional_requirement_ids(text), (set(feature["requirements"]), []))
        self.assertEqual(criteria_ids(text), set(feature["criteria"]))
        self.assertIn("The next thing.", text)
        self.assertNotIn("The earlier thing.", text)
        self.assertEqual(git(wt, "status", "--porcelain"), "")
        return wt


class TestAC1(Base):
    def test_one_feature_from_main_not_head(self):
        fx = self.fixture()
        self.assertNotEqual(fx.base, fx.head)
        self.started(fx)
        wt = self.check_feature(fx, ONE["features"][0])
        old = wt / ".harness" / "archive" / "before-solo"
        self.assertEqual((old / "requirements.md").read_text(), EARLIER)
        for name, text in EARLIER_STATE.items():
            self.assertEqual((old / name).read_text(), text)
            self.assertFalse((wt / ".harness" / name).exists(), name)

    def test_two_features_each_from_main(self):
        fx = self.fixture()
        self.started(fx, TWO)
        for feature in TWO["features"]:
            wt = self.check_feature(fx, feature)
            old = wt / ".harness" / "archive" / f"before-{feature['name']}" / "requirements.md"
            self.assertEqual(old.read_text(), EARLIER)

    def test_main_without_harness_directory(self):
        fx = self.fixture(harness_on_main=False)
        self.started(fx)
        wt = self.check_feature(fx, ONE["features"][0])
        self.assertEqual([p.name for p in (wt / ".harness" / "archive").iterdir()], ["held-solo"])

    def test_master_when_there_is_no_main(self):
        fx = self.fixture(main="master")
        self.started(fx)
        self.check_feature(fx, ONE["features"][0])


class TestAC2(Base):
    def run_and_check(self, keep_out):
        fx = self.fixture()
        if keep_out:
            subprocess.run([sys.executable, str(ROOT / "scripts" / "held-requirements.py"),
                            "--project", str(fx.proj), "keep-out"], check=True, capture_output=True)
        head, branch, status, hashes = checkout_state(fx.proj)
        refs = git(fx.proj, "rev-parse", "m1-work", "main")
        self.started(fx, TWO)
        self.assertFalse(fx.holding.exists())
        after = checkout_state(fx.proj)
        self.assertEqual(after[:2], (head, branch))
        self.assertLessEqual(after[2], status)
        self.assertEqual(after[3], hashes)
        self.assertEqual(git(fx.proj, "rev-parse", "m1-work", "main"), refs)
        dest = ".harness/archive/held-alpha"
        note = "# Feature split\n\n- FR7 \u2192 alpha\n- FR8 \u2192 beta\n- AC11 \u2192 alpha\n- AC12 \u2192 beta\n"
        for name in ("alpha", "beta"):
            self.assertEqual(show(fx, f"feature/{name}", f"{dest}/requirements.md"), BATCH)
            self.assertEqual(show(fx, f"feature/{name}", f"{dest}/feature-split.md"), note)
            self.assertNotIn(HOLDING, tree(fx, f"feature/{name}"))

    def test_checkout_untouched(self):
        self.run_and_check(keep_out=False)

    def test_checkout_untouched_after_keep_out(self):
        self.run_and_check(keep_out=True)

    def test_existing_held_archive_not_overwritten_and_bytes_kept(self):
        fx = self.fixture()
        wt = fx.parent / "on-main"
        git(fx.proj, "worktree", "add", "-q", str(wt), "main")
        write(wt / ".harness" / "archive" / "held-solo" / "old.md", "keep me\n")
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", "earlier held batch")
        base = git(wt, "rev-parse", "HEAD").strip()
        data = BATCH.replace("\n", "\r\n").encode()
        fx.holding.write_bytes(data)
        self.started(fx)
        archive = fx.features_dir / "solo" / ".harness" / "archive"
        self.assertEqual((archive / "held-solo-2" / "requirements.md").read_bytes(), data)
        self.assertEqual([p.name for p in (archive / "held-solo").iterdir()], ["old.md"])
        self.assertEqual(git(fx.proj, "merge-base", "feature/solo", "main").strip(), base)


class TestAC3(Base):
    def refused(self, fx, data=TWO, **kwargs):
        def snapshot():
            return (git(fx.proj, "for-each-ref"), git(fx.proj, "worktree", "list"),
                    git(fx.proj, "rev-list", "--all", "--count"),
                    sorted(fx.features_dir.iterdir()) if fx.features_dir.exists() else None,
                    fx.holding.read_bytes() if fx.holding.exists() else None,
                    checkout_state(fx.proj))
        before = snapshot()
        r = fx.run(data, **kwargs)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout, "")
        lines = r.stderr.splitlines()
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertTrue(lines[0].startswith("refused: "), lines[0])
        self.assertEqual(snapshot(), before)
        return lines[0]

    def without(self, key, ident):
        data = json.loads(json.dumps(TWO))
        data["features"][1][key].remove(ident)
        return data

    def test_refusals(self):
        def bad_name():
            data = json.loads(json.dumps(TWO))
            data["features"][1]["name"] = "Beta_2"
            return data

        def no_main(fx):
            git(fx.proj, "branch", "-q", "-m", "main", "trunk")

        def tracked(fx):
            git(fx.proj, "add", HOLDING)
            git(fx.proj, "commit", "-q", "-m", "track holding file")

        cases = [
            ("existing branch", lambda fx: git(fx.proj, "branch", "feature/beta"), TWO, "feature/beta"),
            ("existing worktree path", lambda fx: (fx.features_dir / "beta").mkdir(parents=True), TWO, "beta"),
            ("bad name", None, bad_name(), "Beta_2"),
            ("FR id to no feature", None, self.without("requirements", "FR8"), "FR8"),
            ("AC id to no feature", None, self.without("criteria", "AC12"), "AC12"),
            ("no features", None, {"features": []}, "at least one"),
            ("no main branch", no_main, TWO, "main branch"),
            ("tracked holding file", tracked, TWO, "tracked"),
            ("missing holding file", lambda fx: fx.holding.unlink(), TWO, "next-requirements.md"),
            ("unreadable holding file", lambda fx: fx.holding.write_bytes(b"\xff\xfe\x00"), TWO,
             "next-requirements.md"),
        ]
        for label, prepare, data, word in cases:
            with self.subTest(label):
                fx = self.fixture()
                if prepare:
                    prepare(fx)
                self.assertIn(word, self.refused(fx, data))

    def test_without_held_one_feature_is_still_no_split(self):
        fx = self.fixture()
        self.assertEqual(self.refused(fx, ONE, held=False),
                         "refused: a split needs at least two features; one feature is no split")


class TestAC4(Base):
    def test_run_from_a_feature_worktree(self):
        fx = self.fixture()
        first = fx.features_dir / "first"
        git(fx.proj, "worktree", "add", "-q", "-b", "feature/first", str(first), "main")
        write(first / ".harness" / "milestones.md", "## M5 - first\nStatus: TODO\n")
        git(first, "add", "-A")
        git(first, "commit", "-q", "-m", "first work")
        first_head = git(first, "rev-parse", "HEAD").strip()
        write(first / HOLDING, BATCH)
        fx.holding.unlink()
        before_first, before_main = checkout_state(first), checkout_state(fx.proj)
        self.started(fx, root=first)
        wt = self.check_feature(fx, ONE["features"][0])
        self.assertNotIn(first_head, git(fx.proj, "rev-list", "feature/solo").split())
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "milestone-branch.py"), "M1", "x"],
                             cwd=wt, capture_output=True, text=True, check=True).stdout
        self.assertEqual(out.strip(), "feature/solo")
        self.assertFalse((first / HOLDING).exists())
        after_first = checkout_state(first)
        self.assertEqual(after_first[:2], before_first[:2])
        self.assertLessEqual(after_first[2], before_first[2])
        self.assertEqual(after_first[3], before_first[3])
        self.assertEqual(checkout_state(fx.proj), before_main)


class TestDefaultBranch(Base):
    def origin_head(self, fx, name):
        git(fx.proj, "update-ref", f"refs/remotes/origin/{name}", fx.base)
        git(fx.proj, "symbolic-ref", "refs/remotes/origin/HEAD", f"refs/remotes/origin/{name}")

    def trunk_commit(self, fx):
        """A commit on `trunk` that neither main nor the checkout has."""
        sha = git(fx.proj, "commit-tree", f"{fx.base}^{{tree}}", "-p", fx.base, "-m", "trunk").strip()
        git(fx.proj, "branch", "trunk", sha)
        return sha

    def test_origin_head_names_the_base(self):
        fx = self.fixture()
        trunk = self.trunk_commit(fx)
        self.origin_head(fx, "trunk")
        self.started(fx)
        self.check_feature(fx, ONE["features"][0], base=trunk)

    def test_remote_tracking_ref_when_no_local_branch(self):
        fx = self.fixture()
        trunk = self.trunk_commit(fx)
        self.origin_head(fx, "trunk")
        git(fx.proj, "update-ref", "refs/remotes/origin/trunk", trunk)
        git(fx.proj, "branch", "-q", "-D", "trunk")
        self.started(fx)
        self.check_feature(fx, ONE["features"][0], base=trunk)
        r = subprocess.run(["git", "config", "--get", "branch.feature/solo.merge"],
                           cwd=fx.proj, capture_output=True, text=True)
        self.assertEqual(r.stdout, "")


if __name__ == "__main__":
    unittest.main()
