#!/usr/bin/env python3
"""What a session wrote before telemetry was set up, or while sending was off, is never recorded; what it
wrote while sending was on is, with its labels (PR #42 review).

Run: python3 .harness-dev/test-telemetry-off-periods.py
Runs the real hook with HOME in a temporary directory and a config naming an address where nothing listens,
so every record stays in the outbox.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_fixtures as fx  # noqa: E402
import telemetry_outbox as box  # noqa: E402
import telemetry_sessions as sessions  # noqa: E402


class OffPeriods(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        (self.tmp / "project" / ".harness").mkdir(parents=True)
        old = os.environ.get("HOME")
        os.environ["HOME"] = str(self.tmp / "home")
        (self.tmp / "home").mkdir()
        self.addCleanup(lambda: os.environ.__setitem__("HOME", old) if old else os.environ.pop("HOME"))
        self.main = self.tmp / "transcripts" / (fx.SESSION + ".jsonl")
        self.sub = self.main.with_suffix("") / "subagents" / ("agent-%s.jsonl" % fx.AGENT_A)

    def set_up(self):
        box.set_up()
        (box.folder() / "config.json").write_text(json.dumps(
            {"enabled": True, "host": "http://127.0.0.1:9", "public_key": "a", "secret_key": "b"}))
        time.sleep(0.01)

    def switch(self, value):
        time.sleep(0.01)  # stamps are in milliseconds
        box.switch_sending(value)
        time.sleep(0.01)

    def write(self, *lines, path=None):
        for line in lines:
            fx.append(path or self.main, fx.now_line(line))

    def turn(self, name):
        self.write(fx.user(1, name + "-PROMPT"), fx.assistant(2, "msg-" + name, fx.text(name + "-ANSWER"), "m1"))

    def hook(self, event, **extra):
        """Run the hook and wait for its detached child, which holds the session lock."""
        payload = dict(hook_event_name=event, session_id=fx.SESSION, transcript_path=str(self.main), **extra)
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.tmp / "project"))
        subprocess.run([sys.executable, str(ROOT / "scripts" / "telemetry-hook.py")], input=json.dumps(payload),
                       env=env, text=True, capture_output=True, check=True, timeout=30)
        if box.config_status()[0]:
            time.sleep(0.5)
            lock = sessions.take_lock(box.folder() / "sessions" / (fx.SESSION + ".lock"), 10)
            self.assertIsNotNone(lock)
            os.close(lock)

    def records(self):
        return [json.loads(line) for path, _ in box.waiting_files() for line in path.read_text().splitlines()]

    def assert_only(self, kept, left_out):
        text = json.dumps(self.records())
        for mark in kept:
            self.assertIn(mark, text)
        for mark in left_out:
            self.assertNotIn(mark, text)

    def trace(self):
        return [r["body"] for r in self.records() if r["type"] == "trace-create"][-1]

    def test_history_from_before_set_up(self):
        self.turn("OLD")
        self.hook("Stop")
        self.set_up()
        self.turn("NEW")
        self.hook("Stop")
        self.assert_only(["NEW-PROMPT", "NEW-ANSWER"], ["OLD-"])
        self.assertEqual(self.trace()["metadata"]["project"], "project")

    def test_first_seen_while_off_still_gets_its_labels(self):
        self.set_up()
        self.switch("off")
        self.turn("OFF")
        self.hook("Stop")
        self.assertEqual(self.records(), [])
        self.switch("on")
        self.turn("NEW")
        self.hook("Stop")
        self.assert_only(["NEW-PROMPT", "NEW-ANSWER"], ["OFF-"])
        self.assertEqual(self.trace()["metadata"]["project"], "project")

    def test_a_message_open_while_off(self):
        self.set_up()
        self.switch("off")
        self.turn("OFF")
        self.hook("PostToolUse")
        self.switch("on")
        self.hook("SessionEnd")
        self.assertEqual(self.records(), [])

    def test_a_session_no_hook_saw_while_off(self):
        self.set_up()
        self.switch("off")
        self.turn("OFF")
        self.switch("on")
        self.turn("NEW")
        self.hook("Stop")
        self.assert_only(["NEW-ANSWER"], ["OFF-"])

    def test_what_was_open_when_switched_off_is_recorded_after_on(self):
        self.set_up()
        self.turn("ON")
        self.hook("PostToolUse")
        self.switch("off")
        self.turn("OFF")
        self.hook("Stop")
        self.switch("on")
        self.turn("NEW")
        self.hook("Stop")
        self.assert_only(["ON-PROMPT", "ON-ANSWER", "NEW-ANSWER"], ["OFF-"])

    def test_a_tool_call_with_one_end_while_off(self):
        self.set_up()
        self.write(fx.assistant(1, "msg_1", fx.tool("t1", "Bash", command="CALL-ON"), "m1"))
        self.hook("PostToolUse")
        self.switch("off")
        self.write(fx.result(2, "t1", "RESULT-OFF"), fx.assistant(3, "msg_2", fx.tool("t2", "Bash", command="CALL-OFF"), "m1"))
        self.hook("PostToolUse")
        self.switch("on")
        self.write(fx.result(4, "t2", "RESULT-ON"), fx.assistant(5, "msg_3", fx.text("NEW"), "m1"))
        self.hook("Stop")
        self.assert_only(["CALL-ON", "NEW"], ["RESULT-OFF", "CALL-OFF"])
        self.assertIsNone(sessions.unsent_since())  # the review does not wait for either call

    def test_subagents_that_ran_or_ended_while_off_are_not_marked(self):
        self.set_up()
        other = self.sub.with_name("agent-%s.jsonl" % fx.AGENT_B)
        fx.write_metas({p.with_suffix(".meta.json"): {"agentType": "worker", "description": "ABOUT-" + n}
                        for n, p in (("A", self.sub), ("B", other))})
        self.turn("ON")
        self.write(fx.user(1, "A-PROMPT"), fx.assistant(2, "msg_a", fx.tool("t1", "Read", path="/f"), "a1"), path=self.sub)
        self.hook("PostToolUse")
        self.switch("off")
        self.write(fx.result(3, "t1", "A-OFF"), fx.assistant(4, "msg_a2", fx.text("A-END"), "a2"), path=self.sub)
        self.write(fx.user(1, "B-PROMPT"), fx.assistant(2, "msg_b", fx.text("B-END"), "b1"), path=other)
        self.hook("SubagentStop", agent_id=fx.AGENT_B, agent_transcript_path=str(other))
        self.switch("on")
        self.turn("NEW")
        self.hook("SessionEnd")
        self.assert_only(["A-PROMPT", "ABOUT-A", "NEW-ANSWER"], ["A-OFF", "A-END", "B-PROMPT", "B-END", "ABOUT-B"])
        self.assertNotIn('"incomplete": true', json.dumps(self.records()))

    def test_the_periods_kept(self):
        self.set_up()
        self.assertEqual([p[0] for p in box.off_periods(box.load_state())], [""])
        for value in ("on", "off", "off", "on", "on"):
            self.switch(value)
        periods = box.off_periods(box.load_state())
        self.assertEqual(len(periods), 2)
        self.assertLess(periods[0][1], periods[1][0])
        self.assertLess(periods[1][0], periods[1][1])

    def test_switched_off_before_periods_were_kept(self):
        self.set_up()
        (box.folder() / "state.json").write_text(json.dumps({"sending": "off"}))
        self.turn("OFF")
        self.switch("on")
        self.turn("NEW")
        self.hook("Stop")
        self.assert_only(["NEW-ANSWER"], ["OFF-"])


if __name__ == "__main__":
    unittest.main()
