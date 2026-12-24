#!/usr/bin/env python3
"""Tests for `held-requirements.py fold` (M28). Run: python3 .harness-dev/test-fold-held.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "held-requirements.py"
CHECK = ROOT / "scripts" / "check-state.py"
REQ = ".harness/requirements.md"
HOLD = ".harness/next-requirements.md"
MILESTONES = ".harness/milestones.md"

REQUIREMENTS = """# Requirements

## Goal

Old goal.

## Functional Requirements

### Planning

- [FR1] one
  continued
- [FR2] two

## Acceptance Criteria

### Planning

- AC1 (FR1): a
- **AC3** (FR2): b

## Constraints

- old constraint

## Non-Goals

## Edge Cases

- old edge

## Decisions / Clarifications

- old decision

## Open Questions

None
"""

HOLDING = """# Next requirements

## Goal

New goal.

## Functional Requirements

### Held work

- [FR7] later
  on two lines

  and a third paragraph
- [FR8] later still

## Acceptance Criteria

- AC11 (FR7): c
  wrapped
- **AC12** (FR8): d

## Constraints

None

## Non-Goals

## Edge Cases

- new edge

## Decisions / Clarifications

- new decision

## Open Questions

None
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())


def milestones(*pairs):
    return "# Milestones\n\n" + "".join(f"## {name} — title\n\nStatus: {status}\n\n" for name, status in pairs)


def state():
    done = {"status": "DONE", "review_cycles": 0}
    return json.dumps({"schema_version": 1, "current_milestone": None,
                       "requirements": {"FR1": "M1", "FR2": "M6a"},
                       "milestones": {"M1": done, "M6a": done}})


def section(text, heading):
    after = text.split(f"\n## {heading}\n", 1)[1]
    return after.split("\n## ", 1)[0]


def is_subsequence(old, new):
    rest = iter(new.splitlines())
    return all(line in rest for line in old.splitlines())


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.proj = Path(self.tmp.name).resolve()
        subprocess.run(["git", "init", "-q"], cwd=self.proj, check=True)
        write(self.proj / MILESTONES, milestones(("M1", "DONE"), ("M6a", "DONE")))
        write(self.proj / ".harness/state.json", state())
        write(self.proj / REQ, REQUIREMENTS)
        write(self.proj / HOLD, HOLDING)

    def fold(self):
        return subprocess.run([sys.executable, str(SCRIPT), "--project", str(self.proj), "fold"],
                              capture_output=True, text=True)

    def folded(self):
        result = self.fold()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len((result.stdout + result.stderr).splitlines()), 1)
        self.assertFalse((self.proj / HOLD).exists())
        return (self.proj / REQ).read_bytes().decode()

    def snapshot(self):
        return {str(p.relative_to(self.proj)): p.read_bytes()
                for p in (self.proj / ".harness").rglob("*") if p.is_file()}

    def refused(self, why):
        before = self.snapshot()
        result = self.fold()
        output = result.stdout + result.stderr
        self.assertNotEqual(result.returncode, 0, output)
        self.assertEqual(len(output.splitlines()), 1, output)
        self.assertNotIn("Traceback", output)
        self.assertIn(why, output)
        self.assertEqual(self.snapshot(), before)


class FoldIn(Case):
    def test_ac1(self):
        new = self.folded()
        for heading, ids in (("Functional Requirements", ("[FR1]", "[FR2]", "[FR7]", "[FR8]")),
                             ("Acceptance Criteria", ("AC1 ", "AC3**", "AC11 ", "AC12**"))):
            for ident in ids:
                self.assertEqual(new.count(ident), 1, ident)
                self.assertIn(ident, section(new, heading))
        self.assertTrue(is_subsequence(REQUIREMENTS, new))
        self.assertIn("### Held work\n\n- [FR7] later\n  on two lines\n\n  and a third paragraph\n- [FR8]", new)
        self.assertIn("- AC11 (FR7): c\n  wrapped\n", new)
        self.assertIn("- [FR2] two\n\n### Held work", new)
        self.assertIn("Old goal.\n\nNew goal.\n\n## Functional", new)
        self.assertIn("new edge", section(new, "Edge Cases"))
        self.assertIn("new decision", section(new, "Decisions / Clarifications"))
        self.assertEqual(section(new, "Constraints").strip(), "- old constraint")
        self.assertEqual(section(new, "Open Questions").strip(), "None")
        check = subprocess.run(
            [sys.executable, str(CHECK), str(self.proj / ".harness/state.json"),
             "--milestones", str(self.proj / MILESTONES), "--requirements", str(self.proj / REQ)],
            capture_output=True, text=True)
        self.assertEqual(check.stderr.splitlines(),
                         ["ERROR: requirements missing milestone ownership: FR7, FR8"])

    def test_missing_section_and_preamble(self):
        write(self.proj / HOLD, HOLDING.replace(
            "# Next requirements\n", "# Next requirements\n\nAgreed on Tuesday.\n")
            + "\n## Risks\n\n- a risk\n")
        new = self.folded()
        self.assertTrue(is_subsequence(REQUIREMENTS, new))
        self.assertIn("Old goal.\n\nAgreed on Tuesday.\n\nNew goal.\n", new)
        self.assertIn("- old decision\n\n- new decision\n\n## Risks\n\n- a risk\n\n## Open Questions", new)
        self.assertNotIn("# Next requirements", new)

    def test_empty_and_none_bodies_skipped(self):
        write(self.proj / HOLD, "# Next\n\n## Constraints\n\nNone\n\n## Non-Goals\n\n## Extra\n\nNone\n\n"
                                "## Open Questions\n\nNone\n")
        self.assertEqual(self.folded(), REQUIREMENTS)

    def test_no_final_newline_and_crlf_kept(self):
        old = REQUIREMENTS.replace("\n", "\r\n")
        write(self.proj / REQ, old)
        self.folded()
        data = (self.proj / REQ).read_bytes()
        for line in old.encode().splitlines(keepends=True):
            self.assertIn(line, data)

    def test_missing_requirements_file(self):
        (self.proj / REQ).unlink()
        self.assertEqual(self.folded(), HOLDING)


class Refusals(Case):
    def test_no_holding_file(self):
        (self.proj / HOLD).unlink()
        self.refused("no holding file")

    def test_todo_milestone(self):
        write(self.proj / MILESTONES, milestones(("M1", "TODO")))
        self.refused("M1 is TODO")

    def test_blocked_milestone(self):
        write(self.proj / MILESTONES, milestones(("M1", "BLOCKED")))
        self.refused("M1 is BLOCKED")

    def test_split_milestone(self):
        write(self.proj / MILESTONES, milestones(("M1", "DONE"), ("M6a", "TODO")))
        self.refused("M6a is TODO")

    def test_live_loop(self):
        process = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)", "implement-loop", "_driver"])
        self.addCleanup(process.wait)
        self.addCleanup(process.kill)
        write(self.proj / ".harness/loop/driver.pid", f"{process.pid}\n")
        self.refused("an implement loop is running")

    def test_open_questions(self):
        for body in ("- which colour?", "", "None\n\n- also this?"):
            write(self.proj / HOLD, HOLDING.rsplit("None", 1)[0] + body + "\n")
            self.refused("Open Questions")

    def test_open_questions_section_missing(self):
        write(self.proj / HOLD, HOLDING.split("## Open Questions")[0])
        self.refused("Open Questions")

    def test_second_open_questions_section(self):
        write(self.proj / HOLD, HOLDING + "\n## Open Questions\n\n- really?\n")
        self.refused("Open Questions")

    def test_requirements_open_questions(self):
        write(self.proj / REQ, REQUIREMENTS.rsplit("None", 1)[0] + "- what?\n")
        self.refused("Open Questions")

    def test_id_already_present(self):
        for old, new in (("[FR7]", "[FR2]"), ("**AC12**", "**AC3**"), ("AC11", "AC1")):
            write(self.proj / HOLD, HOLDING.replace(old, new))
            self.refused("already in requirements.md")

    def test_id_repeated_in_holding(self):
        for old, new in (("[FR8]", "[FR7]"), ("**AC12**", "**AC11**")):
            write(self.proj / HOLD, HOLDING.replace(old, new))
            self.refused("repeated")

    def test_unlabelled_requirement(self):
        write(self.proj / HOLD, HOLDING.replace("[FR7] ", "").replace("[FR8] ", ""))
        self.refused("FR")

    def test_unreadable_text(self):
        (self.proj / REQ).write_bytes(b"\xff\xfe\x00")
        self.refused("cannot fold")


if __name__ == "__main__":
    unittest.main()
