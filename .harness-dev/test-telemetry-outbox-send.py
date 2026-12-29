#!/usr/bin/env python3
"""Tests for scripts/telemetry_outbox.py and scripts/telemetry-send.py (M29).

Run: python3 .harness-dev/test-telemetry-outbox-send.py
Every test runs against a temporary HOME; the real ~/.config/harness/telemetry is never touched.
"""
import fcntl
import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_outbox as box  # noqa: E402
from fake_langfuse import PUBLIC_KEY, SECRET_KEY, FakeLangfuse  # noqa: E402


def event(i):
    return {"id": "e%04d" % i, "type": "trace-create", "body": {"n": i}}


def wait_for(condition, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.02)
    return False


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        saved = {key: os.environ.get(key) for key in ("HOME", "HTTP_PROXY", "http_proxy", "ALL_PROXY", "HTTPS_PROXY")}
        self.addCleanup(self.restore, saved)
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

    def configure(self, host, **extra):
        box.ensure_folder()
        config = {"enabled": True, "host": host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}
        config.update(extra)
        (self.dir / "config.json").write_text(json.dumps(config))

    def server(self):
        server = FakeLangfuse()
        server.__enter__()
        self.addCleanup(server.__exit__)
        self.configure(server.host)
        return server

    def start(self):
        proc = box.ensure_sender()
        if proc:
            self.procs.append(proc)
        return proc

    def run_sender(self):
        """Start a sender and wait for it to exit; returns its exit status."""
        proc = self.start()
        self.assertIsNotNone(proc)
        return proc.wait(timeout=60)

    def sender_free(self):
        fd = box.lock_file("sender.lock", blocking=False)
        if fd is None:
            return False
        os.close(fd)
        return True

    def pending(self):
        return [self.dir / name for name in ("outbox.jsonl", "sending.jsonl") if (self.dir / name).exists()
                and (self.dir / name).stat().st_size]

    def idle(self):
        return not self.pending() and self.sender_free()

    def stored(self):
        return lines(self.dir / "sending.jsonl") + lines(self.dir / "outbox.jsonl")


class Config(Base):
    def test_valid(self):
        for host in ("http://localhost:3000", "http://127.0.0.1:3000", "http://127.5.5.5", "http://[::1]:3000",
                     "https://localhost"):
            self.configure(host)
            self.assertIsNotNone(box.load_config(), host)

    def test_off_cases(self):
        self.assertIsNone(box.load_config())  # absent
        box.ensure_folder()
        path = self.dir / "config.json"
        path.mkdir()
        self.assertIsNone(box.load_config())  # unreadable
        path.rmdir()
        path.write_text("{not json")
        self.assertIsNone(box.load_config())  # malformed
        path.write_text("[1]")
        self.assertIsNone(box.load_config())
        good = {"enabled": True, "host": "http://127.0.0.1:3000", "public_key": "a", "secret_key": "b"}
        for field in good:
            path.write_text(json.dumps({k: v for k, v in good.items() if k != field}))
            self.assertIsNone(box.load_config(), "missing " + field)
        for enabled in (False, "true", 1, None):
            path.write_text(json.dumps(dict(good, enabled=enabled)))
            self.assertIsNone(box.load_config(), repr(enabled))

    def test_not_loopback(self):
        for host in ("http://example.com", "http://127.0.0.1.example.com", "http://localhost@example.com",
                     "ftp://127.0.0.1", "127.0.0.1:3000", "http://0.0.0.0", "http://[::ffff:127.0.0.1]",
                     "http://10.0.0.1", "http://localhost.example.com", "http://127.0.0.1:notaport", ""):
            self.configure(host)
            self.assertIsNone(box.load_config(), host)


class Append(Base):
    def test_append_and_empty(self):
        box.append([])
        self.assertFalse(self.dir.exists())
        box.append([event(1), event(2)])
        box.append([event(3)])
        self.assertEqual(lines(self.dir / "outbox.jsonl"), [event(1), event(2), event(3)])

    def test_partial_line_gets_a_new_line(self):
        box.append([event(1)])
        with open(self.dir / "outbox.jsonl", "a") as handle:
            handle.write('{"id": "cut')
        box.append([event(2)])
        text = (self.dir / "outbox.jsonl").read_text().splitlines()
        self.assertEqual(json.loads(text[0]), event(1))
        self.assertEqual(json.loads(text[-1]), event(2))
        self.assertEqual(len(text), 3)

    def test_many_processes_appending_at_once(self):
        code = ("import sys, telemetry_outbox as b\n"
                "n = int(sys.argv[1])\n"
                "for i in range(30): b.append([{'id': 'p%d-%d' % (n, i), 'pad': 'x' * 2000}])\n")
        procs = [subprocess.Popen([sys.executable, "-c", code, str(n)], cwd=str(ROOT / "scripts"),
                                  env=dict(os.environ)) for n in range(8)]
        self.procs += procs
        for proc in procs:
            self.assertEqual(proc.wait(timeout=60), 0)
        records = lines(self.dir / "outbox.jsonl")
        self.assertEqual(len(records), 240)
        self.assertEqual(len({r["id"] for r in records}), 240)
        server = self.server()
        self.start()
        self.assertTrue(wait_for(self.idle))
        self.assertEqual(sorted(server.ids()), sorted(r["id"] for r in records))
        self.assertEqual(len(server.ids()), 240)


class Send(Base):
    def test_delivers_in_order_and_leaves_nothing(self):
        server = self.server()
        box.append([event(i) for i in range(250)])
        proc = self.start()
        self.assertEqual(proc.wait(timeout=60), 0)
        self.assertEqual(server.ids(), [e["id"] for e in map(event, range(250))])
        self.assertEqual([len(b) for b in server.batches], [100, 100, 50])
        self.assertEqual(self.pending(), [])
        self.assertTrue(self.sender_free())
        self.assertIsNotNone(proc.returncode)  # the sender process is gone
        self.assertIsNone(self.start())  # nothing to send, nothing started

    def test_nothing_started_when_outbox_empty(self):
        self.server()
        self.assertIsNone(self.start())

    def test_modes(self):
        self.server()
        box.append([event(1)])
        self.run_sender()
        (self.dir / "rejected.jsonl").write_text("")  # exists for the check below
        for path in (self.dir, self.dir.parent, self.dir.parent.parent):
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o700, path)
        for name in ("outbox.lock", "sender.lock"):
            self.assertEqual(stat.S_IMODE((self.dir / name).stat().st_mode), 0o600, name)
        box.append([event(2)])
        self.assertEqual(stat.S_IMODE((self.dir / "outbox.jsonl").stat().st_mode), 0o600)

    def test_rejected_file_and_sending_file_modes(self):
        server = self.server()
        server.reject = {"e0001": 422}
        box.append([event(i) for i in range(3)])
        self.run_sender()
        self.assertEqual(stat.S_IMODE((self.dir / "rejected.jsonl").stat().st_mode), 0o600)

    def test_ensure_sender_many_at_once_gives_one_delivery(self):
        server = self.server()
        server.delay = 0.3
        box.append([event(i) for i in range(30)])
        found = []
        threads = [threading.Thread(target=lambda: found.append(self.start())) for _ in range(20)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        for proc in [p for p in found if p]:
            self.assertEqual(proc.wait(timeout=60), 0)
        self.assertTrue(wait_for(self.idle))
        self.assertEqual(server.ids(), [e["id"] for e in map(event, range(30))])

    def test_records_appended_while_the_sender_finishes_are_delivered(self):
        server = self.server()
        total = 150
        for i in range(total):
            box.append([event(i)])
            self.start()
            if i % 10 == 0:
                time.sleep(0.03)
        self.assertTrue(wait_for(self.idle))
        for proc in self.procs:
            self.assertEqual(proc.wait(timeout=60), 0)
        self.assertEqual(server.ids(), [e["id"] for e in map(event, range(total))])

    def test_server_down_keeps_records_then_later_run_delivers(self):
        down = FakeLangfuse()
        host = down.host
        down.httpd.server_close()
        self.configure(host)
        box.append([event(i) for i in range(5)])
        self.assertEqual(self.run_sender(), 0)
        self.assertEqual(self.stored(), [event(i) for i in range(5)])
        self.assertTrue(self.sender_free())
        box.append([event(5)])
        self.assertEqual(self.run_sender(), 0)
        self.assertEqual(self.stored(), [event(i) for i in range(6)])
        server = self.server()
        self.assertEqual(self.run_sender(), 0)
        self.assertEqual(server.ids(), [e["id"] for e in map(event, range(6))])
        self.assertEqual(self.pending(), [])

    def test_leftover_sending_file_goes_first(self):
        server = self.server()
        box.ensure_folder()
        (self.dir / "sending.jsonl").write_text("".join(json.dumps(event(i)) + "\n" for i in range(3)))
        box.append([event(3), event(4)])
        self.run_sender()
        self.assertEqual(server.ids(), [e["id"] for e in map(event, range(5))])
        self.assertEqual(self.pending(), [])

    def test_sender_killed_mid_delivery(self):
        server = self.server()
        server.delay_once = 30
        box.append([event(i) for i in range(5)])
        proc = self.start()
        self.assertTrue(server.arrived.wait(30))
        os.kill(proc.pid, signal.SIGKILL)
        proc.wait()
        self.assertTrue(self.sender_free())  # a killed sender leaves no stale lock
        self.assertEqual(lines(self.dir / "sending.jsonl"), [event(i) for i in range(5)])
        box.append([event(5)])
        self.assertEqual(self.run_sender(), 0)
        self.assertEqual(server.ids(), [e["id"] for e in map(event, range(6))])
        self.assertEqual(self.pending(), [])

    def test_off_midway_stops_and_keeps(self):
        self.server()
        box.append([event(1)])
        (self.dir / "config.json").write_text(json.dumps({"enabled": False}))
        self.assertEqual(self.run_sender(), 0)
        self.assertEqual(self.stored(), [event(1)])

    def test_refused_events_go_to_rejected(self):
        server = self.server()
        server.reject = {"e0001": 422, "e0003": 400}
        box.append([event(i) for i in range(5)])
        self.run_sender()
        self.assertEqual(server.ids(), ["e0000", "e0002", "e0004"])
        rejected = lines(self.dir / "rejected.jsonl")
        self.assertEqual([r["record"]["id"] for r in rejected], ["e0001", "e0003"])
        self.assertTrue(all(r["reason"] for r in rejected))
        self.assertEqual(self.pending(), [])

    def test_5xx_event_is_kept_and_sending_stops(self):
        server = self.server()
        server.reject = {"e0002": 500}
        box.append([event(i) for i in range(5)])
        self.assertEqual(self.run_sender(), 0)
        self.assertEqual(server.ids(), ["e0000", "e0001", "e0003", "e0004"])
        self.assertEqual([e["id"] for e in self.stored()], ["e0002"])
        self.assertFalse((self.dir / "rejected.jsonl").exists())

    def test_whole_request_400_sends_one_at_a_time(self):
        server = self.server()
        server.refuse_whole = {"e0002"}
        box.append([event(i) for i in range(5)])
        self.run_sender()
        self.assertEqual(server.ids(), ["e0000", "e0001", "e0003", "e0004"])
        self.assertEqual([r["record"]["id"] for r in lines(self.dir / "rejected.jsonl")], ["e0002"])
        self.assertEqual(self.pending(), [])

    def test_whole_request_413_each_refused_alone_is_rejected(self):
        server = self.server()
        server.status = 413
        box.append([event(i) for i in range(3)])
        self.run_sender()
        self.assertEqual([r["record"]["id"] for r in lines(self.dir / "rejected.jsonl")], ["e0000", "e0001", "e0002"])
        self.assertEqual(self.pending(), [])

    def test_undeliverable_statuses_keep_everything(self):
        server = self.server()
        for status in (200, 401, 403, 404, 429, 500, 503):
            with self.subTest(status=status):
                server.status = status
                box.append([event(1)])
                self.assertEqual(self.run_sender(), 0)
                self.assertEqual(self.stored(), [event(1)])
                self.assertFalse((self.dir / "rejected.jsonl").exists())
                for name in ("sending.jsonl", "outbox.jsonl"):
                    if (self.dir / name).exists():
                        (self.dir / name).unlink()

    def test_wrong_credentials_keep_records(self):
        server = self.server()
        self.configure(server.host, secret_key="wrong")
        box.append([event(1)])
        self.assertEqual(self.run_sender(), 0)
        self.assertEqual(self.stored(), [event(1)])
        self.assertEqual(server.ids(), [])

    def test_invalid_outbox_line_is_rejected_and_the_rest_delivered(self):
        server = self.server()
        box.append([event(1)])
        with open(self.dir / "outbox.jsonl", "a") as handle:
            handle.write("this is not json\n[1, 2]\n")
        box.append([event(2)])
        self.run_sender()
        self.assertEqual(server.ids(), ["e0001", "e0002"])
        rejected = lines(self.dir / "rejected.jsonl")
        self.assertEqual([r["record"] for r in rejected], ["this is not json", [1, 2]])
        self.assertEqual(self.pending(), [])

    def test_proxy_variables_are_ignored(self):
        server = self.server()
        with FakeLangfuse() as proxy:
            for key in ("HTTP_PROXY", "http_proxy", "ALL_PROXY", "HTTPS_PROXY"):
                os.environ[key] = proxy.host
            box.append([event(1)])
            self.run_sender()
            self.assertEqual(server.ids(), ["e0001"])
            self.assertEqual(proxy.requests, [])

    def test_redirect_is_not_followed(self):
        server = self.server()
        with FakeLangfuse() as elsewhere:
            server.redirect_to = elsewhere.host + "/api/public/ingestion"
            box.append([event(1)])
            self.assertEqual(self.run_sender(), 0)
            self.assertEqual(elsewhere.requests, [])
            self.assertEqual(self.stored(), [event(1)])

    def test_one_large_event_goes_alone(self):
        server = self.server()
        big = {"id": "big", "body": "x" * 3_500_000}
        box.append([event(1), big, event(2)])
        self.run_sender()
        self.assertEqual([[e["id"] for e in b] for b in server.batches], [["e0001"], ["big"], ["e0002"]])

    def test_second_sender_exits_when_lock_is_held(self):
        server = self.server()
        box.append([event(1)])
        fd = box.lock_file("sender.lock", blocking=False)
        self.assertIsNone(self.start())  # ensure_sender sees it held
        proc = subprocess.Popen([sys.executable, str(ROOT / "scripts" / "telemetry-send.py")], env=dict(os.environ))
        self.procs.append(proc)
        self.assertEqual(proc.wait(timeout=30), 0)  # the sender itself also exits at once
        os.close(fd)
        self.assertEqual(server.ids(), [])
        self.assertEqual(self.stored(), [event(1)])


if __name__ == "__main__":
    unittest.main(verbosity=1)
