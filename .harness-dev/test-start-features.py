#!/usr/bin/env python3
"""Black-box tests for scripts/start-features.py (feature branches and worktrees)."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "start-features.py"
sys.path.insert(0, str(ROOT / "scripts"))
from requirements_ids import functional_requirement_ids  # noqa: E402

REQUIREMENTS = """# Requirements

## Goal
Build the thing.

## Functional Requirements

### Alpha group
- [FR1] First requirement
  continues here.
- [FR2] Second requirement.

### Beta group
- [FR3] Third requirement.

## Acceptance Criteria
- AC1 (FR1-FR2): alpha works
  with a second line.
- AC2 (FR3): beta works

## Constraints
- Keep it small.

## Non-Goals
- Nothing fancy.

## Decisions / Clarifications
- D1: decided.
"""

SPLIT = {"features": [
    {"name": "alpha", "requirements": ["FR1", "FR2"], "criteria": ["AC1"], "why": "a"},
    {"name": "beta", "requirements": ["FR3"], "criteria": ["AC2"], "why": "b"},
]}

NEW_BATCH_REQUIREMENTS = """# Requirements

## Goal
Build the next thing.

## Functional Requirements
- [FR1] First requirement.
- [FR2] Second requirement.
- [FR3] Third requirement.
- [FR4] Fourth requirement.

## Acceptance Criteria
- AC1 (FR1–FR2): old batch works
- AC2 (FR3): alpha works
- AC3 (FR4): beta works

## Constraints
- Keep it small.

## Non-Goals
- Nothing fancy.

## Decisions / Clarifications
- D1: decided.
"""

NEW_BATCH_SPLIT = {"features": [
    {"name": "alpha", "requirements": ["FR3"], "criteria": ["AC2"], "why": "a"},
    {"name": "beta", "requirements": ["FR4"], "criteria": ["AC3"], "why": "b"},
]}


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


class Fixture:
    def __init__(self, earlier_batch=False, new_batch=False):
        self.tmp = tempfile.TemporaryDirectory()
        self.parent = Path(self.tmp.name)
        self.proj = self.parent / "proj"
        self.proj.mkdir()
        git(self.proj, "init", "-q", "-b", "main")
        git(self.proj, "config", "user.name", "T")
        git(self.proj, "config", "user.email", "t@example.com")
        h = self.proj / ".harness"
        h.mkdir()
        (h / "requirements.md").write_text(NEW_BATCH_REQUIREMENTS if new_batch else REQUIREMENTS)
        if new_batch:
            (h / "milestones.md").write_text("M1 milestones\n")
            (h / "state.json").write_text('{"requirements": {"FR1": "M1", "FR2": "M1"}}\n')
        (h / "guard-tests.md").write_text("guards\n")
        if earlier_batch:
            (h / "milestones.md").write_text("old milestones\n")
            (h / "state.json").write_text("{}\n")
            for sub, name in (("tasks", "x.md"), ("evidence", "y.txt"), ("reviews", "z.md")):
                (h / sub).mkdir()
                (h / sub / name).write_text(sub + "\n")
            (h / "archive" / "before-alpha").mkdir(parents=True)
            (h / "archive" / "before-alpha" / "old.md").write_text("keep me\n")
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "base")
        self.base = git(self.proj, "rev-parse", "HEAD").strip()
        self.features_dir = self.parent / "proj.features"

    def split_file(self, data=SPLIT):
        p = self.parent / "split.json"
        p.write_text(json.dumps(data))
        return p

    def run(self, data=SPLIT):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.split_file(data)), "--root", str(self.proj)],
            capture_output=True, text=True,
        )

    def branches(self):
        return git(self.proj, "branch", "--list", "feature/*").split()

    def snapshot(self):
        return (git(self.proj, "rev-parse", "HEAD"), git(self.proj, "status", "--porcelain"))

    def close(self):
        if self.features_dir.exists():
            os.chmod(self.features_dir, 0o755)
        self.tmp.cleanup()


def show(fx, branch, path):
    return git(fx.proj, "show", f"{branch}:{path}")


class TestAC1(unittest.TestCase):
    def test_branches_worktrees_and_requirements(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)
        expected = {"alpha": ({"FR1", "FR2"}, ["AC1"], ["AC2"]),
                    "beta": ({"FR3"}, ["AC2"], ["AC1"])}
        for name, (frs, acs, other_acs) in expected.items():
            branch = f"feature/{name}"
            wt = fx.features_dir / name
            self.assertTrue(wt.is_dir())
            self.assertEqual(git(fx.proj, "merge-base", branch, "main").strip(), fx.base)
            self.assertIn(fx.base, git(fx.proj, "rev-list", branch).split())
            text = show(fx, branch, ".harness/requirements.md")
            ids, errors = functional_requirement_ids(text)
            self.assertEqual(errors, [])
            self.assertEqual(ids, frs)
            for ac in acs:
                self.assertIn(f"- {ac} ", text)
            for ac in other_acs:
                self.assertNotIn(f"- {ac} ", text)
            for part in ("Build the thing.", "Keep it small.", "Nothing fancy.", "D1: decided."):
                self.assertIn(part, text)
            self.assertEqual((wt / ".harness" / "requirements.md").read_text(), text)
            self.assertEqual(git(wt, "status", "--porcelain"), "")
        self.assertIn("continues here.", show(fx, "feature/alpha", ".harness/requirements.md"))
        self.assertIn("with a second line.", show(fx, "feature/alpha", ".harness/requirements.md"))
        self.assertNotIn("Beta group", show(fx, "feature/alpha", ".harness/requirements.md"))
        self.assertNotIn("Alpha group", show(fx, "feature/beta", ".harness/requirements.md"))


class TestAC2(unittest.TestCase):
    def test_earlier_batch_state_archived(self):
        fx = Fixture(earlier_batch=True)
        self.addCleanup(fx.close)
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        for name, arch in (("alpha", "before-alpha-2"), ("beta", "before-beta")):
            wt = fx.features_dir / name
            h = wt / ".harness"
            for gone in ("milestones.md", "state.json", "tasks", "evidence", "reviews"):
                self.assertFalse((h / gone).exists(), gone)
            a = h / "archive" / arch
            self.assertEqual((a / "milestones.md").read_text(), "old milestones\n")
            self.assertTrue((a / "state.json").exists())
            self.assertTrue((a / "tasks" / "x.md").exists())
            self.assertTrue((a / "evidence" / "y.txt").exists())
            self.assertTrue((a / "reviews" / "z.md").exists())
            self.assertTrue((h / "guard-tests.md").exists())
            self.assertEqual(git(wt, "status", "--porcelain"), "")
            tracked = git(wt, "ls-tree", "-r", "--name-only", f"feature/{name}").split()
            self.assertIn(f".harness/archive/{arch}/tasks/x.md", tracked)
        pre = fx.features_dir / "alpha" / ".harness" / "archive" / "before-alpha"
        self.assertEqual((pre / "old.md").read_text(), "keep me\n")
        self.assertEqual(sorted(p.name for p in pre.iterdir()), ["old.md"])


class TestAC3(unittest.TestCase):
    def refused(self, fx, data=SPLIT, before=None):
        before_snap = fx.snapshot()
        pre_branches = fx.branches()
        r = fx.run(data)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(r.stdout, "")
        lines = r.stderr.strip().splitlines()
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertTrue(lines[0].strip())
        self.assertEqual(fx.branches(), pre_branches)
        self.assertEqual(fx.snapshot(), before_snap)
        for name in ("alpha", "beta"):
            if not (before and name in before):
                self.assertFalse((fx.features_dir / name).exists())
        return lines[0]

    def test_branch_exists(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        git(fx.proj, "branch", "feature/beta")
        self.assertIn("feature/beta", self.refused(fx))
        self.assertFalse(fx.features_dir.exists())

    def test_worktree_path_exists(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        (fx.features_dir / "beta").mkdir(parents=True)
        self.assertIn("beta", self.refused(fx, before={"beta"}))
        self.assertFalse((fx.features_dir / "alpha").exists())

    def test_bad_name(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        data = json.loads(json.dumps(SPLIT))
        data["features"][0]["name"] = "Auth_2"
        self.assertIn("Auth_2", self.refused(fx, data))
        self.assertFalse(fx.features_dir.exists())

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root ignores permissions")
    def test_parent_not_writable(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        fx.features_dir.mkdir()
        os.chmod(fx.features_dir, 0o555)
        self.refused(fx)

    def test_id_to_no_feature(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        data = json.loads(json.dumps(SPLIT))
        data["features"][1]["requirements"] = []
        self.assertIn("FR3", self.refused(fx, data))
        self.assertFalse(fx.features_dir.exists())

    def test_id_to_two_features(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        data = json.loads(json.dumps(SPLIT))
        data["features"][1]["criteria"] = ["AC1", "AC2"]
        self.assertIn("AC1", self.refused(fx, data))
        self.assertFalse(fx.features_dir.exists())

    def test_single_feature_is_no_split(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        data = {"features": SPLIT["features"][:1]}
        self.refused(fx, data)


class TestM3AC3(unittest.TestCase):
    NOTE = ("# Feature split\n\n- FR1 → alpha\n- FR2 → alpha\n- FR3 → beta\n"
            "- AC1 → alpha\n- AC2 → beta\n")

    def changes(self, fx):
        out = git(fx.proj, "show", "--name-status", "--format=", "HEAD")
        removed, added = set(), set()
        for line in out.splitlines():
            cols = line.split("\t")
            if cols[0] == "D":
                removed.add(cols[1])
            elif cols[0] == "A":
                added.add(cols[1])
            elif cols[0].startswith("R"):
                removed.add(cols[1])
                added.add(cols[2])
            else:
                self.fail(f"unexpected change {line!r}")
        return removed, added

    def test_requirements_archived_with_note(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)
        self.assertEqual(git(fx.proj, "rev-parse", "HEAD~1").strip(), fx.base)
        dest = ".harness/archive/feature-split"
        removed, added = self.changes(fx)
        self.assertEqual(removed, {".harness/requirements.md"})
        self.assertEqual(added, {f"{dest}/requirements.md", f"{dest}/feature-split.md"})
        self.assertFalse((fx.proj / ".harness" / "requirements.md").exists())
        self.assertEqual((fx.proj / dest / "requirements.md").read_text(), REQUIREMENTS)
        self.assertEqual((fx.proj / dest / "feature-split.md").read_text(), self.NOTE)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        for name in ("alpha", "beta"):
            self.assertEqual(git(fx.proj, "merge-base", f"feature/{name}", "main").strip(), fx.base)

    def test_existing_archive_directory_not_overwritten(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        old = fx.proj / ".harness" / "archive" / "feature-split"
        old.mkdir(parents=True)
        (old / "old.md").write_text("keep me\n")
        git(fx.proj, "add", "-A")
        git(fx.proj, "commit", "-q", "-m", "earlier split")
        fx.base = git(fx.proj, "rev-parse", "HEAD").strip()
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(git(fx.proj, "rev-parse", "HEAD~1").strip(), fx.base)
        self.assertEqual(sorted(p.name for p in old.iterdir()), ["old.md"])
        self.assertEqual((old / "old.md").read_text(), "keep me\n")
        new = fx.proj / ".harness" / "archive" / "feature-split-2"
        self.assertEqual((new / "feature-split.md").read_text(), self.NOTE)
        self.assertEqual((new / "requirements.md").read_text(), REQUIREMENTS)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")

    def test_untracked_requirements_archived(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        git(fx.proj, "rm", "-q", "--cached", ".harness/requirements.md")
        git(fx.proj, "commit", "-q", "-m", "untrack requirements")
        fx.base = git(fx.proj, "rev-parse", "HEAD").strip()
        self.assertTrue((fx.proj / ".harness" / "requirements.md").exists())
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)
        self.assertEqual(git(fx.proj, "rev-parse", "HEAD~1").strip(), fx.base)
        dest = ".harness/archive/feature-split"
        removed, added = self.changes(fx)
        self.assertEqual(removed, set())
        self.assertEqual(added, {f"{dest}/requirements.md", f"{dest}/feature-split.md"})
        self.assertFalse((fx.proj / ".harness" / "requirements.md").exists())
        self.assertEqual((fx.proj / dest / "requirements.md").read_text(), REQUIREMENTS)
        self.assertEqual((fx.proj / dest / "feature-split.md").read_text(), self.NOTE)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")
        for name in ("alpha", "beta"):
            self.assertEqual(git(fx.proj, "merge-base", f"feature/{name}", "main").strip(), fx.base)


class TestNewBatchSplit(unittest.TestCase):
    def refused(self, fx, data, ident):
        before = fx.snapshot()
        r = fx.run(data)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(r.stdout, "")
        lines = r.stderr.strip().splitlines()
        self.assertEqual(len(lines), 1, r.stderr)
        self.assertIn(ident, lines[0])
        self.assertEqual(fx.branches(), [])
        self.assertFalse(fx.features_dir.exists())
        self.assertEqual(fx.snapshot(), before)

    def with_extra(self, key, ident):
        data = json.loads(json.dumps(NEW_BATCH_SPLIT))
        data["features"][0][key].append(ident)
        return data

    def test_subset_split_succeeds(self):
        fx = Fixture(new_batch=True)
        self.addCleanup(fx.close)
        state = (fx.proj / ".harness" / "state.json").read_bytes()
        miles = (fx.proj / ".harness" / "milestones.md").read_bytes()
        r = fx.run(NEW_BATCH_SPLIT)
        self.assertEqual(r.returncode, 0, r.stderr)
        for name, frs, ac in (("alpha", {"FR3"}, "AC2"), ("beta", {"FR4"}, "AC3")):
            text = show(fx, f"feature/{name}", ".harness/requirements.md")
            self.assertEqual(functional_requirement_ids(text)[0], frs)
            self.assertIn(f"- {ac} ", text)
        dest = ".harness/archive/feature-split"
        out = git(fx.proj, "show", "--name-status", "--format=", "HEAD")
        self.assertEqual(sorted(out.splitlines()), sorted([
            "M\t.harness/requirements.md",
            f"A\t{dest}/requirements.md",
            f"A\t{dest}/feature-split.md"]))
        self.assertEqual(git(fx.proj, "rev-parse", "HEAD~1").strip(), fx.base)
        main = (fx.proj / ".harness" / "requirements.md").read_text()
        self.assertEqual(functional_requirement_ids(main)[0], {"FR1", "FR2"})
        self.assertIn("- AC1 ", main)
        for gone in ("- AC2 ", "- AC3 "):
            self.assertNotIn(gone, main)
        for part in ("Build the next thing.", "Keep it small.", "Nothing fancy.", "D1: decided."):
            self.assertIn(part, main)
        arch = (fx.proj / dest / "requirements.md").read_text()
        self.assertEqual(functional_requirement_ids(arch)[0], {"FR3", "FR4"})
        self.assertIn("- AC2 ", arch)
        self.assertIn("- AC3 ", arch)
        self.assertNotIn("- AC1 ", arch)
        self.assertNotIn("FR1", arch)
        self.assertEqual((fx.proj / dest / "feature-split.md").read_text(),
                         "# Feature split\n\n- FR3 \u2192 alpha\n- FR4 \u2192 beta\n"
                         "- AC2 \u2192 alpha\n- AC3 \u2192 beta\n")
        self.assertEqual((fx.proj / ".harness" / "state.json").read_bytes(), state)
        self.assertEqual((fx.proj / ".harness" / "milestones.md").read_bytes(), miles)
        self.assertEqual(git(fx.proj, "status", "--porcelain"), "")

    def test_owned_requirement_refused(self):
        fx = Fixture(new_batch=True)
        self.addCleanup(fx.close)
        self.refused(fx, self.with_extra("requirements", "FR1"), "FR1")

    def test_owned_criterion_refused(self):
        fx = Fixture(new_batch=True)
        self.addCleanup(fx.close)
        self.refused(fx, self.with_extra("criteria", "AC1"), "AC1")

    def test_unplanned_id_still_required(self):
        fx = Fixture(new_batch=True)
        self.addCleanup(fx.close)
        data = json.loads(json.dumps(NEW_BATCH_SPLIT))
        data["features"][1]["requirements"] = []
        self.refused(fx, data, "FR4")

    def test_unreadable_state_refused(self):
        fx = Fixture(new_batch=True)
        self.addCleanup(fx.close)
        (fx.proj / ".harness" / "state.json").write_text("{not json")
        git(fx.proj, "commit", "-q", "-am", "break state")
        self.refused(fx, NEW_BATCH_SPLIT, "state.json")


INTRO_REQUIREMENTS = """# Requirements

## Goal
Build the next thing.

## Functional Requirements

Shared intro for every requirement.

### Earlier work
Source: the first batch.

- [FR1] First requirement.
- [FR2] Second requirement.

### Lineup
From the owner, 3 Dec: these two go together.

- [FR3] Third requirement
  continues here.
- [FR4] Fourth requirement.

Note: keep the lineup short.

## Acceptance Criteria

Each criterion names its requirements.

- AC1 (FR1–FR2): old batch works
- AC2 (FR3): alpha works
- AC3 (FR4): beta works

## Constraints
- Keep it small.
"""

INTRO_KEPT = INTRO_REQUIREMENTS.replace(
    "- [FR3] Third requirement\n  continues here.\n- [FR4] Fourth requirement.\n", "").replace(
    "- AC2 (FR3): alpha works\n- AC3 (FR4): beta works\n", "")


class TestSplitKeepsOtherLines(unittest.TestCase):
    """Fives, 9 Dec 2026 (split fffce48f): only the split features' lines leave main's document."""

    def fixture(self, text=INTRO_REQUIREMENTS):
        fx = Fixture(new_batch=True)
        self.addCleanup(fx.close)
        (fx.proj / ".harness" / "requirements.md").write_text(text)
        git(fx.proj, "commit", "-q", "-am", "requirements with intros")
        return fx

    def test_intros_headings_and_notes_survive_the_split(self):
        fx = self.fixture()
        r = fx.run(NEW_BATCH_SPLIT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((fx.proj / ".harness" / "requirements.md").read_text(), INTRO_KEPT)

    def test_check_flags_any_other_changed_line(self):
        from requirements_doc import remove_items, removal_problems
        ids = {"FR3", "FR4", "AC2", "AC3"}
        self.assertEqual(remove_items(INTRO_REQUIREMENTS, ids), INTRO_KEPT)
        self.assertEqual(removal_problems(INTRO_REQUIREMENTS, INTRO_KEPT, ids), [])
        dropped = INTRO_KEPT.replace("From the owner, 3 Dec: these two go together.\n", "")
        problems = removal_problems(INTRO_REQUIREMENTS, dropped, ids)
        self.assertTrue(any("From the owner" in p for p in problems), problems)
        edited = INTRO_KEPT.replace("Keep it small.", "Keep it tiny.")
        self.assertTrue(removal_problems(INTRO_REQUIREMENTS, edited, ids))

    def test_split_that_would_renumber_remaining_requirements_is_refused(self):
        legacy = ("# Requirements\n\n## Goal\nG.\n\n## Functional Requirements\n"
                  "- [FR1] First.\n- Second, unlabelled.\n- Third, unlabelled.\n- [FR4] Fourth.\n\n"
                  "## Acceptance Criteria\n- AC1 (FR1, FR3): old\n- AC2 (FR2): alpha\n- AC3 (FR4): beta\n")
        fx = self.fixture(legacy)
        (fx.proj / ".harness" / "state.json").write_text('{"requirements": {"FR1": "M1", "FR3": "M1"}}\n')
        git(fx.proj, "commit", "-q", "-am", "plan owns FR1 and FR3")
        before = fx.snapshot()
        r = fx.run({"features": [
            {"name": "alpha", "requirements": ["FR2"], "criteria": ["AC2"], "why": "a"},
            {"name": "beta", "requirements": ["FR4"], "criteria": ["AC3"], "why": "b"}]})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("keep their ids", r.stderr)
        self.assertEqual(fx.branches(), [])
        self.assertEqual(fx.snapshot(), before)


class TestLegacyIds(unittest.TestCase):
    """Review finding: unlabelled (legacy) requirements keep their position-based ids in a subset."""

    def test_subset_writes_synthesised_ids(self):
        fx = Fixture()
        self.addCleanup(fx.close)
        legacy = REQUIREMENTS.replace("- [FR1] ", "- ").replace("- [FR2] ", "- ").replace("- [FR3] ", "- ")
        (fx.proj / ".harness" / "requirements.md").write_text(legacy)
        git(fx.proj, "commit", "-q", "-am", "legacy ids")
        r = fx.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        sys.path.insert(0, str(ROOT / "scripts"))
        from requirements_ids import functional_requirement_ids
        for name, want in (("alpha", {"FR1", "FR2"}), ("beta", {"FR3"})):
            text = show(fx, f"feature/{name}", ".harness/requirements.md")
            ids, errors = functional_requirement_ids(text)
            self.assertEqual(errors, [], name)
            self.assertEqual(ids, want, name)
        self.assertIn("- [FR3] Third requirement.", show(fx, "feature/beta", ".harness/requirements.md"))


class TestCriteriaLabelledByRequirement(unittest.TestCase):
    """Criteria labelled by their requirement's id (`- FR3:`) belong to that requirement,
    even when their text cites an earlier, already-planned requirement."""

    TEXT = NEW_BATCH_REQUIREMENTS.replace(
        "- AC1 (FR1\u2013FR2): old batch works\n- AC2 (FR3): alpha works\n- AC3 (FR4): beta works\n",
        "- FR1:\n  old batch works\n- FR3:\n  alpha works, like FR1 does\n- FR4:\n  beta works, after FR2\n")

    def fixture(self):
        fx = Fixture(new_batch=True)
        self.addCleanup(fx.close)
        (fx.proj / ".harness" / "requirements.md").write_text(self.TEXT)
        git(fx.proj, "commit", "-q", "-am", "criteria labelled by requirement")
        fx.base = git(fx.proj, "rev-parse", "HEAD").strip()
        return fx

    def split(self, extra=None):
        data = {"features": [
            {"name": "alpha", "requirements": ["FR3"], "criteria": ["FR3"], "why": "a"},
            {"name": "beta", "requirements": ["FR4"], "criteria": ["FR4"], "why": "b"},
        ]}
        if extra:
            data["features"][0]["criteria"].append(extra)
        return data

    def test_new_criterion_citing_planned_requirement_splits(self):
        fx = self.fixture()
        r = fx.run(self.split())
        self.assertEqual(r.returncode, 0, r.stderr)
        alpha = show(fx, "feature/alpha", ".harness/requirements.md")
        self.assertIn("- FR3:\n  alpha works, like FR1 does\n", alpha)
        self.assertNotIn("beta works", alpha)
        main = (fx.proj / ".harness" / "requirements.md").read_text()
        self.assertIn("- FR1:\n  old batch works\n", main)
        self.assertNotIn("alpha works", main)

    def test_planned_requirements_criterion_still_refused(self):
        fx = self.fixture()
        before = fx.snapshot()
        r = fx.run(self.split("FR1"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("criterion FR1 already belongs", r.stderr)
        self.assertEqual(fx.branches(), [])
        self.assertEqual(fx.snapshot(), before)

    def test_unlabelled_criteria_still_owned_by_citation(self):
        # Review finding (PR 36): an unlabelled criterion's position-based id (`FR<n>`)
        # is not a requirement label, so ownership still comes from what it cites.
        fx = Fixture(new_batch=True)
        self.addCleanup(fx.close)
        text = NEW_BATCH_REQUIREMENTS.replace(
            "- AC1 (FR1–FR2): old batch works\n- AC2 (FR3): alpha works\n- AC3 (FR4): beta works\n",
            "- Old batch works (FR1–FR2)\n- Alpha works (FR3)\n- Beta works (FR4)\n"
            "- Old batch still works (FR1)\n")
        (fx.proj / ".harness" / "requirements.md").write_text(text)
        git(fx.proj, "commit", "-q", "-am", "unlabelled criteria")
        r = fx.run({"features": [
            {"name": "alpha", "requirements": ["FR3"], "criteria": ["FR2"], "why": "a"},
            {"name": "beta", "requirements": ["FR4"], "criteria": ["FR3"], "why": "b"},
        ]})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Alpha works (FR3)", show(fx, "feature/alpha", ".harness/requirements.md"))
        self.assertIn("Beta works (FR4)", show(fx, "feature/beta", ".harness/requirements.md"))


if __name__ == "__main__":
    unittest.main()
