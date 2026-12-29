#!/usr/bin/env python3
"""Tests for the capped telemetry outbox (M35).

Run: python3 .harness-dev/test-telemetry-outbox.py
Every test runs against a temporary HOME; the real ~/.config/harness/telemetry is never touched.
The only network is the loopback fake Langfuse, or a loopback port with nothing listening.
"""
import fcntl
import importlib.util
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_fixtures as fx  # noqa: E402
import telemetry_outbox as box  # noqa: E402
from fake_langfuse import PUBLIC_KEY, SECRET_KEY, FakeLangfuse, Handler  # noqa: E402
from telemetry_records import observation_id  # noqa: E402


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, str(Path(__file__).resolve().parent / file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


send = load("telemetry_send_test", "test-telemetry-send.py")
loop_events = load("telemetry_loop_events_test", "test-telemetry-loop-events.py")

CAP_VARIABLE = "HARNESS_TELEMETRY_TEST_OUTBOX_CAP"
SAVED = ("HOME", CAP_VARIABLE, "HTTP_PROXY", "http_proxy", "ALL_PROXY", "HTTPS_PROXY")

# One writer: appends its records in small groups, starts senders as the hooks do, waits for its own senders.
WRITER = """
import sys, telemetry_outbox as box
name, total, group = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
senders = []
for start in range(0, total, group):
    box.append([{"id": "%s-%04d" % (name, i), "pad": "x" * 200} for i in range(start, min(start + group, total))])
    senders.append(box.ensure_sender())
for sender in senders:
    if sender:
        sender.wait()
"""


def event(i):
    return {"id": "e%05d" % i, "type": "trace-create", "body": {"n": i}}


def ids(numbers):
    return [event(i)["id"] for i in numbers]


def wait_for(condition, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.02)
    return False


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self.restore, {key: os.environ.get(key) for key in SAVED})
        for key in SAVED:
            os.environ.pop(key, None)
        os.environ["HOME"] = self.tmp.name
        self.dir = box.folder()
        self.procs = []
        self.addCleanup(self.reap)

    def restore(self, saved):
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def reap(self):
        for proc in self.procs:
            if proc.poll() is None:
                os.kill(proc.pid, signal.SIGKILL)
                proc.wait()

    def configure(self, host):
        box.ensure_folder()
        (self.dir / "config.json").write_text(json.dumps(
            {"enabled": True, "host": host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}))

    def server(self):
        server = FakeLangfuse()
        server.__enter__()
        self.addCleanup(server.__exit__)
        self.configure(server.host)
        return server

    def server_down(self):
        """Point the config at a loopback address where nothing listens."""
        down = FakeLangfuse()
        down.httpd.server_close()
        self.configure(down.host)

    def lower_cap(self, value):
        os.environ[CAP_VARIABLE] = str(value)

    def start(self):
        proc = box.ensure_sender()
        if proc:
            self.procs.append(proc)
        return proc

    def run_sender(self):
        proc = self.start()
        self.assertIsNotNone(proc)
        self.assertEqual(proc.wait(timeout=60), 0)

    def run_writers(self, count, total, group):
        """Run writers at once; returns once they and every sender they started have exited."""
        writers = [subprocess.Popen([sys.executable, "-c", WRITER, "w%d" % n, str(total), str(group)],
                                    cwd=str(ROOT / "scripts"), env=dict(os.environ)) for n in range(count)]
        self.procs += writers
        for writer in writers:
            self.assertEqual(writer.wait(timeout=120), 0)

    def segments(self):
        found = [p for p in self.dir.iterdir() if re.fullmatch(r"outbox-\d+\.jsonl", p.name)]
        return sorted(found, key=lambda p: int(re.search(r"\d+", p.name).group()))

    def waiting_files(self):
        """Every waiting file, oldest first, found without the code under test."""
        paths = [self.dir / "sending.jsonl"] + self.segments() + [self.dir / "outbox.jsonl"]
        return [path for path in paths if path.exists()]

    def waiting(self):
        return [json.loads(line)["id"] for path in self.waiting_files() for line in path.read_text().splitlines()]

    def waiting_bytes(self):
        return sum(path.stat().st_size for path in self.waiting_files())

    def dropped(self):
        return box.load_state().get("dropped", 0)

    def status(self):
        """The output lines of the status command, with no docker on PATH."""
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / "telemetry.py"), "status"],
                                env=dict(os.environ, PATH=self.tmp.name), capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout.splitlines()


class Cap(Base):
    def test_default_cap_is_1_gb(self):
        self.assertEqual(box.CAP, 1_000_000_000)
        self.assertEqual(box.cap(), 1_000_000_000)
        self.assertEqual(box.segment_size(), 4_000_000)

    def test_override(self):
        self.lower_cap(16_000)
        self.assertEqual((box.cap(), box.segment_size()), (16_000, 1_000))
        for bad in ("", "abc", "-5", "0", "1.5", "1e6", " "):
            self.lower_cap(bad)
            self.assertEqual(box.cap(), 1_000_000_000, repr(bad))

    def test_oldest_dropped_first_and_status_shows_the_number(self):
        self.lower_cap(16_000)
        total = 1000
        for start in range(0, total, 7):
            box.append([event(i) for i in range(start, min(start + 7, total))])
            self.assertLessEqual(self.waiting_bytes(), 16_000)
        waiting = self.waiting()
        self.assertEqual(waiting, ids(range(total - len(waiting), total)))
        self.assertGreater(self.waiting_bytes(), 14_000)  # no more than about a segment too many was dropped
        out = self.status()
        at = out.index("Records waiting: %d" % len(waiting))
        self.assertEqual(out[at + 1], "Records dropped: %d" % (total - len(waiting)))

    def test_one_append_larger_than_the_cap(self):
        self.lower_cap(16_000)
        box.append([event(i) for i in range(1000)])
        waiting = self.waiting()
        self.assertGreater(self.waiting_bytes(), 14_000)
        self.assertLessEqual(self.waiting_bytes(), 16_000)
        self.assertEqual(waiting, ids(range(1000 - len(waiting), 1000)))
        self.assertEqual(self.dropped(), 1000 - len(waiting))

    def test_record_larger_than_the_cap_is_dropped_and_counted(self):
        self.lower_cap(1_000)
        box.append([{"id": "big", "pad": "x" * 2_000}])
        self.assertEqual((self.waiting(), self.dropped()), ([], 1))
        box.append([event(1)])
        self.assertEqual((self.waiting(), self.dropped()), (ids([1]), 1))

    def test_blank_lines_are_not_counted_as_dropped(self):
        self.lower_cap(1_000)
        box.ensure_folder()
        (self.dir / "sending.jsonl").write_text('{"id":"a"}\n\n  \n{"id":"b"}\n' + " " * 1_000 + "\n")
        box.append([event(1)])
        self.assertEqual((self.waiting(), self.dropped()), (ids([1]), 2))

    def test_nothing_dropped_below_the_cap(self):
        box.append([event(i) for i in range(1000)])
        self.assertEqual(self.waiting(), ids(range(1000)))
        self.assertIn("Records dropped: 0", self.status())

    def test_dropped_count_survives_other_state_changes(self):
        box.ensure_folder()
        box.update_state(dropped=3, last_sent="then")
        self.lower_cap(1_000)
        box.append([event(i) for i in range(100)])
        self.assertEqual(self.dropped(), 3 + 100 - len(self.waiting()))
        self.assertEqual(box.load_state()["last_sent"], "then")

    def test_running_sender_trims_instead_of_the_append(self):
        self.server_down()
        self.lower_cap(16_000)
        box.append([event(i) for i in range(200)])
        before = self.dropped()
        held = box.lock_file("sender.lock")
        try:
            started = time.monotonic()
            box.append([event(i) for i in range(200, 1000)])
            self.assertLess(time.monotonic() - started, 1)  # never waits for sender.lock
            self.assertGreater(self.waiting_bytes(), 16_000)
            self.assertEqual(self.dropped(), before)
        finally:
            os.close(held)
        self.run_sender()
        waiting = self.waiting()
        self.assertLessEqual(self.waiting_bytes(), 16_000)
        self.assertEqual(waiting, ids(range(1000 - len(waiting), 1000)))
        self.assertEqual(self.dropped(), 1000 - len(waiting))

    def test_records_added_during_a_failing_delivery_are_trimmed_before_the_sender_exits(self):
        server = self.server()
        server.status, server.delay = 503, 1.5
        self.lower_cap(16_000)
        box.append([event(i) for i in range(100)])
        proc = self.start()
        self.assertTrue(server.arrived.wait(30))
        box.append([event(i) for i in range(100, 1000)])
        self.assertTrue((self.dir / "sending.jsonl").exists())  # never dropped while the sender holds it
        self.assertEqual(self.dropped(), 0)
        self.assertEqual(proc.wait(timeout=60), 0)
        waiting = self.waiting()
        self.assertLessEqual(self.waiting_bytes(), 16_000)
        self.assertEqual(waiting, ids(range(1000 - len(waiting), 1000)))
        self.assertEqual(self.dropped(), 1000 - len(waiting))


class Segments(Base):
    def test_append_splits_between_lines_with_private_modes(self):
        self.lower_cap(160_000)
        box.append([event(i) for i in range(1000)])
        self.assertGreater(len(self.segments()), 3)
        for path in self.waiting_files():
            for line in path.read_text().splitlines():
                json.loads(line)
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600, path)
        self.assertEqual(stat.S_IMODE(self.dir.stat().st_mode), 0o700)
        self.assertEqual(self.waiting(), ids(range(1000)))
        self.assertIn("Records waiting: 1000", self.status())

    def test_segment_numbers_sort_by_value(self):
        self.lower_cap(160_000)
        box.ensure_folder()
        for number, i in ((9, 0), (99999999, 1), (100000000, 2)):
            (self.dir / ("outbox-%08d.jsonl" % number)).write_text(json.dumps(event(i)) + "\n")
        box.append([event(i) for i in range(3, 400)])
        self.assertEqual(self.waiting(), ids(range(400)))
        server = self.server()
        self.run_sender()
        self.assertEqual(server.ids(), ids(range(400)))

    def test_partial_line_at_the_end_of_a_full_file(self):
        self.lower_cap(16_000)
        box.ensure_folder()
        (self.dir / "outbox.jsonl").write_text('{"id":"cut' + "x" * 1_000)
        box.append([event(1)])
        self.assertEqual(json.loads((self.dir / "outbox.jsonl").read_text()), event(1))
        self.assertEqual(len(self.segments()), 1)

    def test_short_write_raises_and_leaves_no_partial_line(self):
        box.append([event(1)])
        real = os.write
        with mock.patch.object(box.os, "write", lambda fd, data: real(fd, data[:5])):
            with self.assertRaises(OSError):
                box.append([event(2)])
        box.append([event(3)])
        self.assertEqual(self.waiting(), ids([1, 3]))

    def test_ensure_sender_sees_a_segment_alone(self):
        server = self.server()
        box.ensure_folder()
        (self.dir / "outbox-00000001.jsonl").write_text(json.dumps(event(1)) + "\n")
        self.run_sender()
        self.assertEqual(server.ids(), ids([1]))
        self.assertIsNone(self.start())

    def test_backlog_of_several_segments_is_delivered_in_order(self):
        self.server_down()
        self.lower_cap(160_000)
        for start in range(0, 1000, 100):
            box.append([event(i) for i in range(start, start + 100)])
            self.run_sender()
        self.assertGreater(len(self.segments()), 3)
        self.assertEqual(self.waiting(), ids(range(1000)))
        server = self.server()
        self.run_sender()
        self.assertEqual(server.ids(), ids(range(1000)))
        self.assertEqual((self.waiting_files(), self.dropped()), ([], 0))

    def test_sender_killed_mid_backlog_then_restarted(self):
        server = self.server()
        self.lower_cap(160_000)
        box.append([event(i) for i in range(1000)])
        server.delay = 0.05
        proc = self.start()
        self.assertTrue(wait_for(lambda: len(server.ids()) >= 300))
        os.kill(proc.pid, signal.SIGKILL)
        proc.wait()
        self.assertGreater(len(self.segments()), 0)
        box.append([event(1000)])
        self.run_sender()
        # The batch in flight at the kill may arrive twice, with the same ids: Langfuse keeps one.
        self.assertEqual(sorted(set(server.ids())), ids(range(1001)))
        self.assertLessEqual(len(server.ids()), 1001 + 100)
        self.assertEqual(list(dict.fromkeys(server.ids())), ids(range(1001)))
        self.assertEqual((self.waiting_files(), self.dropped()), ([], 0))


class ManyProcesses(Base):
    WRITERS, TOTAL, GROUP = 6, 150, 3

    def by_writer(self, found):
        return {"w%d" % n: [i for i in found if i.startswith("w%d-" % n)] for n in range(self.WRITERS)}

    def test_appending_past_the_cap_while_senders_fail(self):
        self.server_down()
        self.lower_cap(40_000)
        self.run_writers(self.WRITERS, self.TOTAL, self.GROUP)
        waiting = self.waiting()
        self.assertLessEqual(self.waiting_bytes(), 40_000)
        self.assertGreater(self.waiting_bytes(), 35_000)
        self.assertEqual(self.dropped() + len(waiting), self.WRITERS * self.TOTAL)
        for name, kept in self.by_writer(waiting).items():  # the newest of each writer, in order, no gap
            self.assertEqual(kept, ["%s-%04d" % (name, i) for i in range(self.TOTAL - len(kept), self.TOTAL)])
        self.assertIn("Records dropped: %d" % self.dropped(), self.status())

    def test_no_dropped_count_is_lost_when_processes_update_the_state_at_once(self):
        code = ("import telemetry_outbox as box\n"
                "for i in range(100): box.update_state(add_dropped=2, last_sent='now')\n")
        procs = [subprocess.Popen([sys.executable, "-c", code], cwd=str(ROOT / "scripts"), env=dict(os.environ))
                 for _ in range(self.WRITERS)]
        self.procs += procs
        for proc in procs:
            self.assertEqual(proc.wait(timeout=60), 0)
        self.assertEqual(self.dropped(), self.WRITERS * 100 * 2)

    def test_appending_while_the_server_is_up(self):
        server = self.server()
        self.lower_cap(640_000)  # far more than is written, but small segments
        self.run_writers(self.WRITERS, self.TOTAL, self.GROUP)
        self.assertEqual((self.waiting_files(), self.dropped()), ([], 0))  # nothing stranded
        for name, sent in self.by_writer(server.ids()).items():
            self.assertEqual(sent, ["%s-%04d" % (name, i) for i in range(self.TOTAL)])


def warning(host):
    return ("Harness telemetry is waiting: Langfuse at %s is not taking records right now, so they are kept on "
            "this computer and sent when it is back. Your work is not affected." % host)


class HookBase(send.Base):
    """Hooks run by their registered commands, HOME a temporary directory."""

    def setUp(self):
        super().setUp()
        self.outputs = []
        self.addCleanup(self.stop_senders)

    def stop_senders(self):
        for line in self.sender_processes():  # only those carrying this test's HOME
            try:
                os.kill(int(line.split()[0]), signal.SIGKILL)
            except ProcessLookupError:
                pass

    def configure(self, host):
        self.dir.mkdir(parents=True, exist_ok=True)
        self.dir.chmod(0o700)
        (self.dir / "config.json").write_text(json.dumps(
            {"enabled": True, "host": host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}))

    def down_host(self):
        down = FakeLangfuse()
        down.httpd.server_close()  # nothing listens there now
        self.configure(down.host)
        return down.host

    def come_back(self, host):
        server = FakeLangfuse()
        server.httpd.server_close()
        server.httpd = ThreadingHTTPServer(("127.0.0.1", int(host.rsplit(":", 1)[1])), Handler)
        server.httpd.daemon_threads = True
        server.httpd.fake = server
        server.host = host
        server.thread = threading.Thread(target=server.httpd.serve_forever, daemon=True)
        server.__enter__()
        self.addCleanup(server.__exit__)
        return server

    def hook(self, event, main, root=ROOT, env=None, **extra):
        """Run the registered command; returns its stdout. Exit 0, empty stderr, under 1 second."""
        command = self.commands[event].replace(str(ROOT), str(root))
        data = json.dumps(self.payload(event, main, **extra)).encode()
        environment = dict(self.env(self.project), CLAUDE_PLUGIN_ROOT=str(root), **(env or {}))
        began = time.monotonic()
        done = subprocess.run(command, shell=True, input=data, env=environment, cwd=str(self.tmp),
                              capture_output=True, timeout=30)
        elapsed = time.monotonic() - began
        self.assertEqual((done.returncode, done.stderr), (0, b""), event)
        self.assertLess(elapsed, 1.0, event)
        if done.stdout:
            self.outputs.append(done.stdout)
        return done.stdout

    def seven_events(self, main, steps, after_each=lambda: None):
        """Replay a session through all seven registered events."""
        def fire(event, **extra):
            self.hook(event, main, **extra)
            after_each()

        fire("SessionStart")
        last = {path: n for n, (path, _) in enumerate(steps)}
        for n, (path, text) in enumerate(steps):
            fx.append(path, text)
            if "MARK-PROMPT" in text:
                fire("UserPromptSubmit")
            else:
                fire("PostToolUseFailure" if "MARK-ERR" in text else "PostToolUse")
            if path != main and last[path] == n:
                fire("SubagentStop", agent_id=path.stem[len("agent-"):])
        fire("Stop")
        fire("SessionEnd")

    def flag(self):
        try:
            return json.loads((self.dir / "state.json").read_text()).get("waiting")
        except (OSError, ValueError):
            return None

    def senders_gone(self):
        return send.wait_for(lambda: self.lock_free() and not self.sender_processes())

    def records(self):
        paths = [self.dir / "sending.jsonl"] + sorted(self.dir.glob("outbox-*.jsonl")) + [self.dir / "outbox.jsonl"]
        return [json.loads(line) for path in paths if path.exists() for line in path.read_text().splitlines()]

    def assert_private(self):
        self.assertEqual(stat.S_IMODE(self.dir.stat().st_mode), 0o700)
        files = [p for p in self.dir.rglob("*") if p.is_file() and p.name != "config.json"]
        self.assertTrue([p for p in files if p.suffix == ".jsonl"])
        for path in files:
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600, path)


class LangfuseDown(HookBase):
    def test_nothing_listening_every_event_is_quick_and_one_warning_shows(self):
        host = self.down_host()
        main, steps = self.start_session()

        def after_each():
            if self.records():
                self.assertTrue(send.wait_for(lambda: self.flag() is True), "the sender never reported waiting")

        self.seven_events(main, steps, after_each)
        self.assertEqual([json.loads(out) for out in self.outputs], [{"systemMessage": warning(host)}])
        self.assertTrue(self.senders_gone())
        self.assertGreater(len(self.records()), 15)
        self.assert_private()

    def test_a_langfuse_that_never_answers_and_one_sender_at_a_time(self):
        server = self.server()
        server.delay = 60
        main, steps = self.start_session()
        self.write_all(steps)
        seen, stop = [], threading.Event()

        def sample():
            for _ in iter(lambda: stop.wait(0.02), True):
                seen.append(len(self.sender_processes()))

        sampler = threading.Thread(target=sample)
        sampler.start()
        try:
            with ThreadPoolExecutor(8) as pool:
                for _ in range(3):
                    list(pool.map(lambda name: self.hook(name, main), send.EVENTS))
        finally:
            stop.set()
            sampler.join()
        self.assertEqual(max(seen), 1)
        self.assertEqual(self.outputs, [])  # the sender is still waiting for its first answer
        self.assertTrue(send.wait_for(lambda: self.flag() is True, 30))
        for name in send.EVENTS:
            self.hook(name, main)
        self.assertEqual([json.loads(out) for out in self.outputs], [{"systemMessage": warning(server.host)}])
        self.assert_private()

    def test_held_session_lock_and_a_last_message_that_never_arrives(self):
        self.down_host()
        main, steps = self.start_session()
        self.write_all(steps)
        sessions = self.dir / "sessions"
        sessions.mkdir(mode=0o700)
        fd = os.open(str(sessions / (fx.SESSION + ".lock")), os.O_RDWR | os.O_CREAT, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            self.hook("Stop", main, last_assistant_message="MARK-NEVER-WRITTEN")
            self.assertEqual(self.records(), [])
        finally:
            os.close(fd)
        self.assertTrue(send.wait_for(lambda: self.records(), 3), "records lost")

    def test_session_end_does_not_use_up_the_warning(self):
        host = self.down_host()
        main, steps = self.start_session()
        self.write_all(steps)
        self.hook("PostToolUse", main)
        self.assertTrue(send.wait_for(lambda: self.flag() is True))
        self.assertEqual(self.hook("SessionEnd", main), b"")
        self.assertEqual(json.loads(self.hook("SessionStart", main)), {"systemMessage": warning(host)})
        self.assertEqual(self.hook("PostToolUse", main), b"")

    def test_no_warning_when_nothing_waits_or_sending_is_off(self):
        self.down_host()
        main, steps = self.start_session()
        self.write_all(steps)
        (self.dir / "state.json").write_text(json.dumps({"waiting": True}))
        self.assertEqual(self.hook("SessionStart", self.transcripts / "none.jsonl"), b"")  # nothing waiting
        (self.dir / "outbox.jsonl").write_text(json.dumps(event(1)) + "\n")
        (self.dir / "state.json").write_text(json.dumps({"waiting": True, "sending": "off"}))
        self.assertEqual(self.hook("PostToolUse", main), b"")


class WaitingFlag(Base):
    def state_file(self):
        found = (self.dir / "state.json").stat()
        return found.st_ino, found.st_mtime_ns

    def test_set_while_not_taken_cleared_on_delivery_and_not_rewritten(self):
        server = self.server()
        for number, status in enumerate((503, 200)):  # a forced 200 has no successes or errors: malformed
            box.append([event(number)])
            server.status = status
            self.run_sender()
            self.assertIs(box.load_state().get("waiting"), True, status)
            before = self.state_file()
            self.run_sender()
            self.assertEqual(self.state_file(), before)
            server.status = 0
            self.run_sender()
            self.assertIs(box.load_state().get("waiting"), False)

    def test_cleared_when_every_record_is_refused(self):
        server = self.server()
        box.update_state(waiting=True)
        server.reject = {event(1)["id"]: 422}
        box.append([event(1)])
        self.run_sender()
        self.assertIs(box.load_state().get("waiting"), False)

    def test_switched_off_midway_is_not_waiting(self):
        server = self.server()
        server.delay = 1.5
        box.append([event(i) for i in range(250)])
        proc = self.start()
        self.assertTrue(server.arrived.wait(30))
        box.update_state(sending="off")
        self.assertEqual(proc.wait(timeout=60), 0)
        self.assertTrue(self.waiting())
        self.assertFalse(box.load_state().get("waiting"))


class OneSender(Base):
    def test_a_second_start_at_once_starts_nothing(self):
        server = self.server()
        server.delay = 0.5
        box.append([event(1)])
        first = self.start()
        self.assertIsNone(self.start())  # already held, before the new sender has even loaded
        self.assertEqual(first.wait(timeout=60), 0)
        self.assertEqual(server.ids(), ids([1]))


class ComesBack(HookBase):
    OTHER = "22222222-aaaa-4bbb-8ccc-000000000002"

    def sessions(self):
        found = []
        for name, session in (("a", fx.SESSION), ("b", self.OTHER)):
            main, steps, metas = send.steps_with_long_tool(self.transcripts / name, session)
            fx.write_metas(metas)
            found.append((main, steps))
        return found

    def replay_at_once(self, sessions):
        with ThreadPoolExecutor(2) as pool:
            for done in [pool.submit(self.seven_events, *one) for one in sessions]:
                done.result()

    def stored(self, events):
        """What Langfuse ends up holding: the bodies of each id merged in arrival order."""
        out = {}
        for found in events:
            out.setdefault((found["type"], found["body"]["id"]), {}).update(found["body"])
        return out

    def test_every_queued_record_arrives_once_and_in_order(self):
        up = self.server()
        self.replay_at_once(self.sessions())
        self.settle()
        expected = self.stored(up.events)
        for folder in (self.transcripts, self.dir):
            shutil.rmtree(str(folder))

        self.outputs = []
        host = self.down_host()
        sessions = self.sessions()
        self.replay_at_once(sessions)
        self.assertTrue(self.senders_gone())
        queued = [found["id"] for found in self.records()]
        self.assertGreater(len(queued), 30)
        self.assertEqual(set(self.outputs), {(json.dumps({"systemMessage": warning(host)}) + "\n").encode()})
        self.assertLessEqual(len(self.outputs), 2)  # at most one for each session

        server = self.come_back(host)
        self.hook("PostToolUse", sessions[0][0])
        self.settle()
        ids = server.ids()
        self.assertEqual(ids[:len(queued)], queued)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(self.stored(server.events), expected)
        self.assertIs(self.flag(), False)


MODULES = ("telemetry_outbox", "telemetry_records", "telemetry_events", "telemetry_labels", "telemetry_direct")
BREAKS = {
    "raises at import": "raise RuntimeError('broken')\n",
    "SystemExit": "raise SystemExit(3)\n",
    "syntax error": "def broken(:\n",
}


class Broken(HookBase):
    def plugin(self, name, change):
        root = self.tmp / name
        shutil.copytree(str(ROOT / "scripts"), str(root / "scripts"), ignore=shutil.ignore_patterns("__pycache__"))
        change(root / "scripts")
        return root

    def broken_plugins(self):
        for name, text in BREAKS.items():
            yield name, self.plugin(name.replace(" ", "-"),
                                    lambda scripts: [(scripts / (m + ".py")).write_text(text) for m in MODULES])

        def break_collect(scripts):
            with open(str(scripts / "telemetry_records.py"), "a") as handle:
                handle.write("\ndef collect(*args, **kwargs):\n    raise RuntimeError('broken')\n")

        yield "inside collect", self.plugin("collect", break_collect)

    def test_every_hook_survives_broken_telemetry(self):
        self.down_host()
        main, steps = self.start_session()
        self.write_all(steps)
        for name, root in self.broken_plugins():
            for event_name in send.EVENTS:
                with self.subTest(broken=name, event=event_name):
                    self.assertEqual(self.hook(event_name, main, root=root), b"")
                    self.assertEqual(self.records(), [])
        self.hook("PostToolUse", main, root=self.plugin("intact", lambda scripts: None))
        self.assertTrue(self.records())  # the same call records when nothing is broken

    def test_every_hook_survives_a_failing_fork_or_pipe(self):
        self.down_host()
        main, steps = self.start_session()
        self.write_all(steps)
        for call in ("fork", "pipe"):
            site = self.tmp / ("site-" + call)
            site.mkdir()
            (site / "sitecustomize.py").write_text(
                "import os\ndef fail(*args):\n    raise OSError('no')\nos.%s = fail\n" % call)
            for event_name in send.EVENTS:
                with self.subTest(call=call, event=event_name):
                    self.assertEqual(self.hook(event_name, main, env={"PYTHONPATH": str(site)}), b"")
                    self.assertEqual(self.records(), [])

    def test_guards_answer_the_same_with_broken_telemetry(self):
        class Guards(loop_events.GuardBlockTests):
            def runTest(self):
                pass

        guards = Guards()
        guards.setUp()
        self.addCleanup(guards.doCleanups)
        down = FakeLangfuse()
        down.httpd.server_close()
        guards.config(down.host)
        for name, root in self.broken_plugins():
            for guard in loop_events.GUARDS:
                for blocked in (True, False):
                    with self.subTest(broken=name, guard=guard, blocked=blocked):
                        shutil.rmtree(str(guards.state), ignore_errors=True)
                        expected = guards.scenario(guard, blocked)[:3]
                        shutil.rmtree(str(guards.state), ignore_errors=True)
                        self.assertEqual(guards.scenario(guard, blocked, root=root)[:3], expected)
                        self.assertEqual(expected[1:], (b"", 0))
                        self.assertEqual(b'"deny"' in expected[0], blocked)
        self.assertTrue(send.wait_for(lambda: guards.lock_free() and not guards.sender_processes()))


OTHER_SESSION = "33333333-aaaa-4bbb-8ccc-000000000003"
KILLED = "session ended without its last hook"
MISSING = "subagent transcript missing"
SHORT = "subagent transcript cut short"


class SessionsBase(HookBase):
    """A tracked session in the outbox (Langfuse down), aged with os.utime instead of waiting."""

    def setUp(self):
        super().setUp()
        self.host = self.down_host()
        self.sessions_dir = self.dir / "sessions"

    def marker(self, session=fx.SESSION):
        return self.sessions_dir / (session + ".open")

    def done(self, event, main, **extra):
        """Run the hook and wait for its detached child, which holds the hook's HOME and lock."""
        self.hook(event, main, **extra)
        self.assertTrue(wait_for(lambda: not self.hook_processes()), "hook child still running")

    def hook_processes(self):
        out = subprocess.run(["ps", "eww", "-ax", "-o", "pid=,command="], capture_output=True, text=True).stdout
        return [l for l in out.splitlines() if "telemetry-hook.py" in l and "HOME=%s " % self.home in l + " "]

    def lines(self, name, *texts):
        main = self.transcripts / name / (fx.SESSION + ".jsonl")
        for text in texts:
            fx.append(main, text)
        return main

    def simple(self, name="a", session=fx.SESSION):
        main = self.transcripts / name / (session + ".jsonl")
        fx.append(main, fx.user(1, "MARK-PROMPT-1"))
        fx.append(main, fx.assistant(2, "msg_1", fx.text("MARK-ONE"), "m1"))
        return main

    def age(self, main, seconds=7200):
        then = time.time() - seconds
        paths = [main, self.marker(main.stem)] + list((main.with_suffix("") / "subagents").rglob("*.jsonl"))
        for path in paths:
            if path.exists():
                os.utime(str(path), (then, then))

    def another_hook(self):
        self.done("PostToolUse", self.simple("other", OTHER_SESSION))

    def traces(self, session=fx.SESSION):
        return [e for e in self.records() if e["type"] == "trace-create" and e["body"]["id"] == session]

    def metadata(self, kind, obs):
        out = {}
        for e in self.records():
            if e["type"] == kind and e["body"]["id"] == obs:
                out.update(e["body"].get("metadata", {}))
        return out

    def trace_metadata(self, session=fx.SESSION):
        return self.metadata("trace-create", session)

    def span(self, agent=fx.AGENT_A):
        return self.metadata("span-create", observation_id(fx.SESSION, agent))

    def marked(self, metadata, reason):
        self.assertEqual((metadata.get("incomplete"), metadata.get("incomplete_reason")), (True, reason))

    def assert_clean(self):
        for e in self.records():
            self.assertNotIn("incomplete", e["body"].get("metadata", {}), e)

    def assert_nothing_failed(self):
        for e in self.records():
            body = e["body"]
            self.assertNotIn("failed", json.dumps(body.get("metadata", {})))
            self.assertNotIn("level", body)
            self.assertNotIn("statusMessage", body)


class KilledSessions(SessionsBase):
    def killed(self):
        """A session with one hook run, then more transcript that no hook ever saw."""
        main = self.simple()
        self.done("PostToolUse", main)
        fx.append(main, fx.assistant(3, "msg_2", fx.text("MARK-UNREAD-TAIL"), "m2"))
        return main

    def test_marked_by_another_sessions_hook_with_the_unread_tail(self):
        main = self.killed()
        self.assertEqual(stat.S_IMODE(self.marker().stat().st_mode), 0o600)
        queued = [e["id"] for e in self.records()]
        self.assertNotIn("MARK-UNREAD-TAIL", json.dumps(self.records()))
        self.age(main)
        self.another_hook()
        self.marked(self.trace_metadata(), KILLED)
        self.assertIn("MARK-UNREAD-TAIL", json.dumps(self.records()))
        self.assertEqual([e["id"] for e in self.records()][:len(queued)], queued)
        self.assertFalse(self.marker().exists())
        self.assertNotIn("incomplete", self.trace_metadata(OTHER_SESSION))
        self.assert_nothing_failed()

    def test_marked_by_status_and_delivered(self):
        main = self.killed()
        self.assertTrue(self.senders_gone())
        self.age(main)
        server = self.come_back(self.host)
        self.status()
        self.settle()
        sent = json.dumps(server.events)
        self.assertIn("MARK-ONE", sent)
        self.assertIn("MARK-UNREAD-TAIL", sent)
        self.assertEqual(merged_metadata(server.events, fx.SESSION)["incomplete"], True)
        self.assertFalse(self.marker().exists())

    def status(self):
        done = subprocess.run([sys.executable, str(ROOT / "scripts" / "telemetry.py"), "status"],
                              env=dict(self.env(), PATH=str(self.tmp)), capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("Records waiting: ", done.stdout)
        return done.stdout

    def test_status_survives_a_broken_sweep(self):
        main = self.killed()
        self.age(main)
        (self.sessions_dir / (OTHER_SESSION + ".open")).mkdir()
        os.utime(str(self.sessions_dir / (OTHER_SESSION + ".open")), (0, 0))
        (self.sessions_dir / (OTHER_SESSION + ".json")).write_text("{not json")
        self.status()
        self.marked(self.trace_metadata(), KILLED)  # one bad session does not stop the others

    def test_recent_session_or_recent_transcript_is_not_marked(self):
        main = self.killed()
        self.age(main, 3000)
        self.another_hook()
        self.age(main)
        os.utime(str(main))  # only the transcript is recent
        self.another_hook()
        self.assertNotIn("incomplete", self.trace_metadata())
        self.assertTrue(self.marker().exists())

    def test_held_session_lock_is_skipped(self):
        main = self.killed()
        self.age(main)
        fd = os.open(str(self.sessions_dir / (fx.SESSION + ".lock")), os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            self.another_hook()
        finally:
            os.close(fd)
        self.assertNotIn("incomplete", self.trace_metadata())
        self.assertTrue(self.marker().exists())

    def test_marked_once(self):
        main = self.killed()
        self.age(main)
        self.another_hook()
        count = len(self.traces())
        self.age(main)
        self.another_hook()
        self.status()
        self.assertEqual(len(self.traces()), count)

    def test_deleted_transcript_still_gives_the_mark(self):
        main = self.killed()
        self.age(main)
        main.unlink()
        self.another_hook()
        self.marked(self.trace_metadata(), KILLED)
        self.assertFalse(self.marker().exists())

    def test_state_with_no_trace_only_removes_the_marker(self):
        self.sessions_dir.mkdir(mode=0o700)
        self.marker().write_text("")
        os.utime(str(self.marker()), (0, 0))
        self.status()
        self.assertFalse(self.marker().exists())
        self.assertEqual(self.records(), [])

    def test_resumed_session_is_healed(self):
        main = self.killed()
        self.age(main)
        self.another_hook()
        self.done("UserPromptSubmit", main)
        metadata = self.trace_metadata()
        self.assertIs(metadata["incomplete"], False)
        self.assertTrue(self.marker().exists())
        self.age(main)
        self.another_hook()
        self.marked(self.trace_metadata(), KILLED)
        self.done("PostToolUse", main)
        self.assertIs(self.trace_metadata()["incomplete"], False)
        found = [e["id"] for e in self.traces()]
        self.assertEqual(len(found), len(set(found)))  # every flip has its own event id

    def test_session_end_is_never_marked_also_after_a_late_post_tool_use(self):
        main = self.simple()
        self.done("PostToolUse", main)
        self.done("SessionEnd", main)
        self.assertFalse(self.marker().exists())
        for event_name in ("PostToolUse", "Stop", "SubagentStop", "SessionEnd", "PostToolUse"):
            self.done(event_name, main)
        self.assertFalse(self.marker().exists())
        self.age(main)
        self.another_hook()
        self.assert_clean()
        self.done("SessionStart", main)
        self.assertTrue(self.marker().exists())

    def test_session_end_waits_for_a_busy_lock(self):
        main = self.simple()
        self.done("PostToolUse", main)
        fd = os.open(str(self.sessions_dir / (fx.SESSION + ".lock")), os.O_RDWR)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            self.hook("SessionEnd", main)
            time.sleep(1.2)
        finally:
            os.close(fd)
        self.assertTrue(wait_for(lambda: not self.marker().exists(), 10))

    def test_a_hook_while_sending_is_off_stops_tracking(self):
        main = self.killed()
        (self.dir / "state.json").write_text(json.dumps({"sending": "off"}))
        self.done("PostToolUse", main)
        self.assertFalse(self.marker().exists())


class SubagentTranscripts(SessionsBase):
    def session_with_agent(self, *texts):
        main = self.simple()
        sub = main.with_suffix("") / "subagents" / ("agent-%s.jsonl" % fx.AGENT_A)
        fx.write_metas({sub.with_suffix(".meta.json"): {"agentType": "worker", "toolUseId": "toolu_3"}})
        for text in texts:
            fx.append(sub, text)
        return main, sub

    def stop(self, main):
        self.done("SubagentStop", main, agent_id=fx.AGENT_A)

    def assert_cut(self, main, reason=SHORT):
        self.marked(self.span(), reason)
        self.marked(self.trace_metadata(), reason)
        self.assert_nothing_failed()

    PROMPT = fx.user(3, "MARK-SA-PROMPT")
    CALL = fx.assistant(4, "msg_a1", fx.tool("toolu_a1", "Read", path="/f"), "a1")
    ANSWER = fx.assistant(6, "msg_a2", fx.text("MARK-SA-ANSWER"), "a2")

    def test_missing(self):
        main = self.simple()
        self.stop(main)
        self.assert_cut(main, MISSING)
        sub = main.with_suffix("") / "subagents" / ("agent-%s.jsonl" % fx.AGENT_A)
        fx.write_metas({sub.with_suffix(".meta.json"): {"agentType": "worker"}})
        fx.append(sub, self.PROMPT)
        fx.append(sub, self.ANSWER)
        self.done("PostToolUse", main)
        self.assertIs(self.span()["incomplete"], False)
        self.assertIs(self.trace_metadata()["incomplete"], False)
        self.done("SessionEnd", main)
        self.assertIn("MARK-SA-ANSWER", json.dumps(self.records()))
        self.assertIs(self.span()["incomplete"], False)

    def test_partial_last_line_then_completed(self):
        main, sub = self.session_with_agent(self.PROMPT, self.ANSWER, '{"type": "assist')
        self.stop(main)
        self.assert_cut(main)
        self.assertIn("MARK-SA-ANSWER", json.dumps(self.records()))
        fx.append(sub, 'ant"}\n')
        self.done("PostToolUse", main)
        self.assertIs(self.span()["incomplete"], False)
        self.assertIs(self.trace_metadata()["incomplete"], False)
        spans = [e["id"] for e in self.records() if e["type"] == "span-create"]
        self.assertEqual(len(spans), len(set(spans)))

    def test_unresolved_tool_call(self):
        main, _ = self.session_with_agent(self.PROMPT, self.CALL)
        self.stop(main)
        self.assert_cut(main)

    def test_ends_after_an_ordinary_tool_result(self):
        main, _ = self.session_with_agent(self.PROMPT, self.CALL, fx.result(5, "toolu_a1", "MARK-R"))
        self.done("SessionEnd", main)
        self.assert_cut(main)

    def test_hand_back_ending_is_complete(self):
        main, _ = self.session_with_agent(
            self.PROMPT, fx.assistant(4, "msg_a1", fx.tool("toolu_h", "SubagentHandback"), "a1"),
            fx.result(5, "toolu_h", "MARK-HANDED"))
        self.stop(main)
        self.done("SessionEnd", main)
        self.assert_clean()

    def test_not_judged_while_not_closed_and_a_resumed_one_does_not_flicker(self):
        main, sub = self.session_with_agent(self.PROMPT, self.ANSWER)
        self.stop(main)
        fx.append(sub, fx.assistant(7, "msg_a3", fx.tool("toolu_a3", "Read", path="/f"), "a1"))
        self.done("PostToolUse", main)
        self.assert_clean()

    def test_a_killed_session_marks_its_running_subagent(self):
        main, _ = self.session_with_agent(self.PROMPT, self.CALL)
        self.done("PostToolUse", main)
        self.assert_clean()
        self.age(main)
        self.another_hook()
        self.marked(self.span(), SHORT)
        self.marked(self.trace_metadata(), KILLED)

    def test_an_internal_helper_without_transcript_or_sidecar_gives_no_span(self):
        main = self.simple()
        given = str(main.with_suffix("") / "subagents" / ("agent-%s.jsonl" % fx.AGENT_A))
        self.done("SubagentStop", main, agent_id=fx.AGENT_A, agent_type="", agent_transcript_path=given)
        self.done("SessionEnd", main)
        self.assertEqual(self.span(), {})
        self.assert_clean()

    def test_an_empty_agent_type_with_a_transcript_or_a_sidecar_is_closed(self):
        main, sub = self.session_with_agent()  # only the sidecar
        self.done("SubagentStop", main, agent_id=fx.AGENT_A, agent_type="")
        self.assert_cut(main, MISSING)
        sub.with_suffix(".meta.json").unlink()
        fx.append(sub, self.PROMPT + self.ANSWER)
        self.done("SubagentStop", main, agent_id=fx.AGENT_A, agent_type="")
        self.assertIn("MARK-SA-ANSWER", json.dumps(self.records()))
        self.assertIs(self.span()["incomplete"], False)

    def test_a_transcript_deleted_before_it_ended_marks_its_span_which_keeps_its_name_and_parent(self):
        main, sub = self.session_with_agent(self.PROMPT, self.CALL)
        self.done("PostToolUse", main)
        sub.unlink()
        sub.with_suffix(".meta.json").unlink()
        self.done("SessionEnd", main)
        self.assert_cut(main, MISSING)
        spans = [e["body"] for e in self.records() if e["body"]["id"] == observation_id(fx.SESSION, fx.AGENT_A)]
        self.assertEqual(len(spans), 2)
        for key in ("name", "parentObservationId", "startTime"):
            self.assertEqual(spans[0][key], spans[1][key])

    def test_a_lifted_mark_is_newer_than_the_mark_when_no_line_was_added(self):
        """Langfuse merges by event time, so equal times would leave the result to chance."""
        main, sub = self.session_with_agent(self.PROMPT, self.ANSWER, '{"type": "assist')
        self.done("PostToolUse", main)
        self.stop(main)
        fx.append(sub, 'ant"}\n')
        self.done("PostToolUse", main)
        for obs in (fx.SESSION, observation_id(fx.SESSION, fx.AGENT_A)):
            sent = [e for e in self.records() if e["body"]["id"] == obs and "incomplete" in e["body"]["metadata"]]
            self.assertEqual([e["body"]["metadata"]["incomplete"] for e in sent], [True, False])
            self.assertLess(sent[0]["timestamp"], sent[1]["timestamp"])

    def test_a_mark_lifted_by_a_rewritten_shorter_transcript_has_its_own_event_id(self):
        main, sub = self.session_with_agent(self.PROMPT, fx.user(3.5, "x" * 2000), self.CALL)
        self.stop(main)
        sub.write_text(self.PROMPT + self.ANSWER)
        self.done("PostToolUse", main)
        self.assertIs(self.span()["incomplete"], False)
        spans = [e["id"] for e in self.records() if e["body"]["id"] == observation_id(fx.SESSION, fx.AGENT_A)]
        self.assertEqual(len(spans), len(set(spans)))

    def test_a_normal_session_has_no_incomplete_key(self):
        main, steps, metas = send.steps_with_long_tool(self.transcripts)
        fx.write_metas(metas)
        self.seven_events(main, steps)
        self.assertTrue(wait_for(lambda: not self.hook_processes()))
        self.assertGreater(len(self.records()), 15)
        self.assert_clean()


def merged_metadata(events, trace):
    out = {}
    for e in events:
        if e["type"] == "trace-create" and e["body"]["id"] == trace:
            out.update(e["body"]["metadata"])
    return out


if __name__ == "__main__":
    unittest.main(verbosity=1)
