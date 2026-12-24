#!/usr/bin/env python3
"""End-to-end test of the events sent straight to the outbox (M34): guard blocks.

Run: python3 .harness-dev/test-telemetry-loop-events.py
The guards run by the commands registered in hooks/hooks.json, with HOME and HARNESS_GUARD_STATE_DIR
in a temporary directory. The real ~/.config/harness/telemetry is never touched.
"""
import fcntl
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_fixtures as fx  # noqa: E402
from fake_langfuse import PUBLIC_KEY, SECRET_KEY  # noqa: E402
from telemetry_records import observation_id  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "test_telemetry_send", str(Path(__file__).resolve().parent / "test-telemetry-send.py"))
send = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(send)

HOOKS = json.loads((ROOT / "hooks" / "hooks.json").read_text())["hooks"]
GUARDS = ("guard-bash", "guard-after-handback")


def guard_command(event, guard, root=ROOT):
    (found,) = [hook["command"] for entry in HOOKS[event] for hook in entry["hooks"]
                if guard + ".py" in hook["command"]]
    return found.replace("${CLAUDE_PLUGIN_ROOT}", str(root))


class GuardBlockTests(send.Base):
    def setUp(self):
        super().setUp()
        self.main = self.transcripts / (fx.SESSION + ".jsonl")
        self.state = self.tmp / "guard-state"

    def guard(self, event, guard, payload, project="default", root=ROOT):
        """Run the registered command; returns (stdout, stderr, exit status, seconds)."""
        env = self.env(self.project if project == "default" else project)
        env["HARNESS_GUARD_STATE_DIR"] = str(self.state)
        began = time.monotonic()
        done = subprocess.run(guard_command(event, guard, root), shell=True, input=json.dumps(payload).encode(),
                              env=env, cwd=str(self.tmp), capture_output=True, timeout=30)
        return done.stdout, done.stderr, done.returncode, time.monotonic() - began

    def call(self, command="ls", **extra):
        data = self.payload("PreToolUse", self.main, tool_name="Bash", tool_use_id="toolu_g1",
                            tool_input={"command": command})
        data.update(extra)
        return data

    def scenario(self, guard, blocked, root=ROOT, **extra):
        """A fixture action for `guard` that it blocks or allows; returns the PreToolUse result."""
        if guard == "guard-bash":
            return self.guard("PreToolUse", guard, self.call("sleep 5" if blocked else "ls", **extra), root=root)
        extra = dict({"agent_id": fx.AGENT_A, "agent_type": "harness:worker"}, **extra)
        if blocked:
            self.guard("SubagentStop", guard, self.payload("SubagentStop", self.main, **extra), root=root)
        return self.guard("PreToolUse", guard, self.call(**extra), root=root)

    def config(self, host, enabled=True):
        self.dir.mkdir(parents=True, exist_ok=True)
        self.dir.chmod(0o700)
        (self.dir / "config.json").write_text(json.dumps(
            {"enabled": enabled, "host": host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}))

    def blocks(self, server):
        self.settle()
        return [e["body"] for e in server.events if e["type"] == "event-create" and e["body"]["name"] == "guard-block"]

    def waiting(self):
        return [json.loads(line) for path in self.pending() for line in path.read_text().splitlines()]

    def reason(self, out):
        return json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]

    def test_bash_guard_block_is_one_event_on_the_session_trace(self):
        server = self.server()
        out = self.scenario("guard-bash", True)[0]
        (body,) = self.blocks(server)
        self.assertEqual(body["traceId"], fx.SESSION)
        self.assertEqual(body["metadata"], {"guard": "guard-bash", "reason": self.reason(out), "tool": "Bash"})
        self.assertNotIn("parentObservationId", body)

    def test_handback_guard_block_hangs_under_the_subagent_span(self):
        server = self.server()
        out = self.scenario("guard-after-handback", True)[0]
        (body,) = self.blocks(server)
        self.assertEqual(body["traceId"], fx.SESSION)
        self.assertEqual(body["metadata"],
                         {"guard": "guard-after-handback", "reason": self.reason(out), "tool": "Bash"})
        self.assertEqual(body["parentObservationId"], observation_id(fx.SESSION, fx.AGENT_A))

    def test_subagent_transcript_path_gives_the_session_trace(self):
        server = self.server()
        path = self.transcripts / fx.SESSION / "subagents" / ("agent-%s.jsonl" % fx.AGENT_A)
        self.guard("PreToolUse", "guard-bash", self.call("sleep 5", transcript_path=str(path), agent_id=fx.AGENT_A))
        (body,) = self.blocks(server)
        self.assertEqual(body["traceId"], fx.SESSION)
        self.assertEqual(body["parentObservationId"], observation_id(fx.SESSION, fx.AGENT_A))

    def test_ids_repeat_for_one_tool_use_and_differ_without_one(self):
        server = self.server()
        for _ in range(2):
            self.scenario("guard-bash", True)
        self.assertEqual(len({body["id"] for body in self.blocks(server)}), 1)
        server.events.clear()
        for _ in range(2):
            self.scenario("guard-bash", True, tool_use_id=None)
        self.assertEqual(len({body["id"] for body in self.blocks(server)}), 2)

    def test_allowed_calls_give_no_event(self):
        server = self.server()
        for guard in GUARDS:
            self.scenario(guard, False)
        self.assertEqual(self.blocks(server), [])

    def test_incomplete_payload_records_nothing(self):
        server = self.server()
        for bad in ({"transcript_path": None}, {"transcript_path": ""}, {"session_id": "../x"}):
            self.scenario("guard-bash", True, **bad)
        self.assertEqual(self.blocks(server), [])

    def test_project_without_harness_records_nothing(self):
        server = self.server()
        bare = self.tmp / "bare"
        (bare / ".git").mkdir(parents=True)
        out = self.guard("PreToolUse", "guard-bash", self.call("sleep 5", cwd=str(bare)), project=bare)[0]
        self.assertIn(b'"deny"', out)
        self.assertEqual(self.blocks(server), [])

    def test_output_is_byte_identical_whatever_telemetry_does(self):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            down = "http://127.0.0.1:%d" % probe.getsockname()[1]
        server = self.server()
        setups = {"no config": None, "off": (server.host, False), "on": (server.host, True), "down": (down, True)}
        for guard in GUARDS:
            for blocked in (True, False):
                seen = {}
                for name, setup in setups.items():
                    shutil.rmtree(self.home / ".config", ignore_errors=True)
                    shutil.rmtree(self.state, ignore_errors=True)
                    if setup:
                        self.config(*setup)
                    out, err, status, seconds = self.scenario(guard, blocked)
                    seen[name] = (out, err, status)
                    with self.subTest(guard=guard, blocked=blocked, setup=name):
                        if name == "no config":
                            self.assertFalse((self.home / ".config").exists())
                            continue
                        self.settle() if name != "down" else None
                        if name == "off":
                            self.assertFalse((self.dir / "outbox.jsonl").exists())
                        if name == "down":
                            self.assertLess(seconds, 1.0)
                            self.assertTrue(send.wait_for(lambda: self.lock_free() and not self.sender_processes()))
                            names = [e["body"]["name"] for e in self.waiting()]
                            self.assertEqual(names, ["guard-block"] if blocked else [])
                with self.subTest(guard=guard, blocked=blocked):
                    self.assertEqual(set(seen.values()), {seen["no config"]})
                    self.assertEqual(seen["no config"][1:], (b"", 0))
                    if blocked:
                        self.assertIn(b'"deny"', seen["no config"][0])

    def test_held_outbox_lock_does_not_hold_the_guard(self):
        server = self.server()
        fd = os.open(str(self.dir / "outbox.lock"), os.O_RDWR | os.O_CREAT, 0o600)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        out, err, status, seconds = self.scenario("guard-bash", True)
        self.assertIn(b'"deny"', out)
        self.assertEqual((err, status), (b"", 0))
        self.assertLess(seconds, 1.0)
        self.assertFalse((self.dir / "outbox.jsonl").exists())
        self.assertEqual(server.events, [])

    def test_missing_or_broken_telemetry_module_changes_nothing(self):
        self.server()
        plugin = self.tmp / "plugin"
        (plugin / "scripts").mkdir(parents=True)
        for guard in GUARDS:
            shutil.copy(ROOT / "scripts" / (guard + ".py"), plugin / "scripts")
        for module in (None, "raise SystemExit(3)\n", "def broken(:\n"):
            if module:
                (plugin / "scripts" / "telemetry_direct.py").write_text(module)
            for guard in GUARDS:
                with self.subTest(guard=guard, module=module):
                    shutil.rmtree(self.state, ignore_errors=True)
                    expected = self.scenario(guard, True)[:3]
                    shutil.rmtree(self.state, ignore_errors=True)
                    self.assertEqual(self.scenario(guard, True, root=plugin)[:3], expected)
                    self.settle()


if __name__ == "__main__":
    unittest.main()
