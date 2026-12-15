#!/usr/bin/env python3
"""Tests for M24: phases open with phase-brief.py, record through state.py, hand off via a Handoff block.
Run: python3 .harness-dev/test-phase-brief-opening.py"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORCH = ROOT / "agents" / "orchestrator.md"
FIX = ROOT / "skills" / "implement" / "references" / "fix-cycle.md"
STATE = ROOT / "scripts" / "state.py"
BRIEF = ROOT / "scripts" / "phase-brief.py"

REQUIREMENTS = "# Requirements\n\n## Functional Requirements\n\n- [FR1] First requirement.\n"
MILESTONES = """# Milestones

## M1 — First

Status: IN_PROGRESS

Cites FR1.

### Baseline
old on main

### Decisions
- none
"""


def flat(path):
    return re.sub(r"\s+", " ", path.read_text())


class Text(unittest.TestCase):
    def test_ac1_opening_call(self):
        for path in (ORCH, FIX):
            text = flat(path)
            self.assertIn("phase-brief.py <milestone>", text, path.name)
            self.assertRegex(text, r"in place of hand-written state probes", path.name)
        orch = flat(ORCH)
        self.assertNotIn("State file line count", orch)
        self.assertIn("not asked for an opening state brief", orch)

    def test_ac2_recording_through_state_py(self):
        for path in (ORCH, FIX):
            text = flat(path)
            self.assertRegex(text.lower(), r"status, accepted tasks, evidence, baseline and handoff "
                                           r"(are recorded )?only through `state\.py`", path.name)
            self.assertIn("hand edits are allowed only for free-text notes (decisions, follow-ups)",
                          text.lower(), path.name)

    def test_ac3_continue_handoff_text(self):
        text = flat(ORCH)
        self.assertIn("### Handoff", text)
        self.assertIn("state.py handoff", text)
        self.assertRegex(text, r"accepted tasks, remaining tasks, the next action and the baseline")
        self.assertRegex(text, r"starts from `phase-brief\.py` alone and reads no reference file")

    def test_ac4_guards_kept(self):
        raw = ORCH.read_text()
        self.assertIn("**Count your turns. At 20, stop taking on new work and hand off.**", raw)
        self.assertIn("maxTurns: 30", raw)
        self.assertLessEqual(len(raw.splitlines()), 720)


class Handoff(unittest.TestCase):
    def test_handoff_appears_in_next_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            h = root / ".harness"
            h.mkdir()
            state = {"schema_version": 1, "current_milestone": "M1", "requirements": {"FR1": "M1"},
                     "milestones": {"M1": {"status": "IN_PROGRESS", "review_cycles": 0,
                                           "criteria": [{"id": "M1-AC1", "status": "PENDING"}],
                                           "tasks": [], "reviews": [], "findings": [],
                                           "validation": [], "follow_ups": []}}}
            (h / "state.json").write_text(json.dumps(state, indent=2))
            (h / "milestones.md").write_text(MILESTONES)
            (h / "requirements.md").write_text(REQUIREMENTS)
            done = subprocess.run([sys.executable, str(STATE), "handoff", "M1", "--accepted", "T1,T2",
                                   "--remaining", "T3", "--next", "do T3", "--baseline", "abc on main"],
                                  cwd=root, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            block = ("### Handoff\nAccepted: T1, T2\nRemaining: T3\nNext: do T3\nBaseline: abc on main\n")
            self.assertIn(block, (h / "milestones.md").read_text())
            brief = subprocess.run([sys.executable, str(BRIEF), "M1"], cwd=root,
                                   capture_output=True, text=True)
            self.assertEqual(brief.returncode, 0, brief.stderr)
            after = brief.stdout.split("== Handoff ==\n", 1)
            self.assertEqual(len(after), 2, brief.stdout)
            self.assertTrue(after[1].startswith(block), after[1])


if __name__ == "__main__":
    unittest.main()
