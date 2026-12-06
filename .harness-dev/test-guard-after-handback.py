#!/usr/bin/env python3
"""Black-box tests for the hook that stops a worker acting after its hand-back."""

import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "scripts" / "guard-after-handback.py"


class GuardAfterHandbackTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

    def run_hook(self, event, tool, *, agent="w1", agent_type="harness:worker"):
        payload = {"hook_event_name": event, "session_id": "s1", "agent_id": agent,
                   "agent_type": agent_type, "tool_name": tool, "tool_input": {}}
        env = os.environ.copy()
        env["HARNESS_GUARD_STATE_DIR"] = self.temp.name
        done = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                              text=True, capture_output=True, env=env, check=False)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stderr, "")
        return json.loads(done.stdout) if done.stdout.strip() else None

    def test_no_decision_before_hand_back(self):
        for tool in ("Bash", "Edit", "Write"):
            self.assertIsNone(self.run_hook("PreToolUse", tool))

    def test_denies_acting_after_hand_back(self):
        self.run_hook("PostToolUse", "SubagentHandback")
        for tool in ("Bash", "Edit", "Write", "NotebookEdit"):
            with self.subTest(tool=tool):
                result = self.run_hook("PreToolUse", tool)
                self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIsNone(self.run_hook("PreToolUse", "SubagentHandback"))

    def test_subagent_stop_records_the_hand_back_outside_auto_mode(self):
        # The loop runs sessions in bypassPermissions mode, where SubagentHandback
        # is not provided; SubagentStop (which carries no tool_name) must arm the guard.
        for agent_type in ("harness:worker", "harness:verifier"):
            with self.subTest(agent_type=agent_type):
                agent = agent_type + "-1"
                self.assertIsNone(self.run_hook("PreToolUse", "Bash", agent=agent, agent_type=agent_type))
                self.assertIsNone(self.run_hook("SubagentStop", None, agent=agent, agent_type=agent_type))
                result = self.run_hook("PreToolUse", "Edit", agent=agent, agent_type=agent_type)
                self.assertEqual(result["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_hooks_json_registers_both_hand_back_signals(self):
        hooks = json.loads((ROOT / "hooks" / "hooks.json").read_text())["hooks"]
        script = "guard-after-handback.py"
        handback = [e for e in hooks["PostToolUse"] if e["matcher"] == "SubagentHandback"]
        self.assertTrue(handback and script in handback[0]["hooks"][0]["command"])
        stop = hooks["SubagentStop"]
        self.assertEqual(len(stop), 1)
        self.assertIn(script, stop[0]["hooks"][0]["command"])
        matcher = re.compile(stop[0]["matcher"])
        for agent_type in ("harness:worker", "harness:verifier", "worker", "verifier"):
            self.assertTrue(matcher.fullmatch(agent_type), agent_type)
        for agent_type in ("harness:orchestrator", "harness:reviewer", "Explore", ""):
            self.assertFalse(matcher.search(agent_type), agent_type)

    def test_scoped_to_the_agent_that_handed_back(self):
        self.run_hook("PostToolUse", "SubagentHandback", agent="w1")
        self.assertIsNone(self.run_hook("PreToolUse", "Bash", agent="w2"))

    def test_orchestrator_and_main_session_unaffected(self):
        for agent_type in ("harness:orchestrator", ""):
            self.run_hook("PostToolUse", "SubagentHandback", agent="o1", agent_type=agent_type)
            self.assertIsNone(self.run_hook("PreToolUse", "Bash", agent="o1", agent_type=agent_type))

    def test_malformed_input_makes_no_decision(self):
        done = subprocess.run([sys.executable, str(HOOK)], input="not-json",
                              text=True, capture_output=True, check=False)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stdout, "")


if __name__ == "__main__":
    unittest.main()
