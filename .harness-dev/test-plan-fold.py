#!/usr/bin/env python3
"""Static tests for /harness:plan folding a finished holding file and checking dependencies (M28-AC3, AC4, FR68, FR70)."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
FOLD = "python3 ${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py --project <project root> fold"


def read(name):
    return " ".join((ROOT / name).read_text().split())


class FoldInAlgorithm(unittest.TestCase):
    """M28-AC3, FR70: a finished holding file is folded in before planning."""

    @classmethod
    def setUpClass(cls):
        cls.text = read("skills/plan/SKILL.md")
        start = cls.text.find("## Algorithm")
        end = cls.text.find("## Deciding on a feature split")
        cls.algorithm = cls.text[start:end] if start != -1 and end > start else ""
        block_start = cls.algorithm.find("IF `.harness/next-requirements.md` exists:")
        block_end = cls.algorithm.find("Read .harness/requirements.md")
        cls.block = (
            cls.algorithm[block_start:block_end]
            if block_start != -1 and block_end > block_start
            else ""
        )
        cls.unfinished = cls.block.find("IF it prints `unfinished:`")
        cls.finished = cls.block.find("IF it prints `finished`")
        cls.fold = cls.block.find(FOLD)

    def test_block_found(self):
        self.assertTrue(self.block, "missing 'IF `.harness/next-requirements.md` exists:' before 'Read .harness/requirements.md'")

    def test_finished_branch_sits_after_unfinished_line_inside_block(self):
        self.assertNotEqual(self.unfinished, -1, "missing 'IF it prints `unfinished:`' line")
        self.assertNotEqual(self.finished, -1, "missing 'IF it prints `finished`' branch")
        self.assertGreater(self.finished, self.unfinished)

    def test_fold_command_sits_in_finished_branch(self):
        self.assertNotEqual(self.fold, -1, "missing fold command in the holding block")
        self.assertGreater(self.fold, self.finished)
        self.assertLess(self.fold, len(self.block))

    def test_fold_appears_only_in_holding_block(self):
        self.assertEqual(self.text.count("held-requirements.py --project <project root> fold"), 1)
        self.assertEqual(self.algorithm.count("fold"), self.block.count("fold"))

    def test_fold_branch_precedes_requirements_read(self):
        self.assertLess(self.finished, self.algorithm.find("Read .harness/requirements.md"))

    def test_nonzero_exit_stops_and_changes_nothing(self):
        branch = self.block[self.finished:]
        for phrase in [
            "If it exits non-zero, STOP",
            "give the owner its one-line reason",
            "nothing was changed",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, branch)
        self.assertLess(branch.find("exits non-zero"), branch.find("nothing was changed"))

    def test_planning_continues_with_no_split_rule(self):
        branch = self.block[self.finished:]
        self.assertIn("planned as an ordinary new batch", branch)
        rule = 'one-feature "no split" rule in "Deciding on a feature split"'
        self.assertIn(rule, branch)
        self.assertGreater(branch.find(rule), branch.find("planned as an ordinary new batch"))


class HeldDependencyCheck(unittest.TestCase):
    """M28-AC3, FR68: the held section checks for dependencies on unfinished milestones first."""

    @classmethod
    def setUpClass(cls):
        text = read("skills/plan/SKILL.md")
        start = text.find("## Planning a held batch")
        end = text.find("## Closing message")
        cls.section = text[start:end] if start != -1 and end > start else ""
        cls.point3 = ""
        yes = cls.section.find("4. **yes**")
        point3 = cls.section.find("3. ")
        if point3 != -1 and yes > point3:
            cls.point3 = cls.section[point3:yes]
        cls.check = cls.section.find("`.harness/milestones.md`")
        cls.show = cls.section.find("Before anything is created, show the owner each feature")

    def test_section_found(self):
        self.assertTrue(self.section, "missing '## Planning a held batch' before '## Closing message'")
        self.assertEqual(len(self.section.split("## ")) - 1, 1)

    def test_check_is_at_start_of_point_3(self):
        self.assertTrue(self.point3, "missing numbered point 3 before '4. **yes**'")
        self.assertIn("**Show before creating.**", self.point3)
        self.assertLess(self.point3.find("`.harness/milestones.md`"), self.point3.find("**Show before creating.**"))

    def test_check_precedes_showing_features(self):
        self.assertNotEqual(self.check, -1, "dependency check does not read .harness/milestones.md")
        self.assertNotEqual(self.show, -1, "missing 'Before anything is created, show the owner each feature'")
        self.assertLess(self.check, self.show)

    def test_check_reads_unfinished_milestones_only(self):
        point = self.point3[: self.point3.find("**Show before creating.**")]
        for phrase in [
            "read the milestones in this checkout's `.harness/milestones.md` that are not `DONE`",
            "decide whether any new requirement depends on work only one of those unfinished milestones delivers",
            "the new copy starts from the main branch",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, point)

    def test_names_requirement_and_milestone(self):
        point = self.point3[: self.point3.find("**Show before creating.**")]
        self.assertIn("name the requirement and the milestone", point)

    def test_offers_own_copy_anyway_or_wait(self):
        point = self.point3[: self.point3.find("**Show before creating.**")]
        for phrase in [
            "**own copy anyway** (continue to the features below)",
            "**wait** (create nothing, keep `.harness/next-requirements.md`, and STOP;",
            "`/harness:plan` again once that milestone is done",
            "No answer counts as **wait**",
            "If nothing depends on unfinished work, go straight to the features without asking",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, point)
        self.assertLess(point.find("**own copy anyway**"), point.find("**wait**"))

    def test_no_new_heading_and_no_fold_word(self):
        self.assertNotIn("### ", self.section)
        self.assertNotIn("fold", self.section.lower())


class ClosingMessageCoversWait(unittest.TestCase):
    """M28-AC3: the closing message says what happens after wait or no on a held batch."""

    @classmethod
    def setUpClass(cls):
        text = read("skills/plan/SKILL.md")
        start = text.find("## Closing message")
        cls.closing = text[start:] if start != -1 else ""

    def test_existing_refusal_sentence_kept(self):
        self.assertIn(
            "After a refusal, a failed check, or no answer to the split question, no plan exists: "
            "the owner deals with the stated reason and then runs `/harness:plan` again.",
            self.closing,
        )

    def test_wait_and_no_on_held_batch_keep_requirements(self):
        self.assertIn(
            "After **wait** or **no** on a held batch, no plan exists either: the requirements are kept, "
            "and the owner runs `/harness:plan` again later.",
            self.closing,
        )


class HeldScopeAndRoastWrites(unittest.TestCase):
    """M28-AC4: held paths apply only with a holding file or unfinished work; roast writes as before."""

    @classmethod
    def setUpClass(cls):
        cls.plan = read("skills/plan/SKILL.md")
        cls.roast = read("skills/roast-requirements/SKILL.md")

    def test_held_scope_needs_file_and_unfinished(self):
        self.assertIn(
            "It applies only when `.harness/next-requirements.md` exists and "
            "`held-requirements.py status` prints `unfinished:`.",
            self.plan,
        )

    def test_one_feature_no_split_rule_still_governs_ordinary_planning(self):
        start = self.plan.find("## Deciding on a feature split")
        end = self.plan.find("## After the owner's yes to a feature split")
        section = self.plan[start:end]
        self.assertGreater(start, -1)
        self.assertIn("(one feature is no split)", section)
        self.assertLess(section.find("Plan as one piece, without asking"), section.find("(one feature is no split)"))

    def test_roast_step_six_finished_writes_requirements(self):
        start = self.roast.find("## Step 6 — Write the file")
        finished = self.roast.find("If it prints `finished`", start)
        unfinished = self.roast.find("If it prints a line starting `unfinished:`", start)
        finished_case = self.roast.find("Finished case:", start)
        self.assertGreater(finished, start)
        self.assertGreater(unfinished, finished)
        self.assertGreater(finished_case, unfinished)
        finished_branch = self.roast[finished:unfinished]
        self.assertIn("write `.harness/requirements.md`", finished_branch)
        self.assertNotIn("next-requirements.md", finished_branch)

    def test_roast_step_six_only_unfinished_writes_holding_file(self):
        start = self.roast.find("## Step 6 — Write the file")
        unfinished = self.roast.find("If it prints a line starting `unfinished:`", start)
        finished_case = self.roast.find("Finished case:", start)
        unfinished_branch = self.roast[unfinished:finished_case]
        self.assertIn("Write the agreed requirements to `.harness/next-requirements.md`", unfinished_branch)
        self.assertNotIn("write `.harness/requirements.md`", unfinished_branch)
        self.assertNotIn("Write `.harness/requirements.md`", unfinished_branch)
        # the holding file is written only in the unfinished branch of step 6
        self.assertEqual(self.roast[start:finished_case].count("next-requirements.md"), 2)


if __name__ == "__main__":
    unittest.main()
