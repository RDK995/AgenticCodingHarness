#!/usr/bin/env python3
"""Tests for scripts/telemetry.py start (M31 T1) and skills/telemetry/SKILL.md.

Run: python3 .harness-dev/test-telemetry-command.py
Every test runs against a temporary HOME and a fake `docker` on PATH.
"""
import json
import os
import re
import socket
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_fixtures as fx  # noqa: E402
from fake_langfuse import PUBLIC_KEY, SECRET_KEY, FakeLangfuse  # noqa: E402
SCRIPT = ROOT / "scripts" / "telemetry.py"
HOOK = ROOT / "scripts" / "telemetry-hook.py"
SKILL = ROOT / "skills" / "telemetry" / "SKILL.md"

FAKE_DOCKER = """#!%s
import os, sys
ctl = os.environ["FAKE_DOCKER_DIR"]
with open(os.path.join(ctl, "calls.log"), "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\\n")
args = sys.argv[1:]
if args[:1] == ["info"]:
    sys.exit(int(open(os.path.join(ctl, "info_exit")).read().strip() or 0))
if args[:1] == ["compose"]:
    if "up" in args:
        sys.exit(int(open(os.path.join(ctl, "up_exit")).read().strip() or 0))
    if "ps" in args:
        if os.path.exists(os.path.join(ctl, "running")):
            print("langfuse-web")
        sys.exit(0)
sys.exit(0)
""" % sys.executable


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        tmp = Path(self.tmp.name)
        self.home = tmp / "home"
        self.home.mkdir()
        self.ctl = tmp / "ctl"
        self.ctl.mkdir()
        self.bin = tmp / "bin"
        self.bin.mkdir()
        self.empty = tmp / "empty"
        self.empty.mkdir()
        fake = self.bin / "docker"
        fake.write_text(FAKE_DOCKER)
        fake.chmod(0o755)
        (self.ctl / "info_exit").write_text("0")
        (self.ctl / "up_exit").write_text("0")
        self.telemetry = self.home / ".config" / "harness" / "telemetry"

    def run_sub(self, command, *args):
        env = {"HOME": str(self.home), "PATH": str(self.bin), "FAKE_DOCKER_DIR": str(self.ctl)}
        return subprocess.run([sys.executable, str(SCRIPT), command, *args],
                              env=env, capture_output=True, text=True, timeout=60)

    def run_start(self, *args, docker=True, port=None):
        env = {
            "HOME": str(self.home),
            "PATH": str(self.bin) if docker else str(self.empty),
            "FAKE_DOCKER_DIR": str(self.ctl),
            "HARNESS_TELEMETRY_WAIT": "0",
        }
        if port is not None:
            env["HARNESS_TELEMETRY_PORT"] = str(port)
        return subprocess.run(
            [sys.executable, str(SCRIPT), "start", *args],
            env=env, capture_output=True, text=True, timeout=60,
        )

    def calls(self):
        path = self.ctl / "calls.log"
        return path.read_text().splitlines() if path.exists() else []

    def assert_refused(self, result):
        self.assertNotEqual(result.returncode, 0)
        output = (result.stdout + result.stderr).strip()
        self.assertTrue(output)
        self.assertEqual(len(output.splitlines()), 1, output)
        self.assertNotIn("Traceback", output)
        self.assertFalse(any("up" in c.split() for c in self.calls() if c.startswith("compose")))
        for name in ("config.json", "outbox.jsonl", "docker-compose.yml", ".env"):
            self.assertEqual(list(self.telemetry.rglob(name)) if self.telemetry.exists() else [], [], name)


class RefusalTests(Base):
    def test_no_docker(self):
        result = self.run_start(docker=False, port=free_port())
        self.assert_refused(result)
        self.assertIn("not installed", result.stdout + result.stderr)
        self.assertFalse(self.telemetry.exists())

    def test_daemon_not_running(self):
        (self.ctl / "info_exit").write_text("1")
        result = self.run_start(port=free_port())
        self.assert_refused(result)
        self.assertIn("not running", result.stdout + result.stderr)
        self.assertFalse(self.telemetry.exists())

    def test_port_taken_and_not_running(self):
        with socket.socket() as held:
            held.bind(("127.0.0.1", 0))
            held.listen()
            port = held.getsockname()[1]
            result = self.run_start(port=port)
        self.assert_refused(result)
        self.assertIn("already in use", result.stdout + result.stderr)
        self.assertIn(str(port), result.stdout + result.stderr)
        self.assertFalse(self.telemetry.exists())

    def test_wildcard_listener_is_refused(self):
        with socket.socket() as held:
            held.bind(("", 0))
            held.listen()
            port = held.getsockname()[1]
            result = self.run_start(port=port)
        self.assert_refused(result)
        self.assertIn("already in use", result.stdout + result.stderr)

    def test_time_wait_only_port_is_free(self):
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        client = socket.create_connection(("127.0.0.1", port))
        served, _ = listener.accept()
        served.close()  # server side closes first: TIME_WAIT lands on the server's port
        time.sleep(0.2)
        client.close()
        listener.close()
        result = self.run_start(port=port)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("already in use", result.stdout + result.stderr)
        self.assertTrue(any(c.startswith("compose") and "up" in c.split() for c in self.calls()), self.calls())


class StartTests(Base):
    def test_every_image_is_pinned_and_minio_is_not_the_removed_hub_name(self):
        self.assertEqual(self.run_start(port=free_port()).returncode, 0)
        text = (self.telemetry / "langfuse" / "docker-compose.yml").read_text()
        images = re.findall(r"(?m)^\s+image:\s*(\S+)\s*$", text)
        self.assertEqual(len(images), 6, images)
        for image in images:
            self.assertRegex(image, r"(:[\w][\w.-]*|@sha256:[0-9a-f]{64})$", image)
            self.assertFalse(image.endswith(":latest"), image)
        # Docker Hub no longer serves minio/minio (pull access denied on the live run).
        self.assertNotIn("minio/minio", " ".join(i for i in images if not i.startswith(("quay.io/", "cgr.dev/"))))

    def test_first_and_second_start(self):
        port = free_port()
        result = self.run_start(port=port)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        compose_file = self.telemetry / "langfuse" / "docker-compose.yml"
        text = compose_file.read_text()
        version = re.search(r'^LANGFUSE_VERSION = "([^"]+)"', SCRIPT.read_text(), re.M).group(1)
        self.assertRegex(version, r"^3\.\d+\.\d+$")
        self.assertIn("langfuse/langfuse:" + version, text)
        self.assertIn("langfuse/langfuse-worker:" + version, text)
        self.assertNotIn("latest", text)
        published = re.findall(r'^\s*-\s*"?(\d[^\s"]*:\d+(?::\d+)?)"?\s*$', text, re.M)
        self.assertEqual(published, ["127.0.0.1:%d:3000" % port])
        self.assertRegex(text, r"(?m)^volumes:\n\s+\w+:")
        for key in ("ORG_ID", "ORG_NAME", "PROJECT_ID", "PROJECT_NAME", "PROJECT_PUBLIC_KEY",
                    "PROJECT_SECRET_KEY", "USER_EMAIL", "USER_NAME", "USER_PASSWORD"):
            self.assertIn("LANGFUSE_INIT_" + key, text)
        self.assertTrue(any(c.startswith("compose") and " up " in c + " " and "-d" in c.split()
                            for c in self.calls()), self.calls())

        config_path = self.telemetry / "config.json"
        self.assertEqual(stat.S_IMODE(config_path.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE((self.telemetry / "langfuse" / ".env").stat().st_mode), 0o600)
        config = json.loads(config_path.read_text())
        self.assertIs(config["enabled"], True)
        self.assertEqual(config["host"], "http://127.0.0.1:%d" % port)
        self.assertTrue(config["public_key"].startswith("pk-lf-"))
        self.assertTrue(config["secret_key"].startswith("sk-lf-"))
        self.assertIn("http://127.0.0.1:%d" % port, result.stdout)
        self.assertIn(config["email"], result.stdout)
        self.assertIn(config["password"], result.stdout)
        env_before = (self.telemetry / "langfuse" / ".env").read_text()
        periods = json.loads((self.telemetry / "state.json").read_text())["off_periods"]
        self.assertEqual((len(periods), periods[0][0]), (1, ""))  # nothing from before now is recorded

        (self.ctl / "running").write_text("1")
        with socket.socket() as held:
            held.bind(("127.0.0.1", port))
            held.listen()
            again = self.run_start(port=port)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        config2 = json.loads(config_path.read_text())
        self.assertEqual(config2["public_key"], config["public_key"])
        self.assertEqual(config2["secret_key"], config["secret_key"])
        self.assertEqual((self.telemetry / "langfuse" / ".env").read_text(), env_before)
        self.assertEqual(json.loads((self.telemetry / "state.json").read_text())["off_periods"], periods)
        (self.telemetry / "state.json").unlink()  # as set up before off periods were kept
        self.assertEqual(self.run_start(port=port).returncode, 0)
        self.assertEqual(json.loads((self.telemetry / "state.json").read_text())["off_periods"][0][0], "")

    def test_compose_failure_writes_no_config(self):
        (self.ctl / "up_exit").write_text("1")
        result = self.run_start(port=free_port())
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stdout + result.stderr)
        self.assertFalse((self.telemetry / "config.json").exists())


class StopStatusTests(Base):
    def write_state(self, **state):
        self.telemetry.mkdir(parents=True, exist_ok=True)
        (self.telemetry / "state.json").write_text(json.dumps(state))

    def test_stop_keeps_data(self):
        self.assertEqual(self.run_start(port=free_port()).returncode, 0)
        compose_file = self.telemetry / "langfuse" / "docker-compose.yml"
        compose_before = compose_file.read_text()
        config_before = (self.telemetry / "config.json").read_text()
        volumes = re.findall(r"(?m)^  (langfuse_\w+):$", compose_before)
        self.assertTrue(volumes)
        result = self.run_sub("stop")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("data is kept", result.stdout)
        stops = [c for c in self.calls() if c.startswith("compose") and c.split()[-1] == "stop"]
        self.assertEqual(len(stops), 1, self.calls())
        for call in self.calls():
            self.assertNotIn("down", call.split())
            self.assertNotIn("-v", call.split())
            self.assertNotIn("volume", call.split())
        self.assertEqual(re.findall(r"(?m)^  (langfuse_\w+):$", compose_file.read_text()), volumes)
        self.assertEqual((self.telemetry / "config.json").read_text(), config_before)

    def test_stop_never_set_up(self):
        result = self.run_sub("stop")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("start", result.stdout)
        self.assertEqual([c for c in self.calls() if c.startswith("compose")], [])

    def test_stop_without_docker(self):
        env = {"HOME": str(self.home), "PATH": str(self.empty)}
        result = subprocess.run([sys.executable, str(SCRIPT), "stop"], env=env,
                                capture_output=True, text=True, timeout=60)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(result.stdout.strip().splitlines()), 1)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_status_running(self):
        with FakeLangfuse() as server:
            self.telemetry.mkdir(parents=True)
            (self.telemetry / "config.json").write_text(json.dumps(
                {"enabled": True, "host": server.host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}))
            (self.telemetry / "outbox.jsonl").write_text('{"id":"a"}\n{"id":"b"}\n')
            (self.telemetry / "sending.jsonl").write_text('{"id":"c"}\n\n{"id":"d"}\n{"id":"e"}\n')
            self.write_state(last_sent="2026-12-24T10:15:00Z", last_review="2026-12-01")
            (self.ctl / "running").write_text("1")
            result = self.run_sub("status")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out = result.stdout
        self.assertIn("Running: yes", out)
        self.assertIn("Reachable: yes", out)
        self.assertIn("Address: " + server.host, out)
        self.assertIn("Records waiting: 5", out)
        self.assertIn("Last sent: 2026-12-24T10:15:00Z", out)
        self.assertIn("Last review: 2026-12-01", out)
        self.assertNotIn(SECRET_KEY, out)

    def test_status_not_running(self):
        port = free_port()
        self.telemetry.mkdir(parents=True)
        (self.telemetry / "config.json").write_text(json.dumps(
            {"enabled": False, "host": "http://127.0.0.1:%d" % port, "public_key": "p", "secret_key": "s"}))
        result = self.run_sub("status")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        out = result.stdout
        self.assertIn("Running: no", out)
        self.assertIn("Reachable: no", out)
        self.assertIn("Address: http://127.0.0.1:%d" % port, out)
        self.assertIn("Records waiting: 0", out)
        self.assertIn("Last sent: never", out)
        self.assertIn("Last review: never", out)

    def test_status_writes_nothing(self):
        result = self.run_sub("status")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Address: not set up", result.stdout)
        self.assertFalse((self.home / ".config").exists())


class SenderStateTests(unittest.TestCase):
    def test_sender_records_last_sent(self):
        import telemetry_outbox as box
        with tempfile.TemporaryDirectory() as tmp:
            saved = os.environ.get("HOME")
            os.environ["HOME"] = tmp
            try:
                with FakeLangfuse() as server:
                    box.ensure_folder()
                    (box.folder() / "config.json").write_text(json.dumps(
                        {"enabled": True, "host": server.host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}))
                    box.append([{"id": "e1", "type": "trace-create", "body": {}}])
                    proc = box.ensure_sender()
                    self.assertIsNotNone(proc)
                    proc.wait(timeout=30)
                    self.assertEqual(server.ids(), ["e1"])
                state_path = box.folder() / "state.json"
                self.assertRegex(box.load_state().get("last_sent", ""), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
                self.assertEqual(stat.S_IMODE(state_path.stat().st_mode), 0o600)
            finally:
                if saved is None:
                    os.environ.pop("HOME", None)
                else:
                    os.environ["HOME"] = saved


class SwitchTests(Base):
    def setUp(self):
        super().setUp()
        self.project = Path(self.tmp.name) / "project"
        (self.project / ".harness").mkdir(parents=True)
        self.transcripts = Path(self.tmp.name) / "transcripts"

    def configure(self, host):
        self.telemetry.mkdir(parents=True, exist_ok=True)
        (self.telemetry / "config.json").write_text(json.dumps(
            {"enabled": True, "host": host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}))

    def hook(self, session, transcript, event="PostToolUse"):
        env = {"HOME": str(self.home), "PATH": str(self.bin), "CLAUDE_PROJECT_DIR": str(self.project)}
        payload = {"hook_event_name": event, "session_id": session, "transcript_path": str(transcript),
                   "cwd": str(self.project)}
        result = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload), env=env,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def outbox_lines(self):
        path = self.telemetry / "outbox.jsonl"
        return [x for x in path.read_text().splitlines() if x.strip()] if path.exists() else []

    def wait_for(self, check, seconds=20):
        for _ in range(int(seconds * 10)):
            if check():
                return True
            time.sleep(0.1)
        return check()

    def test_off_and_on(self):
        with FakeLangfuse() as server:
            self.configure(server.host)
            pre = [{"id": "pre%d" % i, "type": "trace-create", "body": {"id": "pre%d" % i}} for i in range(3)]
            (self.telemetry / "outbox.jsonl").write_text("".join(json.dumps(e) + "\n" for e in pre))
            config_before = (self.telemetry / "config.json").read_bytes()
            off = self.run_sub("off")
            self.assertEqual(off.returncode, 0, off.stdout + off.stderr)
            self.assertEqual(len(off.stdout.strip().splitlines()), 1)
            self.assertEqual(self.calls(), [])
            main, steps, metas = fx.session(self.transcripts)
            fx.write_metas(metas)
            during, after = steps[:10], steps[10:]
            for _ in fx.replay_now(during):
                self.assertEqual(self.hook(fx.SESSION, main), "")
            self.assertEqual(len(self.outbox_lines()), 3)
            time.sleep(1)
            self.assertEqual(server.ids(), [])
            on = self.run_sub("on")
            self.assertEqual(on.returncode, 0, on.stdout + on.stderr)
            self.assertEqual(len(on.stdout.strip().splitlines()), 1)
            self.assertTrue(self.wait_for(lambda: server.ids() == ["pre0", "pre1", "pre2"]), server.ids())
            for _ in fx.replay_now(after):
                self.assertEqual(self.hook(fx.SESSION, main), "")
            self.assertEqual(self.hook(fx.SESSION, main, "SessionEnd"), "")
            self.assertTrue(self.wait_for(lambda: "MARK-FINAL" in json.dumps(server.events)))
            delivered = json.dumps(server.events)
            for mark in ("MARK-PROMPT-1", "MARK-THINK-1", "msg_1", "MARK-FULL-OUTPUT-1", "MARK-ERR-2"):
                self.assertNotIn(mark, delivered)
            for mark in ("MARK-SA-ANSWER", "MARK-SC-ANSWER", "MARK-FINAL"):
                self.assertIn(mark, delivered)
            self.assertEqual(server.ids()[:3], ["pre0", "pre1", "pre2"])
        self.assertEqual((self.telemetry / "config.json").read_bytes(), config_before)
        self.assertEqual(self.calls(), [])

    def test_off_on_without_config(self):
        for command in ("off", "on"):
            result = self.run_sub(command)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(len(result.stdout.strip().splitlines()), 1)
            self.assertIn("start", result.stdout)
        self.assertFalse(self.telemetry.exists())

    def test_not_local_says_so_once_per_session(self):
        with FakeLangfuse() as server:
            host = "http://0.0.0.0:" + server.host.rsplit(":", 1)[1]
            self.configure(host)
            (self.telemetry / "outbox.jsonl").write_text('{"id":"pre0","type":"trace-create","body":{}}\n')
            main, steps, metas = fx.session(self.transcripts)
            fx.write_metas(metas)
            outputs = [self.hook(fx.SESSION, main) for _ in fx.replay(steps[:6])]
            self.assertEqual(len(outputs[0].strip().splitlines()), 1, outputs[0])
            self.assertIn(host, json.loads(outputs[0])["systemMessage"])
            self.assertEqual(outputs[1:], [""] * 5)
            other = "22222222-aaaa-4bbb-8ccc-000000000002"
            main2, steps2, _ = fx.session(self.transcripts / "two", other)
            outputs2 = [self.hook(other, main2) for _ in fx.replay(steps2[:3])]
            self.assertIn("systemMessage", json.loads(outputs2[0]))
            self.assertEqual(outputs2[1:], [""] * 2)
            self.assertEqual(len(self.outbox_lines()), 1)
            time.sleep(1)
            self.assertEqual(server.ids(), [])
            self.assertEqual(server.requests, [])

    def test_no_config_hook_prints_and_creates_nothing(self):
        main, steps, metas = fx.session(self.transcripts)
        for _ in fx.replay(steps[:3]):
            self.assertEqual(self.hook(fx.SESSION, main), "")
        self.assertFalse((self.telemetry / "sessions").exists())


class SkillTests(unittest.TestCase):
    def test_skill_text(self):
        text = SKILL.read_text()
        self.assertRegex(text, r"(?m)^name: telemetry$")
        self.assertIn("Run this only when the owner invokes `/harness:telemetry` themselves.", text)
        self.assertIn("The implement loop and the orchestrator never run it.", text)
        self.assertIn('python3 "${CLAUDE_PLUGIN_ROOT}/scripts/telemetry.py"', text)
        for sub in ("start", "stop", "status", "off", "on"):
            self.assertRegex(text, r"`%s`" % sub)


if __name__ == "__main__":
    unittest.main()
