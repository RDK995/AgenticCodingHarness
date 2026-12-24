#!/usr/bin/env python3
"""Tests for the capped telemetry outbox (M35).

Run: python3 .harness-dev/test-telemetry-outbox.py
Every test runs against a temporary HOME; the real ~/.config/harness/telemetry is never touched.
The only network is the loopback fake Langfuse, or a loopback port with nothing listening.
"""
import json
import os
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_outbox as box  # noqa: E402
from fake_langfuse import PUBLIC_KEY, SECRET_KEY, FakeLangfuse  # noqa: E402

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


if __name__ == "__main__":
    unittest.main(verbosity=1)
