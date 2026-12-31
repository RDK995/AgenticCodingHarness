#!/usr/bin/env python3
"""Tests for scripts/slow-tests.py (M40, M41): saving and reusing slow-test passes.
Run: python3 .harness-dev/test-slow-tests.py

No test sleeps for a minute: `run` is called in-process with the script's elapsed
clock patched, then `check` and `list` run as real subprocesses on what was saved.
The M41 cases call `check` in this process, skip running the fixture's test and ask git
once per set of file names, to save time; each criterion keeps one test on the real
command line.
"""
import contextlib
import datetime
import hashlib
import importlib.util
import io
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest import mock
from xml.sax.saxutils import quoteattr

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "slow-tests.py"
sys.dont_write_bytecode = True

# The fixture's slow test. FIXTURE_DO changes what it does without changing the
# command or any file in the project.
TEST_SOURCE = '''import os, signal, subprocess, sys, time, unittest

DO = os.environ.get("FIXTURE_DO", "")


def child():
    code = "import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); print(1, flush=True); time.sleep(30)"
    proc = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE)
    proc.stdout.readline()
    with open(os.environ["FIXTURE_PIDFILE"] + ".new", "w") as out:
        out.write(str(proc.pid))
    os.replace(os.environ["FIXTURE_PIDFILE"] + ".new", os.environ["FIXTURE_PIDFILE"])


class AppTest(unittest.TestCase):
    def test_app(self):
        print("fixture output line", flush=True)
        if DO == "fail":
            self.fail("asked to fail")
        if DO == "edit":
            with open("app.py", "a") as out:
                out.write("# changed during the run\\n")
        if DO == "killed":
            os.kill(os.getpid(), signal.SIGKILL)
        if DO in ("leftover", "hang"):
            child()
        if DO == "hang":
            time.sleep(30)


if __name__ == "__main__":
    unittest.main()
'''
COMMAND = [sys.executable, "slow_test.py"]


def load():
    spec = importlib.util.spec_from_file_location("slow_tests", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.parent = Path(tmp.name).resolve()
        self.proj = self.parent / "proj"
        self.proj.mkdir()
        git(self.proj, "init", "-q", "-b", "main")
        git(self.proj, "config", "user.name", "T")
        git(self.proj, "config", "user.email", "t@example.com")
        self.write(".gitignore", "__pycache__/\n*.ignored\n")
        self.write("app.py", "VALUE = 1\n")
        self.write("slow_test.py", TEST_SOURCE)
        self.commit()
        self.mod = load()
        self.pidfile = self.parent / "child.pid"
        env = mock.patch.dict(os.environ, {"FIXTURE_PIDFILE": str(self.pidfile), "FIXTURE_DO": ""})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(self.kill_child)

    def kill_child(self):
        if self.pidfile.exists():
            pid = int(self.pidfile.read_text())
            if alive(pid):
                os.kill(pid, signal.SIGKILL)

    def write(self, name, text, root=None):
        path = (root or self.proj) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def commit(self, message="c"):
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", message)

    def inside(self, argv, root=None):
        """Call main() in this process; return (status, stdout)."""
        raw = io.BytesIO()
        out = io.TextIOWrapper(raw, encoding="utf-8", write_through=True)
        old = os.getcwd()
        os.chdir(root or self.proj)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                status = self.mod.main(argv)
        finally:
            os.chdir(old)
        return status, raw.getvalue().decode()

    def run_test(self, seconds=75.0, role="verifier", do="", milestone="M1", command=COMMAND,
                 test_file="slow_test.py", extra=(), root=None):
        times = iter([100.0, 100.0 + seconds])
        if seconds in (59.9, 59.96, 60.0):
            times = iter([0.0, seconds])
        argv = ["run", "--test-file", test_file, "--milestone", milestone, "--role", role,
                *extra, "--", *command]
        with mock.patch.object(self.mod, "clock", lambda: next(times)), \
                mock.patch.dict(os.environ, {"FIXTURE_DO": do}):
            return self.inside(argv, root)

    def cli(self, *argv, cwd=None):
        return subprocess.run([sys.executable, str(SCRIPT), *argv], cwd=cwd or self.proj,
                              capture_output=True, text=True, timeout=30)

    def check(self, milestone="M1", command=COMMAND, test_file="slow_test.py", cwd=None):
        r = self.cli("check", "--test-file", test_file, "--milestone", milestone, "--", *command, cwd=cwd)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, "")
        self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
        return r.stdout.strip()

    def assert_reuse(self, **kw):
        answer = self.check(**kw)
        self.assertTrue(answer.startswith("reuse: "), answer)
        return answer

    def assert_run(self, reason, **kw):
        answer = self.check(**kw)
        self.assertTrue(answer.startswith("run: "), answer)
        self.assertIn(reason, answer)

    def saved(self, suffix):
        found = list((self.proj / ".harness/evidence/slow-tests").glob("*" + suffix))
        self.assertEqual(len(found), 1, found)
        return found[0]

    def record(self):
        return json.loads(self.saved(".pass.json").read_text())

    def rewrite_record(self, **changes):
        """Change fields and give the record a valid checksum again."""
        record = {**self.record(), **changes}
        del record["checksum"]
        text = json.dumps(record, sort_keys=True, separators=(",", ":"))
        record["checksum"] = hashlib.sha256(text.encode()).hexdigest()
        self.saved(".pass.json").write_text(json.dumps(record))

    def assert_no_pass(self, result, why):
        status, out = result
        last = out.strip().splitlines()[-1]
        self.assertIn("no pass saved", last)
        self.assertIn(why, last)
        self.assertEqual(list(self.proj.glob(".harness/evidence/slow-tests/*.pass.json")), [])
        self.assert_run("")


class SaveAndReuse(Base):
    """M40-AC1"""

    def test_verifier_pass_is_saved_and_reused(self):
        status, out = self.run_test()
        self.assertEqual(status, 0, out)
        self.assertIn("fixture output line", out)
        self.assertTrue(out.strip().splitlines()[-1].startswith("slow-tests: pass saved"), out)
        record = self.record()
        self.assertEqual(record["test_file"], "slow_test.py")
        self.assertEqual(record["command"], COMMAND)
        self.assertEqual(record["exit_status"], 0)
        self.assertEqual(record["role"], "verifier")
        self.assertEqual(record["milestone"], "M1")
        self.assertEqual(record["checkout"], str(self.proj))
        self.assertRegex(record["fingerprint"], "^[0-9a-f]{64}$")
        finished = datetime.datetime.fromisoformat(record["finished"])
        self.assertEqual(finished.utcoffset(), datetime.timedelta(0))
        self.assertLess(abs(finished.timestamp() - time.time()), 60)
        log = (self.proj / record["log"]).read_bytes()
        self.assertEqual(self.proj / record["log"], self.saved(".log"))
        self.assertIn(b"fixture output line", log)
        self.assertIn(b"Ran 1 test", log)  # stderr is in the log too
        self.assertEqual(record["log_sha256"], hashlib.sha256(log).hexdigest())
        answer = self.assert_reuse()
        for part in ("slow_test.py", shlex.join(COMMAND), "exit status 0", record["log"],
                     record["finished"], "verifier"):
            self.assertIn(part, answer)

    def test_reviewer_pass_is_reused_and_absolute_test_file_and_subdirectory_work(self):
        self.write("sub/keep.txt", "k\n")
        status, out = self.run_test(role="reviewer", test_file=str(self.proj / "slow_test.py"),
                                    root=self.proj / "sub")
        self.assertEqual(status, 0, out)
        self.assertEqual(self.record()["test_file"], "slow_test.py")
        self.assert_reuse(cwd=self.proj / "sub")

    def test_still_reused_after_commit_including_untracked_file(self):
        self.write("new.py", "NEW = 1\n")
        self.write("app.py", "VALUE = 2\n")
        self.run_test()
        self.assert_reuse()
        git(self.proj, "add", "-A")
        self.assert_reuse()
        self.commit()
        self.assert_reuse()

    def test_untracked_test_file_then_committed(self):
        self.write("other_test.py", TEST_SOURCE)
        command = [sys.executable, "other_test.py"]
        self.run_test(command=command, test_file="other_test.py")
        self.assert_reuse(command=command, test_file="other_test.py")
        self.commit()
        self.assert_reuse(command=command, test_file="other_test.py")

    def test_deletion_then_committed(self):
        (self.proj / "app.py").unlink()
        self.run_test()
        self.assert_reuse()
        self.commit()
        self.assert_reuse()

    def test_harness_only_change_and_ignored_file_keep_the_pass(self):
        self.write(".harness/milestones.md", "one\n")
        self.commit()
        self.run_test()
        self.write(".harness/milestones.md", "two\n")
        self.write(".harness/state.json", "{}\n")
        self.write("cache.ignored", "x\n")
        self.assert_reuse()
        self.commit()
        self.assert_reuse()


class CodeChanges(Base):
    """M40-AC2"""

    def setUp(self):
        super().setUp()
        self.run_test()
        self.assert_reuse()

    def test_tracked_edit_unstaged_and_staged(self):
        self.write("app.py", "VALUE = 2\n")
        self.assert_run("code has changed")
        git(self.proj, "add", "app.py")
        self.assert_run("code has changed")
        self.write("app.py", "VALUE = 1\n")  # index still differs
        self.assert_reuse()

    def test_added_file(self):
        self.write("extra.py", "X = 1\n")
        self.assert_run("code has changed")
        (self.proj / "extra.py").unlink()
        self.assert_reuse()

    def test_deleted_tracked_file(self):
        (self.proj / "app.py").unlink()
        self.assert_run("code has changed")
        self.write("app.py", "VALUE = 1\n")
        self.assert_reuse()

    def test_executable_bit_and_nested_harness_folder_count(self):
        os.chmod(self.proj / "app.py", 0o755)
        self.assert_run("code has changed")
        os.chmod(self.proj / "app.py", 0o644)
        self.assert_reuse()
        self.write("pkg/.harness/x.txt", "x\n")
        self.assert_run("code has changed")

    def test_symlink_target_contents_count(self):
        outside = self.write("outside.txt", "a\n", root=self.parent)
        os.symlink(outside, self.proj / "link")
        self.run_test()
        self.assert_reuse()
        outside.write_text("b\n")
        self.assert_run("code has changed")

    def test_things_the_fingerprint_cannot_cover(self):
        os.symlink(self.parent, self.proj / "dirlink")
        self.assert_run("dirlink")
        self.assert_no_pass(self.run_test(), "dirlink")
        (self.proj / "dirlink").unlink()
        self.run_test()
        self.assert_reuse()
        nested = self.proj / "nested"
        nested.mkdir()
        git(nested, "init", "-q")
        self.write("nested/a", "a\n")
        self.assert_run("nested")

    def test_harness_mentions(self):
        self.write("slow_test.py", "import uses\n" + TEST_SOURCE)
        self.write("uses.py", 'def f(root):\n    return open(".harness/x")\n')
        self.run_test()
        self.assert_reuse()
        self.write(".harness/x", "new\n")
        self.assert_run("the code has changed")
        self.write("uses.py", 'def f(root):\n    return Path(root) / ".harness"\n')
        self.run_test()
        self.assert_run("uses.py builds the path while running")
        self.write("uses.py", "class C:\n    def f(self):\n        self.harness = '.harness-dev/x'\n")
        self.write("notes.md", "see .harness/x\n")
        self.run_test()
        self.assert_reuse()

    def test_harness_mention_in_command_or_test_file(self):
        command = [*COMMAND, "-k", "app"]
        self.run_test(command=command)
        self.assert_reuse(command=command)
        with mock.patch.dict(os.environ, {"X": "1"}):
            marked = ["env", "D=.harness", *COMMAND]
            self.run_test(command=marked)
        self.assert_run("the command builds the path while running", command=marked)
        self.write("t.md", "uses .harness/\n")
        self.run_test(test_file="t.md")
        self.assert_run("t.md is in a language whose imports are not followed", test_file="t.md")


class PassNotUsable(Base):
    """M40-AC3"""

    def setUp(self):
        super().setUp()
        self.run_test()
        self.assert_reuse()

    def test_age_limit(self):
        saved_at = 1_900_000_000
        with mock.patch.object(self.mod, "now", lambda: saved_at):
            self.run_test()
        argv = ["check", "--test-file", "slow_test.py", "--milestone", "M1", "--", *COMMAND]
        for age, answer in ((0, "reuse: "), (86399, "reuse: "), (86400, "run: "),
                            (90000, "run: "), (-1, "run: ")):
            with mock.patch.object(self.mod, "now", lambda: saved_at + age):
                status, out = self.inside(argv)
            self.assertEqual(status, 0)
            self.assertTrue(out.startswith(answer), (age, out))

    def test_other_milestone_command_and_test_file(self):
        self.assert_run("another milestone", milestone="M2")
        self.assert_run("another command", command=[*COMMAND, "-v"])
        self.assert_run("no recorded time", test_file="app.py")
        self.rewrite_record(test_file="other.py")
        self.assert_run("another test file")

    def test_other_checkout(self):
        copy = self.parent / "copy"
        shutil.copytree(self.proj, copy)
        self.assert_run("another checkout", cwd=copy)

    def test_worker_record_and_nonzero_status(self):
        self.rewrite_record(role="worker")
        self.assert_run("worker")
        self.rewrite_record(role="verifier", exit_status=1)
        self.assert_run("exit status")

    def test_record_missing_cut_short_or_altered(self):
        path = self.saved(".pass.json")
        whole = path.read_text()
        path.write_text(whole[:len(whole) // 2])
        self.assert_run("damaged")
        path.write_text(whole.replace('"M1"', '"M2"'))
        self.assert_run("altered", milestone="M2")
        path.write_text("[]")
        self.assert_run("altered")
        path.unlink()
        self.assert_run("no saved pass")

    def test_log_missing_cut_short_or_altered(self):
        log = self.saved(".log")
        whole = log.read_bytes()
        log.write_bytes(whole[:-1])
        self.assert_run("log has changed")
        log.write_bytes(b"X" + whole[1:])
        self.assert_run("log has changed")
        log.unlink()
        self.assert_run("log is missing")

    def test_error_inside_the_script(self):
        argv = ["check", "--test-file", "slow_test.py", "--milestone", "M1", "--", *COMMAND]
        with mock.patch.object(self.mod, "fingerprint", side_effect=RuntimeError("forced\nerror")):
            status, out = self.inside(argv)
        self.assertEqual((status, out), (0, "run: forced error\n"))

    def test_bad_arguments_and_places(self):
        for argv in (["check"], ["check", "-h"], ["check", "--bogus", "--", "x"],
                     ["check", "--test-file", "slow_test.py", "--milestone", "M1"],
                     ["check", "--test-file", "none.py", "--milestone", "M1", "--", "x"],
                     ["check", "--test-file", "../x", "--milestone", "M1", "--", "x"]):
            r = self.cli(*argv)
            self.assertEqual((r.returncode, r.stderr), (0, ""), argv)
            self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
            self.assertTrue(r.stdout.startswith("run: "), r.stdout)

    def test_outside_git(self):
        plain = self.parent / "plain"
        plain.mkdir()
        self.write("slow_test.py", TEST_SOURCE, root=plain)
        status, out = self.run_test(root=plain)
        self.assertEqual(status, 0, out)
        self.assertIn("no pass saved: not a git", out)
        self.assert_run("not a git", cwd=plain)
        self.assertIn("slow 75.0s slow_test.py", self.cli("list", cwd=plain).stdout)


class NeverSaved(Base):
    """M40-AC4"""

    def test_failed_run_removes_an_earlier_pass(self):
        self.run_test()
        self.assert_reuse()
        result = self.run_test(do="fail")
        self.assertEqual(result[0], 1)
        self.assert_no_pass(result, "exit status 1")

    def test_command_killed_or_unstartable(self):
        result = self.run_test(do="killed")
        self.assertEqual(result[0], 128 + signal.SIGKILL)
        self.assert_no_pass(result, "exit status 137")
        result = self.run_test(command=["no-such-command-here"])
        self.assertEqual(result[0], 127)
        self.assert_no_pass(result, "could not start")

    def test_code_changes_during_the_run(self):
        result = self.run_test(do="edit")
        self.assertEqual(result[0], 0)
        self.assert_no_pass(result, "changed during the run")

    def test_worker_slow_pass(self):
        self.run_test()
        result = self.run_test(role="worker")
        self.assertEqual(result[0], 0)
        self.assert_no_pass(result, "worker")

    def test_ignored_test_file(self):
        self.write("t.ignored", TEST_SOURCE)
        result = self.run_test(test_file="t.ignored", command=[sys.executable, "t.ignored"])
        self.assertIn("no pass saved", result[1])
        self.assertIn("not covered", result[1])

    def test_trouble_saving_keeps_the_exit_status(self):
        with mock.patch.object(self.mod, "write_atomic", side_effect=OSError("disk full")):
            result = self.run_test()
        self.assertEqual(result[0], 0)
        self.assert_no_pass(result, "disk full")

    @unittest.skipIf(os.getuid() == 0, "root ignores folder permissions")
    def test_old_pass_that_cannot_be_deleted_stops_the_run(self):
        self.run_test()
        folder = self.saved(".pass.json").parent
        os.chmod(folder, 0o500)
        try:
            status, out = self.run_test()
        finally:
            os.chmod(folder, 0o700)
        self.assertNotEqual(status, 0)
        self.assertIn("cannot delete", out)
        self.assertNotIn("fixture output line", out)

    def stopped(self, extra, sig):
        """A real `run` of a hanging test, after an earlier pass."""
        self.run_test()
        self.assert_reuse()
        before = self.saved(".time.json").read_bytes()
        proc = subprocess.Popen(
            [sys.executable, str(SCRIPT), "run", "--test-file", "slow_test.py", "--milestone", "M1",
             "--role", "verifier", *extra, "--", *COMMAND],
            cwd=self.proj, env={**os.environ, "FIXTURE_DO": "hang"},
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            if sig:
                deadline = time.monotonic() + 15
                while not self.pidfile.exists() and time.monotonic() < deadline:
                    time.sleep(0.02)
                proc.send_signal(sig)
            out = proc.communicate(timeout=20)[0]
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        pid = int(self.pidfile.read_text())
        deadline = time.monotonic() + 5
        while alive(pid) and time.monotonic() < deadline:
            time.sleep(0.02)
        self.assertFalse(alive(pid), "the command's child survived")
        self.assertEqual(self.saved(".time.json").read_bytes(), before)
        self.assert_no_pass((proc.returncode, out), "stopped" if sig else "timed out")
        return proc.returncode

    def test_timeout_stops_the_group(self):
        self.assertEqual(self.stopped(["--timeout", "3"], None), 124)

    def test_signals_stop_the_group(self):
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            with self.subTest(sig=sig):
                self.pidfile.unlink(missing_ok=True)
                self.assertEqual(self.stopped([], sig), 128 + sig)

    def test_leftover_background_child_does_not_hang_run(self):
        started = time.monotonic()
        r = subprocess.run(
            [sys.executable, str(SCRIPT), "run", "--test-file", "slow_test.py", "--milestone", "M1",
             "--role", "verifier", "--", *COMMAND],
            cwd=self.proj, env={**os.environ, "FIXTURE_DO": "leftover"},
            capture_output=True, text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertLess(time.monotonic() - started, 15)
        self.assertIn("fixture output line", r.stdout)
        self.assertIn("no pass saved", r.stdout.strip().splitlines()[-1])  # quick


class HarnessFiles(Base):
    """Helpers for M41: each case starts from the same fixture."""

    def setUp(self):
        super().setUp()
        self.added = []
        real, answers = self.mod.git, {}

        def git_once(root, *args):
            """git's answer only depends on the file names and .gitignore here: ask once for each."""
            names = tuple(sorted(os.path.join(top, name) for top, dirs, files in os.walk(self.proj)
                                 if ".git" not in Path(top).parts for name in dirs + files))
            key = (os.getcwd(), root, args, names, (self.proj / ".gitignore").read_text())
            if key not in answers:
                answers[key] = real(root, *args)
            return answers[key]

        patch = mock.patch.object(self.mod, "git", git_once)
        patch.start()
        self.addCleanup(patch.stop)

    def case(self, files, body="", test_file="slow_test.py"):
        """Replace the last case's files with these; `body` goes in an uncalled function of the slow test."""
        for name in self.added:
            (self.proj / name).unlink(missing_ok=True)
        shutil.rmtree(self.proj / ".harness", ignore_errors=True)
        self.added = list(files)
        self.test_file = test_file
        source = TEST_SOURCE
        if body:
            source += "\n\ndef unused(self, root, n):\n" + textwrap.indent(body, "    ") + "\n"
        self.write("slow_test.py", source)
        for name, text in files.items():
            self.write(name, text)

    def check(self, milestone="M1", command=COMMAND, test_file="slow_test.py", cwd=None):
        """Base.check without a new process; stderr is merged, so it would be a second line."""
        status, out = self.inside(["check", "--test-file", test_file, "--milestone", milestone, "--", *command], cwd)
        self.assertEqual(status, 0, out)
        self.assertEqual(len(out.splitlines()), 1, out)
        return out.strip()

    def passed(self, command=COMMAND):
        """A saved pass; the command itself is not started."""
        with mock.patch.object(self.mod, "execute", lambda *args: (0, b"ok\n", 75.0, None)):
            status, out = self.run_test(command=command, test_file=self.test_file)
        self.assertEqual(status, 0, out)
        self.assertIn("pass saved: .harness", out)

    def real_command_line(self, files, body, reason, change=None):
        """A real run and real `check` processes: `reuse`, then `run` for `reason`."""
        self.case(files, body)
        self.write(".harness/x.json", "one\n")
        self.assertEqual(self.run_test()[0], 0)
        self.assertRegex(Base.check(self), "^reuse: ")
        if change:
            change()
        else:
            self.write(".harness/x.json", "two\n")
        answer = Base.check(self)
        self.assertRegex(answer, "^run: ")
        self.assertIn(reason, answer)

    def reused(self, command=COMMAND):
        self.assert_reuse(command=command, test_file=self.test_file)

    def ran(self, reason="the code has changed", command=COMMAND):
        self.assert_run(reason, command=command, test_file=self.test_file)

    def tracks(self, command=COMMAND, name=".harness/x.json"):
        """Edit, delete, create and another file's changes, after a saved pass."""
        named = self.proj / name
        self.write(name, "one\n")
        self.passed(command)
        self.reused(command)
        other = self.write(".harness/other.json", "a\n")
        self.reused(command)
        other.write_text("b\n")
        self.reused(command)
        other.unlink()
        self.reused(command)
        named.write_text("two\n")
        self.ran(command=command)
        named.write_text("one\n")
        self.reused(command)
        named.unlink()
        self.ran(command=command)
        self.passed(command)
        self.reused(command)
        named.write_text("one\n")
        self.ran(command=command)


READ = 'def f():\n    return open(".harness/x.json").read()\n'
IMPORTS = {"slow_test.py": "import uses\n" + TEST_SOURCE}


class NamedFiles(HarnessFiles):
    """M41-AC1"""

    def test_real_command_line(self):
        self.real_command_line({}, 'open(".harness/x.json")', "the code has changed")

    def test_named_file(self):
        self.case({}, 'open(".harness/x.json")')
        self.tracks()

    def test_git_ignored_named_file(self):
        self.case({}, 'open(".harness/x.ignored")')
        self.tracks(name=".harness/x.ignored")
        self.assertEqual(git(self.proj, "check-ignore", ".harness/x.ignored").strip(), ".harness/x.ignored")

    def test_named_folder(self):
        for named in (".harness/tasks", ".harness/tasks/"):
            with self.subTest(named):
                self.case({}, f'os.listdir("{named}")')
                first = self.write(".harness/tasks/a.md", "a\n")
                self.passed()
                self.reused()
                self.write(".harness/elsewhere/a.md", "a\n")
                self.reused()
                for path in (self.proj / ".harness/tasks/b.md", self.proj / ".harness/tasks/deep/er/c.md"):
                    self.write(str(path), "new\n")
                    self.ran()
                    self.passed()
                    path.write_text("edited\n")
                    self.ran()
                    self.passed()
                    path.unlink()
                    self.ran()
                    self.passed()
                first.write_text("edited\n")
                self.ran()
                first.write_text("a\n")
                self.reused()

    def test_absent_folder_executable_bit_case_and_symlinked_file(self):
        self.case({}, 'os.listdir(".harness/Tasks")')
        self.passed()
        self.reused()
        path = self.write(".harness/tasks/a.md", "a\n")
        self.ran()
        self.passed()
        path.chmod(0o755)
        self.ran()
        target = self.write("t.ignored", "1\n")
        path.unlink()
        path.symlink_to(target)
        self.passed()
        self.reused()
        target.write_text("2\n")
        self.ran()

    def test_folder_links_saved_passes_and_special_files_are_not_trusted(self):
        (self.parent / "out").mkdir()
        for link in (".harness", ".harness/tasks", ".harness/tasks/in"):
            with self.subTest(link):
                self.case({}, 'os.listdir(".harness/tasks")')
                path = self.proj / link
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(self.parent / "out")
                if link == ".harness":  # the script saves through the link
                    self.assertEqual(self.run_test()[0], 0)
                    self.assert_run("is a link to a folder")
                    path.unlink()
                else:
                    self.passed()
                    self.ran(f"{link} is a link to a folder")
        for named in (".harness/evidence", ".harness/evidence/slow-tests/x.log"):
            with self.subTest(named):
                self.case({}, f'open("{named}")')
                self.passed()
                self.ran("takes in the saved passes")
        self.case({}, 'open(".harness/evidence/other.log")')
        self.passed()
        self.reused()
        self.case({}, 'open(".harness/pipe")')
        (self.proj / ".harness").mkdir()
        os.mkfifo(self.proj / ".harness/pipe")
        self.assert_no_pass(self.run_test(), "not an ordinary file")

    def test_a_test_that_changes_its_file_saves_no_pass(self):
        self.case({}, 'open(".harness/x.json")')
        self.write("slow_test.py", (self.proj / "slow_test.py").read_text().replace(
            'open("app.py", "a")', 'open(".harness/x.json", "a")'))
        self.write(".harness/x.json", "one\n")
        self.assert_no_pass(self.run_test(do="edit"), "the code changed during the run")


class IndirectUse(HarnessFiles):
    """M41-AC2"""

    def test_real_command_line(self):
        self.real_command_line(dict(IMPORTS, **{"uses.py": READ}), "", "the code has changed")

    def test_imports_in_code_held_in_a_string(self):
        for label, files, code in (
                ("import", {"helper.py": READ}, "import helper; helper.run()"),
                ("from", {"pkg/__init__.py": "", "pkg/helper.py": READ}, "from pkg import helper\nhelper.run()")):
            with self.subTest(label):
                self.case(files, f'run([sys.executable, "-c", {code!r}])')
                self.tracks()

    def test_command_only(self):
        self.case({})
        for command in ([*COMMAND, "-k", "app", "-k", ".harness/x.json"],
                        ["env", "F=.harness/x.json", *COMMAND]):
            with self.subTest(command):
                self.case({})
                self.tracks(command)

    def test_python_imports(self):
        direct = dict(IMPORTS, **{"uses.py": READ})
        through = dict(IMPORTS, **{"uses.py": "import deeper\n", "deeper.py": READ})
        package = dict(IMPORTS, **{"uses.py": "from pkg import sub\n", "pkg/__init__.py": "",
                                   "pkg/sub.py": "from . import leaf\n", "pkg/leaf.py": "from .cfg import f\n",
                                   "pkg/cfg.py": READ})
        init = dict(IMPORTS, **{"uses.py": "import pkg.sub\n", "pkg/__init__.py": READ, "pkg/sub.py": ""})
        cycle = dict(IMPORTS, **{"uses.py": "import deeper\n", "deeper.py": "import uses\n" + READ})
        source_layout = {"slow_test.py": "import sys\nsys.path.insert(0, 'src')\n" + TEST_SOURCE
                         + "\ndef unused():\n    from lib.cfg import f\n",
                         "src/lib/__init__.py": "", "src/lib/cfg.py": READ}
        literal = {"slow_test.py": TEST_SOURCE + "\nimportlib_name = lambda: __import__('cfg')\n", "cfg.py": READ}
        for label, files in (("direct", direct), ("through", through), ("package", package), ("init", init),
                             ("cycle", cycle), ("src", source_layout), ("__import__", literal)):
            with self.subTest(label):
                self.case(files)
                self.tracks()

    def test_named_scripts_modules_conftest_and_tools(self):
        for label, files, body, command in (
                ("script by name", {"tools/go.py": READ}, 'run(["python3", f"{root}/tools/go.py"])', COMMAND),
                ("module by name", {"tools/go.py": READ}, 'run(["python3", "-m", "tools.go"])', COMMAND),
                ("conftest", {"conftest.py": READ}, "", COMMAND),
                ("command script", {"tools/go.py": READ}, "", [*COMMAND, "-k", "app", "-k", "tools/go.py"]),
                ("command script dotted", {"tools/go.py": READ}, "", [*COMMAND, "-k", "app", "-k", "tools.go"])):
            with self.subTest(label):
                self.case(files, body)
                self.tracks(command)
        with self.subTest("package.json"):  # an npm command reaches it, and a mention there cannot be followed
            self.case({"package.json": '{"scripts": {"t": "cat .harness/x.json"}}'})
            command = [*COMMAND, "-k", "app", "-k", "npm"]
            self.passed(command)
            self.ran("package.json is neither Python nor JavaScript and mentions .harness", command=command)

    def test_package_manager_and_make_in_the_command(self):
        for tool, name in (("npm", "package.json"), ("make", "Makefile")):
            with self.subTest(tool):
                self.case({name: '{"t": "go .harness/x.json"}'})
                stub = self.parent / "bin" / tool
                self.write(str(stub), "#!/bin/sh\n").chmod(0o755)
                self.passed([str(stub)])
                self.ran("is neither Python nor JavaScript", command=[str(stub)])

    def test_javascript_and_typescript_imports(self):
        read = 'import { readFileSync } from "node:fs";\nexport const x = readFileSync(".harness/x.json", "utf8");\n'
        for label, files in (
                ("in the test", {"x.test.ts": read}),
                ("relative", {"x.test.ts": 'import { x } from "./lib/uses";\n', "lib/uses.ts": read}),
                ("folder index", {"x.test.ts": 'import "./lib";\n', "lib/index.tsx": read}),
                (".js means .ts", {"x.test.ts": 'import { x } from "./uses.js";\n', "uses.ts": read}),
                ("through", {"x.test.ts": 'export * from "./a";\n', "a.ts": 'const b = require("./b");\n',
                             "b.js": read}),
                ("import()", {"x.test.ts": 'const a = await import("./a.mjs");\n', "a.mjs": read}),
                ("alias", {"x.test.ts": 'import {\n  x, // it\'s here\n} from "@/lib/uses";\n',
                           "src/lib/uses.ts": read}),
                ("workspace", {"x.test.ts": 'import x from "@acme/util";\n',
                               "package.json": '{"devDependencies": {"@acme/util": "*"}}',
                               "packages/u/package.json": '{"name": "@acme/util"}',
                               "packages/u/src/main.ts": read}),
                ("dependency beside a file", {"x.test.ts": 'import "zod";\nimport "fs/promises";\nimport "./a";\n',
                                              "package.json": '{"dependencies": {"zod": "^3"}}', "a.ts": read}),
                ("config", {"x.test.ts": "", "vitest.config.ts": read})):
            with self.subTest(label):
                self.case(files, test_file="x.test.ts")
                self.tracks()

    def test_mention_in_a_file_that_is_not_used_does_not_matter(self):
        self.case({"unused.py": 'x = ".harness" + "/"\n', "unused.sh": "cat .harness/$X\n",
                   "notes.md": ".harness/x.json\n"}, 'open("notes.md")\nopen(".harness/x.json")')
        self.tracks()


class CannotTell(HarnessFiles):
    """M41-AC3"""

    def test_real_command_line(self):
        def build_a_path():
            self.case({}, 'open(".harness/" + n)')
            self.assertEqual(self.run_test()[0], 0)

        self.real_command_line({}, 'open(".harness/x.json")', "builds the path while running", build_a_path)

    def test_a_named_script_under_harness_is_never_trusted(self):
        """Nothing listed mentions .harness: only the command names the script."""
        self.case({})
        self.write(".harness/run.sh", "cat .harness/data\n")
        self.passed(["sh", ".harness/run.sh"])
        self.ran(".harness/run.sh is a script under .harness/", command=["sh", ".harness/run.sh"])

    def test_relative_imports_that_are_all_there_are_reused(self):
        package = {"slow_test.py": "import pkg.uses\n" + TEST_SOURCE, "pkg/__init__.py": "name = 1\n",
                   "pkg/uses.py": "from . import name\nfrom .ns import mod\ndef helper(page):\n    pass\n",
                   "pkg/ns/mod.py": READ}
        script = {"x.test.ts": 'import d from "./data";\nimport h from "./.harness/x.json";\n', "data.json": "{}\n"}
        for files, test_file in ((package, "slow_test.py"), (script, "x.test.ts")):
            with self.subTest(test_file):
                self.case(files, test_file=test_file)
                self.write("elsewhere.txt", "see .harness/x\n")
                self.added.append("elsewhere.txt")
                self.tracks()

    def both_places(self, body, reason):
        """The same code in the slow test and in a file it imports."""
        source = "def unused(self, root, n):\n" + textwrap.indent(body, "    ") + "\n"
        for name, files, inline in (("slow_test.py", {}, body), ("uses.py", dict(IMPORTS, **{"uses.py": source}), "")):
            with self.subTest(f"{name}: {body}"):
                self.case(files, inline)
                self.passed()
                self.ran(f"cannot tell which .harness/ files are used: {name} {reason}")

    def test_path_built_while_running(self):
        for body in (
                'root / ".harness" / n', 'os.path.join(".harness", n)', 'open(".harness/" + n)',
                'open(f".harness/{n}")', 'open(".harness/%s" % n)', 'open(".harness/{}".format(n))',
                'open(".harness/x-%s.json" % n)', 'open(".harness/tasks" + n)', 'open(".harness/tasks/" f"{n}")',
                'open(f"{root}/.harness/tasks/{n}")', 'open(root + "/.harness/tasks" + n)',
                'os.path.join(root, ".harness/tasks", n)', 'root.joinpath(".harness/tasks", n)',
                '"/".join([".harness/tasks", n])', 'Path(".harness/tasks") / n', '(root / ".harness/tasks") / n',
                'Path(".harness/x.json").parent', 'Path(".harness/x.json").with_name(n)',
                'os.path.dirname(".harness/x.json")', 'open(".harness/../x")', 'open("cd .harness && ls")',
                'D = ".harness/tasks"\nD + "/" + n', 'D = ".harness/tasks"\nPath(D) / n',
                'D = ".harness/tasks"\nf"{D}/x"', 'D = root / ".harness/tasks"\nD.joinpath(n)',
                'self.d = ".harness/tasks"\nos.path.join(self.d, n)', 'D = ".harness/tasks"\nE = D\nE += n',
                'Path(".harness/tasks", n)', 'PurePath(".harness/tasks", n)', 'pathlib.PosixPath(".harness/tasks", n)',
                'PurePosixPath(root, ".harness/tasks", n)', 'D = ".harness/tasks"\nPath(D, n)'):
            self.both_places(body, "builds the path while running")

    def test_wildcard(self):
        for body in (
                'open(".harness/*.json")', 'open(".harness/tasks/x?.md")', 'open(".harness/x[0]")',
                'open(".harness/{a,b}")', 'run("cat .harness/$NAME")', 'Path(".harness/tasks").glob(n)',
                'D = ".harness/tasks"\nPath(D).rglob(n)', 'fnmatch.fnmatch(n, ".harness/tasks")'):
            self.both_places(body, "uses a wildcard")

    def test_variable_from_another_file(self):
        for body, reason in (("from conf import D\ndef f(n):\n    return D + n\n", "builds the path"),
                             ("from conf import D as E\ndef f(n):\n    return E / n\n", "builds the path"),
                             ("import conf\ndef f(n):\n    return conf.D + n\n", "builds the path"),
                             ("from conf import *\ndef f(n):\n    return D.glob(n)\n", "uses a wildcard")):
            with self.subTest(body):
                self.case(dict(IMPORTS, **{"uses.py": body, "conf.py": 'D = ".harness/tasks"\n'}))
                self.passed()
                self.ran(f"uses.py {reason}")

    def test_complete_names_are_reused(self):
        for body in (
                'open(root / ".harness/x.json")', 'Path(".harness/x.json").read_text()', 'Path(root, ".harness/x.json")',
                'os.path.join(root, ".harness/x.json")', 'root.joinpath(".harness/x.json").resolve()',
                'open(root + "/.harness/x.json")', 'open(f"{root}/.harness/x.json")',
                'open("{}/.harness/x.json".format(root))', 'open("%s/.harness/x.json" % root)',
                'run("cat .harness/x.json | head")', 'open(b".harness/x.json")',
                'data = open(".harness/x.json").read()\ndata + n',
                'D = ".harness/x.json"\nopen(D).read() + n\nPath(D).read_text() + n',
                'open(".harness/x.json")\ndef inner():\n    """Not .harness/ + n."""\n# .harness/ + n'):
            with self.subTest(body):
                self.case({}, body)
                self.tracks()

    def test_complete_names_in_javascript_are_reused(self):
        for line in (
                'readFileSync(".harness/x.json", "utf8");', 'path.join(root, ".harness/x.json");',
                'path.resolve(".harness/x.json");', 'readFileSync(`${root}/.harness/x.json`);',
                'const data = readFileSync(".harness/x.json");\ndata + n;', '// see .harness/x.json'):
            with self.subTest(line):
                self.case({"x.test.ts": line + "\n"}, test_file="x.test.ts")
                self.tracks()

    def test_javascript_built_paths(self):
        builds, wild = "builds the path while running", "uses a wildcard"
        for line, reason in (
                ('open(".harness/" + n);', builds), ('open(`.harness/${n}`);', builds),
                ('open(`.harness/tasks/${n}`);', builds), ('open(".harness/tasks" + n);', builds),
                ('path.join(".harness", n);', builds), ('path.join(root, ".harness/tasks", n);', builds),
                ('path.resolve(".harness/tasks", n);', builds), ('path.join(".harness/tasks") + n;', builds),
                ('path.dirname(".harness/x.json");', builds), ('open(".harness/../x");', builds),
                ('// don\'t worry\nopen(".harness/tasks" + n);', builds),
                ('const D = ".harness/tasks";\nD + "/" + n;', builds),
                ('const D = ".harness/tasks";\n`${D}/x`;', builds),
                ('const D = path.join(root, ".harness/tasks");\npath.join(D, n);', builds),
                ('const c = { dir: ".harness/tasks" };\nc.dir + n;', builds),
                ('open(".harness/*.json");', wild), ('glob(".harness/tasks");', wild),
                ('const D = ".harness/tasks";\nglobSync(D);', wild)):
            for name, files in (("x.test.ts", {"x.test.ts": line + "\n"}),
                                ("uses.ts", {"x.test.ts": 'import "./uses";\n', "uses.ts": line + "\n"})):
                with self.subTest(f"{name}: {line}"):
                    self.case(files, test_file="x.test.ts")
                    self.passed()
                    self.ran(f"{name} {reason}")
        self.case({"x.test.ts": 'import { D as E } from "./conf";\nE + n;\n',
                   "conf.ts": 'export const D = ".harness/tasks";\n'}, test_file="x.test.ts")
        self.passed()
        self.ran(f"x.test.ts {builds}")

    def test_code_that_cannot_be_followed(self):
        def python(line):
            return dict(IMPORTS, **{"uses.py": f"def f(n):\n    {line}\n"}), "slow_test.py"

        def script(line):
            return {"x.test.ts": line + "\n"}, "x.test.ts"

        def named(files, name):
            return dict(files, **{"slow_test.py": TEST_SOURCE + f"\nNAMED = {name!r}\n"}), "slow_test.py"

        computed, browser = "imports by a computed name", "drives a browser"
        other = "is in a language whose imports are not followed"
        for (files, test_file), reason in (
                (python("import_module(n)"), f"uses.py {computed}"),
                (python("importlib.import_module(f'x.{n}')"), f"uses.py {computed}"),
                (python("__import__(n)"), f"uses.py {computed}"),
                (python("from playwright.sync_api import Page"), f"uses.py {browser}"),
                (python("import selenium"), f"uses.py {browser}"),
                (python("def test_a(page): pass"), f"uses.py {browser}"),
                (python("async def test_a(self, browser): pass"), f"uses.py {browser}"),
                (python("def test_a(*, context): pass"), f"uses.py {browser}"),
                (python("def test_a(driver): pass"), f"uses.py {browser}"),
                (python("@pytest.fixture\n    def logged_in(page): pass"), f"uses.py {browser}"),
                (python("from .generated import VALUE"), "uses.py imports .generated, which cannot be followed"),
                (python("from . import a\n    from ..gen.deep import b"), "uses.py imports ..gen.deep, which cannot"),
                (script('import x from "./generated";'), "x.test.ts imports ./generated, which cannot be followed"),
                (script('require("../gen/client.js");'), "x.test.ts imports ../gen/client.js, which cannot"),
                (script("require(n);"), f"x.test.ts {computed}"),
                (script("await import(`./x/${n}`);"), f"x.test.ts {computed}"),
                (script('import.meta.glob("./x/*.ts");'), f"x.test.ts {computed}"),
                (script('import { test } from "@playwright/test";'), f"x.test.ts {browser}"),
                (script('const p = require("puppeteer");'), f"x.test.ts {browser}"),
                (script('cy.visit("/");'), f"x.test.ts {browser}"),
                (script('import x from "@/nowhere";'), "x.test.ts imports @/nowhere, which cannot be followed"),
                (script('import x from "left-pad";'), "x.test.ts imports left-pad, which cannot be followed"),
                (({"x.test.ts": 'import "w";\n', "package.json": '{"dependencies": {"w": "file:../w"}}'},
                  "x.test.ts"), "x.test.ts imports w, which cannot be followed"),
                (named({"broken.py": "def (\n"}, "broken.py"), "broken.py does not parse"),
                (({"t.go": "package t\n"}, "t.go"), f"t.go {other}"),
                (({"t.sh": "true\n"}, "t.sh"), f"t.sh {other}")):
            with self.subTest(reason=reason, files=files):
                self.case(files, test_file=test_file)
                self.passed()
                self.reused()  # nothing in the project mentions .harness
                self.write("elsewhere.txt", "see .harness/x\n")
                self.added.append("elsewhere.txt")
                self.passed()
                self.ran(f"cannot tell which .harness/ files are used: {reason}")
                (self.proj / "elsewhere.txt").unlink()
                self.write(".gitignore", "__pycache__/\n*.ignored\n.harness/\n")
                self.passed()
                self.reused()  # .gitignore does not count as a mention

    ODD = "uses a .harness/ path in a way that is not recognised"

    def other_changed(self):
        """After a saved pass, the file the code reaches changes."""
        self.write(".harness/other.md", "one\n")
        self.passed()
        self.write(".harness/other.md", "two\n")
        self.ran("cannot tell which .harness/ files are used")

    def test_paths_that_leave_a_container_a_call_or_the_folder(self):
        """M41 review F1, cases 1 to 6."""
        for body in (
                "FILES = ['.harness/tasks/a.md']\nfor f in FILES:\n    Path(f).parent.parent / 'other.md'",
                "F = {'a': '.harness/tasks/a.md'}\nPath(F['a']).parent.parent / 'other.md'",
                "def p(): return '.harness/tasks/a.md'\nPath(p()).parent.parent / 'other.md'",
                "def f(x):\n    Path(x).parent.parent / 'other.md'\nf('.harness/tasks/a.md')",
                "os.chdir('.harness/tasks')\nopen('../other.md')",
                "subprocess.run(['cat', '../other.md'], cwd='.harness/tasks')"):
            self.both_places(body, self.ODD)
            if body.startswith(("FILES", "os.chdir")):
                with self.subTest(f"other.md edited: {body}"):
                    self.other_changed()

    def test_default_export_is_not_followed_blindly(self):
        """M41 review F1, case 7."""
        self.case({"x.test.ts": 'import p from "./conf";\npath.join(path.dirname(p), "..", "other.md");\n',
                   "conf.ts": "export default '.harness/tasks/a.md';\n"}, test_file="x.test.ts")
        self.passed()
        self.ran(f"cannot tell which .harness/ files are used: conf.ts {self.ODD}")
        self.other_changed()

    def test_uses_that_are_not_recognised(self):
        path = "'.harness/tasks/a.md'"
        for body in (
                f"x = [{path}]", f"x = ({path}, n)", f"x = {{{path}}}", f"x = {{n: {path}}}", f"x = {{{path}: n}}",
                f"def p():\n    return {path}", f"def p():\n    yield {path}", f"x = lambda: {path}",
                f"run(n, cwd={path})", f"os.chdir({path})", f"climb({path})", f"n.parametrize('a', {path})",
                f"n[{path}] = 1", f"n[0] = {path}", f"a, b = {path}", f"for c in {path}:\n    pass",
                f"[c for c in {path}]", f"run(*{path})", f"x = {path} * 2", f"os.walk({path})",
                f"Path({path}).iterdir()", f"x = Path({path}).name", f"n.exists(cwd={path})", f"n.check({path})",
                f"D = {path}\nx = [D]", f"D = {path}\ndef p():\n    return D", f"D = {path}\nclimb(D)",
                f"D = {path}\nrun(n, cwd=D)", f"climb(x := {path})",
                f"def open(p): pass\nopen({path})", f"from lib import climb as open\nopen({path})",
                f"class Path: pass\nPath({path}).read_text()", f"def read_text(p): pass\nPath({path}).read_text()",
                'run("cd .harness/tasks && cat ../other.md")', 'run("python3 tool.py .harness/tasks/a.md")',
                'run("cat .harness/tasks/a.md & python3 tool.py .harness/tasks/a.md")',
                'run("cat $(python3 tool.py .harness/tasks/a.md)")', 'run(["python3", ".harness/tasks/a.md"])',
                'cmd = "cat .harness/tasks/a.md"',
                'shlex.split("cat .harness/tasks/a.md")', 'x = ["cat", ".harness/tasks/a.md"]',
                'def cat(c): pass\ncat("cat .harness/tasks/a.md")'):
            self.both_places(body, self.ODD)

    def test_command_that_changes_folder_is_not_recognised(self):
        for command in (["sh", "-c", "cd .harness/tasks && cat ../other.md"], ["env", "-C", ".harness/tasks"],
                        ["make", "-C.harness/tasks"], ["go", "--directory=.harness/tasks"],
                        ["go", "--cwd", ".harness/tasks"], ["go", "--prefix=.harness/tasks"],
                        ["go", "--rootdir", ".harness/tasks"], ["sh", "-c", "pushd x"]):
            with self.subTest(command):
                self.case({})
                self.passed(command)
                self.ran(f"the command {self.ODD}", command=command)

    def test_javascript_uses_that_are_not_recognised(self):
        path = '".harness/tasks/a.md"'
        held = f"const D = {path};\n"
        for line in (
                f"export default {path};", held + "export default D;", held + "export { D };",
                f"module.exports = {path};", held + "module.exports = D;", held + "module.exports.d = D;",
                f"const c = {{ a: {path} }};", f"const c = [{path}];", held + "const c = [D];",
                held + "const c = { D };", f"function p() {{ return {path}; }}", held + "function p() { return D; }",
                f"const p = () => {path};", held + "const p = () => D;", f"const c = n ? {path} : n;",
                held + "const c = n ? D : n;", f"climb({path});", held + "climb(D);", f"run(n, {{ cwd: {path} }});",
                held + "run(n, { cwd: D });", f"process.chdir({path});", held + "process.chdir(D);",
                f"path.join({path}).toString();", f"const c = {path}\n  .padEnd(9);",
                f"function readFileSync(p) {{}}\nreadFileSync({path});", 'run("cd .harness/tasks && cat ../a");',
                'run("python3 tool.py .harness/tasks/a.md");', 'spawnSync("cat", [".harness/tasks/a.md"]);',
                'const c = `run ${root}/.harness/tasks/a.md`;', held + "climb(`${D}`);",
                held + "run(`cat ${D}`);"):
            for name, files in (("x.test.ts", {"x.test.ts": line + "\n"}),
                                ("uses.ts", {"x.test.ts": 'import "./uses";\n', "uses.ts": line + "\n"})):
                with self.subTest(f"{name}: {line}"):
                    self.case(files, test_file="x.test.ts")
                    self.passed()
                    self.ran(f"{name} {self.ODD}")

    def test_ways_round_the_recognised_uses(self):
        """M41-C2: a name as a string, a path read back off the file, a second program, a rebound name."""
        path = "'.harness/tasks/a.md'"
        held = f"D = {path}\n"
        python = [held + body for body in (
            "globals()['D']", "locals().get('D')", "getattr(n, 'D')", "eval('str(D)')", "exec('x = D')",
            "open(D).name", "Path(D).open().name", "with open(D) as f:\n    f.name", "f = open(D)\nf.buffer.name")]
        python += [f"run('cat .harness/tasks/a.md | {rest}')" for rest in ("xargs python3 climb.py", "sh")]
        python += [f"open = climb\nopen({path})", f"os.path.exists = climb\nos.path.exists({path})",
                   f"def f(open):\n    open({path})"]
        js = f'const D = "{path[1:-1]}";\n'
        script = [js + line for line in (
            'eval("D");', 'conf["D"];', "createReadStream(D).path;", "const s = fs.createReadStream(D);\ns.path;")]
        script += [f"createReadStream({path}, o).path;", f"fs.readFileSync = climb;\nfs.readFileSync({path});",
                   f"function f(readFileSync) {{\n  readFileSync({path});\n}}",
                   f"const f = (n, existsSync) => {{\n  existsSync({path});\n}};"]
        for body in python:
            with self.subTest(body):
                self.case({}, body)
                self.passed()
                self.ran(f"cannot tell which .harness/ files are used: slow_test.py {self.ODD}")
        for text in script:
            with self.subTest(text):
                self.case({"x.test.ts": text + "\n"}, test_file="x.test.ts")
                self.passed()
                self.ran(f"cannot tell which .harness/ files are used: x.test.ts {self.ODD}")

    def test_recognised_uses_are_reused(self):
        for body in (
                'D = ".harness/x.json"\nPath(D).exists()', 'D = ".harness/x.json"\nwith open(D) as f:\n    f.read()',
                'run(["cat", ".harness/x.json"])', 'run("cat .harness/x.json && grep a app.py")',
                'if n == ".harness/x.json":\n    pass',
                'D = ".harness/x.json"\nwith open(D) as f:\n    json.load(f)'):
            with self.subTest(body):
                self.case({}, body)
                self.tracks()
        for text in (
                'const D: string = ".harness/x.json";\nreadFileSync(D);',
                'export const D = ".harness/x.json"\nif (n === D) {}\nfs.existsSync(`${D}`)',
                '/* .harness/x.json */\nconst a = `${n} and\n`; // .harness/x.json',
                'import d from "./.harness/x.json";\nrun("cat .harness/x.json");\n".harness/x.json";'):
            with self.subTest(text):
                self.case({"x.test.ts": text + "\n"}, test_file="x.test.ts")
                self.tracks()

    def test_other_files_that_mention_harness(self):
        for name in ("go.sh", "data.json"):
            with self.subTest(name):
                self.case({name: "cat .harness/x\n"}, f'run("{name}")')
                self.passed()
                self.ran(f"{name} is neither Python nor JavaScript and mentions .harness")
        self.case({}, 'run(".harness/go.py")')
        self.write(".harness/go.py", "pass\n")
        self.passed()
        self.ran(".harness/go.py is a script under .harness/")


class SlowList(Base):
    """M40-AC5"""

    def listing(self):
        r = self.cli("list")
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def test_nothing_measured(self):
        self.assertEqual(self.listing(), ["No test file has a recorded time yet."])
        self.assert_run("no recorded time")

    def test_every_role_records_time_and_command(self):
        for role in ("worker", "verifier", "reviewer"):
            shutil.rmtree(self.proj / ".harness", ignore_errors=True)
            status, out = self.run_test(role=role)
            self.assertEqual(status, 0, out)
            self.assertEqual(self.listing(), [f"slow 75.0s slow_test.py {shlex.join(COMMAND)}"])

    def test_line_is_60_seconds_and_last_time_decides(self):
        for seconds, label, shown in ((60.0, "slow", "60.0"), (59.9, "quick", "59.9"),
                                      (75.0, "slow", "75.0"), (59.96, "quick", "59.9")):
            status, out = self.run_test(seconds=seconds)
            self.assertEqual(status, 0, out)
            self.assertEqual(self.listing(), [f"{label} {shown}s slow_test.py {shlex.join(COMMAND)}"])
            if label == "slow":
                self.assert_reuse()
            else:
                self.assertIn("under 1 minute", out)
                self.assert_run("under 1 minute")

    def test_quick_time_blocks_reuse_of_an_intact_record(self):
        self.run_test()
        time_file = self.saved(".time.json")
        data = json.loads(time_file.read_text())
        time_file.write_text(json.dumps({**data, "seconds": 59.9}))
        self.assert_run("under 1 minute")
        time_file.unlink()
        self.assert_run("no recorded time")

    def test_failed_run_keeps_the_time_and_damaged_file_is_skipped(self):
        self.run_test()
        self.run_test(seconds=2.0, do="fail")
        self.assertEqual(self.listing(), [f"slow 75.0s slow_test.py {shlex.join(COMMAND)}"])
        self.write("b_test.py", TEST_SOURCE)
        command = [sys.executable, "b_test.py"]
        self.run_test(seconds=3.0, test_file="b_test.py", command=command)
        self.assertEqual(len(self.listing()), 2)
        broken = next(p for p in (self.proj / ".harness/evidence/slow-tests").glob("*.time.json")
                      if p.name.startswith("b_test"))
        broken.write_text("{")
        r = self.cli("list")
        self.assertEqual(r.stdout.splitlines(), [f"slow 75.0s slow_test.py {shlex.join(COMMAND)}"])
        self.assertIn("warning", r.stderr)
        self.assert_run("time file is damaged", test_file="b_test.py", command=command)


def suite(cases, **attrs):
    return f"<testsuite{xml_attrs(attrs)}>{''.join(cases)}</testsuite>"


def case(inner="", **attrs):
    return f"<testcase{xml_attrs(attrs)}>{inner}</testcase>"


def xml_attrs(attrs):
    return "".join(f" {key}={quoteattr(str(value))}" for key, value in attrs.items())


class Times(Base):
    """M43-AC5, script part: `times` takes each test file's time from a JUnit XML report."""

    def report(self, *suites, **attrs):
        self.write("report.ignored", f"<testsuites{xml_attrs(attrs)}>{''.join(suites)}</testsuites>")
        return "report.ignored"

    def listing(self):
        r = self.cli("list")
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return r.stdout.splitlines()

    def times(self, *suites, extra=()):
        return self.inside(["times", "--junit", self.report(*suites), *extra])

    def files(self, *names):
        for name in names:
            self.write(name, "\n")

    def recorded(self):
        found = (self.proj / ".harness/evidence/slow-tests").glob("*.time.json")
        return {data["test_file"]: data["seconds"] for data in (json.loads(p.read_text()) for p in found)}

    def saved_files(self):
        folder = self.proj / ".harness/evidence/slow-tests"
        return {p.name: p.read_bytes() for p in folder.glob("*")}

    def assert_times(self, expected, *suites, extra=()):
        status, out = self.times(*suites, extra=extra)
        self.assertEqual(status, 0, out)
        self.assertEqual(self.recorded(), expected)
        return out

    def test_command_line_records_slow_and_quick_without_a_pass(self):
        self.files("b_test.py")
        self.report(suite([case(file="slow_test.py", time=60)], time=60),
                    suite([case(file="b_test.py", time=59.9)], time=59.9))
        r = self.cli("times", "--junit", "report.ignored")
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        self.assertEqual(r.stdout, "slow-tests: times recorded for 2 test files\n")
        self.assertEqual(self.listing(), ["quick 59.9s b_test.py", "slow 60.0s slow_test.py"])
        self.assertEqual({Path(name).suffixes[-2] for name in self.saved_files()}, {".time"})
        self.assert_run("no saved pass")

    def test_earlier_command_and_saved_pass_are_kept(self):
        self.run_test()
        before = self.saved_files()
        self.assert_times({"slow_test.py": 90.0}, suite([case(file="slow_test.py", time=90)], time=90))
        self.assertEqual(self.listing(), [f"slow 90.0s slow_test.py {shlex.join(COMMAND)}"])
        after = self.saved_files()
        self.assertEqual(set(after), set(before))
        changed = [name for name in after if after[name] != before[name]]
        self.assertEqual(changed, [self.saved(".time.json").name])

    def test_damaged_old_time_file_is_replaced(self):
        self.run_test()
        for damaged in ("{", '{"command": "a b", "seconds": 1, "test_file": "slow_test.py"}'):
            self.saved(".time.json").write_text(damaged)
            self.assert_times({"slow_test.py": 70.0}, suite([case(file="slow_test.py", time=70)]))
            self.assertEqual(self.listing(), ["slow 70.0s slow_test.py"])

    def test_pytest_shape(self):
        self.files("tests/test_a.py", "tests/test_b.py")
        self.assert_times(
            {"tests/test_a.py": 70.0, "tests/test_b.py": 3.0},
            suite([case(classname="tests.test_a", name="x", time=30),
                   case(classname="tests.test_a.TestB.Inner", name="y", time=40),
                   case(classname="tests.test_b", name="z", time=3)], name="pytest", time=80))

    def test_vitest_shape(self):
        self.files("src/a.test.ts", "src/b.test.ts")
        self.assert_times(
            {"src/a.test.ts": 65.0, "src/b.test.ts": 2.0},
            suite([case(classname="src/a.test.ts", name="x", time=1)], name="src/a.test.ts", time=65),
            suite([case(classname="src/b.test.ts", name="y", time=2)], name="src/b.test.ts", time=2))

    def test_playwright_shape_in_a_subfolder(self):
        self.files("web/e2e/a.spec.ts")
        suites = [suite([case(classname="a.spec.ts", time=1)], name="e2e/a.spec.ts", time=seconds)
                  for seconds in (40, 25)]
        self.assert_times({"web/e2e/a.spec.ts": 65.0}, *suites, extra=("--folder", "web"))

    def test_nested_suites_are_not_counted_twice(self):
        self.files("a_test.py", "b_test.py")
        inner = suite([case(time=20), case(time=21)], file=self.proj / "a_test.py", time=41)
        outer = suite([inner, case(file="b_test.py", time=5)], file="a_test.py", time=46)
        self.assert_times({"a_test.py": 41.0, "b_test.py": 5.0}, outer)
        self.write("report.ignored", inner)
        self.assertEqual(self.inside(["times", "--junit", "report.ignored"])[0], 0)

    def test_bad_reports_change_nothing(self):
        self.files("b_test.py")
        self.run_test()
        before = self.saved_files()
        passing = suite([case(file="b_test.py", time=90)])
        bad = {
            "malformed": "<testsuites><testsuite>",
            "unknown encoding": '<?xml version="1.0" encoding="nope"?><testsuites/>',
            "non-JUnit": "<html/>",
            "failure": suite([case("<failure/>", file="b_test.py", time=90)]),
            "error": f"<testsuites>{passing}{suite([case('<error/>')])}</testsuites>",
            "failure count": f'<testsuites failures="1">{passing}</testsuites>',
            "error count": suite([case(file="b_test.py", time=90)], errors=2),
            "unreadable count": suite([case(file="b_test.py", time=90)], errors="x"),
        }
        for name, text in [("missing", None), *bad.items()]:
            with self.subTest(name):
                if text is not None:
                    self.write("bad.ignored", text)
                status, out = self.inside(["times", "--junit", "bad.ignored"])
                self.assertEqual(status, 2, out)
                self.assertEqual(len(out.splitlines()), 1, out)
                self.assertIn("no time changed", out)
                self.assertEqual(self.saved_files(), before)

    def test_unusable_files_are_left_out(self):
        outside = self.write("out_test.py", "\n", root=self.parent)
        names = ["good.py", "missing.py", "word.py", "negative.py", "infinite.py", "nan.py",
                 "skipped.py", "huge.py", "part.py"]
        self.files(*names)
        bad = {"missing.py": {}, "word.py": {"time": "x"}, "negative.py": {"time": -1},
               "infinite.py": {"time": "inf"}, "nan.py": {"time": "nan"}}
        out = self.assert_times(
            {"good.py": 5.0, "part.py": 2.0},
            suite([case(file="good.py", time=5)], time="x"),
            *(suite([case(file=name, **attrs)]) for name, attrs in bad.items()),
            suite([case("<skipped/>", file="skipped.py", time=0)], time=0),
            suite([case("<skipped/>", file="part.py", time=0), case(file="part.py", time=2)]),
            suite([case(file="huge.py", time="1e308"), case(file="huge.py", time="1e308")]),
            suite([case(file="../out_test.py", time=90), case(file=outside, time=90),
                   case(classname="x" * 5000, time=90)], time=270))
        self.assertEqual(out, "slow-tests: times recorded for 2 test files; 3 test cases matched no file\n")

    def test_nothing_could_be_timed(self):
        out = self.assert_times({}, suite([case(classname="no.such", time=90)]))
        self.assertEqual(out, "slow-tests: no test file could be timed; 1 test case matched no file\n")


class LargeScripts(unittest.TestCase):
    """FR94, FR95, AC40: fingerprinting time grows with the size of a script, not with its square."""

    CHILD = ("import json, importlib.util, sys\n"
             "from pathlib import Path\n"
             "spec = importlib.util.spec_from_file_location('slow_tests', sys.argv[1])\n"
             "mod = importlib.util.module_from_spec(spec)\n"
             "spec.loader.exec_module(mod)\n"
             "digest, doubt = mod.fingerprint(Path(sys.argv[2]).resolve(), 'x.test.ts', ['node', 'x.test.ts'])\n"
             "print(json.dumps([digest, doubt]))\n")

    def test_large_scripts_are_fingerprinted_quickly(self):
        shapes = {
            "100,000-character string": 'const s = "' + "a" * 100000 + '";\n',
            "30,000 blank lines": "const a = 1;\n" + "\n" * 30000,
        }
        for name, text in shapes.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                git(root, "init", "-q", "-b", "main")
                git(root, "config", "user.name", "T")
                git(root, "config", "user.email", "t@example.com")
                (root / "x.test.ts").write_text(text)
                git(root, "add", "-A")
                git(root, "commit", "-q", "-m", "c")
                try:
                    proc = subprocess.run([sys.executable, "-c", self.CHILD, str(SCRIPT), str(root)],
                                          capture_output=True, text=True, timeout=5)
                except subprocess.TimeoutExpired:
                    self.fail(f"fingerprinting a {name} took longer than 5 seconds")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                digest, doubt = json.loads(proc.stdout)
                self.assertRegex(digest, "^[0-9a-f]{64}$")
                self.assertIsNone(doubt)


if __name__ == "__main__":
    unittest.main()
