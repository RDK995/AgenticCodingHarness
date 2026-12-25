#!/usr/bin/env python3
"""End-to-end test of the events sent straight to the outbox (M34): guard blocks, loop steps and waits.

Run: python3 .harness-dev/test-telemetry-loop-events.py
The guards run by the commands registered in hooks/hooks.json, with HOME and HARNESS_GUARD_STATE_DIR
in a temporary directory. The loop driver runs with the same temporary HOME and a fake `claude`. The real ~/.config/harness/telemetry is never touched.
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
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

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

_spec = importlib.util.spec_from_file_location(
    "test_implement_loop", str(Path(__file__).resolve().parent / "test-implement-loop.py"))
loop = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(loop)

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


# The loop's deny rules as committed at the M34 baseline, written out so that a change to them fails here.
BASELINE_DENY_RULES = [
    "Bash(git push:*)", "Bash(git merge:*)", "Bash(git pull:*)", "Bash(gh pr merge:*)", "Bash(git rebase:*)",
    "Bash(git reset --hard:*)", "Bash(git commit --amend:*)", "Bash(git filter-branch:*)",
    "Bash(git filter-repo:*)", "Bash(git checkout main:*)", "Bash(git checkout master:*)",
    "Bash(git switch main:*)", "Bash(git switch master:*)", "Bash(git branch -f:*)", "Bash(git update-ref:*)",
    "Bash(git branch -m:*)", "Bash(git branch -M:*)", "Bash(git branch --move:*)", "Bash(git branch --force:*)",
    "Bash(git checkout -B:*)", "Bash(git switch -C:*)", "Bash(git switch --force-create:*)",
    "Bash(git reset --soft:*)", "Bash(git reset --mixed:*)", "Bash(git reset --keep:*)",
    "Bash(git reset --merge:*)", "Bash(git reset HEAD~*)", "Bash(git reset HEAD^*)",
    "Bash(git commit * --amend*)",
]
NOW = 1_800_000_000
RESET = NOW + 60
PLAN = [
    {"statuses": {"M1": "REVIEW", "M2": "TODO"}, "print": "HARNESS_LOOP_RESULT: BOUNDARY"},
    {"print": "Claude AI usage limit reached|%d" % RESET, "exit": 1},
    {"print": "HARNESS_LOOP_RESULT: HUMAN \u2014 pick a name"},
]


class LoopEventTests(send.Base):
    def run_loop(self, label, script=ROOT / "scripts" / "implement-loop.py"):
        """Run PLAN to the loop's end in a fresh project; returns what the loop left and was started with."""
        base = self.tmp / label
        project, tools = base / "project", base / "tools"
        (project / ".harness").mkdir(parents=True)
        tools.mkdir()
        (project / ".harness" / "state.json").write_text(json.dumps(
            {"schema_version": 1, "current_milestone": "M1",
             "milestones": {m: {"outcome": m, "status": "TODO"} for m in ("M1", "M2")}}))
        (project / ".harness" / "requirements.md").write_text("## Open Questions\n\nNone\n")
        (project / ".harness" / "milestones.md").write_text("# milestones\n")
        for args in (["init", "-q"], ["add", "-A"],
                     ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "init"],
                     ["checkout", "-q", "-b", "work"]):
            subprocess.run(["git", *args], cwd=project, env=self.env(), capture_output=True, check=True)
        fake = SimpleNamespace(tools=tools, notify=tools / "notifications.txt")
        claude = loop.ImplementLoopTests.scripted_claude(fake, PLAN)
        env = self.env()
        env.pop("HARNESS_LOOP_CLAUDE", None)
        env["HARNESS_LOOP_ALERT_CONFIG"] = str(tools / "alert.json")
        env.update(loop.clock_env(NOW, 30))
        state = project / ".harness" / "loop"
        self.addCleanup(subprocess.run, [sys.executable, str(script), "stop", "--project", str(project)],
                        env=env, capture_output=True, timeout=60)
        done = subprocess.run(
            [sys.executable, str(script), "start", "--project", str(project), "--claude", str(claude),
             "--notify-file", str(fake.notify)], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(loop.wait_for(
            lambda: (state / "outcome.json").exists() and not (state / "driver.pid").exists()
            and "implement loop stopped: " in fake.notify.read_text(), timeout=30), "driver did not finish")
        outcome = json.loads((state / "outcome.json").read_text())
        del outcome["time"]
        return {
            "outcome": outcome,
            "notifications": [loop.TIMESTAMP.sub("", line) for line in fake.notify.read_text().splitlines()],
            "argv": [run["argv"] for run in loop.ImplementLoopTests.recorded_runs(fake)],
        }

    def flag(self, argv, name):
        return argv[argv.index(name) + 1]

    def deny(self, argv):
        values = argv[argv.index("--disallowedTools") + 1:argv.index("--append-system-prompt")]
        values = values[:values.index("--session-id")] if "--session-id" in values else values
        self.assertEqual(json.loads(self.flag(argv, "--settings"))["permissions"]["deny"], values)
        return values

    def events(self, server, name):
        return [e["body"] for e in server.events if e["type"] == "event-create" and e["body"]["name"] == name]

    def test_each_step_and_wait_is_one_event_on_that_steps_session_trace(self):
        server = self.server()
        run = self.run_loop("on")
        self.settle()
        sessions = [self.flag(argv, "--session-id") for argv in run["argv"]]
        self.assertEqual(len(set(sessions)), 3)
        for argv in run["argv"]:
            self.assertEqual(argv[argv.index("--session-id") + 2], "-p")
        steps = sorted(self.events(server, "loop-step"), key=lambda body: body["metadata"]["step"])
        self.assertEqual([body["traceId"] for body in steps], sessions)
        limit = "usage limit reached (resets %s)" % loop.reset_text(RESET)
        expected = [
            (1, 0, "BOUNDARY", "progress", "progress"),
            (2, 1, "NONE", limit, limit),
            (3, 0, "HUMAN", "pick a name", "stopped for the human: pick a name"),
        ]
        self.assertEqual([body["metadata"] for body in steps], [
            {"step": step, "attempt": 1, "milestone": "M1", "exit_status": status, "result": result,
             "sentence": sentence, "outcome": outcome}
            for step, status, result, sentence, outcome in expected])
        (wait,) = self.events(server, "usage-limit-wait")
        self.assertEqual(wait["traceId"], sessions[1])
        self.assertEqual(wait["metadata"], {
            "reset": loop.reset_text(RESET), "step": 2, "milestone": "M1",
            "reset_at": datetime.fromtimestamp(RESET).astimezone().isoformat(timespec="seconds")})

    def test_the_loop_decides_and_denies_the_same_whatever_telemetry_does(self):
        quiet = self.run_loop("none")
        self.assertFalse((self.home / ".config").exists())
        for argv in quiet["argv"]:
            self.assertNotIn("--session-id", argv)
        server = self.server()
        on = self.run_loop("on")
        self.settle()
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            host = "http://127.0.0.1:%d" % probe.getsockname()[1]
        (self.dir / "config.json").write_text(json.dumps(
            {"enabled": True, "host": host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}))
        down = self.run_loop("down")
        self.assertTrue(send.wait_for(lambda: self.lock_free() and not self.sender_processes()))
        self.assertIn("--session-id", down["argv"][0])
        self.assertEqual(quiet["outcome"]["outcome"], "stopped for the human: pick a name")
        for name, run in (("on", on), ("down", down)):
            with self.subTest(setup=name):
                self.assertEqual(run["outcome"], quiet["outcome"])
                self.assertEqual(run["notifications"], quiet["notifications"])
        for argv in quiet["argv"] + on["argv"] + down["argv"]:
            self.assertEqual(self.deny(argv), BASELINE_DENY_RULES)

    def test_missing_or_broken_telemetry_module_leaves_the_loop_as_it_was(self):
        expected = self.run_loop("plain")
        self.server()
        plugin = self.tmp / "plugin"
        for module, text in (("telemetry_outbox", "raise SystemExit(3)\n"),
                             ("telemetry_direct", "def broken(:\n"),
                             ("telemetry_events", "raise SystemExit(3)\n")):
            shutil.rmtree(plugin, ignore_errors=True)
            shutil.copytree(ROOT / "scripts", plugin / "scripts")
            (plugin / "scripts" / (module + ".py")).write_text(text)
            with self.subTest(module=module):
                run = self.run_loop("broken-" + module, plugin / "scripts" / "implement-loop.py")
                self.assertEqual(run["outcome"], expected["outcome"])
                self.assertEqual(run["notifications"], expected["notifications"])
                self.assertEqual(len(run["argv"]), 3)


if __name__ == "__main__":
    unittest.main()
