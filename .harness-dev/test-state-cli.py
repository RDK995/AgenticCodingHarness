#!/usr/bin/env python3
"""Tests for scripts/state.py (M22): both state files change together, or neither.
Run: python3 .harness-dev/test-state-cli.py"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "state.py"
CHECK = ROOT / "scripts" / "check-state.py"

REQUIREMENTS = """# Requirements

## Functional Requirements

- [FR1] First requirement.
- [FR2] Second requirement.
"""

MILESTONES = """# Milestones

## M1 — First

Status: IN_PROGRESS

Cites FR1.

### Baseline
old on main

### Evidence
- M1-AC1: earlier note

### Decisions
- none

## M2 — Second

Status: TODO

Cites FR2.

### Baseline
none

### Evidence

## M3 — Third

Status: TODO

### Notes
bare
"""


def fixture_state():
    def milestone(mid, status):
        return {
            "status": status,
            "review_cycles": 0,
            "criteria": [{"id": f"{mid}-AC1", "status": "PENDING"}],
            "tasks": [],
            "reviews": [],
            "findings": [],
            "validation": [],
            "follow_ups": [],
        }
    return {
        "schema_version": 1,
        "current_milestone": "M1",
        "requirements": {"FR1": "M1", "FR2": "M2"},
        "milestones": {
            "M1": milestone("M1", "IN_PROGRESS"),
            "M2": milestone("M2", "TODO"),
            "M3": milestone("M3", "TODO"),
        },
    }


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sections(text):
    parts = re.split(r"(?m)^(?=## M)", text)
    return {re.match(r"## (M\S+)", p).group(1): p for p in parts if p.startswith("## M")}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.h = self.root / ".harness"
        self.h.mkdir()
        (self.h / "state.json").write_text(json.dumps(fixture_state(), indent=2, ensure_ascii=False) + "\n")
        (self.h / "milestones.md").write_text(MILESTONES)
        (self.h / "requirements.md").write_text(REQUIREMENTS)

    def run_state(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              capture_output=True, text=True)

    def check(self):
        done = subprocess.run(
            [sys.executable, str(CHECK), ".harness/state.json", "--milestones", ".harness/milestones.md",
             "--requirements", ".harness/requirements.md"],
            cwd=self.root, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def ok(self, *args):
        done = self.run_state(*args)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.check()
        return done

    def state(self):
        return json.loads((self.h / "state.json").read_text())

    def md(self):
        return (self.h / "milestones.md").read_text()


class CommandTests(Base):
    def test_status(self):
        before = sections(self.md())
        self.ok("status", "M1", "REVIEW")
        self.assertEqual(self.state()["milestones"]["M1"]["status"], "REVIEW")
        after = sections(self.md())
        self.assertIn("\nStatus: REVIEW\n", after["M1"])
        self.assertEqual(after["M1"], before["M1"].replace("Status: IN_PROGRESS", "Status: REVIEW"))
        self.assertEqual(after["M2"], before["M2"])
        self.assertEqual(after["M3"], before["M3"])

    def test_task(self):
        before = sections(self.md())
        self.ok("task", "M1", "T1", "--tier", "Mid", "--model", "sonnet", "--reason-code", "ORD",
                "--title", "Do it", "--packet", ".harness/tasks/M1-T1.md",
                "--attempt", "1:Mid:PASS", "--evidence", "a.log", "--evidence", "b.log",
                "--verifier", "ran tests")
        task = self.state()["milestones"]["M1"]["tasks"][0]
        self.assertEqual(task, {
            "id": "T1", "title": "Do it", "packet": ".harness/tasks/M1-T1.md", "status": "ACCEPTED",
            "routing": {"tier": "Mid", "model": "sonnet", "reason_code": "ORD", "detail": ""},
            "attempts": [{"attempt": 1, "tier": "Mid", "result": "PASS"}],
            "evidence": ["a.log", "b.log"], "verifier": "ran tests"})
        line = ("- T1 — Do it: Mid (sonnet), attempt 1 Mid PASS — routed Mid: ORD."
                " Verifier: ran tests. Logs: `a.log`, `b.log`.")
        after = sections(self.md())
        self.assertIn("\n" + line + "\n", after["M1"])
        self.assertEqual(after["M1"].replace(line + "\n", ""), before["M1"].replace(
            "Status: IN_PROGRESS", "Status: IN_PROGRESS"))
        self.assertEqual(after["M2"], before["M2"])
        # recording the same task again replaces, not duplicates
        self.ok("task", "M1", "T1", "--tier", "Top", "--model", "opus", "--reason-code", "ORD",
                "--detail", "why")
        self.assertEqual(len(self.state()["milestones"]["M1"]["tasks"]), 1)
        self.assertEqual(self.md().count("- T1 — "), 1)
        self.assertIn("- T1 — : Top (opus) — routed Top: ORD.", self.md())

    def test_evidence(self):
        before = sections(self.md())
        self.ok("evidence", "M1", "M1-AC1", "it works")
        crit = self.state()["milestones"]["M1"]["criteria"][0]
        self.assertEqual(crit["evidence"], ["it works"])
        after = sections(self.md())
        self.assertIn("- M1-AC1: earlier note\n- M1-AC1: it works\n\n### Decisions", after["M1"])
        self.assertEqual(after["M2"], before["M2"])
        self.ok("evidence", "M2", "M2-AC1", "empty section")
        self.assertIn("### Evidence\n- M2-AC1: empty section\n", sections(self.md())["M2"])

    def test_baseline(self):
        before = sections(self.md())
        self.ok("baseline", "M1", "abc123", "feature")
        self.assertEqual(self.state()["milestones"]["M1"]["baseline"],
                         {"commit": "abc123", "branch": "feature"})
        after = sections(self.md())
        self.assertIn("### Baseline\nabc123 on feature\n\n### Evidence", after["M1"])
        self.assertEqual(after["M2"], before["M2"])
        self.ok("baseline", "M2", "--not-git")
        self.assertEqual(self.state()["milestones"]["M2"]["baseline"],
                         {"commit": "", "branch": "", "note": "not a git repository"})
        self.assertIn("### Baseline\nnot a git repository\n\n### Evidence", sections(self.md())["M2"])

    def test_handoff_replaces_earlier(self):
        block1 = ("### Handoff\nAccepted: T1, T2\nRemaining: T3\nNext: do T3\nBaseline: abc on main\n\n")
        self.ok("handoff", "M1", "--accepted", "T1,T2", "--remaining", "T3",
                "--next", "do T3", "--baseline", "abc on main")
        self.assertEqual(self.state()["milestones"]["M1"]["handoff"], {
            "accepted": ["T1", "T2"], "remaining": ["T3"], "next": "do T3", "baseline": "abc on main"})
        text = self.md()
        self.assertIn(block1 + "### Decisions", text)
        self.ok("handoff", "M1", "--accepted", "T1,T2,T3", "--remaining", "",
                "--next", "review", "--baseline", "def on main")
        text = self.md()
        self.assertEqual(text.count("### Handoff"), 1)
        self.assertIn("### Handoff\nAccepted: T1, T2, T3\nRemaining: none\nNext: review\n"
                      "Baseline: def on main\n\n### Decisions", text)
        self.assertEqual(self.state()["milestones"]["M1"]["handoff"]["remaining"], [])
        # no Decisions heading: block goes at the end of the section
        self.ok("handoff", "M3", "--accepted", "", "--remaining", "T1", "--next", "n", "--baseline", "b")
        self.assertTrue(sections(self.md())["M3"].endswith("bare\n\n### Handoff\nAccepted: none\n"
                                                           "Remaining: T1\nNext: n\nBaseline: b\n\n"))
        brief = subprocess.run([sys.executable, str(ROOT / "scripts" / "phase-brief.py"), "M1"],
                               cwd=self.root, capture_output=True, text=True)
        if brief.returncode == 0:
            self.assertIn("Next: review", brief.stdout)


class RefusalTests(Base):
    def assert_refused(self, *args):
        files = [self.h / "state.json", self.h / "milestones.md"]
        before = [sha(f) for f in files]
        done = self.run_state(*args)
        self.assertNotEqual(done.returncode, 0)
        self.assertTrue(done.stderr.strip())
        self.assertTrue(done.stderr.startswith("state.py: "), done.stderr)
        self.assertEqual(before, [sha(f) for f in files])

    def test_unknown_status(self):
        self.assert_refused("status", "M1", "FINISHED")

    def test_unknown_milestone(self):
        self.assert_refused("status", "M99", "DONE")

    def test_unknown_criterion(self):
        self.assert_refused("evidence", "M1", "M1-AC9", "x")

    def test_task_without_routing(self):
        self.assert_refused("task", "M1", "T1", "--model", "sonnet", "--reason-code", "X")
        self.assert_refused("task", "M1", "T1", "--tier", "Top", "--model", "opus", "--reason-code", "X")
        self.assert_refused("task", "M1", "T1", "--tier", "Huge", "--model", "m", "--reason-code", "X")

    def test_validation_failure_restores(self):
        self.assert_refused("status", "M1", "DONE")
        done = self.run_state("status", "M1", "DONE")
        self.assertIn("is DONE but M1-AC1 is not PASS", done.stderr)


class TemplateTests(unittest.TestCase):
    def test_template_names_handoff(self):
        text = (ROOT / "skills/implement/references/milestones-template.md").read_text()
        self.assertIn("### Handoff", text)
        self.assertIn("scripts/state.py", text)
        self.assertIn("optional", text)
        collapsed = re.sub(r"\s+", " ", text)
        self.assertIn("optional `### Handoff` block, which only `scripts/state.py` writes", collapsed)


class RealRepositoryTests(unittest.TestCase):
    def test_older_records_accepted(self):
        real = ROOT / ".harness"
        state = json.loads((real / "state.json").read_text())
        todo = [m for m, r in state["milestones"].items() if r.get("status") == "TODO"]
        if not todo or "M3" not in state["milestones"]:
            self.skipTest("no TODO milestone or no M3 in this repository's .harness/")
        target = "M23" if "M23" in todo else todo[0]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(real, root / ".harness")
            files = ("state.json", "milestones.md")
            orig = {f: (root / ".harness" / f).read_bytes() for f in files}
            run = lambda *a: subprocess.run([sys.executable, str(SCRIPT), *a], cwd=root,
                                            capture_output=True, text=True)
            done = run("status", target, "IN_PROGRESS")
            self.assertEqual(done.returncode, 0, done.stderr)
            for f in files:
                old = orig[f].decode().splitlines()
                new = (root / ".harness" / f).read_text().splitlines()
                self.assertEqual(len(old), len(new))
                diff = [(a, b) for a, b in zip(old, new) if a != b]
                self.assertEqual(len(diff), 1, (f, diff))
                index = [i for i, (a, b) in enumerate(zip(old, new)) if a != b][0]
                if f == "milestones.md":
                    self.assertEqual(diff[0], ("Status: TODO", "Status: IN_PROGRESS"))
                    start = next(i for i, line in enumerate(old) if line.startswith(f"## {target} — "))
                    end = next((i for i in range(start + 1, len(old)) if old[i].startswith("## ")), len(old))
                    self.assertTrue(start < index < end, (index, start, end))
                else:
                    self.assertEqual(diff[0][0].strip(), '"status": "TODO",')
                    self.assertEqual(diff[0][1].strip(), '"status": "IN_PROGRESS",')
                    expected = json.loads(orig[f].decode())
                    expected["milestones"][target]["status"] = "IN_PROGRESS"
                    self.assertEqual(json.loads((root / ".harness" / f).read_text()), expected)
            for f in files:
                (root / ".harness" / f).write_bytes(orig[f])
            done = run("status", "M3", "DONE")
            self.assertEqual(done.returncode, 0, done.stderr)
            for f in files:
                self.assertEqual((root / ".harness" / f).read_bytes(), orig[f])


if __name__ == "__main__":
    unittest.main()
