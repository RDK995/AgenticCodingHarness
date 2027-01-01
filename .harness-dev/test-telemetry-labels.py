#!/usr/bin/env python3
"""Tests for scripts/telemetry_labels.py, using real temporary git repositories."""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import telemetry_labels as labels  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
_spec = importlib.util.spec_from_file_location("telemetry_send_test", str(Path(__file__).resolve().parent / "test-telemetry-send.py"))
send = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(send)
fx = send.fx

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

    def test_git_failure_reading_branch_is_no_answer_not_detached(self):
        repo = make_repo(self.tmp / "proj")
        git(repo, "checkout", "-q", "-b", "combine/a+b")
        real = shutil.which("git")
        fake = self.tmp / "bin"
        fake.mkdir()
        flag = self.tmp / "symbolic-ref-failed"
        (fake / "git").write_text(
            '#!/bin/sh\n'
            'for a in "$@"; do\n'
            '  if [ "$a" = symbolic-ref ] && [ ! -e "%s" ]; then : > "%s"; exit 128; fi\n'
            'done\n'
            'exec "%s" "$@"\n' % (flag, flag, real))
        (fake / "git").chmod(0o755)
        # A freshly written script is slow on its first run (macOS checks it), which would spend the
        # per-call git budget before the test starts; run it once so the timing is about git alone.
        subprocess.run([str(fake / "git"), "--version"], capture_output=True)
        old_path = os.environ["PATH"]
        os.environ["PATH"] = str(fake) + os.pathsep + old_path
        try:
            first = labels.session_facts(repo, self.tmp / "no-plugin", None)
            second = labels.session_facts(repo, self.tmp / "no-plugin", first)
        finally:
            os.environ["PATH"] = old_path
        self.assertNotIn("checkout_kind", first)
        self.assertNotIn("checkout_name", first)
        self.assertEqual((second["checkout_kind"], second["checkout_name"], second["git_branch"]),
                         ("combined", "a+b", "combine/a+b"))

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


OLD_SHA = "0123456789ab" + "c" * 28
NEW_SHA = "fedcba987654" + "d" * 28


class InstalledCopyVersionTests(Base):
    """M46-AC3: a copy in `<plugins>/cache/<marketplace>/<plugin>/<folder>`, with no `.git` entry."""

    def copy(self, folder=OLD_SHA[:12], version=None):
        root = self.tmp / "plugins" / "cache" / "agentic-harness" / "harness" / folder
        (root / ".claude-plugin").mkdir(parents=True)
        manifest = {"name": "harness"} if version is None else {"name": "harness", "version": version}
        (root / ".claude-plugin" / "plugin.json").write_text(json.dumps(manifest))
        return root

    def list_path(self):
        return self.tmp / "plugins" / "installed_plugins.json"

    def write_list(self, *entries):
        self.list_path().write_text(json.dumps({"version": 2, "plugins": {"harness@agentic-harness": list(entries)}}))

    def entry(self, root, sha):
        return {"scope": "user", "installPath": str(root), "gitCommitSha": sha}

    def test_list_names_the_copy(self):
        root = self.copy()
        self.write_list(self.entry(root, OLD_SHA))
        self.assertEqual(labels.harness_version(root), OLD_SHA)

    def test_later_entry_of_several_names_the_copy(self):
        root = self.copy()
        self.write_list(self.entry(self.tmp / "elsewhere", NEW_SHA), self.entry(root, OLD_SHA))
        self.assertEqual(labels.harness_version(root), OLD_SHA)

    def test_older_copy_keeps_its_own_commit_after_an_update(self):
        old, new = self.copy(OLD_SHA[:12]), self.copy(NEW_SHA[:12])
        self.write_list(self.entry(new, NEW_SHA))
        self.assertEqual(labels.harness_version(old), OLD_SHA[:12])
        self.assertEqual(labels.harness_version(new), NEW_SHA)

    def test_missing_list_gives_the_folder_commit(self):
        self.assertEqual(labels.harness_version(self.copy(version="1.0.0")), OLD_SHA[:12])

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root can read a chmod 000 file")
    def test_unreadable_list_gives_the_folder_commit(self):
        root = self.copy()
        self.write_list(self.entry(root, OLD_SHA))
        self.list_path().chmod(0)
        self.assertEqual(labels.harness_version(root), OLD_SHA[:12])

    def test_directory_in_place_of_the_list_gives_the_folder_commit(self):
        root = self.copy()
        self.list_path().mkdir()
        self.assertEqual(labels.harness_version(root), OLD_SHA[:12])

    def test_unparsable_list_gives_the_folder_commit(self):
        root = self.copy()
        for name, data in (("not JSON", b"{not json"), ("not UTF-8", b"\xff\xfe\x00{"),
                           ("too deep", b"[" * 100000)):
            with self.subTest(name):
                self.list_path().write_bytes(data)
                self.assertEqual(labels.harness_version(root), OLD_SHA[:12])

    def test_wrong_types_at_each_level_give_the_folder_commit(self):
        root = self.copy()
        good = self.entry(root, OLD_SHA)
        for data in ([], "x", 3, None, {}, {"plugins": []}, {"plugins": "x"}, {"plugins": {"p": {}}},
                     {"plugins": {"p": "x"}}, {"plugins": {"p": 5}}, {"plugins": {"p": ["x", None, 1]}},
                     {"plugins": {"p": [dict(good, installPath=5)]}},
                     {"plugins": {"p": [dict(good, installPath="a\x00b")]}},
                     {"plugins": {"p": [dict(good, gitCommitSha=5)]}},
                     {"plugins": {"p": [dict(good, gitCommitSha=OLD_SHA[:12])]}},
                     {"plugins": {"p": [dict(good, gitCommitSha="z" * 40)]}}):
            with self.subTest(data=data):
                self.list_path().write_text(json.dumps(data))
                self.assertEqual(labels.harness_version(root), OLD_SHA[:12])

    def test_list_not_naming_the_copy_gives_the_folder_commit(self):
        root = self.copy()
        self.write_list(self.entry(root.parent, OLD_SHA), self.entry(root / "sub", OLD_SHA))
        self.assertEqual(labels.harness_version(root), OLD_SHA[:12])

    def test_list_commit_that_disagrees_with_the_folder_is_not_trusted(self):
        root = self.copy()
        self.write_list(self.entry(root, NEW_SHA))
        self.assertEqual(labels.harness_version(root), OLD_SHA[:12])

    def test_folder_that_is_no_commit(self):
        root = self.copy("1.2.0", version="1.2.0")
        self.assertEqual(labels.harness_version(root), "1.2.0")
        self.write_list(self.entry(root, NEW_SHA))
        self.assertEqual(labels.harness_version(root), NEW_SHA)
        bare = self.copy("unknown")
        self.assertIsNone(labels.harness_version(bare))

    def test_commit_named_folder_outside_the_layout_is_not_a_label(self):
        root = self.tmp / OLD_SHA[:12]
        root.mkdir()
        self.assertIsNone(labels.harness_version(root))

    def test_broken_git_entry_is_none_even_when_the_list_names_it(self):
        root = self.copy()
        self.write_list(self.entry(root, OLD_SHA))
        (root / ".git").write_text("gitdir: /nonexistent/place\n")
        self.assertIsNone(labels.harness_version(root))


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


# ---- the labels on traces and subagent spans, through the registered hook into a fake Langfuse ----

VERSION = "9.8.7-test"  # written into the copied manifest; the real one has no version
SPAN_KEYS = ("agent_id", "agent_type", "description", "dispatch", "dispatched_by")


def command(name, sec, **top):
    text = "<command-message>harness:%s</command-message>\n<command-name>/harness:%s</command-name>" % (name, name)
    return fx.line("user", sec, message={"role": "user", "content": text}, **top)


def reply(sec, message_id, model="claude-opus-9", block=None):
    return fx.assistant(sec, message_id, block or fx.text("ok"), "m1", model=model)


def set_milestones(project, current, *others):
    state = {"current_milestone": current, "milestones": {m: {"status": "IN_PROGRESS" if m == current else "TODO"}
                                                           for m in (current,) + others}}
    (project / ".harness" / "state.json").write_text(json.dumps(state))


def copy_plugin(target):
    for name in ("scripts", "hooks", ".claude-plugin"):
        shutil.copytree(str(ROOT / name), str(target / name), ignore=shutil.ignore_patterns("__pycache__"))
    manifest = target / ".claude-plugin" / "plugin.json"
    manifest.write_text(json.dumps(dict(json.loads(manifest.read_text()), version=VERSION)))
    return target


class HookBase(send.Base):
    def setUp(self):
        super().setUp()
        self.set_plugin(copy_plugin(self.tmp / "plugin"))
        self.extra_env = {}
        self.server_ = self.server()

    def set_plugin(self, plugin):
        self.plugin = plugin
        self.commands = {e: c.replace(str(ROOT), str(plugin)) for e, c in send.registered_commands().items()}

    def env(self, project_dir=None):
        env = super().env(project_dir)
        env.update(CLAUDE_PLUGIN_ROOT=str(self.plugin), PYTHONDONTWRITEBYTECODE="1")
        env.update(self.extra_env)
        return env

    def checkout(self, name="proj", branch=None):
        repo = make_repo(self.tmp / name)
        (repo / ".harness").mkdir(exist_ok=True)
        set_milestones(repo, "M3", "M4")
        if branch:
            git(repo, "checkout", "-q", "-b", branch)
        return repo

    def main(self, session=fx.SESSION):
        return self.transcripts / (session + ".jsonl")

    def hook(self, project, session=fx.SESSION, event="PostToolUse", **extra):
        self.project = project
        return self.fire(event, self.main(session), **extra)

    def finish(self, project, session=fx.SESSION):
        self.hook(project, session, "Stop")
        self.hook(project, session, "SessionEnd")
        self.settle()

    def trace(self, session=fx.SESSION):
        body = send.merged(self.server_.events, "trace-create")[session]
        return body["metadata"], body["sessionId"]

    def spans(self, session=fx.SESSION):
        found = send.merged(self.server_.events, "span-create")
        return {key: found[send.observation_id(session, key)]["metadata"] for key in
                (fx.AGENT_A, fx.AGENT_B, fx.AGENT_C) if send.observation_id(session, key) in found}

    def played(self, project, *lines, session=fx.SESSION):
        fx.append(self.main(session), "".join(lines))
        self.hook(project, session)
        self.finish(project, session)
        return self.trace(session)

    def full(self, where, **more):
        names = {"project": where.name, "checkout_kind": "main", "checkout_name": "main", "git_branch": "main",
                 "milestone": "M3", "phase": "implementation", "agent_role": "main", "model": "claude-opus-9",
                 "skill": "implement", "harness_version": VERSION}
        names.update(more)
        return names


class CheckoutTraceTests(HookBase):
    def test_main_checkout(self):
        repo = self.checkout()
        meta, group = self.played(repo, command("implement", 1.0), reply(2.0, "msg_1"))
        self.assertEqual(meta, self.full(repo))
        self.assertEqual(group, "proj/main/M3")

    def test_feature_worktree_on_feature_branch(self):
        repo = self.checkout()
        wt = self.tmp / "proj.features" / "login"
        git(repo, "worktree", "add", "-q", "-b", "feature/login", str(wt))
        (wt / ".harness").mkdir()
        set_milestones(wt, "M3")
        meta, group = self.played(wt, command("implement", 1.0), reply(2.0, "msg_1"))
        self.assertEqual(meta, self.full(wt, project="proj", checkout_kind="feature", checkout_name="login",
                                         git_branch="feature/login"))
        self.assertEqual(group, "proj/login/M3")

    def test_combined_branch(self):
        repo = self.checkout(branch="combine/a+b")
        meta, group = self.played(repo, command("implement", 1.0), reply(2.0, "msg_1"))
        self.assertEqual(meta, self.full(repo, checkout_kind="combined", checkout_name="a+b",
                                         git_branch="combine/a+b"))
        self.assertEqual(group, "proj/a+b/M3")

    def test_loop_step_with_sdk_entrypoint(self):
        repo = self.checkout()
        meta, group = self.played(repo, command("implement", 1.0, entrypoint="sdk-cli"), reply(2.0, "msg_1"))
        self.assertEqual(meta, self.full(repo))
        self.assertEqual(group, "proj/main/M3")

    def test_hook_with_git_stays_under_a_second(self):
        repo = self.checkout()
        fx.append(self.main(), command("implement", 1.0) + reply(2.0, "msg_1"))
        self.assertLess(self.hook(repo), 1.0)
        self.settle()


class SkillTests(HookBase):
    def test_skill_from_tool_use_and_the_first_skill_stays(self):
        repo = self.checkout()
        use = fx.tool("toolu_s", "Skill", skill="harness:roast-requirements", args="x")
        meta, group = self.played(repo, fx.user(1.0, "hello"), reply(2.0, "msg_1", block=use),
                                  command("design", 3.0), reply(4.0, "msg_2"))
        self.assertEqual((meta["skill"], meta["phase"], "milestone" in meta), ("roast-requirements", "roasting", False))
        self.assertEqual(group, "proj/main/roast-requirements")

    def test_phases(self):
        for number, (skill, phase) in enumerate([("plan", "planning"), ("design", "design"), ("tidy", "tidy"),
                                                 ("combine-features", "combine"), ("full-suite", "full suite"),
                                                 ("something-new", "other")]):
            repo = self.checkout("p%d" % number)
            session = "33333333-aaaa-4bbb-8ccc-00000000000%d" % number
            meta, _ = self.played(repo, command(skill, 1.0), reply(2.0, "msg_1"),
                                  session=session)
            self.assertEqual((meta["skill"], meta["phase"], "milestone" in meta), (skill, phase, False))

    def test_text_that_only_mentions_a_command_is_not_one(self):
        repo = self.checkout()
        mention = "<command-name>/harness:implement</command-name>"
        clear = fx.user(1.0, "<command-name>/clear</command-name>\n<command-message>clear</command-message>")
        use = fx.tool("toolu_x", "Bash", command="echo " + mention)
        meta, group = self.played(
            repo, clear, fx.user(2.0, "please run " + mention), reply(3.0, "msg_1", block=use),
            fx.result(4.0, "toolu_x", mention), reply(5.0, "msg_2", block=fx.text(mention)))
        self.assertEqual(meta, {"project": "proj", "checkout_kind": "main", "checkout_name": "main",
                                "git_branch": "main", "phase": "other", "agent_role": "main",
                                "model": "claude-opus-9", "harness_version": VERSION})
        self.assertEqual(group, "proj/main/other")

    def test_skill_in_a_forked_sessions_copied_history_still_counts(self):
        import telemetry_records
        main = self.main()
        copied = fx.raw_assistant(2.0, "msg_old", fx.text("old"), {"input_tokens": 1, "output_tokens": 1},
                                  model="claude-old", requestSessionId="other-session")
        fx.append(main, command("implement", 1.0) + copied + reply(3.0, "msg_new", model="claude-new"))
        events, _ = telemetry_records.collect(main, {}, "all", {"project": "proj", "milestone": "M8"})
        meta = events[0]["body"]["metadata"]
        self.assertEqual((meta["skill"], meta["milestone"], meta["model"]), ("implement", "M8", "claude-new"))
        self.assertEqual(sum(1 for e in events if e["type"] == "generation-create"), 1)


class GroupingTests(HookBase):
    def test_sessions_of_one_milestone_share_an_id_and_checkouts_differ(self):
        repo = self.checkout()
        wt_one, wt_two = (self.tmp / "proj.features" / n for n in ("one", "two"))
        for wt, name in ((wt_one, "one"), (wt_two, "two")):
            git(repo, "worktree", "add", "-q", "-b", "feature/" + name, str(wt))
            (wt / ".harness").mkdir()
            set_milestones(wt, "M3")
        second = "44444444-aaaa-4bbb-8ccc-000000000004"
        groups = [self.played(repo, command("implement", 1.0), reply(2.0, "msg_1"))[1],
                  self.played(repo, command("implement", 1.0), reply(2.0, "msg_1"), session=second)[1]]
        self.assertEqual(groups, ["proj/main/M3", "proj/main/M3"])
        third, fourth = ("55555555-aaaa-4bbb-8ccc-00000000000%d" % n for n in (5, 6))
        a = self.played(wt_one, command("implement", 1.0), reply(2.0, "msg_1"), session=third)[1]
        b = self.played(wt_two, command("implement", 1.0), reply(2.0, "msg_1"), session=fourth)[1]
        self.assertEqual((a, b), ("proj/one/M3", "proj/two/M3"))

    def test_no_milestone_groups_by_skill_then_other(self):
        repo = self.checkout()
        (repo / ".harness" / "state.json").unlink()
        second = "44444444-aaaa-4bbb-8ccc-000000000004"
        implement = self.played(repo, command("implement", 1.0), reply(2.0, "msg_1"))
        roast = self.played(repo, command("roast-requirements", 1.0), reply(2.0, "msg_1"), session=second)
        self.assertEqual((implement[1], roast[1]), ("proj/main/implement", "proj/main/roast-requirements"))
        self.assertNotIn("milestone", implement[0])
        plain = "66666666-aaaa-4bbb-8ccc-000000000006"
        self.assertEqual(self.played(repo, fx.user(1.0, "hi"), reply(2.0, "msg_1"), session=plain)[1],
                         "proj/main/other")

    def test_milestone_is_kept_after_state_moves_on_and_after_a_branch_change(self):
        repo = self.checkout()
        fx.append(self.main(), command("implement", 1.0) + reply(2.0, "msg_1"))
        self.hook(repo)
        set_milestones(repo, "M4")
        git(repo, "checkout", "-q", "-b", "m3-work")
        fx.append(self.main(), reply(3.0, "msg_2"))
        self.hook(repo)
        git(repo, "checkout", "-q", "-b", "combine/zz")
        fx.append(self.main(), reply(4.0, "msg_3"))
        self.hook(repo)
        self.finish(repo)
        meta, group = self.trace()
        self.assertEqual(meta, self.full(repo, git_branch="combine/zz"))  # the branch moves, the group does not
        self.assertEqual(group, "proj/main/M3")


class GradualTests(HookBase):
    def test_labels_arrive_hook_by_hook_and_nothing_repeats(self):
        repo = self.checkout()
        main = self.main()
        server = self.server_
        steps = [fx.user(1.0, "<command-name>/clear</command-name>"), command("implement", 2.0),
                 reply(3.0, "msg_1", model="claude-opus-9"), reply(4.0, "msg_2", model="claude-other")]
        for text in steps:
            fx.append(main, text)
            self.hook(repo)
        before = len(server.events)
        self.hook(repo)  # nothing new at all
        self.hook(repo)
        git(repo, "checkout", "-q", "-b", "m3-x")
        fx.append(main, fx.user(5.0, "go on"))
        self.hook(repo)
        self.finish(repo)
        meta, group = self.trace()
        self.assertEqual(meta, self.full(repo, git_branch="m3-x"))
        self.assertEqual(group, "proj/main/M3")
        traces = [e for e in server.events if e["type"] == "trace-create"]
        self.assertIs(server.events[0], traces[0])
        self.assertEqual(len({e["id"] for e in traces}), len(traces))
        self.assertEqual(len({e["id"] for e in server.events}), len(server.events))
        first = traces[0]["body"]
        self.assertEqual(first["sessionId"], "proj/main/other")  # at the first line only the checkout is known
        self.assertEqual(first["metadata"]["phase"], "other")
        stamps = [e["timestamp"] for e in traces]
        self.assertEqual(stamps, sorted(stamps))
        for e in traces[1:]:
            self.assertEqual(e["body"]["timestamp"], first["timestamp"])
            self.assertGreater(e["timestamp"], first["timestamp"])
        self.assertEqual(len(traces), 4)  # model came with the first call, skill before it, branch last
        self.assertEqual(len([e for e in server.events[:before] if e["type"] == "trace-create"]), 3)

    def test_unchanged_hooks_send_nothing(self):
        repo = self.checkout()
        fx.append(self.main(), command("implement", 1.0) + reply(2.0, "msg_1"))
        self.hook(repo)
        self.finish(repo)
        count = len(self.server_.events)
        for _ in range(3):
            self.hook(repo)
            self.hook(repo, event="Stop")
        time.sleep(0.5)
        self.settle()
        self.assertEqual(len(self.server_.events), count)

    def test_failed_first_git_look_sends_no_checkout_labels_and_is_retried(self):
        repo = self.checkout()
        real = shutil.which("git")
        fake = self.tmp / "bin"
        fake.mkdir()
        (fake / "git").write_text('#!/bin/sh\nif [ ! -e "%s" ]; then : > "%s"; exit 1; fi\nexec "%s" "$@"\n'
                                  % (self.tmp / "failed-once", self.tmp / "failed-once", real))
        (fake / "git").chmod(0o755)
        self.extra_env = {"PATH": str(fake) + os.pathsep + os.environ["PATH"]}
        fx.append(self.main(), command("implement", 1.0) + reply(2.0, "msg_1"))
        self.hook(repo)
        self.settle()
        meta, group = self.trace()
        for key in ("project", "checkout_kind", "checkout_name", "git_branch"):
            self.assertNotIn(key, meta)
        self.assertEqual((meta["skill"], meta["milestone"], group), ("implement", "M3", fx.SESSION))
        fx.append(self.main(), reply(3.0, "msg_2"))
        self.finish(repo)
        self.assertEqual(self.trace(), (self.full(repo), "proj/main/M3"))

    def test_not_a_repository_is_a_known_answer(self):
        meta, group = self.played(self.project, command("implement", 1.0), reply(2.0, "msg_1"))
        self.assertEqual(meta["project"], "project")
        self.assertNotIn("git_branch", meta)
        self.assertEqual(group, "project/main/implement")  # no state.json: grouped by skill


class VersionTests(HookBase):
    def version_of(self, plugin, name):
        self.set_plugin(plugin)
        repo = self.checkout(name)
        return self.played(repo, command("implement", 1.0), reply(2.0, "msg_1"),
                           session="77777777-aaaa-4bbb-8ccc-00000000000%s" % len(name))[0]["harness_version"]

    def plugin_repository(self):
        plugin = copy_plugin(self.tmp / "clean")
        make_repo(plugin, commit=False)
        git(plugin, "add", ".")
        git(plugin, "commit", "-q", "-m", "plugin")
        return plugin

    def test_clean_dirty_and_not_a_repository(self):
        self.assertEqual(self.version_of(self.plugin, "p"), VERSION)
        plugin = self.plugin_repository()
        head = git(plugin, "rev-parse", "HEAD")
        self.assertEqual(self.version_of(plugin, "pp"), head)
        label = plugin / "scripts" / "telemetry_labels.py"
        label.write_text(label.read_text() + "\n# changed\n")
        self.assertEqual(self.version_of(plugin, "ppp"), head + "-dirty")

    def test_version_is_read_once_per_session(self):
        plugin = self.plugin_repository()
        self.set_plugin(plugin)
        repo = self.checkout()
        fx.append(self.main(), command("implement", 1.0) + reply(2.0, "msg_1"))
        self.hook(repo)
        (plugin / "hooks" / "extra.json").write_text("{}")
        fx.append(self.main(), reply(3.0, "msg_2"))
        self.finish(repo)
        self.assertEqual(self.trace()[0]["harness_version"], git(plugin, "rev-parse", "HEAD"))


class InstalledCopyTraceTests(HookBase):
    def test_installed_copy_traces_carry_the_full_commit(self):
        plugins = self.tmp / "config" / "plugins"
        root = copy_plugin(plugins / "cache" / "agentic-harness" / "harness" / OLD_SHA[:12])
        (plugins / "installed_plugins.json").write_text(json.dumps({"version": 2, "plugins": {
            "harness@agentic-harness": [{"scope": "user", "installPath": str(root), "gitCommitSha": OLD_SHA}]}}))
        self.set_plugin(root)
        repo = self.checkout()
        meta, _ = self.played(repo, command("implement", 1.0), reply(2.0, "msg_1"))
        self.assertEqual(meta, self.full(repo, harness_version=OLD_SHA))


class SubagentTests(HookBase):
    IDS = {"o": "a0000000000000a", "w": "b0000000000000b", "v": "c0000000000000c"}

    def agent(self, session, agent, meta, prompt, model="claude-sonnet-5", *more):
        main = self.main(session)
        folder = main.with_suffix("") / "subagents"
        fx.write_metas({folder / ("agent-%s.meta.json" % agent): meta})
        fx.append(folder / ("agent-%s.jsonl" % agent),
                  fx.user(10.0, prompt) + (reply(11.0, "msg_" + agent, model=model) if model else "") + "".join(more))

    def test_nested_worker_verifier_and_session_fallback(self):
        repo = self.checkout()
        o, w, v = fx.AGENT_A, fx.AGENT_B, fx.AGENT_C
        fx.append(self.main(), command("implement", 1.0)
                  + reply(2.0, "msg_1", block=fx.tool("toolu_o", "Agent", prompt="go")))
        self.agent(fx.SESSION, o, {"agentType": "harness:orchestrator", "description": "Run it", "toolUseId": "toolu_o",
                                   "model": "opus"}, "Work on the next thing.", "claude-opus-9")
        self.agent(fx.SESSION, w, {"agentType": "harness:worker", "description": "implement", "toolUseId": "toolu_w",
                                   "parentAgentId": o, "model": "sonnet"},
                   "Your task packet is /x/.harness/tasks/M29-T3.md. Read it and carry it out.", "claude-sonnet-5")
        self.agent(fx.SESSION, v, {"agentType": "harness:verifier", "description": "Verify M1b T2",
                                   "toolUseId": "toolu_v", "parentAgentId": o, "model": "claude-haiku-5-5"},
                   "Check it.", None)
        self.hook(repo)
        self.finish(repo)
        common = {"project": "proj", "checkout_kind": "main", "checkout_name": "main", "git_branch": "main",
                  "harness_version": VERSION}
        spans = self.spans()
        strip = lambda m: {k: v for k, v in m.items() if k not in SPAN_KEYS}  # noqa: E731
        self.assertEqual(strip(spans[o]), dict(common, agent_role="orchestrator", milestone="M3",
                                               phase="implementation", model="claude-opus-9"))
        self.assertEqual(strip(spans[w]), dict(common, agent_role="worker", milestone="M29", task_id="T3",
                                               worker_tier="Mid", phase="implementation", model="claude-sonnet-5"))
        self.assertEqual(strip(spans[v]), dict(common, agent_role="verifier", milestone="M1b", task_id="T2",
                                               phase="implementation", model="claude-haiku-5-5", incomplete=True,
                                               incomplete_reason="subagent transcript cut short"))
        self.assertEqual(spans[w]["agent_type"], "harness:worker")  # the keys already there stay

    def test_reviewer_and_fix_cycle_orchestrators(self):
        repo = self.checkout()
        o, w, v = fx.AGENT_A, fx.AGENT_B, fx.AGENT_C
        fx.append(self.main(), command("implement", 1.0) + reply(2.0, "msg_1"))
        self.agent(fx.SESSION, o, {"agentType": "harness:orchestrator", "description": "M1a fix cycle 1",
                                   "toolUseId": "t1"}, "Go.", "claude-opus-9")
        self.agent(fx.SESSION, w, {"agentType": "harness:orchestrator", "description": "Do the work",
                                   "toolUseId": "t2"},
                   "Read /x/.harness/reviews/M5-cycle1.md and fix.", "claude-opus-9")
        self.agent(fx.SESSION, v, {"agentType": "harness:reviewer", "description": "M1b cycle 1 review",
                                   "toolUseId": "t3", "parentAgentId": o}, "Review milestone M7.", "claude-opus-9")
        self.hook(repo)
        self.finish(repo)
        spans = self.spans()
        self.assertEqual((spans[o]["phase"], spans[o]["milestone"]), ("fix cycle", "M1a"))
        self.assertEqual((spans[w]["phase"], spans[w]["milestone"]), ("fix cycle", "M3"))
        self.assertEqual((spans[v]["phase"], spans[v]["milestone"], spans[v]["agent_role"]), ("review", "M1b", "reviewer"))
        self.assertNotIn("task_id", spans[v])
        self.assertNotIn("worker_tier", spans[v])

    def test_prompt_milestone_and_a_dispatcher_that_sorts_after_its_subagent(self):
        repo = self.checkout()
        early, late = fx.AGENT_A, fx.AGENT_C  # files are read in id order: the dispatcher comes last
        fx.append(self.main(), command("plan", 1.0) + reply(2.0, "msg_1"))
        self.agent(fx.SESSION, early, {"agentType": "harness:worker", "description": "Locate code", "toolUseId": "t1",
                                       "parentAgentId": late, "model": "mystery"}, "Look around.", "claude-mystery-1")
        self.agent(fx.SESSION, late, {"agentType": "harness:orchestrator", "description": "Plan work",
                                      "toolUseId": "t2"}, "Plan for milestone M7 please.", "claude-opus-9")
        self.hook(repo)
        self.finish(repo)
        spans = self.spans()
        self.assertEqual((spans[late]["milestone"], spans[late]["phase"]), ("M7", "planning"))
        self.assertEqual((spans[early]["milestone"], spans[early]["phase"]), ("M7", "planning"))
        self.assertNotIn("worker_tier", spans[early])  # an unknown model has no tier
        self.assertNotIn("task_id", spans[early])

    def test_late_labels_resend_the_span_with_the_same_ids(self):
        repo = self.checkout()
        fx.append(self.main(), command("implement", 1.0) + reply(2.0, "msg_1"))
        self.agent(fx.SESSION, fx.AGENT_A, {"agentType": "harness:worker", "description": "x", "toolUseId": "t1",
                                            "model": "opus"}, "Hello.", None)
        self.hook(repo)
        fx.append(self.main(fx.SESSION).with_suffix("") / "subagents" / ("agent-%s.jsonl" % fx.AGENT_A),
                  reply(12.0, "msg_late", model="claude-opus-9"))
        self.hook(repo)
        self.finish(repo)
        obs = send.observation_id(fx.SESSION, fx.AGENT_A)
        sent = [e for e in self.server_.events if e["type"] == "span-create" and e["body"]["id"] == obs]
        self.assertEqual(len(sent), 2)
        self.assertEqual(len({e["id"] for e in sent}), 2)
        self.assertNotIn("model", sent[0]["body"]["metadata"])
        self.assertEqual((sent[1]["body"]["metadata"]["model"], sent[1]["body"]["metadata"]["worker_tier"]),
                         ("claude-opus-9", "Top"))
        self.assertEqual(sent[1]["body"]["startTime"], sent[0]["body"]["startTime"])


if __name__ == "__main__":
    unittest.main()
