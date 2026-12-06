#!/usr/bin/env python3
"""Tests for skills/full-suite/SKILL.md (text rules and the literal fix-milestone template)."""

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "full-suite" / "SKILL.md"
CHECK_STATE = ROOT / "scripts" / "check-state.py"

FAILING = ["tests/login.spec.ts › logs in", "cart.spec.ts:4:3 › adds item"]
FINAL_CRITERION = "The full browser suite passes (`scripts/full-suite.py` exits 0)"
REPORT = ".harness/full-suite/20261206-120000.md"


def skill_text():
    return SKILL.read_text()


def template_block(heading, fence):
    text = skill_text()
    start = text.index(heading)
    match = re.search(r"```" + fence + r"\n(.*?)\n```", text[start:], re.S)
    assert match, f"no {fence} block after {heading}"
    return match.group(1)


class SkillText(unittest.TestCase):
    def test_frontmatter_and_script(self):
        text = skill_text()
        self.assertTrue(text.startswith("---\nname: full-suite\n"))
        self.assertRegex(text, r"(?m)^description: .+")
        self.assertIn("scripts/full-suite.py", text)

    def test_success_path_changes_nothing(self):
        self.assertIn(
            "On PASS, report the result line and the report path, and change no file under `.harness/` other than what the script itself wrote.",
            skill_text(),
        )

    def test_refuses_while_loop_runs(self):
        text = skill_text()
        self.assertIn("implement-loop.py", text)
        self.assertIn("status", text)
        self.assertIn("If the first line is `running`, change nothing", text)
        self.assertIn("stop the loop first", text)

    def test_updates_existing_open_fix_milestone(self):
        self.assertIn(
            "update its failing-test list instead of adding a second",
            skill_text(),
        )

    def test_fix_milestone_asks_owner_for_full_suite_line(self):
        text = skill_text()
        self.assertIn("Ask the owner, in plain words", text)
        self.assertIn(
            "Explicit yes: write `Full suite: runs here (end of batch) — owner chose on <date>`",
            text,
        )
        self.assertIn("first line of the fix milestone's `### Validation`", text)
        self.assertIn("remove the final \"full browser suite passes\" criterion", text)
        self.assertIn("kept only on the owner's yes (step 7)", text)
        reviewer = " ".join((ROOT / "agents" / "reviewer.md").read_text().split())
        self.assertIn("when `/harness:full-suite` adds a fix milestone", reviewer)


def criteria_for(milestone_id):
    texts = [f"`{t}` passes" for t in FAILING] + [FINAL_CRITERION]
    return [(f"{milestone_id}-AC{i}", t) for i, t in enumerate(texts, 1)]


def fill(template, milestone_id, criteria):
    md = "\n".join(f"- [ ] {cid}: {text}" for cid, text in criteria)
    js = json.dumps(
        [{"id": cid, "status": "PENDING", "text": text, "evidence": []} for cid, text in criteria]
    )
    return (
        template.replace("{id}", milestone_id)
        .replace("{report}", REPORT)
        .replace("{criteria_md}", md)
        .replace("{criteria_json}", js)
    )


def section(milestone_id, status, criterion_id):
    return (
        f"## {milestone_id} — Outcome {milestone_id}\n\nStatus: {status}\n\n"
        f"### Outcome\nx\n\n### Acceptance Criteria\n- [ ] {criterion_id}: c\n\n"
        "### Review Cycles\n0\n\n"
    )


def plain_milestone(status, criterion_status, criterion_id):
    return {
        "outcome": "o", "status": status, "review_cycles": 0, "review_override": None,
        "baseline": {"commit": "", "branch": ""},
        "as_built": {"artifact": None, "result": "N/A"},
        "criteria": [{"id": criterion_id, "status": criterion_status, "text": "c", "evidence": []}],
        "tasks": [], "reviews": [], "findings": [], "validation": [], "follow_ups": [],
    }


class TemplateFill(unittest.TestCase):
    def test_filled_template_passes_check_state(self):
        md_template = template_block("## Markdown template", "markdown")
        json_template = template_block("## State template", "json")
        with tempfile.TemporaryDirectory() as tmp:
            harness = Path(tmp) / ".harness"
            harness.mkdir()
            (harness / "requirements.md").write_text(
                "# Requirements\n\n## Functional Requirements\n\n- [FR1] Something.\n"
            )
            criteria = criteria_for("M3")
            new_md = fill(md_template, "M3", criteria).rstrip("\n") + "\n\n"
            plan = (
                "# Milestones\n\n" + section("M1", "DONE", "M1-AC1")
                + new_md + section("M2", "TODO", "M2-AC1")
            )
            (harness / "milestones.md").write_text(plan)

            fix = json.loads(fill(json_template, "M3", criteria))
            state = {
                "schema_version": 1,
                "current_milestone": "M3",
                "requirements": {"FR1": "M1"},
                "milestones": {
                    "M1": plain_milestone("DONE", "PASS", "M1-AC1"),
                    "M3": fix,
                    "M2": plain_milestone("TODO", "PENDING", "M2-AC1"),
                },
            }
            (harness / "state.json").write_text(json.dumps(state, indent=2))

            result = subprocess.run(
                [sys.executable, str(CHECK_STATE), str(harness / "state.json"),
                 "--milestones", str(harness / "milestones.md"),
                 "--requirements", str(harness / "requirements.md")],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

            written = json.loads((harness / "state.json").read_text())["milestones"]["M3"]
            self.assertEqual(written["status"], "TODO")
            self.assertEqual(len(written["criteria"]), 3)
            passes = [c["text"] for c in written["criteria"] if c["text"].endswith("passes")]
            self.assertEqual(len(passes), 2)
            for test, text in zip(FAILING, passes):
                self.assertIn(test, text)
            md = (harness / "milestones.md").read_text()
            self.assertRegex(md, r"(?m)^## M3 — The full browser suite passes again$")
            self.assertEqual(md.count("- [ ] M3-AC"), 3)
            self.assertIn("Status: TODO", md.split("## M3")[1].split("## M2")[0])
            self.assertIn(REPORT, md)
            self.assertLess(md.index("## M3"), md.index("## M2"))


if __name__ == "__main__":
    unittest.main()
