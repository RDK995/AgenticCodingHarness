#!/usr/bin/env python3
"""Text tests for the README section on telemetry and reviewing runs (M39-AC4, FR86, AC37)."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
HEADING = "## Telemetry and reviewing runs"
PREVIOUS_HEADING = "## Running the full browser suite"
NEXT_HEADING = "## Measuring a run"


def read(name):
    return " ".join((ROOT / name).read_text().split())


def sentences(text):
    return re.split(r"(?<=\.)\s+", text)


class TelemetryReadmeSection(unittest.TestCase):
    """M39-AC4: README documents telemetry setup, what is sent, cost, controls, outbox, review and nudge."""

    @classmethod
    def setUpClass(cls):
        text = read("docs/guides/telemetry.md")
        start = text.find(HEADING)
        end = text.find(NEXT_HEADING, start + 1) if start != -1 else -1
        previous = read("docs/guides/testing.md").find(PREVIOUS_HEADING)
        readme = read("README.md")
        guides = readme[readme.find("## Guides"):]
        before = guides.find("](docs/guides/testing.md)")
        after = guides.find("](docs/guides/telemetry.md)")
        cls.found = start != -1 and end != -1 and previous != -1 and start < end and "## Guides" in readme and -1 < before < after
        cls.section = text[start:end] if cls.found else ""

    def assertSentence(self, *phrases):
        matches = [s for s in sentences(self.section.lower()) if all(p.lower() in s for p in phrases)]
        self.assertTrue(matches, f"no sentence in the section contains all of: {phrases}")

    def test_section_sits_between_browser_suite_and_philosophy(self):
        self.assertTrue(self.found, "missing '## Telemetry and reviewing runs' before '## Measuring a run', or testing.md is not linked before telemetry.md")

    def test_optional_and_records_nothing_without_setup(self):
        self.assertSentence("optional", "without setup", "records nothing")
        self.assertSentence("every project", "this computer", ".harness/")

    def test_setup_starts_with_docker_and_memory_use(self):
        self.assertSentence("/harness:telemetry start")
        self.assertSentence("docker", "installed", "running")
        self.assertSentence("several GB", "memory")

    def test_setup_prints_address_and_login_and_default_port(self):
        self.assertSentence("web address", "login")
        self.assertSentence("3000", "--port")

    def test_sends_full_text_unmasked_and_kept_on_this_computer(self):
        self.assertSentence("full text")
        self.assertSentence("not masked", "secrets")
        self.assertSentence("stays on this computer", "this computer")

    def test_says_the_model_provider_still_receives_the_calls(self):
        self.assertSentence("model provider", "as any Claude Code session does")

    def test_cost_is_list_price_estimate_not_a_bill(self):
        self.assertSentence("list-price estimate", "not a bill")
        self.assertSentence("unpriced")

    def test_stop_keeps_data_and_records_wait(self):
        self.assertSentence("`stop`", "keeps its data", "wait")

    def test_status_shows_what_is_running_and_waiting(self):
        self.assertSentence("`status`", "waiting")

    def test_off_and_on_switch_sending(self):
        self.assertSentence("`off`", "nothing new is recorded", "waiting records stay")
        self.assertSentence("`on`", "resumes sending")

    def test_stop_and_off_are_told_apart(self):
        self.assertSentence("`off`", "leaves Langfuse running")

    def test_outbox_waits_on_disk_and_is_capped(self):
        self.assertSentence("outbox", "~/.config/harness/telemetry/", "Langfuse cannot be reached")
        self.assertSentence("1 GB", "oldest", "dropped")
        self.assertSentence("`status`", "how many", "dropped")

    def test_review_is_run_by_owner_and_names_what_it_holds(self):
        self.assertSentence("/harness:review-runs", "only by the owner")
        self.assertSentence("report", "previous report", "per milestone")

    def test_reports_are_kept_in_one_folder_for_all_projects(self):
        self.assertSentence("~/.config/harness/telemetry/run-reviews/<date>.md", "all projects")

    def test_review_gives_verdict_for_each_change_and_suggestion(self):
        self.assertSentence("each harness change", "each suggestion of the previous report", "one verdict")

    def test_names_the_six_verdicts(self):
        self.assertSentence("worked", "partly worked", "no effect seen", "made things worse", "too little data", "intent unclear")

    def test_review_changes_nothing_but_the_report_and_review_date(self):
        self.assertSentence("changes nothing", "report", "review date")

    def test_nudge_when_done_with_telemetry_on(self):
        self.assertSentence("DONE", "telemetry", "on", "/harness:review-runs")
        self.assertSentence("10 milestones", "7 days", "all projects")
        self.assertSentence("once a day")


if __name__ == "__main__":
    unittest.main()
