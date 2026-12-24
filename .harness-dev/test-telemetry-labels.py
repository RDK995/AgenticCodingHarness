#!/usr/bin/env python3
"""Tests for scripts/telemetry_labels.py, using real temporary git repositories."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import telemetry_labels as labels  # noqa: E402

CLEAN_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git(cwd, *args):
    done = subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.com",
                           "-c", "commit.gpgsign=false", "-C", str(cwd), *args],
                          capture_output=True, text=True, env=CLEAN_ENV)
    assert done.returncode == 0, (args, done.stderr)
    return done.stdout.strip()


def make_repo(path, commit=True):
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q", "-b", "main")
    if commit:
        (path / "README").write_text("x\n")
        git(path, "add", ".")
        git(path, "commit", "-q", "-m", "init")
    return path


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name).resolve()
        self.addCleanup(self._tmp.cleanup)


class CheckoutLabelTests(Base):
    def test_main_checkout(self):
        repo = make_repo(self.tmp / "proj")
        self.assertEqual(labels.checkout_labels(repo), {
            "project": "proj", "checkout_kind": "main", "checkout_name": "main", "git_branch": "main"})

    def test_main_on_milestone_branch(self):
        repo = make_repo(self.tmp / "proj")
        git(repo, "checkout", "-q", "-b", "m3-thing")
        got = labels.checkout_labels(repo)
        self.assertEqual((got["checkout_kind"], got["checkout_name"], got["git_branch"]), ("main", "main", "m3-thing"))

    def test_feature_worktree_and_other_branch(self):
        repo = make_repo(self.tmp / "proj")
        wt = self.tmp / "proj.features" / "login"
        git(repo, "worktree", "add", "-q", "-b", "feature/login", str(wt))
        got = labels.checkout_labels(wt)
        self.assertEqual(got, {"project": "proj", "checkout_kind": "feature", "checkout_name": "login",
                               "git_branch": "feature/login"})
        git(wt, "checkout", "-q", "-b", "m2-other")
        got = labels.checkout_labels(wt)
        self.assertEqual((got["project"], got["checkout_kind"], got["checkout_name"], got["git_branch"]),
                         ("proj", "feature", "login", "m2-other"))

    def test_feature_branch_outside_features_folder(self):
        repo = make_repo(self.tmp / "proj")
        git(repo, "checkout", "-q", "-b", "feature/pay")
        got = labels.checkout_labels(repo)
        self.assertEqual((got["checkout_kind"], got["checkout_name"]), ("feature", "pay"))

    def test_combined_branch(self):
        repo = make_repo(self.tmp / "proj")
        git(repo, "checkout", "-q", "-b", "combine/a+b")
        got = labels.checkout_labels(repo)
        self.assertEqual((got["project"], got["checkout_kind"], got["checkout_name"]), ("proj", "combined", "a+b"))

    def test_plain_linked_worktree(self):
        repo = make_repo(self.tmp / "proj")
        wt = self.tmp / "elsewhere"
        git(repo, "worktree", "add", "-q", "-b", "m9", str(wt))
        got = labels.checkout_labels(wt)
        self.assertEqual((got["project"], got["checkout_kind"], got["checkout_name"]), ("proj", "main", "elsewhere"))

    def test_detached_head_has_no_branch(self):
        repo = make_repo(self.tmp / "proj")
        git(repo, "checkout", "-q", "--detach")
        got = labels.checkout_labels(repo)
        self.assertNotIn("git_branch", got)
        self.assertEqual((got["checkout_kind"], got["checkout_name"]), ("main", "main"))

    def test_no_commits_yet(self):
        repo = make_repo(self.tmp / "proj", commit=False)
        got = labels.checkout_labels(repo)
        self.assertEqual((got["project"], got["checkout_name"], got["git_branch"]), ("proj", "main", "main"))

    def test_not_a_repository(self):
        plain = self.tmp / "plain"
        plain.mkdir()
        self.assertEqual(labels.checkout_labels(plain),
                         {"project": "plain", "checkout_kind": "main", "checkout_name": "main"})

    def test_missing_directory_does_not_raise(self):
        self.assertEqual(labels.checkout_labels(self.tmp / "nope")["checkout_kind"], "main")

    def test_project_in_subfolder_uses_own_name(self):
        repo = make_repo(self.tmp / "proj")
        sub = repo / "apps" / "web"
        sub.mkdir(parents=True)
        self.assertEqual(labels.checkout_labels(sub)["project"], "web")

    def test_hostile_git_dir_is_ignored(self):
        repo = make_repo(self.tmp / "proj")
        other = make_repo(self.tmp / "other")
        saved = {k: os.environ.get(k) for k in ("GIT_DIR", "GIT_WORK_TREE")}
        os.environ["GIT_DIR"] = str(other / ".git")
        os.environ["GIT_WORK_TREE"] = str(other)
        try:
            self.assertEqual(labels.checkout_labels(repo)["project"], "proj")
        finally:
            for k, v in saved.items():
                os.environ.pop(k, None)
                if v is not None:
                    os.environ[k] = v


class SessionGroupTests(Base):
    def test_milestone_sessions_share_an_id(self):
        a = {"project": "p", "checkout_name": "main", "milestone": "M3", "skill": "implement"}
        b = dict(a, skill="review")
        self.assertEqual(labels.session_group(a), "p/main/M3")
        self.assertEqual(labels.session_group(a), labels.session_group(b))

    def test_features_with_same_milestone_differ(self):
        one = {"project": "p", "checkout_name": "login", "milestone": "M1"}
        two = {"project": "p", "checkout_name": "pay", "milestone": "M1"}
        self.assertNotEqual(labels.session_group(one), labels.session_group(two))

    def test_no_milestone_groups_by_skill_then_other(self):
        self.assertEqual(labels.session_group({"project": "p", "checkout_name": "main", "skill": "roast"}), "p/main/roast")
        self.assertEqual(labels.session_group({"project": "p", "checkout_name": "main"}), "p/main/other")

    def test_long_and_non_ascii_names_are_trimmed_with_a_hash(self):
        long_a = {"project": "p" * 300 + "a", "checkout_name": "main", "milestone": "M1"}
        long_b = {"project": "p" * 300 + "b", "checkout_name": "main", "milestone": "M1"}
        for item in (long_a, long_b):
            got = labels.session_group(item)
            self.assertLessEqual(len(got), 200)
            self.assertTrue(got.isascii())
        self.assertNotEqual(labels.session_group(long_a), labels.session_group(long_b))
        uni_a = {"project": "café", "checkout_name": "main", "milestone": "M1"}
        uni_b = {"project": "cafè", "checkout_name": "main", "milestone": "M1"}
        got = labels.session_group(uni_a)
        self.assertTrue(got.isascii())
        self.assertNotEqual(got, labels.session_group(uni_b))
        self.assertEqual(got, labels.session_group(uni_a))


def plugin(path, version="1.2.3"):
    for d in labels.PLUGIN_DIRS:
        (path / d).mkdir(parents=True, exist_ok=True)
    (path / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}))
    (path / "scripts" / "a.py").write_text("x = 1\n")
    (path / "NOTES.md").write_text("n\n")
    (path / ".gitignore").write_text("ignored.tmp\n")
    git(path, "init", "-q", "-b", "main")
    git(path, "add", ".")
    git(path, "commit", "-q", "-m", "init")
    return path


class HarnessVersionTests(Base):
    def setUp(self):
        super().setUp()
        self.p = self.tmp / "plug"
        self.p.mkdir()
        plugin(self.p)
        self.commit = git(self.p, "rev-parse", "HEAD")

    def test_clean(self):
        self.assertEqual(labels.harness_version(self.p), self.commit)
        self.assertEqual(len(self.commit), 40)

    def test_each_kind_of_dirty(self):
        (self.p / "scripts" / "a.py").write_text("x = 2\n")
        self.assertEqual(labels.harness_version(self.p), self.commit + "-dirty")
        git(self.p, "add", ".")
        self.assertEqual(labels.harness_version(self.p), self.commit + "-dirty")
        git(self.p, "commit", "-q", "-m", "c")
        commit = git(self.p, "rev-parse", "HEAD")
        self.assertEqual(labels.harness_version(self.p), commit)
        (self.p / "scripts" / "a.py").unlink()
        self.assertEqual(labels.harness_version(self.p), commit + "-dirty")
        git(self.p, "checkout", "-q", "--", "scripts")
        (self.p / "skills" / "new.md").write_text("n")
        self.assertEqual(labels.harness_version(self.p), commit + "-dirty")

    def test_untracked_folder_is_dirty(self):
        (self.p / "agents" / "deep" / "er").mkdir(parents=True)
        (self.p / "agents" / "deep" / "er" / "x.md").write_text("n")
        self.assertTrue(labels.harness_version(self.p).endswith("-dirty"))

    def test_dirty_only_outside_plugin_folders_or_ignored_is_clean(self):
        (self.p / "NOTES.md").write_text("changed\n")
        (self.p / "other.txt").write_text("new\n")
        (self.p / "scripts" / "ignored.tmp").write_text("i")
        self.assertEqual(labels.harness_version(self.p), self.commit)

    def test_not_a_repository_uses_version_string(self):
        plain = self.tmp / "plain"
        (plain / ".claude-plugin").mkdir(parents=True)
        (plain / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": "0.9.0"}))
        self.assertEqual(labels.harness_version(plain), "0.9.0")

    def test_not_a_repository_and_no_manifest_is_none(self):
        plain = self.tmp / "plain"
        plain.mkdir()
        self.assertIsNone(labels.harness_version(plain))

    def test_nested_in_another_repository_uses_version_string(self):
        outer = make_repo(self.tmp / "dotfiles")
        inner = outer / "tools" / "plug"
        (inner / ".claude-plugin").mkdir(parents=True)
        (inner / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": "0.5.0"}))
        git(outer, "add", ".")
        git(outer, "commit", "-q", "-m", "p")
        self.assertEqual(labels.harness_version(inner), "0.5.0")

    def test_broken_git_entry_is_none(self):
        broken = self.tmp / "broken"
        (broken / ".claude-plugin").mkdir(parents=True)
        (broken / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": "0.5.0"}))
        (broken / ".git").write_text("gitdir: /nonexistent/place\n")
        self.assertIsNone(labels.harness_version(broken))

    def test_no_commits_in_own_repository_is_none(self):
        fresh = self.tmp / "fresh"
        make_repo(fresh, commit=False)
        (fresh / ".claude-plugin").mkdir()
        (fresh / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": "0.5.0"}))
        self.assertIsNone(labels.harness_version(fresh))

    def test_hostile_git_dir_is_ignored(self):
        other = make_repo(self.tmp / "other")
        saved = os.environ.get("GIT_DIR")
        os.environ["GIT_DIR"] = str(other / ".git")
        try:
            self.assertEqual(labels.harness_version(self.p), self.commit)
        finally:
            os.environ.pop("GIT_DIR", None)
            if saved is not None:
                os.environ["GIT_DIR"] = saved


class CurrentMilestoneTests(Base):
    def state(self, data):
        (self.tmp / ".harness").mkdir(exist_ok=True)
        text = data if isinstance(data, str) else json.dumps(data)
        (self.tmp / ".harness" / "state.json").write_text(text)

    def test_named_unsettled_wins(self):
        self.state({"current_milestone": "M2", "milestones": {
            "M1": {"status": "TODO"}, "M2": {"status": "IN_PROGRESS"}}})
        self.assertEqual(labels.current_milestone(self.tmp), "M2")

    def test_named_settled_falls_to_first_unsettled(self):
        self.state({"current_milestone": "M1", "milestones": {
            "M1": {"status": "DONE"}, "M2": {"status": "DEFERRED"}, "M3": {"status": "TODO"}, "M4": {"status": "TODO"}}})
        self.assertEqual(labels.current_milestone(self.tmp), "M3")

    def test_all_settled_is_none(self):
        self.state({"current_milestone": "M1", "milestones": {
            "M1": {"status": "DONE"}, "M2": {"status": "DEFERRED"}}})
        self.assertIsNone(labels.current_milestone(self.tmp))

    def test_missing_and_corrupt_state_is_none(self):
        self.assertIsNone(labels.current_milestone(self.tmp))
        self.state("{not json")
        self.assertIsNone(labels.current_milestone(self.tmp))
        self.state([1, 2])
        self.assertIsNone(labels.current_milestone(self.tmp))
        self.state({"milestones": "x"})
        self.assertIsNone(labels.current_milestone(self.tmp))


if __name__ == "__main__":
    unittest.main()
