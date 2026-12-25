#!/usr/bin/env python3
"""End-to-end test of the telemetry hook (M29 T3).

Run: python3 .harness-dev/test-telemetry-send.py
The hook commands are read from the plugin's own registration and run through the shell exactly as
registered, with hook-input JSON on stdin and HOME pointed at a temporary directory that holds a
per-user config naming a fake local Langfuse. The real ~/.config/harness/telemetry is never touched.
"""
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_fixtures as fx  # noqa: E402
from fake_langfuse import PUBLIC_KEY, SECRET_KEY, FakeLangfuse  # noqa: E402
from telemetry_records import observation_id  # noqa: E402

EVENTS = ["SessionStart", "UserPromptSubmit", "PostToolUse", "PostToolUseFailure", "Stop", "SubagentStop",
          "SessionEnd"]
LONG_IN = "".join(str(i % 10) for i in range(30000))
LONG_OUT = "".join(chr(97 + i % 26) for i in range(40000))
# What the session produces: msg_1..5, a1, a2, b1, c1 are model calls; 6 tool calls; 3 subagent spans.
COUNTS = {"trace-create": 1, "generation-create": 9, "span-create": 9}


def command(name):
    return {"type": "command", "command": 'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/%s.py"' % name}


GUARD_HOOKS = {
    "PreToolUse": [{"matcher": "Bash", "hooks": [command("guard-bash")]},
                   {"matcher": "Bash|Edit|Write|MultiEdit|NotebookEdit", "hooks": [command("guard-after-handback")]}],
    "PostToolUse": [{"matcher": "SubagentHandback", "hooks": [command("guard-after-handback")]}],
    "SubagentStop": [{"matcher": "^(harness:)?(worker|verifier)$", "hooks": [command("guard-after-handback")]}],
}


def registered_commands():
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    hooks = json.loads((ROOT / plugin["hooks"]).read_text())["hooks"]
    return {event: entries[0]["hooks"][0]["command"].replace("${CLAUDE_PLUGIN_ROOT}", str(ROOT))
            for event, entries in hooks.items()}


def wait_for(condition, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.02)
    return False


def steps_with_long_tool(root, session_id=fx.SESSION):
    """The fixture session plus a tool call with a very long input and output."""
    main, steps, metas = fx.session(root, session_id)
    steps = steps + [
        (main, fx.assistant(11.0, "msg_4", fx.tool("toolu_9", "Write", content=LONG_IN), "m3")),
        (main, fx.result(11.5, "toolu_9", LONG_OUT, False)),
        (main, fx.assistant(12.0, "msg_5", fx.text("MARK-LAST"), "m3")),
    ]
    return main, steps, metas


def merged(events, kind):
    """Observation bodies of one event type, merged per id in arrival order (Langfuse upsert)."""
    out = {}
    for event in events:
        if event["type"] == kind:
            out.setdefault(event["body"]["id"], {}).update(event["body"])
    return out


def counts(events):
    return {kind: len(merged(events, kind)) for kind in COUNTS}


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home = self.tmp / "home"
        self.project = self.tmp / "project"
        (self.project / ".harness").mkdir(parents=True)
        self.transcripts = self.tmp / "transcripts"
        self.home.mkdir()
        self.dir = self.home / ".config" / "harness" / "telemetry"
        self.commands = registered_commands()

    def server(self):
        server = FakeLangfuse()
        server.__enter__()
        self.addCleanup(server.__exit__)
        self.dir.mkdir(parents=True)
        self.dir.chmod(0o700)
        config = {"enabled": True, "host": server.host, "public_key": PUBLIC_KEY, "secret_key": SECRET_KEY}
        (self.dir / "config.json").write_text(json.dumps(config))
        return server

    def env(self, project_dir=None):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        env.update(HOME=str(self.home), CLAUDE_PLUGIN_ROOT=str(ROOT))
        if project_dir:
            env["CLAUDE_PROJECT_DIR"] = str(project_dir)
        return env

    def run_hook(self, event, payload, project_dir="default", stdin=None, cwd=None):
        """Run the registered command for `event`; returns elapsed seconds. Must exit 0 and print nothing."""
        project = self.project if project_dir == "default" else project_dir
        data = stdin if stdin is not None else json.dumps(payload)
        began = time.monotonic()
        done = subprocess.run(self.commands[event], shell=True, input=data.encode(), env=self.env(project),
                              cwd=str(cwd or self.tmp), capture_output=True, timeout=30)
        elapsed = time.monotonic() - began
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((done.stdout, done.stderr), (b"", b""))
        return elapsed

    def payload(self, event, main, **extra):
        data = {"hook_event_name": event, "session_id": main.stem, "transcript_path": str(main),
                "cwd": str(self.project)}
        data.update(extra)
        return data

    def fire(self, event, main, **extra):
        return self.run_hook(event, self.payload(event, main, **extra))

    def replay(self, main, steps):
        """Write the transcript step by step, firing a hook after each; subagents get a SubagentStop."""
        last = {path: n for n, (path, _) in enumerate(steps)}
        for n, (path, text) in enumerate(steps):
            fx.append(path, text)
            self.fire("UserPromptSubmit" if "MARK-PROMPT" in text else "PostToolUse", main)
            if path != main and last[path] == n:
                agent = path.stem[len("agent-"):]
                where = path if agent == fx.AGENT_B else main  # one hook reports the subagent's own transcript
                self.run_hook("SubagentStop", self.payload("SubagentStop", where, agent_id=agent,
                                                           session_id=main.stem))
        self.fire("Stop", main)
        self.fire("SessionEnd", main)

    def start_session(self, session_id=fx.SESSION):
        main, steps, metas = steps_with_long_tool(self.transcripts, session_id)
        fx.write_metas(metas)
        return main, steps

    def write_all(self, steps):
        for path, text in steps:
            fx.append(path, text)

    def lock_free(self):
        try:
            fd = os.open(str(self.dir / "sender.lock"), os.O_RDWR)
        except OSError:
            return True
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            return False
        finally:
            os.close(fd)

    def sender_processes(self):
        out = subprocess.run(["ps", "eww", "-ax", "-o", "pid=,command="], capture_output=True, text=True).stdout
        return [l for l in out.splitlines() if "telemetry-send.py" in l and "HOME=%s " % self.home in l + " "]

    def pending(self):
        return [p for p in (self.dir / "outbox.jsonl", self.dir / "sending.jsonl") if p.exists() and p.stat().st_size]

    def settle(self):
        idle = lambda: not self.pending() and self.lock_free() and not self.sender_processes()  # noqa: E731
        self.assertTrue(wait_for(idle), "outbox not drained / sender still running")


class ReplayTests(Base):
    def run_session(self, session_id=fx.SESSION):
        main, steps = self.start_session(session_id)
        self.replay(main, steps)
        self.settle()
        return main

    def test_one_trace_per_session_with_nested_subagents(self):
        server = self.server()
        self.run_session()
        second = "22222222-aaaa-4bbb-8ccc-000000000002"
        self.run_session(second)
        traces = [e for e in server.events if e["type"] == "trace-create"]
        self.assertEqual(sorted({e["body"]["id"] for e in traces}), sorted([fx.SESSION, second]))  # labels may resend
        for trace in (fx.SESSION, second):
            spans = merged([e for e in server.events if e["body"].get("traceId") == trace], "span-create")
            ids = {k: observation_id(trace, k) for k in ("toolu_3", "toolu_5", "toolu_a1")}
            a, b, c = (spans[observation_id(trace, x)] for x in (fx.AGENT_A, fx.AGENT_B, fx.AGENT_C))
            self.assertEqual((a["name"], b["name"], c["name"]), ("worker", "reviewer", "helper"))
            self.assertEqual(a["parentObservationId"], ids["toolu_3"])
            self.assertEqual(b["parentObservationId"], ids["toolu_5"])
            self.assertEqual(c["parentObservationId"], ids["toolu_a1"])
            self.assertEqual(spans[ids["toolu_a1"]]["parentObservationId"], a["id"])  # third under second
            for tool in ("toolu_3", "toolu_5"):
                self.assertNotIn("parentObservationId", spans[ids[tool]])  # dispatched by the session itself
            self.assertEqual({s["traceId"] for s in spans.values()}, {trace})
            self.assertEqual(len(spans), COUNTS["span-create"])

    def test_model_and_tool_records(self):
        server = self.server()
        self.run_session()
        gens = merged(server.events, "generation-create")
        self.assertEqual(len(gens), COUNTS["generation-create"])
        g1 = gens[observation_id(fx.SESSION, "msg_1")]
        self.assertEqual((g1["model"], g1["startTime"], g1["endTime"]), ("claude-test-1", fx.ts(1.0), fx.ts(2.5)))
        self.assertEqual(g1["usageDetails"], {"input": 10, "output": 20, "cache_read_input_tokens": 100,
                                              "cache_creation_input_tokens": 30})
        self.assertEqual(g1["input"], [{"role": "user", "content": "MARK-PROMPT-1"}])
        self.assertEqual(gens[observation_id(fx.SESSION, "msg_a1")]["usageDetails"]["cache_read_input_tokens"], 130)
        self.assertEqual(gens[observation_id(fx.SESSION, "msg_3")]["usageDetails"]["output"], 22)
        self.assertIn("MARK-FINAL", json.dumps(gens[observation_id(fx.SESSION, "msg_3")]["output"]))
        self.assertIn("MARK-RES-3", json.dumps(gens[observation_id(fx.SESSION, "msg_3")]["input"]))
        seen = Counter()
        for g in gens.values():
            seen.update(set(re.findall(r"MARK-[A-Z0-9-]+", json.dumps([g.get("input"), g.get("output")]))))
        self.assertEqual([m for m, n in seen.items() if n > 1], [])  # no text in two model calls
        spans = merged(server.events, "span-create")
        bad = spans[observation_id(fx.SESSION, "toolu_2")]
        self.assertEqual((bad["name"], bad["input"], bad["output"]), ("Bash", {"command": "false"}, "MARK-ERR-2"))
        self.assertEqual((bad["level"], bad["metadata"]["is_error"], bad["metadata"]["duration_ms"]),
                         ("ERROR", True, 400))
        good = spans[observation_id(fx.SESSION, "toolu_1")]
        self.assertEqual((good["name"], good["input"], good["metadata"]["is_error"]), ("Read", {"path": "/f"}, False))
        self.assertTrue(good["output"].startswith("MARK-FULL-OUTPUT-1 "))  # the full persisted output
        big = spans[observation_id(fx.SESSION, "toolu_9")]
        self.assertEqual((big["input"], big["output"]), ({"content": LONG_IN}, LONG_OUT))

    def test_lock_held_then_released_sends_in_outbox_order(self):
        server = self.server()
        main, steps = self.start_session()
        fd = os.open(str(self.dir / "sender.lock"), os.O_RDWR | os.O_CREAT, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            self.replay(main, steps)
            time.sleep(0.5)
            self.assertEqual(server.requests, [])
            self.assertEqual(self.sender_processes(), [])
            copy = [json.loads(l)["id"] for l in (self.dir / "outbox.jsonl").read_text().splitlines()]
        finally:
            os.close(fd)
        self.assertGreater(len(copy), 15)
        self.fire("PostToolUse", main)
        self.settle()
        self.assertEqual(server.ids(), copy)
        self.assertEqual(len(set(copy)), len(copy))

    def test_live_replay_leaves_nothing_behind_and_no_repeats(self):
        server = self.server()
        self.run_session()
        ids = server.ids()
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(self.pending(), [])
        self.assertEqual(counts(server.events), COUNTS)

    def test_hook_does_not_wait_for_the_network(self):
        server = self.server()
        server.delay = 4
        main, steps = self.start_session()
        for path, text in steps[:3]:
            fx.append(path, text)
        self.fire("PostToolUse", main)  # starts a sender that then waits 4 s on the server
        fx.append(*steps[3])
        self.assertLess(self.fire("PostToolUse", main), 3)
        self.assertLess(self.fire("Stop", main), 3)
        server.delay = 0
        self.settle()

    def test_parallel_hooks_of_one_session(self):
        server = self.server()
        main, steps = self.start_session()
        self.write_all(steps)
        procs = []
        for event in ["PostToolUse"] * 6 + ["SessionEnd"] + ["PostToolUse"] * 3:
            p = subprocess.Popen(self.commands[event], shell=True, stdin=subprocess.PIPE, env=self.env(self.project),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(self.tmp))
            p.stdin.write(json.dumps(self.payload(event, main)).encode())
            p.stdin.close()
            procs.append(p)
        for p in procs:
            self.assertEqual(p.wait(timeout=30), 0)
            self.assertEqual((p.stdout.read(), p.stderr.read()), (b"", b""))
            p.stdout.close()
            p.stderr.close()
        self.fire("SessionEnd", main)  # whatever a busy hook skipped
        self.settle()
        ids = server.ids()
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(counts(server.events), COUNTS)

    def test_last_message_wait_is_bounded(self):
        self.server()
        main, steps = self.start_session()
        self.write_all(steps)
        self.assertGreaterEqual(self.fire("Stop", main, last_assistant_message="MARK-NOT-WRITTEN-YET"), 0.35)
        self.assertLess(self.fire("Stop", main, last_assistant_message="MARK-LAST"), 0.35 + 1.0)
        self.settle()

    def test_state_files_are_private(self):
        self.server()
        main, steps = self.start_session()
        for path, text in steps[:3]:
            fx.append(path, text)
        self.fire("PostToolUse", main)
        sessions = self.dir / "sessions"
        self.assertEqual(sessions.stat().st_mode & 0o777, 0o700)
        state = sessions / (fx.SESSION + ".json")
        self.assertEqual(state.stat().st_mode & 0o777, 0o600)
        self.settle()


class QuietTests(Base):
    def snapshot(self):
        return sorted(str(p.relative_to(self.home)) for p in self.home.rglob("*"))

    def one_step(self):
        main, steps = self.start_session()
        for path, text in steps[:3]:
            fx.append(path, text)
        return main

    def test_no_harness_folder_sends_and_writes_nothing(self):
        server = self.server()
        main = self.one_step()
        bare = self.tmp / "bare"
        (bare / ".git").mkdir(parents=True)
        outer = self.tmp / "outer"  # a .git folder in between stops the walk up
        deep = outer / "inner" / "x"
        (outer / ".harness").mkdir(parents=True)
        (outer / "inner" / ".git").mkdir(parents=True)
        deep.mkdir()
        before = self.snapshot()
        self.run_hook("PostToolUse", self.payload("PostToolUse", main, cwd=str(bare)), project_dir=bare)
        self.run_hook("PostToolUse", self.payload("PostToolUse", main, cwd=str(bare)), project_dir=None, cwd=bare)
        self.run_hook("PostToolUse", self.payload("PostToolUse", main, cwd=str(deep)), project_dir=None, cwd=deep)
        time.sleep(0.3)
        self.assertEqual((server.requests, self.snapshot()), ([], before))

    def test_project_found_by_walking_up_from_cwd(self):
        server = self.server()
        main = self.one_step()
        deep = self.project / "a" / "b"
        deep.mkdir(parents=True)
        self.run_hook("PostToolUse", self.payload("PostToolUse", main, cwd=str(deep)), project_dir=None, cwd=deep)
        self.settle()
        self.assertTrue(server.events)

    def test_no_config_writes_nothing(self):
        server = self.server()
        main = self.one_step()
        (self.dir / "config.json").unlink()
        before = self.snapshot()
        for event in ("PostToolUse", "Stop", "SessionEnd"):
            self.fire(event, main)
        self.assertEqual((server.requests, self.snapshot()), ([], before))

    def test_telemetry_never_set_up_creates_no_folder(self):
        main = self.one_step()  # no self.server(): there is no ~/.config at all
        self.fire("SessionEnd", main)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_bad_input_is_silent_and_writes_nothing(self):
        server = self.server()
        main = self.one_step()
        before = self.snapshot()
        for bad in ("", "not json", "[]", "null", '{"session_id": 5}'):
            self.run_hook("PostToolUse", None, stdin=bad)
        self.run_hook("PostToolUse", self.payload("PostToolUse", self.tmp / "missing" / "x.jsonl"))
        self.run_hook("PostToolUse", self.payload("PostToolUse", main, session_id="../evil"))
        self.run_hook("PostToolUse", self.payload("PostToolUse", main, session_id=""))
        self.assertEqual((server.requests, self.snapshot()), ([], before))
        self.assertFalse(list(self.tmp.rglob("evil*")))

    def test_corrupt_state_file_is_survived(self):
        server = self.server()
        main = self.one_step()
        sessions = self.dir / "sessions"
        sessions.mkdir()
        (sessions / (fx.SESSION + ".json")).write_text("{not json")
        self.fire("PostToolUse", main)
        self.settle()
        self.assertEqual(len([e for e in server.events if e["type"] == "trace-create"]), 1)


class RegistrationTests(unittest.TestCase):
    def test_guard_entries_are_unchanged(self):
        data = json.loads((ROOT / "hooks" / "hooks.json").read_text())
        self.assertEqual(data["hooks"], GUARD_HOOKS)
        shown = subprocess.run(["git", "show", "9c9211d:hooks/hooks.json"], cwd=str(ROOT), capture_output=True)
        if shown.returncode == 0:
            self.assertEqual(json.loads(shown.stdout)["hooks"], data["hooks"])

    def test_telemetry_hooks_are_registered_by_the_plugin(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(plugin["hooks"], "./hooks/telemetry.json")
        data = json.loads((ROOT / plugin["hooks"]).read_text())
        self.assertTrue(data["description"])
        self.assertEqual(sorted(data["hooks"]), sorted(EVENTS))
        for entries in data["hooks"].values():
            self.assertEqual(len(entries), 1)
            self.assertNotIn("matcher", entries[0])
            (hook,) = entries[0]["hooks"]
            self.assertEqual(hook, {"type": "command", "timeout": 5,
                                    "command": 'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/telemetry-hook.py"'})


if __name__ == "__main__":
    unittest.main()
