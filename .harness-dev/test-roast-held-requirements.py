#!/usr/bin/env python3
"""Static tests for the held-write rule in the roast-requirements skill (M26-AC3, FR65, FR66)."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills/roast-requirements/SKILL.md"
STATUS = 'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py" status'
NEXT_IDS = 'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py" next-ids'
KEEP_OUT = 'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py" keep-out'


def read(path):
    return " ".join(path.read_text().split())


class HeldRequirementsRoasting(unittest.TestCase):
    """M26-AC3: roasting writes to the holding file while earlier work is unfinished."""

    @classmethod
    def setUpClass(cls):
        cls.text = read(SKILL)

    def test_status_runs_before_any_write(self):
        status_at = self.text.find(STATUS)
        self.assertGreaterEqual(status_at, 0, "status command missing")
        held_write_at = self.text.find("`.harness/next-requirements.md`")
        finished_write_at = self.text.find("Write `.harness/requirements.md` using the template.")
        self.assertGreaterEqual(held_write_at, 0, "holding-file write missing")
        self.assertGreaterEqual(finished_write_at, 0, "finished-case write missing")
        self.assertLess(status_at, held_write_at)
        self.assertLess(status_at, finished_write_at)

    def test_finished_branch_keeps_existing_write(self):
        self.assertIn("Write `.harness/requirements.md` using the template.", self.text)
        self.assertIn("## Open Questions None", self.text)
        self.assertIn("finished", self.text)

    def test_unfinished_branch_writes_holding_file(self):
        self.assertIn("unfinished:", self.text)
        self.assertIn("`.harness/next-requirements.md`", self.text)
        self.assertIn("same template", self.text)
        self.assertIn("requirements gate", self.text)

    def test_unfinished_branch_adds_to_existing_file_only(self):
        self.assertIn("already exists", self.text)
        self.assertIn("never start a second holding file", self.text)

    def test_unfinished_branch_takes_ids_and_keeps_out(self):
        self.assertIn(NEXT_IDS, self.text)
        self.assertIn(KEEP_OUT, self.text)

    def test_unfinished_branch_leaves_state_files_unchanged(self):
        self.assertIn("unchanged", self.text)
        for path in [
            "`.harness/requirements.md`",
            "`.harness/milestones.md`",
            "`.harness/state.json`",
        ]:
            with self.subTest(path=path):
                self.assertIn(path, self.text)
        self.assertIn("commit nothing", self.text)


if __name__ == "__main__":
    unittest.main()
