#!/usr/bin/env python3
"""Tests for scripts/phase-brief.py (M21): the read-only phase brief and its refusals.
Run: python3 .harness-dev/test-phase-brief.py"""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "phase-brief.py"
BULKY = ("tasks", "reviews", "findings", "validation")

REQUIREMENTS = """# Requirements

## Functional Requirements

- [FR1] First requirement, one line.
- [FR2] Second requirement spans
  several lines with a continuation
  that must be printed whole.
- [FR3] Third requirement.
- **FR4** Fourth, bold style.

## Other

- unrelated
"""

MILESTONES = """# Milestones

## M1 — First

Status: IN_PROGRESS

Cites FR1 and FR2.

### Baseline
{base} on main

### Handoff
Accepted: T1
Remaining: T2
Next: do T2
Baseline: {base} on main

### Notes
trailing notes

## M2 — Second

Status: REVIEW

Cites FR3.

## M3 — Old

Status: DONE

Detail: `.harness/archive/M3.md`

## M4 — Fix milestone

Status: TODO

No requirements here.
"""


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(root).rglob("*")) if p.is_file()}


class Fixture:
    def __init__(self, milestones=MILESTONES, requirements=REQUIREMENTS, owners=None, state_extra=None):
        self.tmp = tempfile.TemporaryDirectory()
        unittest.addModuleCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.name", "T")
        git(self.root, "config", "user.email", "t@example.com")
        (self.root / ".harness" / "tasks").mkdir(parents=True)
        (self.root / ".harness" / "archive").mkdir()
        (self.root / "app.py").write_text("x")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "base")
        self.base = git(self.root, "rev-parse", "HEAD").strip()
        self.milestones = milestones.format(base=self.base) if "{base}" in milestones else milestones
        (self.root / ".harness" / "milestones.md").write_text(self.milestones)
        (self.root / ".harness" / "requirements.md").write_text(requirements)
        self.state = {
            "schema_version": 1, "current_milestone": "M1",
            "requirements": owners or {"FR1": "M1", "FR2": "M1", "FR3": "M2", "FR4": "M5"},
            "milestones": {
                "M1": {"outcome": "Do things", "status": "IN_PROGRESS",
                       "baseline": {"commit": self.base, "branch": "main"},
                       "tasks": [
                           {"id": "T1", "title": "First task", "status": "ACCEPTED", "commit": "abc"},
                           {"id": "T2", "title": "Second task", "status": "PENDING",
                            "packet": ".harness/tasks/M1-T2.md"}],
                       "reviews": [{"cycle": 1, "note": "REVIEWMARKER"}],
                       "findings": [], "validation": ["VALIDMARKER"]},
                "M2": {"outcome": "Reviewing", "status": "REVIEW",
                       "reviews": [{"cycle": 1, "artifact": ".harness/reviews/M2-cycle1.md"}]},
                "M3": {"outcome": "Old", "status": "DONE"},
                "M4": {"outcome": "Fix", "status": "TODO"},
                "M5": {"outcome": "Other", "status": "TODO"},
            },
        }
        if state_extra:
            state_extra(self.state)
        self.write_state()

    def write_state(self):
        (self.root / ".harness" / "state.json").write_text(json.dumps(self.state, indent=2))

    def run(self, mid):
        before = (hashes(self.root), git(self.root, "status", "--porcelain"))
        result = subprocess.run([sys.executable, str(SCRIPT), mid], cwd=self.root,
                                capture_output=True, text=True)
        after = (hashes(self.root), git(self.root, "status", "--porcelain"))
        assert before == after, "script modified the project"
        return result


def section(text, mid):
    start = re.search(rf"(?m)^## {mid} — .*$", text).start()
    nxt = re.search(r"(?m)^## ", text[start + 3:])
    return text[start:start + 3 + nxt.start()] if nxt else text[start:]


def bullet(text, fid):
    lines = text.split("\n")
    i = next(n for n, l in enumerate(lines) if re.match(rf"- (\[{fid}\]|\*\*{fid}\*\*)", l))
    out = [lines[i]]
    for l in lines[i + 1:]:
        if not l.strip() or l.startswith("- ") or l.startswith("## "):
            break
        out.append(l)
    return "\n".join(out)


class PhaseBrief(unittest.TestCase):
    def test_implementation_brief_every_part(self):
        fx = Fixture()
        (fx.root / ".harness" / "tasks" / "M1-T1-extra.md").write_text("packet")
        (fx.root / "dirty.txt").write_text("dirty")
        r = fx.run("M1")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        for label in ("== Phase ==", "== Milestone section ==", "== State record ==",
                      "== Owned requirements ==", "== Git ==", "== Tasks ==",
                      "== Task packets ==", "== Handoff =="):
            self.assertIn(label, out)
        self.assertIn("implementation", out.split("== Milestone section ==")[0])
        self.assertIn(section(fx.milestones, "M1"), out)
        record = out.split("== State record ==")[1].split("== Owned requirements ==")[0]
        self.assertIn("left out as bulky history: " + ", ".join(BULKY), record)
        self.assertIn("Do things", record)
        for marker in ("REVIEWMARKER", "VALIDMARKER", "First task"):
            self.assertNotIn(marker, record)
        self.assertIn(bullet(REQUIREMENTS, "FR1"), out)
        self.assertIn(bullet(REQUIREMENTS, "FR2"), out)
        self.assertIn("several lines with a continuation\n  that must be printed whole.", out)
        self.assertNotIn("Third requirement", out)
        git_part = out.split("== Git ==")[1].split("== Tasks ==")[0]
        self.assertIn("main", git_part)
        self.assertIn(git(fx.root, "rev-parse", "HEAD").strip(), git_part)
        self.assertIn(fx.base, git_part)
        self.assertIn("?? dirty.txt", git_part)
        tasks = out.split("== Tasks ==")[1].split("== Task packets ==")[0]
        self.assertIn("T1 — First task", tasks)
        self.assertIn("T2", tasks)
        self.assertLess(tasks.index("T1"), tasks.index("emaining"))
        self.assertIn("T2", tasks.split("emaining", 1)[1])
        packets = out.split("== Task packets ==")[1].split("== Handoff ==")[0]
        self.assertIn(".harness/tasks/M1-T2.md", packets)
        self.assertIn(".harness/tasks/M1-T1-extra.md", packets)
        handoff = out.split("== Handoff ==")[1]
        self.assertIn(f"### Handoff\nAccepted: T1\nRemaining: T2\nNext: do T2\nBaseline: {fx.base} on main\n", handoff)
        self.assertNotIn("trailing notes", handoff)

    def test_review_with_report_is_fix_cycle(self):
        r = Fixture().run("M2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("fix cycle", r.stdout)
        self.assertIn(".harness/reviews/M2-cycle1.md", r.stdout)

    def test_review_without_report(self):
        def edit(s):
            s["milestones"]["M2"]["reviews"] = []
        r = Fixture(state_extra=edit).run("M2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("review (not an orchestrator phase)", r.stdout)

    def test_done_prints_status_and_archive_path(self):
        fx = Fixture()
        (fx.root / ".harness" / "archive" / "M3.md").write_text("## M3 — Old\n")
        r = fx.run("M3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DONE", r.stdout)
        self.assertIn(section(fx.milestones, "M3"), r.stdout)
        self.assertIn(".harness/archive/M3.md", r.stdout.split("== Milestone section ==")[1])

    def refused(self, fx, mid, *words):
        r = fx.run(mid)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(r.stdout, "")
        self.assertTrue(r.stderr.strip())
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        for w in words:
            self.assertIn(w, r.stderr)

    def test_refuse_owned_id_not_cited(self):
        text = MILESTONES.replace("Cites FR1 and FR2.", "Cites FR1.")
        self.refused(Fixture(milestones=text), "M1", "FR2")

    def test_refuse_cited_id_mapped_nowhere(self):
        text = MILESTONES.replace("Cites FR1 and FR2.", "Cites FR1 and FR2 and FR9.")
        self.refused(Fixture(milestones=text), "M1", "FR9")

    def test_cross_reference_is_not_a_mismatch(self):
        text = MILESTONES.replace("Cites FR1 and FR2.", "Cites FR1, FR2 and FR3.")
        r = Fixture(milestones=text).run("M1")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_id_inside_a_file_path_is_not_a_citation(self):
        paths = ("Cites FR1 and FR2. Pictures `.harness/design/FR350-growth-<n>-*.png` for n = 1, 2,\n"
                 "and .harness/design/FR347-extras-05.png.")
        r = Fixture(milestones=MILESTONES.replace("Cites FR1 and FR2.", paths)).run("M1")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_owned_id_only_in_a_file_path_is_refused(self):
        fx = Fixture(milestones=MILESTONES.replace("Cites FR1 and FR2.", "Cites FR1, `.harness/design/FR2-a.png`."))
        self.refused(fx, "M1", "FR2", "not cited")

    def test_unowned_id_after_a_slash_or_beside_a_path_is_refused(self):
        for text in ("FR1/FR99 and FR2.", "FR1 and FR2 (`.harness/design/a.png`, FR99)."):
            fx = Fixture(milestones=MILESTONES.replace("Cites FR1 and FR2.", "Cites " + text))
            self.refused(fx, "M1", "FR99", "owned by no milestone")

    def test_refuse_owned_id_missing_from_requirements(self):
        reqs = REQUIREMENTS.replace("- [FR1] First requirement, one line.\n", "")
        self.refused(Fixture(requirements=reqs), "M1", "FR1")

    def test_refuse_unknown_milestone(self):
        self.refused(Fixture(), "M99", "M99")

    def test_refuse_missing_state(self):
        fx = Fixture()
        (fx.root / ".harness" / "state.json").unlink()
        self.refused(fx, "M1")

    def test_older_shapes_and_no_handoff(self):
        def edit(s):
            s["milestones"]["M4"]["tasks"] = [
                {"id": "T1", "scope": "old scope", "packet": "p", "artifact": "a", "result": "ok",
                 "commit": "deadbeef", "routing": {}},
                {"id": "T2", "title": "newer", "status": "TODO", "routing": {}, "attempts": 0, "commit": ""}]
        r = Fixture(state_extra=edit).run("M4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("no handoff", r.stdout.lower())
        tasks = r.stdout.split("== Tasks ==")[1].split("== Task packets ==")[0]
        self.assertIn("T1 — old scope", tasks)
        self.assertLess(tasks.index("T1"), tasks.index("emaining"))
        self.assertIn("T2", tasks.split("emaining", 1)[1])

    def test_unlabelled_requirements_use_positional_ids(self):
        # requirements_ids.functional_requirement_ids synthesises FR<n> by bullet
        # order for legacy documents; the brief must resolve the same ids.
        reqs = ("# Requirements\n\n## Functional Requirements\n\n"
                "- Divide numbers\n  and round the result.\n"
                "- [FR2] Labelled second.\n- Third, unlabelled.\n")
        text = MILESTONES.replace("Cites FR1 and FR2.", "Cites FR1, FR2 and FR3.")
        r = Fixture(milestones=text, requirements=reqs,
                    owners={"FR1": "M1", "FR2": "M1", "FR3": "M1"}).run("M1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- Divide numbers\n  and round the result.", r.stdout)
        self.assertIn("- [FR2] Labelled second.", r.stdout)
        self.assertIn("- Third, unlabelled.", r.stdout)

    def test_blank_separated_continuation_paragraph_is_kept(self):
        reqs = REQUIREMENTS.replace(
            "- [FR1] First requirement, one line.\n",
            "- [FR1] First requirement, one line.\n\n  A second paragraph of FR1.\n\n"
            "  And a third.\n\n")
        r = Fixture(requirements=reqs).run("M1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- [FR1] First requirement, one line.\n\n  A second paragraph of FR1.\n\n"
                      "  And a third.", r.stdout)
        owned = r.stdout.split("== Owned requirements ==\n")[1].split("\n== ")[0]
        self.assertIn("  And a third.\n" + bullet(REQUIREMENTS, "FR2"), owned)

    def test_no_owned_ids(self):
        r = Fixture().run("M4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("owns no requirement ids", r.stdout)
        self.assertIn("implementation", r.stdout)


if __name__ == "__main__":
    unittest.main()
