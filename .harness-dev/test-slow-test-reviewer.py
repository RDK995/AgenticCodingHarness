#!/usr/bin/env python3
"""Tests for the slow-test rules in the reviewer (M43).
Run: python3 .harness-dev/test-slow-test-reviewer.py

AC1-AC3 and AC5 read the agent text. AC4 takes the slow-tests.py commands out of that
text and runs them in a temporary git project; `run` is called in-process with the
script's elapsed clock patched, so no test sleeps.
"""
import contextlib
import importlib.util
import io
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "slow-tests.py"
PREFIX = "python3 ${CLAUDE_PLUGIN_ROOT}/scripts/slow-tests.py "
REPORT = ".harness/evidence/slow-tests/<milestone>-review.xml"
LINE = ("- <test file> passed: <command>; exit status 0; log <path>; "
        "finished <time> by the <role>")
sys.dont_write_bytecode = True


def read(name):
    return (ROOT / name).read_text()


def flat(text):
    return " ".join(text.split())


def section(text, heading):
    """From the heading line to the next heading of the same or a higher level."""
    level = len(heading) - len(heading.lstrip("#"))
    lines = text.splitlines()
    start = lines.index(heading)
    fenced, end = False, len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("```"):
            fenced = not fenced
        elif not fenced and re.match(r"#{1,%d} " % level, lines[i]):
            end = i
            break
    return "\n".join(lines[start:end])


def envelope(text):
    """The fenced block of the compact envelope."""
    (block,) = [b for b in section(text, "### Where the report goes").split("```")[1::2] if "Verdict:" in b]
    return block


class Text(unittest.TestCase):
    def setUp(self):
        self.text = read("agents/reviewer.md")
        self.slow = section(self.text, "## Slow test files")

    def assert_says(self, text, *sentences):
        text = flat(text)
        for sentence in sentences:
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, text)


class FirstReview(Text):
    """M43-AC1"""

    def test_slow_means_what_list_marks(self):
        self.assert_says(
            self.slow,
            "A test file is slow when `list` marks it `slow`.",
            "Run `list` before your first test.",
            "`<command>` runs that one test file, whole, never a part of it",
            "Where `list` shows a command that runs the whole file, use exactly that command",
            "Where `list` shows no command for a file, write one that runs that whole file.",
            "It runs without a shell, from the project root. If it needs a shell (`VAR=1 ...`, "
            "`cd web && ...`), write it as `bash -c '<the whole command>'`",
            "to `cd`, since a command with `cd` is never reused.",
            "Files `list` marks `quick`, builds and type checks run as today, directly.",
            "If `list` fails, treat every file as having no recorded time.",
            "Before each slow test, ask `check`. Only an answer starting `reuse:` allows reuse. Anything "
            "else, an error or no answer included, means run it through `run` as the reviewer.")

    def test_whole_run_leaves_out_only_reused_files(self):
        self.assert_says(
            self.slow,
            "Run `list`, then `check` each slow file. Leave out only the files answered `reuse`. Run each "
            "other slow file through `run` as the reviewer.",
            "Run every other test file, quick or with no recorded time, as the whole-suite run always has, "
            "with every slow file excluded by name (each is either reused or run on its own).",
            "If the runner cannot leave a file out, run the whole suite, slow files included, and list no "
            "reused pass for it.")

    def test_the_whole_suite_paragraph_points_here(self):
        self.assert_says(
            section(self.text, "## Review boundary"),
            "**Run the project's whole test suite once, on the first review of a milestone.**",
            'A slow test file with a matching saved pass is left out of the non-browser run, as "Slow test '
            'files" below says; every other test file still runs.',
            'A slow test file they run follows "Slow test files" below.')


class OtherRuns(Text):
    """M43-AC2"""

    def test_later_cycles_and_page_rule_reuse_the_same_way(self):
        self.assert_says(
            self.slow,
            "This applies to every test file you select, browser test files included, also one a rule above "
            "says always runs and one that failed last cycle, unless a paragraph below says otherwise.",
            "**Second and later cycles, and browser tests chosen by the page rule,** reuse the same way: "
            "`check` every slow file selected, leave out only those answered `reuse`, and run the others "
            "through `run` as the reviewer.",
            "Outside the whole run, a selected file with no recorded time goes through `run` as the "
            "reviewer.")

    def test_full_browser_suite_is_never_shortened(self):
        self.assert_says(
            self.slow,
            "**The full browser suite on the owner's `Full suite:` line always runs in full, whatever passes "
            "are saved:** no `check`, nothing left out, and no browser pass listed as reused in that review.")
        self.assert_says(section(self.text, "## Review boundary"),
                         "It always runs in full: no saved pass shortens it.")


class Report(Text):
    """M43-AC3"""

    def test_envelope_carries_the_field(self):
        block = envelope(self.text)
        self.assertEqual(re.findall(r"^([A-Z][A-Za-z-]*(?: [A-Z][a-z]+)?):", block, re.M),
                         ["Verdict", "Report", "Per-Criterion", "Reused Passes", "Findings", "Scope", "Result"])
        self.assertIn("\nReused Passes:\n%s\n(NONE if none)\nFindings:" % LINE, block)
        self.assertIn(LINE, read("agents/verifier.md"))

    def test_report_and_pass_envelope_carry_it(self):
        where = section(self.text, "### Where the report goes")
        self.assert_says(
            where,
            "write the complete table and findings yourself, with the `Reused Passes:` list,",
            "On `PASS`, write no report. Return the same envelope with `Report: NONE`, zero blocking "
            "findings and `Result: PASS`.",
            "The envelope carries `Reused Passes:` on `PASS` too, since no report does.")

    def test_listed_apart_and_never_as_run(self):
        self.assert_says(
            self.slow,
            "List each reused pass under `Reused Passes:`, copying what `check` printed after `reuse: `.",
            "It is never a test you ran or a fresh run: do not describe it as either or list it among the "
            "tests you ran.",
            "Append each to the partial file as it is answered; on a retry, ask `check` again rather than "
            "trusting that row.")
        self.assert_says(section(self.text, "## Evidence-based acceptance review"),
                         "Test Evidence may name a reused pass, marked as reused.")

    def test_files_the_reviewer_may_write(self):
        self.assert_says(
            section(self.text, "### Persisting as you go"),
            "Besides these two, the only files you may create are the validation log and those under "
            "`.harness/evidence/slow-tests/` (`slow-tests.py` writes its own there, and so does the test "
            "runner's report).")

    def test_interrupted_review_may_leave_slow_test_files(self):
        skill = flat(read("skills/implement/SKILL.md"))
        self.assertIn("nothing changed outside the four artifacts a review may leave: "
                      "`<report path>.partial.md`, the report path itself, "
                      "`.harness/evidence/<milestone>-review.log`, and files under "
                      "`.harness/evidence/slow-tests/`.", skill)


class Timing(Text):
    """M43-AC5, text part"""

    def test_a_run_of_many_files_is_timed(self):
        self.assert_says(
            self.slow,
            "When the runner can write a JUnit XML report, delete any earlier `%s`, have the run write a "
            "new one there" % REPORT,
            "nowhere outside `.harness/`, where it would change the code",
            "and after the run passes call `times` with it.",
            "`times` saves no reusable pass.",
            "A runner that cannot write one leaves those files untimed, which is fine.",
            "`<folder>` is where the report's names start from, `.` for the root.")


def commands(name):
    """action -> the command line as written in the agent file."""
    found = {}
    for line in section(read(name), "## Slow test files").splitlines():
        if line.startswith(PREFIX):
            action = line.split()[2]
            assert action not in found, (name, action)
            found[action] = line
    return found


class CommandsAsWritten(unittest.TestCase):
    """M43-AC4"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.proj = Path(tmp.name).resolve() / "proj"
        self.ran = Path(tmp.name).resolve() / "ran"  # outside the project: leaves the code unchanged
        self.proj.mkdir()
        self.git("init", "-q", "-b", "main")
        (self.proj / ".gitignore").write_text("__pycache__/\n")
        (self.proj / "app.py").write_text("VALUE = 1\n")
        (self.proj / "slow_test.py").write_text("import app\nassert app.VALUE\n")
        for name in ("quick_a_test.py", "quick_b_test.py"):
            (self.proj / name).write_text("print('ran %s')\n" % name)
        self.git("add", "-A")
        self.git("-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-q", "-m", "c")
        spec = importlib.util.spec_from_file_location("slow_tests", SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.reviewer = commands("agents/reviewer.md")
        self.command = [sys.executable, "slow_test.py"]
        self.report = REPORT.replace("<milestone>", "M7")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.proj, capture_output=True, check=True)

    def argv(self, line, test_file="slow_test.py"):
        for placeholder, value in (("${CLAUDE_PLUGIN_ROOT}", str(ROOT)), ("<test file>", test_file),
                                   ("<milestone>", "M7"), ("<command>", shlex.join(self.command)),
                                   ("<report>", self.report), ("<folder>", ".")):
            line = line.replace(placeholder, value)
        self.assertNotRegex(line, r"[<>$]")
        argv = shlex.split(line)
        self.assertEqual(argv[:2], ["python3", str(SCRIPT)])
        return argv[2:]

    def cli(self, line):
        result = subprocess.run([sys.executable, str(SCRIPT), *self.argv(line)], cwd=self.proj,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def run_slow(self, line):
        times = iter([100.0, 175.0])
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", write_through=True)
        old = os.getcwd()
        os.chdir(self.proj)
        try:
            with mock.patch.object(self.mod, "clock", lambda: next(times)), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                status = self.mod.main(self.argv(line))
        finally:
            os.chdir(old)
        self.assertEqual(status, 0, out.buffer.getvalue())

    def whole_run(self):
        """The reviewer's whole run: every test file except those answered `reuse`."""
        slow = [row.split()[2] for row in self.cli(self.reviewer["list"]).splitlines()
                if row.startswith("slow ")]
        left_out = [f for f in slow if self.cli(self.reviewer["check"]).startswith("reuse: ")]
        for path in sorted(self.proj.glob("*_test.py")):
            if path.name not in left_out:
                done = subprocess.run([sys.executable, path.name], cwd=self.proj, capture_output=True,
                                      text=True, check=True)
                with self.ran.open("a") as log:
                    log.write(path.name + ": " + done.stdout.strip() + "\n")
        return left_out

    def expected(self, role):
        (saved,) = (self.proj / ".harness/evidence/slow-tests").glob("*.pass.json")
        answer = self.cli(self.reviewer["check"])
        found = re.fullmatch(
            r"reuse: slow_test\.py passed: %s; exit status 0; log (\S+); finished (\S+) by the %s"
            % (re.escape(shlex.join(self.command)), role), answer)
        self.assertTrue(found, answer)
        self.assertTrue((self.proj / found.group(1)).is_file())
        self.assertTrue(saved.is_file())

    def test_the_four_commands(self):
        self.assertEqual(sorted(self.reviewer), ["check", "list", "run", "times"])
        self.assertIn("--role reviewer -- <command>", self.reviewer["run"])

    def test_verifier_pass_is_reused_and_quick_files_run(self):
        self.run_slow(commands("agents/verifier.md")["run"])
        self.assertRegex(self.cli(self.reviewer["list"]), r"^slow 75\.0s slow_test\.py ")
        self.expected("verifier")

        self.assertEqual(self.whole_run(), ["slow_test.py"])
        self.assertEqual(self.ran.read_text(), "quick_a_test.py: ran quick_a_test.py\n"
                                               "quick_b_test.py: ran quick_b_test.py\n")

        (self.proj / "app.py").write_text("VALUE = 2\n")
        self.assertTrue(self.cli(self.reviewer["check"]).startswith("run: "))
        self.run_slow(self.reviewer["run"])
        self.expected("reviewer")

    def test_times_records_a_slow_file_and_no_pass(self):
        report = self.proj / self.report
        report.parent.mkdir(parents=True)
        report.write_text('<testsuites><testsuite name="s" tests="2" failures="0" errors="0">'
                          '<testcase name="a" file="quick_a_test.py" time="60"/>'
                          '<testcase name="b" file="quick_b_test.py" time="1"/>'
                          '</testsuite></testsuites>')
        self.assertEqual(self.cli(self.reviewer["times"]), "slow-tests: times recorded for 2 test files")
        rows = self.cli(self.reviewer["list"]).splitlines()
        self.assertEqual(sorted(rows), ["quick 1.0s quick_b_test.py", "slow 60.0s quick_a_test.py"])
        self.assertEqual(list(report.parent.glob("*.pass.json")), [])


if __name__ == "__main__":
    unittest.main()
