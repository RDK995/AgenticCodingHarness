#!/usr/bin/env python3
"""End-to-end test of harness events sent by the telemetry hook (M33 T1).

Run: python3 .harness-dev/test-telemetry-events.py
Drives the registered hook commands against a fake local Langfuse with HOME at a temporary directory.
The real ~/.config/harness/telemetry is never touched. Also holds the M33-AC4 text assertion.
"""
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_fixtures as fx  # noqa: E402
from telemetry_records import observation_id  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "test_telemetry_send", str(Path(__file__).resolve().parent / "test-telemetry-send.py"))
send = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(send)


def write_harness(project, status):
    state = {"current_milestone": "M1", "milestones": {"M1": {"status": status}, "M2": {"status": "TODO"}}}
    (project / ".harness" / "state.json").write_text(json.dumps(state))
    (project / ".harness" / "milestones.md").write_text("# Milestones\n\n## M1\nStatus: %s\n\n## M2\nStatus: TODO\n" % status)


class StatusChangeTests(send.Base):
    def session(self):
        server = self.server()
        write_harness(self.project, "IN_PROGRESS")
        main = self.transcripts / (fx.SESSION + ".jsonl")
        self.transcripts.mkdir(parents=True)
        fx.append(main, fx.user(1.0, "hello"))
        return server, main

    def changes(self, server):
        self.settle()
        return [e for e in server.events if e["type"] == "event-create" and e["body"]["name"] == "status-change"]

    def test_one_status_change_event_on_the_session_trace(self):
        server, main = self.session()
        self.fire("SessionStart", main)
        write_harness(self.project, "REVIEW")
        self.fire("PostToolUse", main, tool_name="Bash", tool_use_id="toolu_w1")
        self.fire("PostToolUse", main, tool_name="Bash", tool_use_id="toolu_w2")
        self.fire("Stop", main)
        found = self.changes(server)
        self.assertEqual(len(found), 1)
        body = found[0]["body"]
        self.assertEqual(body["traceId"], fx.SESSION)
        self.assertEqual(body["metadata"], {"milestone": "M1", "old_status": "IN_PROGRESS", "new_status": "REVIEW"})
        self.assertNotIn("parentObservationId", body)

    def test_change_inside_a_subagent_hangs_under_its_span(self):
        server, main = self.session()
        self.fire("SessionStart", main)
        write_harness(self.project, "REVIEW")
        self.fire("PostToolUse", main, tool_name="Write", tool_use_id="toolu_w1", agent_id=fx.AGENT_A)
        (event,) = self.changes(server)
        self.assertEqual(event["body"]["parentObservationId"], observation_id(fx.SESSION, fx.AGENT_A))

    def test_read_only_tool_does_not_claim_the_change(self):
        server, main = self.session()
        self.fire("SessionStart", main)
        write_harness(self.project, "REVIEW")
        self.fire("PostToolUse", main, tool_name="Read", tool_use_id="toolu_r1")
        self.assertEqual(self.changes(server), [])


class NoAgentAsksForTelemetryTests(unittest.TestCase):
    def test_only_telemetry_and_review_runs_skills_mention_it(self):
        found = []
        for top in ("agents", "skills"):
            for path in sorted((ROOT / top).rglob("*")):
                if not path.is_file():
                    continue
                try:
                    text = path.read_text()
                except UnicodeDecodeError:
                    continue
                if re.search(r"telemetry|langfuse", text, re.I):
                    found.append(path.relative_to(ROOT).as_posix())
        allowed = ("skills/telemetry/", "skills/review-runs/")
        self.assertEqual([p for p in found if not p.startswith(allowed)], [])


if __name__ == "__main__":
    unittest.main()
