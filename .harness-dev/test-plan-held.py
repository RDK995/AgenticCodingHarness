#!/usr/bin/env python3
"""Static tests for /harness:plan planning a held batch (M27-AC5, FR67, AC29)."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return " ".join((ROOT / name).read_text().split())


class HeldCheckInAlgorithm(unittest.TestCase):
    """M27-AC5: the Algorithm checks the holding file before reading requirements."""

    @classmethod
    def setUpClass(cls):
        text = read("skills/plan/SKILL.md")
        start = text.find("## Algorithm")
        end = text.find("## Deciding on a feature split")
        cls.found = start != -1 and end != -1 and start < end
        cls.algorithm = text[start:end] if cls.found else ""

    def test_algorithm_slice_found(self):
        self.assertTrue(self.found, "missing '## Algorithm' before '## Deciding on a feature split'")

    def test_holding_check_precedes_requirements_read(self):
        holding = self.algorithm.find(".harness/next-requirements.md")
        requirements = self.algorithm.find("Read .harness/requirements.md")
        self.assertNotEqual(holding, -1, "algorithm does not check .harness/next-requirements.md")
        self.assertNotEqual(requirements, -1, "missing 'Read .harness/requirements.md'")
        self.assertLess(holding, requirements)

    def test_step_runs_held_status_with_project_root(self):
        step = self.algorithm[
            self.algorithm.find(".harness/next-requirements.md"):
            self.algorithm.find("Read .harness/requirements.md")
        ]
        self.assertIn("held-requirements.py --project <project root> status", step)
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py", step)

    def test_routes_to_section_only_on_unfinished(self):
        step = self.algorithm[
            self.algorithm.find(".harness/next-requirements.md"):
            self.algorithm.find("Read .harness/requirements.md")
        ]
        self.assertIn("IF it prints `unfinished:`", step)
        self.assertIn('follow "Planning a held batch" below', step)
        self.assertIn("instead of the rest of this algorithm", step)

    def test_step_does_not_invoke_orchestrator(self):
        step = self.algorithm[
            self.algorithm.find(".harness/next-requirements.md"):
            self.algorithm.find("Read .harness/requirements.md")
        ]
        self.assertNotRegex(step, r"(?i)invoke harness:orchestrator")


class HeldBatchSection(unittest.TestCase):
    """M27-AC5, AC29: the '## Planning a held batch' section, points 1-6."""

    @classmethod
    def setUpClass(cls):
        text = read("skills/plan/SKILL.md")
        start = text.find("## Planning a held batch")
        end = text.find("## Closing message")
        cls.found = start != -1 and end != -1 and start < end
        cls.section = text[start:end] if cls.found else ""
        cls.no_answer = ""
        cls.yes_answer = ""
        if cls.found:
            yes = cls.section.find("4. **yes**")
            adjust = cls.section.find("5. **adjust**")
            no = cls.section.find("6. **no**")
            if yes != -1 and adjust != -1 and no != -1 and yes < adjust < no:
                cls.yes_answer = cls.section[yes:adjust]
                cls.no_answer = cls.section[no:]

    def test_section_sits_before_closing_message(self):
        self.assertTrue(self.found, "missing '## Planning a held batch' before '## Closing message'")
        self.assertEqual(len(re.findall(r"## ", self.section)), 1)

    def test_point1_scope_and_stop_conditions(self):
        for phrase in [
            "It applies only when",
            "`.harness/next-requirements.md` exists",
            "`held-requirements.py status` prints `unfinished:`",
            "The batch is the holding file's requirements only",
            "If its Open Questions are not `None`",
            "`.harness/architecture.md` exists and is not AGREED",
            "STOP and say what is unresolved",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.section)

    def test_point2_always_own_worktree(self):
        rules = [
            "always gets its own feature worktree",
            "branched from the main branch",
            "even when it is one feature",
            "one-feature \"no split\" rule",
            "Deciding on a feature split",
            "does not apply here",
            "Two or more groups",
            "built and tested without another group's unmerged work",
            "one feature each",
            "a criterion that spans two groups keeps them together",
        ]
        position = -1
        for rule in rules:
            with self.subTest(rule=rule):
                index = self.section.find(rule)
                self.assertNotEqual(index, -1, f"missing {rule!r}")
                self.assertGreater(index, position, f"{rule!r} is out of order")
                position = index

    def test_point3_shows_features_before_creating(self):
        for phrase in [
            "Before anything is created",
            "name (lowercase letters, digits and hyphens)",
            "every id of the holding file in exactly one feature",
            "one line on why it stands alone",
            "Ask for **yes**, **adjust** or **no**",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.section)

    def test_point4_yes_runs_start_features_held(self):
        self.assertTrue(self.yes_answer, "missing numbered '4. **yes**' answer before '5. **adjust**'")
        for phrase in [
            "**yes**",
            "After the owner's yes to a feature split",
            "scripts/start-features.py <split file> --root <project root> --held",
            "archived on each feature branch",
            "holding file is removed from this checkout",
            "nothing is committed here",
            "plan each feature in its worktree",
            "check-state",
            "commit the plan on `feature/<name>`",
            "STOP",
            "If the script refuses",
            "nothing was created and the holding file is still in place",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.yes_answer)
        self.assertIn("--held", self.yes_answer)

    def test_point5_adjust_reapplies_rules_and_asks_again(self):
        self.assertIn("5. **adjust**", self.section)
        start = self.section.find("5. **adjust**")
        adjust = self.section[start:self.section.find("6. **no**")]
        for phrase in ["**adjust**", "apply it", "check the rules", "show the features again"]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, adjust)

    def test_point6_no_creates_nothing_and_never_adds_to_checkout(self):
        self.assertTrue(self.no_answer, "missing numbered '6. **no**' answer")
        for phrase in [
            "**no**",
            "no answer",
            "create nothing",
            "leave in place",
            "`.harness/next-requirements.md`",
            "STOP",
            "never add to the current checkout's plan",
            "requirements are kept",
            "/harness:plan",
        ]:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.no_answer)

    def test_no_answer_is_not_in_yes_answer(self):
        self.assertNotIn("--held", self.no_answer)
        self.assertNotIn("never add to the current checkout's plan", self.yes_answer)

    def test_does_not_mention_folding_or_dependency_warnings(self):
        self.assertNotIn("fold", self.section.lower())
        self.assertNotIn("dependency warning", self.section.lower())


if __name__ == "__main__":
    unittest.main()
