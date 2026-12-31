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


VERIFIER_PASS = """Command:
python3 .harness-dev/test-x.py

Exit Status:
0

Output:
Ran 3 tests OK

Validation Artifact:
.harness/evidence/M9-T1-verifier.log

Files Changed:
- a.py (allowed)

Tests Weakened:
NO

Criteria Exercised:
- AC1: test_x

Result:
PASS

Discrepancies With The Worker's Claim:
- NONE"""
VERIFIER_FAIL = """**Command:**
python3 -m pytest t.py
  -k one
**Exit Status:** 1
**Validation Artifact:** NONE
**Result:** FAIL
"""
REVIEW = """Verdict: CHANGES REQUIRED
Report: .harness/reviews/M9-cycle2.md
Per-Criterion: AC1=PASS; AC2=FAIL
Findings: 1, 2, 3
Scope: SUBSTANTIVE
Result: CHANGES REQUIRED"""


class SubagentReturnTests(send.Base):
    session = StatusChangeTests.session

    def stop(self, main, agent, kind, text, **extra):
        self.fire("SubagentStop", main, agent_id=agent, agent_type=kind, last_assistant_message=text, **extra)

    def named(self, server, name):
        self.settle()
        return [e for e in server.events if e["type"] == "event-create" and e["body"]["name"] == name]

    def test_verifier_results_pass_and_fail(self):
        server, main = self.session()
        self.fire("SessionStart", main)
        self.stop(main, fx.AGENT_A, "harness:verifier", VERIFIER_PASS)
        self.stop(main, fx.AGENT_A, "harness:verifier", VERIFIER_PASS)
        task = self.transcripts / "agent-task.jsonl"
        fx.append(task, fx.user(1.0, "Verify .harness/tasks/M9-T7.md please"))
        self.stop(main, fx.AGENT_B, "verifier", VERIFIER_FAIL, agent_transcript_path=str(task))
        found = {e["body"]["parentObservationId"]: e["body"] for e in self.named(server, "verifier-result")}
        self.assertEqual(len(found), 2)
        a, b = (found[observation_id(fx.SESSION, x)] for x in (fx.AGENT_A, fx.AGENT_B))
        self.assertEqual(a["traceId"], fx.SESSION)
        self.assertEqual(b["traceId"], fx.SESSION)
        for e in self.named(server, "verifier-result"):
            self.assertEqual(e["body"]["traceId"], fx.SESSION)
        self.assertEqual(a["metadata"], {"task": "M9-T1", "command": "python3 .harness-dev/test-x.py",
                                         "exit_status": 0, "result": "PASS", "passed": True})
        self.assertEqual(b["metadata"], {"task": "M9-T7", "command": "python3 -m pytest t.py\n-k one",
                                         "exit_status": 1, "result": "FAIL", "passed": False})
        # the repeated stop re-sends the same id, which Langfuse stores once
        self.assertEqual(len({e["body"]["id"] for e in self.named(server, "verifier-result")}), 2)

    def test_verifier_return_with_reused_passes(self):
        """M42-AC5: the line's format comes from the verifier's return contract."""
        text = (Path(__file__).resolve().parent.parent / "agents" / "verifier.md").read_text()
        template = re.search(r"^Reused Passes:\n(- .*)$", text, re.M).group(1)
        line = template
        for placeholder, value in (("<test file>", "e2e/a.spec.ts"), ("<command>", "npx playwright test a"),
                                   ("<path>", ".harness/evidence/slow-tests/a.log"),
                                   ("<time>", "2026-12-31T10:00:00+00:00"), ("<role>", "reviewer")):
            line = line.replace(placeholder, value)
        self.assertNotIn("<", line)
        failed = VERIFIER_PASS.replace("Status:\n0", "Status:\n1").replace("Result:\nPASS", "Result:\nFAIL")
        cases = []
        for base in (VERIFIER_PASS, failed):
            used = base.replace("\nFiles Changed:", "\nReused Passes:\n%s\n\nFiles Changed:" % line)
            self.assertIn(line, used)
            cases += [(base, used), (base, re.sub(r"\n\n+", "\n", used))]
        server, main = self.session()
        self.fire("SessionStart", main)
        agents = []
        for number, (without, with_field) in enumerate(cases):
            pair = ("a%d" % number, "b%d" % number)
            self.stop(main, pair[0], "harness:verifier", without)
            self.stop(main, pair[1], "harness:verifier", with_field)
            agents.append(pair)
        events = self.named(server, "verifier-result")
        for without, with_field in agents:
            found = []
            for agent in (without, with_field):
                (event,) = [e["body"] for e in events
                            if e["body"]["parentObservationId"] == observation_id(fx.SESSION, agent)]
                found.append({k: event["metadata"][k] for k in ("result", "exit_status", "task")})
            self.assertEqual(found[0], found[1])
            self.assertEqual(found[1]["task"], "M9-T1")

    def test_reviewer_verdict_and_other_roles(self):
        server, main = self.session()
        self.fire("SessionStart", main)
        self.stop(main, fx.AGENT_A, "harness:reviewer", REVIEW)
        self.stop(main, fx.AGENT_B, "navigator", VERIFIER_PASS)
        self.stop(main, "cccc", "verifier", "no contract here")
        (event,) = self.named(server, "review-verdict")
        self.assertEqual(event["body"]["parentObservationId"], observation_id(fx.SESSION, fx.AGENT_A))
        self.assertEqual(event["body"]["traceId"], fx.SESSION)
        self.assertEqual(event["body"]["metadata"], {
            "verdict": "CHANGES REQUIRED", "findings": 6, "blocker": 1, "important": 2, "optional": 3,
            "review_cycle": 2, "milestone": "M9"})
        self.assertEqual(self.named(server, "verifier-result"), [])


    def test_review_return_with_reused_passes(self):
        """M43-AC3: the envelope and the line's format come from the reviewer's text."""
        text = (Path(__file__).resolve().parent.parent / "agents" / "reviewer.md").read_text()
        block = re.search(r"^```\n(Verdict: CHANGES REQUIRED\n.*?)^```", text, re.M | re.S).group(1)
        line = re.search(r"^Reused Passes:\n(- .*)$", block, re.M).group(1)
        for placeholder, value in (("<test file>", "e2e/a.spec.ts"), ("<command>", "npx playwright test a"),
                                   ("<path>", ".harness/evidence/slow-tests/a.log"),
                                   ("<time>", "2026-12-31T10:00:00+00:00"), ("<role>", "verifier")):
            line = line.replace(placeholder, value)
        self.assertNotIn("<", line)
        passed = (REVIEW.replace("CHANGES REQUIRED", "PASS").replace(".harness/reviews/M9-cycle2.md", "NONE")
                  .replace("AC2=FAIL", "AC2=PASS").replace("1, 2, 3", "0, 0, 0"))
        server, main = self.session()
        self.fire("SessionStart", main)
        agents = []
        for number, base in enumerate((REVIEW, passed)):
            without = base.replace("\nFindings:", "\nReused Passes:\nNONE\nFindings:")
            used = base.replace("\nFindings:", "\nReused Passes:\n%s\n%s\nFindings:" % (line, line))
            self.assertIn(line, used)
            agents.append(["%s%d" % (kind, number) for kind in ("plain", "none", "used")])
            for agent, message in zip(agents[-1], (base, without, used)):
                self.stop(main, agent, "harness:reviewer", message)
        events = self.named(server, "review-verdict")
        self.assertEqual(len(events), 6)
        for group, verdict in zip(agents, ("CHANGES REQUIRED", "PASS")):
            found = []
            for agent in group:
                (event,) = [e["body"] for e in events
                            if e["body"]["parentObservationId"] == observation_id(fx.SESSION, agent)]
                found.append(event["metadata"])
            self.assertEqual(found[0]["verdict"], verdict)
            self.assertEqual(found, [found[0]] * 3)


class DispatchTests(send.Base):
    session = StatusChangeTests.session

    def dispatch(self, main, used, task="M9-T2", model=None, kind="harness:worker"):
        given = {"subagent_type": kind, "prompt": "Carry out .harness/tasks/%s.md" % task}
        if model:
            given["model"] = model
        self.fire("PostToolUse", main, tool_name="Agent", tool_use_id=used, agent_id=fx.AGENT_A, tool_input=given)

    def named(self, server, name):
        self.settle()
        found = {e["body"]["id"]: e["body"] for e in server.events
                 if e["type"] == "event-create" and e["body"]["name"] == name}
        for body in found.values():
            self.assertEqual(body["traceId"], fx.SESSION)
        return list(found.values())

    def test_retry_and_escalation_from_redispatch(self):
        server, main = self.session()
        self.fire("SessionStart", main)
        self.dispatch(main, "toolu_d1")
        self.assertEqual(self.named(server, "retry") + self.named(server, "escalation"), [])
        self.dispatch(main, "toolu_d2")
        self.dispatch(main, "toolu_d2")
        (retry,) = self.named(server, "retry")
        self.assertEqual(retry["metadata"], {"task": "M9-T2", "tier": "Cheap", "previous_tier": "Cheap",
                                             "model": None, "dispatch": 2})
        self.assertEqual(retry["parentObservationId"], observation_id(fx.SESSION, fx.AGENT_A))
        self.assertEqual(self.named(server, "escalation"), [])
        self.dispatch(main, "toolu_d3", model="sonnet")
        (esc,) = self.named(server, "escalation")
        self.assertEqual(esc["metadata"], {"task": "M9-T2", "tier": "Mid", "previous_tier": "Cheap",
                                           "model": "sonnet", "dispatch": 3})
        self.assertEqual(len(self.named(server, "retry")), 1)

    def test_other_dispatches_give_nothing(self):
        server, main = self.session()
        self.fire("SessionStart", main)
        self.dispatch(main, "toolu_e1", task="M9-T5")
        self.dispatch(main, "toolu_e2", kind="harness:verifier")
        self.dispatch(main, "toolu_e3", kind="harness:verifier")
        self.assertEqual(self.named(server, "retry") + self.named(server, "escalation"), [])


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
