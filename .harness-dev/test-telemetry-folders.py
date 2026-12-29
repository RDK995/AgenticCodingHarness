#!/usr/bin/env python3
"""Tests for the names, tags and stage/task folders inside a trace (scripts/telemetry_records.py),
through the registered hook into a fake Langfuse."""

import importlib.util
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "telemetry_labels_test", str(Path(__file__).resolve().parent / "test-telemetry-labels.py"))
lt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lt)
fx, send = lt.fx, lt.send
A, B, C = fx.AGENT_A, fx.AGENT_B, fx.AGENT_C


def meta(kind, description, tool, parent=None):
    found = {"agentType": kind, "description": description, "toolUseId": tool}
    return dict(found, parentAgentId=parent) if parent else found


def is_folder(body):
    return body.get("metadata", {}).get("kind") == "folder"


def obs(key):
    return send.observation_id(fx.SESSION, key)


class FolderTests(lt.HookBase):
    agent = lt.SubagentTests.agent

    def run_of(self, *agents, skill="implement"):
        repo = self.checkout()
        fx.append(self.main(), lt.command(skill, 1.0) + lt.reply(2.0, "msg_1"))
        for agent, sidecar, prompt in agents:
            self.agent(fx.SESSION, agent, sidecar, prompt, "claude-opus-9")
        self.hook(repo)
        self.finish(repo)
        self.all = send.merged(self.server_.events, "span-create")
        self.whole = send.merged(self.server_.events, "trace-create")[fx.SESSION]

    def path(self, identifier):
        """The names from the outermost span down to this one."""
        if not identifier:
            return []
        return self.path(self.all[identifier].get("parentObservationId")) + [self.all[identifier]["name"]]

    def test_build_review_and_task_folders(self):
        self.run_of((A, meta("harness:orchestrator", "Run M3", "t1"), "Go."),
                    (B, meta("harness:worker", "x", "t2", A), "Packet: .harness/tasks/M3-T1b.md"),
                    (C, meta("harness:reviewer", "Review M3", "t3"), "Review."))
        self.assertEqual(self.path(obs(A)), ["M3 · build", "M3 · orchestrator"])
        self.assertEqual(self.path(obs(B)), ["M3 · build", "M3 · T1b", "T1b · worker"])
        self.assertEqual(self.path(obs(C)), ["M3 · review", "M3 · reviewer"])
        self.assertEqual(self.all[obs(B)]["metadata"]["dispatched_by"], obs("t2"))
        self.assertEqual(self.whole["name"], "M3 · implementation")
        self.assertEqual(self.whole["tags"], ["milestone:M3", "stage:build", "stage:review", "task:T1b"])
        folders = [s for s in self.all.values() if is_folder(s)]
        self.assertEqual(len(folders), 3)
        # the run review takes a span with an agent_id for a subagent
        self.assertTrue(all("agent_id" not in f["metadata"] for f in folders))

    def test_a_retry_shares_the_folder_which_is_sent_once_and_first(self):
        packet = ".harness/tasks/M3-T1.md"
        self.run_of((A, meta("harness:worker", "x", "t1"), packet), (B, meta("harness:worker", "x", "t2"), packet))
        parents = {self.all[obs(a)]["parentObservationId"] for a in (A, B)}
        self.assertEqual(len(parents), 1)
        self.assertEqual(len([e for e in self.server_.events if is_folder(e["body"])]), 2)
        order = [e["body"]["id"] for e in self.server_.events]
        self.assertLess(order.index(parents.pop()), order.index(obs(A)))

    def test_a_correction_task_goes_under_fix(self):
        self.run_of((A, meta("harness:orchestrator", "M3 fix cycle 1", "t1"), "Go."),
                    (B, meta("harness:worker", "x", "t2", A), ".harness/tasks/M3-C1.md"),
                    (C, meta("harness:verifier", "Verify M3 C1", "t3", A), "Check AC2."))
        self.assertEqual(self.path(obs(B)), ["M3 · fix", "M3 · C1", "C1 · worker"])
        self.assertEqual(self.path(obs(C)), ["M3 · fix", "M3 · C1", "C1 · verifier"])

    def test_other_agents_stay_under_the_call_that_dispatched_them(self):
        self.run_of((A, meta("harness:navigator", "M3 find", "t1"), "Where?"),
                    (B, meta("Explore", "M3 T1", "t2"), "Look."))
        for agent, tool, name in ((A, "t1", "M3 · navigator"), (B, "t2", "Explore")):
            span = self.all[obs(agent)]
            self.assertEqual((span["parentObservationId"], span["name"]), (obs(tool), name))
            self.assertNotIn("dispatched_by", span["metadata"])

    def test_no_milestone_has_no_folders(self):
        self.run_of((A, meta("harness:reviewer", "look", "t1"), "Hi."), skill="design")
        self.assertFalse([s for s in self.all.values() if is_folder(s)])
        self.assertEqual((self.whole["name"], self.all[obs(A)]["name"]), ("design", "reviewer"))
        self.assertEqual(self.all[obs(A)]["parentObservationId"], obs("t1"))


if __name__ == "__main__":
    unittest.main()
