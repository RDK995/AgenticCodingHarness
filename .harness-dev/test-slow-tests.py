#!/usr/bin/env python3
"""Tests for scripts/slow-tests.py (M40): saving and reusing slow-test passes.
Run: python3 .harness-dev/test-slow-tests.py

No test sleeps for a minute: `run` is called in-process with the script's elapsed
clock patched, then `check` and `list` run as real subprocesses on what was saved.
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
import time
import unittest
from pathlib import Path
from unittest import mock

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
        for text in ('open(".harness/x")', 'Path(root) / ".harness"'):
            self.write("uses.py", text + "\n")
            self.run_test()
            self.assert_run("uses.py mentions .harness")
        self.write("uses.py", "self.harness = '.harness-dev/x'\n")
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
        self.assert_run("command mentions .harness", command=marked)
        self.write("t.md", "uses .harness/\n")
        self.run_test(test_file="t.md")
        self.assert_run("t.md mentions .harness", test_file="t.md")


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


if __name__ == "__main__":
    unittest.main()
