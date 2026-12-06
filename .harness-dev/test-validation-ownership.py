#!/usr/bin/env python3
"""Static tests for single-owner validation and compact evidence."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ValidationOwnershipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.worker = (ROOT / "agents" / "worker.md").read_text()
        cls.verifier = (ROOT / "agents" / "verifier.md").read_text()
        cls.reviewer = (ROOT / "agents" / "reviewer.md").read_text()
        cls.orchestrator = (ROOT / "agents" / "orchestrator.md").read_text()

    def test_worker_and_verifier_write_separate_evidence(self):
        self.assertIn("<task-id>-worker.log", self.worker)
        self.assertIn("<task-id>-verifier.log", self.verifier)

    def test_returns_are_summaries_not_full_logs(self):
        self.assertIn("return only the command, exit", self.worker)
        self.assertIn("Quote only the result or", self.verifier)

    def test_reviewer_owns_milestone_validation_once(self):
        self.assertIn("Run the milestone acceptance command", self.reviewer)
        self.assertIn("<milestone>-review.log", self.reviewer)

    def test_reviewer_honours_only_a_human_recorded_suite_deferral(self):
        self.assertIn("Deferred suite:", self.reviewer)
        self.assertIn("recorded by the human", self.reviewer)
        self.assertIn("Never defer a suite on your own judgement", self.reviewer)

    def test_per_batch_setting_defers_full_suite_except_where_it_must_run(self):
        planning = (ROOT / "agents" / "references" / "planning.md").read_text()
        self.assertIn('"full_suite": "per_batch"', self.reviewer)
        self.assertIn("per-batch setting", self.reviewer)
        self.assertIn("deletes or moves whole screens or routes", self.reviewer)
        self.assertIn("Full suite: runs here", self.reviewer)
        self.assertIn('"full_suite": "per_batch"', self.orchestrator)
        self.assertIn("Full suite per\n   batch", self.orchestrator)
        self.assertIn("Full suite: runs here (end of", planning)
        self.assertIn("per-batch setting; runs", planning)

    def test_on_request_setting_runs_only_impact_assessed_tests(self):
        planning = (ROOT / "agents" / "references" / "planning.md").read_text()
        self.assertIn('"full_suite": "on_request"', self.reviewer)
        self.assertIn("Full suite: requested by the human on", self.reviewer)
        self.assertIn("Impact:", self.reviewer)
        self.assertIn('"full_suite": "on_request"', self.orchestrator)
        self.assertIn("on-request setting; runs only when the human asks", planning)

    def test_long_commands_never_left_running_in_background(self):
        for text in (self.worker, self.verifier):
            self.assertIn("explicit timeout of 600000", text)
            self.assertIn("make sure nothing you started is still", text)
        self.assertIn("Never let two attempts overlap", self.orchestrator)
        self.assertIn("wait for that agent's completion notice", self.orchestrator)
        for text in (self.worker, self.verifier):
            self.assertIn("Once your report", text)
            self.assertIn("never by name", text)

    def test_orchestrator_does_not_normally_run_tests(self):
        self.assertIn("Do not run task or", self.orchestrator)
        self.assertIn("unless two evidence artifacts contradict", self.orchestrator)


if __name__ == "__main__":
    unittest.main()
