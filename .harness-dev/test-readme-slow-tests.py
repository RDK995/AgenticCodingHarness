#!/usr/bin/env python3
"""Text tests for the README section on slow tests, and its agreement with the agents and the script (M44-AC4, FR99).
Run: python3 .harness-dev/test-readme-slow-tests.py

Each clause of M44-AC4 has its own assertion. The README must say each rule. The README's
limits (1 minute, 24 hours) must equal SLOW_SECONDS and MAX_AGE_SECONDS in scripts/slow-tests.py.
The four agent files must not give any other limit, must delegate the slow rule to `list`
and `check`, and must never call a reused pass a fresh run.
"""

import ast
import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
HEADING = "## Slow tests"
NEXT_HEADING = "## Running the full browser suite"
AGENTS = ("worker", "verifier", "reviewer", "orchestrator")
# The one figure in the agent files that looks like a limit but is the Bash tool's default timeout.
KNOWN_OTHER_MINUTES = "the two-minute default"


def read(name):
    return (ROOT / name).read_text()


def flat(text):
    return " ".join(text.split())


def agent(name):
    return read(f"agents/{name}.md")


def readme_section():
    """The README text from the slow-tests heading to the browser-suite heading, and whether the two are adjacent."""
    text = read("docs/guides/testing.md")
    lines = text.splitlines()
    if HEADING not in lines or NEXT_HEADING not in lines:
        return "", False
    end = lines.index(NEXT_HEADING)
    previous = [i for i in range(end) if lines[i].startswith("## ")]
    adjacent = bool(previous) and lines[previous[-1]] == HEADING
    start = lines.index(HEADING)
    return "\n".join(lines[start:end]), adjacent and start < end


def evaluate(node):
    """Value of a constant expression such as `24 * 60 * 60`; anything else is an error."""
    if isinstance(node, ast.Constant) and isinstance(node.value, int):
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Mult, ast.Add, ast.Sub)):
        left, right = evaluate(node.left), evaluate(node.right)
        return {ast.Mult: left * right, ast.Add: left + right, ast.Sub: left - right}[type(node.op)]
    raise ValueError("not a plain integer expression")


def script_constants():
    tree = ast.parse(read("scripts/slow-tests.py"))
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ("SLOW_SECONDS", "MAX_AGE_SECONDS"):
                values[node.targets[0].id] = evaluate(node.value)
    return values


def sentences_with(text, pattern):
    return [s for s in re.split(r"(?<=[.:!?])\s+", flat(text)) if re.search(pattern, s, re.I)]


class ReadmeSection(unittest.TestCase):
    """M44-AC4: README says what counts as slow, who runs and reuses it, the FR95 conditions and the rest."""

    @classmethod
    def setUpClass(cls):
        cls.section, cls.adjacent = readme_section()
        cls.text = flat(cls.section)

    def assertSays(self, *phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.text)

    def test_section_sits_directly_before_the_browser_suite_section(self):
        self.assertTrue(self.adjacent, f"'{HEADING}' must be the heading directly before '{NEXT_HEADING}'")

    def test_slow_means_one_minute_or_more_and_is_measured(self):
        self.assertSays("A test file is slow when its last measured run took 1 minute or more.")
        self.assertSays("The harness measures this itself", "`.harness/evidence/slow-tests/`")

    def test_browser_files_count_and_untimed_files_run_and_are_timed(self):
        self.assertSays("Browser test files count too.")
        self.assertSays("A test file with no recorded time runs as normal and is timed.")

    def test_worker_runs_quick_tests_and_slow_only_to_prove_the_fix(self):
        self.assertSays("The worker runs the quick tests")
        self.assertSays("runs a slow test only when it is needed to prove the fix")

    def test_worker_names_every_slow_test_it_left(self):
        self.assertSays("It names every slow test it left for the verifier.")

    def test_verifier_does_the_slow_run_that_counts(self):
        self.assertSays("The verifier does the slow run that counts.")

    def test_verifier_and_reviewer_passes_are_saved_by_script_and_reusable(self):
        self.assertSays(
            "The verifier's and the reviewer's slow passes are saved by the script, and both may reuse a matching one."
        )

    def test_first_review_leaves_out_only_files_with_a_matching_pass(self):
        self.assertSays("The first review leaves out only the slow test files that have a matching saved pass.")

    def test_worker_own_pass_is_never_saved_for_reuse(self):
        self.assertSays("The worker's own slow pass is never saved for reuse.")

    def test_reuse_needs_every_condition_of_fr95(self):
        self.assertSays("A saved pass is reused only when every one of these is true:")
        conditions = (
            "It is for the same test file.",
            "It is for the same command.",
            "The code is the same.",
            "the contents of every tracked file and every untracked file that git does not ignore",
            "Files under `.harness/` are left out, except any the test itself uses.",
            "Committing unchanged code keeps a pass valid.",
            "It is from the same checkout.",
            "It is from the same milestone.",
            "It finished less than 24 hours ago.",
            "Its record is complete, and its log is still intact.",
        )
        for condition in conditions:
            with self.subTest(condition=condition):
                self.assertIn(condition, self.text)

    def test_any_doubt_or_error_means_the_test_runs(self):
        self.assertSays("Any doubt or error means the test runs.")

    def test_failures_and_quick_checks_are_never_skipped(self):
        self.assertSays("Failures, quick tests, builds, type checks and the full browser suite are never skipped.")

    def test_failed_stopped_timed_out_or_changed_runs_are_never_saved(self):
        self.assertSays("A failed, stopped or timed-out run, or one during which the code changed, is never saved as a pass.")

    def test_reused_passes_are_listed_apart_under_their_heading(self):
        self.assertSays("A reused pass is listed under `Reused Passes:`, apart from the tests that were run.")

    def test_reused_pass_entry_gives_every_field(self):
        self.assertSays(
            "Each entry gives the test file, the command, the exit status, the log, the time finished and who ran it."
        )

    def test_reused_pass_is_never_called_a_fresh_run(self):
        self.assertSays("A reused pass is never called a fresh run.")

    def test_git_ignored_files_and_installed_software_are_not_detected(self):
        self.assertSays("Changes to git-ignored files and to installed software are not detected.")


class Limits(unittest.TestCase):
    """The README's limits equal the script's constants, and no agent file gives another figure."""

    def test_readme_minute_limit_equals_slow_seconds(self):
        minutes = int(re.search(r"(\d+) minute or more", flat(read("docs/guides/testing.md"))).group(1))
        self.assertEqual(minutes * 60, script_constants()["SLOW_SECONDS"])

    def test_readme_hour_limit_equals_max_age_seconds(self):
        hours = int(re.search(r"less than (\d+) hours", flat(read("docs/guides/testing.md"))).group(1))
        self.assertEqual(hours * 3600, script_constants()["MAX_AGE_SECONDS"])

    def test_agents_state_no_limit_other_than_the_readme_s(self):
        pattern = r"\b(\d+|one|two|three|five|ten)[- ](minutes?|hours?|days?|seconds?)\b"
        for name in AGENTS:
            with self.subTest(agent=name):
                text = agent(name).replace(KNOWN_OTHER_MINUTES, "")
                self.assertEqual([], re.findall(pattern, text, re.I))

    def test_running_agents_delegate_the_slow_rule_to_list(self):
        # The orchestrator runs no tests and has no slow-test section; it judges evidence only (see below).
        for name in ("worker", "verifier", "reviewer"):
            with self.subTest(agent=name):
                self.assertIn("A test file is slow when `list` marks it `slow`.", flat(agent(name)))

    def test_agents_that_check_pass_the_milestone(self):
        for name in ("verifier", "reviewer"):
            with self.subTest(agent=name):
                self.assertIn("check --test-file <test file> --milestone <milestone> -- <command>", flat(agent(name)))

    def test_orchestrator_accepts_a_reused_pass_only_with_every_field(self):
        text = flat(agent("orchestrator"))
        self.assertIn("A pass under `Reused Passes:` is evidence for the packet's `Tests` only with all of: "
                      "test file, command, exit status, log, time finished, who ran it.", text)

    def test_worker_runs_its_slow_test_with_the_milestone_and_its_role(self):
        self.assertIn("run --test-file <test file> --milestone <milestone> --role worker -- <command>", flat(agent("worker")))


class ReusedPassIsNeverFresh(unittest.TestCase):
    """None of the five documents calls a reused pass a fresh run; the verifier and reviewer say it is never one."""

    NEGATION = r"\b(not|never|no|nor)\b"

    def test_no_document_calls_a_reused_pass_a_fresh_run(self):
        documents = {"README.md": read("README.md")}
        documents.update({p.relative_to(ROOT).as_posix(): p.read_text() for p in sorted((ROOT / "docs" / "guides").glob("*.md"))})
        documents.update({f"agents/{name}.md": agent(name) for name in AGENTS})
        for label, text in documents.items():
            for sentence in sentences_with(text, r"fresh (run|pass|test run)"):
                with self.subTest(document=label, sentence=sentence):
                    self.assertRegex(sentence, self.NEGATION)

    def test_verifier_says_a_reused_pass_is_never_a_test_it_ran(self):
        self.assertIn("It is never a test you ran", flat(agent("verifier")))

    def test_reviewer_says_a_reused_pass_is_never_a_test_or_fresh_run(self):
        self.assertIn("It is never a test you ran or a fresh run", flat(agent("reviewer")))


if __name__ == "__main__":
    unittest.main()
