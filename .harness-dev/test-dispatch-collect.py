#!/usr/bin/env python3
"""Static contract tests for the orchestrator's dispatch-and-collect rule.

A dispatched subagent normally returns its report as the `Agent` call's result, so
the orchestrator reads it there. Only a dispatch that returns a "started in the
background" notice is awaited: the orchestrator ends its turn and the completion
notification delivers the report. Neither path uses `TaskOutput` or `ToolSearch`.
"""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SECTION = "### Collect what you dispatch"


def normalise(text):
    return " ".join(text.split())


class DispatchCollectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / "agents/orchestrator.md").read_text()
        cls.orchestrator = normalise(cls.raw)
        start = cls.raw.index(SECTION)
        end = cls.raw.index("\n### ", start + 1)
        cls.section = normalise(cls.raw[start:end])
        overlap = cls.raw.index("Never let two attempts overlap")
        end = cls.raw.index("\n\n", overlap)
        cls.overlap = normalise(cls.raw[overlap:end])

    def test_no_taskoutput_or_toolsearch(self):
        # M18-AC1 / FR49: reports arrive on the Agent call, so neither tool is named.
        for name in ("TaskOutput", "ToolSearch"):
            with self.subTest(name=name):
                self.assertNotIn(name, self.raw)

    def test_a_dispatch_returns_its_report_as_the_agent_result(self):
        # M18-AC2 clause 1.
        self.assertIn("returns its report as the `Agent` call's result", self.section)

    def test_a_background_notice_means_ending_the_turn(self):
        # M18-AC2 clause 2.
        self.assertIn('"started in the background"', self.section)
        self.assertIn(
            "you end your turn and the completion notification delivers the report",
            self.section,
        )

    def test_the_wake_up_does_not_reset_the_turn_count(self):
        # M18-AC2 clause 3: the section says it, and the Count-your-turns rule stays.
        self.assertIn("does not reset the 20-turn count", self.section)
        self.assertIn("being woken does not reset it", self.orchestrator)

    def test_waiting_by_sleeping_or_polling_is_forbidden(self):
        # M18-AC2 clause 4.
        self.assertIn(
            "Never wait by sleeping, by polling a file, or by arming a Monitor",
            self.orchestrator,
        )

    def test_ending_the_turn_only_awaits_a_backgrounded_dispatch(self):
        # M18-AC2 clause 5.
        self.assertIn(
            "End your turn only to await a backgrounded dispatch", self.section
        )

    def test_dispatch_stays_parallel(self):
        # Blocking on collection must not serialise dispatch: 88% of measured
        # orchestrator contexts had two or more agents outstanding at once.
        self.assertIn("Dispatch everything that can run at once", self.orchestrator)
        self.assertIn("They run concurrently", self.orchestrator)

    def test_a_notification_for_a_collected_agent_is_nothing(self):
        self.assertIn("whose report you already have is nothing", self.section)

    def test_the_overlap_rule_waits_for_notice_or_report(self):
        # M18-AC3 / FR50: the earlier agent's finish shows as a notice or a report.
        self.assertIn("completion notice", self.overlap)
        self.assertIn("report", self.overlap)

    def test_the_overlap_rule_does_not_use_taskoutput(self):
        # M18-AC3 / FR50.
        self.assertNotIn("TaskOutput", self.overlap)

    def test_the_turn_count_survives_being_woken(self):
        self.assertIn("being woken does not reset it", self.orchestrator)

    def test_subagents_are_named_with_their_plugin_prefix(self):
        # 46 dispatches failed as "Agent type 'navigator' not found" in the
        # measured cohort against 4 in the baseline; each cost an Opus turn.
        for name in ("harness:worker", "harness:verifier", "harness:navigator"):
            with self.subTest(agent=name):
                self.assertIn(name, self.orchestrator)

    def test_the_skill_and_the_orchestrator_agree_on_prefixes(self):
        skill = (ROOT / "skills/implement/SKILL.md").read_text()
        for name in ("harness:orchestrator", "harness:reviewer"):
            with self.subTest(agent=name):
                self.assertIn(name, skill)


if __name__ == "__main__":
    unittest.main()
