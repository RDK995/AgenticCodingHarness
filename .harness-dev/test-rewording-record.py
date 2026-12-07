#!/usr/bin/env python3
"""Static tests for recording each criterion rewording under the milestone's Decisions (FR9)."""

from pathlib import Path
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts" / "check-state.py"
DECISIONS = "### Decisions"
REWORDING_ITEM = '- Reworded <criterion id>: "<original wording>" → "<new wording>" — reason: <reason>; owner may revert.'


def normalised(name):
    return " ".join((ROOT / name).read_text().split())


def milestone_sections(text):
    return re.split(r"(?m)^(?=## M\d+ )", text)[1:]


def template_block():
    template = (ROOT / "skills/implement/references/milestones-template.md").read_text()
    return template.split("```markdown", 1)[1].split("```", 1)[0]


class RewordingRecord(unittest.TestCase):
    """M7-AC1."""

    def test_template_decisions_heading_sits_between_review_cycles_and_follow_ups(self):
        block = template_block()
        self.assertIn(DECISIONS, block)
        self.assertLess(block.index("### Review Cycles"), block.index(DECISIONS))
        self.assertLess(block.index(DECISIONS), block.index("### Follow-ups"))

    def test_example_milestones_with_follow_ups_have_decisions_before_them(self):
        text = (ROOT / "examples/milestones.example.md").read_text()
        checked = 0
        for section in milestone_sections(text):
            if "### Follow-ups" not in section:
                continue
            checked += 1
            self.assertIn(DECISIONS, section, section.splitlines()[0])
            self.assertLess(section.index(DECISIONS), section.index("### Follow-ups"))
        self.assertGreater(checked, 0)

    def test_orchestrator_requires_the_rewording_record(self):
        text = normalised("agents/orchestrator.md")
        for phrase in (
            "record the rewording under the milestone's `### Decisions`",
            REWORDING_ITEM,
            "A criterion you can safely reword is not a blocker.",
        ):
            self.assertIn(phrase, text)

    def test_state_and_milestones_rendered_from_template_pass_check_state(self):
        # The example state and example milestones are not a matching pair (M1 is TODO in
        # the state and DONE in the markdown), so build a matching pair in a temp directory.
        state_text = (ROOT / "examples/state.example.json").read_text()
        state = json.loads(state_text)
        headings = re.findall(r"(?m)^### .*$", template_block())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "state.json").write_text(state_text)
            parts = ["# Milestones", ""]
            for index, (milestone_id, milestone) in enumerate(state["milestones"].items()):
                parts += [f"## {milestone_id} — {milestone['outcome']}", "", f"Status: {milestone['status']}", ""]
                for heading in headings:
                    parts.append(heading)
                    if heading == DECISIONS and index == 0:
                        parts += [
                            f'- Reworded {milestone_id}-AC1: "old" → "new" — reason: unreachable; owner may revert.'
                        ]
                    parts.append("")
            (root / "milestones.md").write_text("\n".join(parts))
            completed = subprocess.run(
                [
                    sys.executable,
                    str(CHECK),
                    str(root / "state.json"),
                    "--milestones",
                    str(root / "milestones.md"),
                ],
                text=True,
                capture_output=True,
                check=False,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            )
        self.assertEqual(completed.returncode, 0, completed.stderr)


if __name__ == "__main__":
    unittest.main()
