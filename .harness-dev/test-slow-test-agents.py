#!/usr/bin/env python3
"""Tests for the slow-test rules in the worker, verifier and orchestrator (M42).
Run: python3 .harness-dev/test-slow-test-agents.py

AC1-AC3 read the agent text. AC4 takes the slow-tests.py commands out of that text
and runs them in a temporary git project; `run` is called in-process with the
script's elapsed clock patched, so no test sleeps.
"""
import contextlib
import importlib.util
import io
import json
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
sys.dont_write_bytecode = True


def read(name):
    return (ROOT / "agents" / name).read_text()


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


def contract(text):
    """The fenced block of the return contract."""
    return section(text, "## Return contract").split("```")[1]


def fields(block):
    return re.findall(r"^([A-Z][A-Za-z' ]+):$", block, re.M)


class Text(unittest.TestCase):
    def assert_says(self, text, *sentences):
        text = flat(text)
        for sentence in sentences:
            with self.subTest(sentence=sentence):
                self.assertIn(sentence, text)


SHARED = (
    "A test file is slow when `list` marks it `slow`. This applies to every test file you selected, "
    "browser test files included, also one the rules above say always runs.",
    "Run `list` before your first test.",
    "`<command>` runs that one test file, whole, never a part of it",
    "Where `list` shows a command that runs the whole file, use exactly that command",
    "A command covering several test files must not sweep in a slow one: leave the slow file out, "
    "or name the other files.",
    "Files `list` marks `quick`, builds and type checks run as today, directly.",
    "If `list` fails, treat every file as having no recorded time.",
    "It runs without a shell, from the project root. If it needs a shell (`VAR=1 ...`, `cd web && ...`), "
    "write it as `bash -c '<the whole command>'`; prefer the tool's own folder option (`npm --prefix web ...`) "
    "to `cd`, since a command with `cd` is never reused.",
)


class Worker(Text):
    """M42-AC1"""

    def setUp(self):
        self.text = read("worker.md")
        self.slow = section(self.text, "## Slow test files")

    def test_looks_up_slow_files_and_runs_the_quick_ones(self):
        self.assert_says(self.slow, "slow-tests.py list", *SHARED)
        self.assert_says(self.text, "Run the requested focused validation:",
                         'Slow test files follow "Slow test files" below.')

    def test_slow_file_only_to_prove_the_fix(self):
        self.assert_says(
            self.slow,
            "Run a slow file only when needed to prove the fix (for example, it is the test that failed "
            "in the previous attempt, or no quick test exercises the change), and then through `run` as "
            "the worker.")

    def test_file_with_no_time_runs_as_the_worker(self):
        self.assert_says(self.slow, "A file with no recorded time runs as normal, through `run` as the "
                                    "worker, which times it.")

    def test_names_what_it_left(self):
        self.assert_says(
            self.slow,
            "Name every slow file you selected and did not run under `Slow Tests Left For The Verifier:`, "
            "one per line.",
            "Leaving a named slow test does not stop `Result: PASS`.")
        block = contract(self.text)
        names = fields(block)
        self.assertEqual(names[names.index("Tests Run") + 1], "Slow Tests Left For The Verifier")
        self.assertIn("Slow Tests Left For The Verifier:\n- <test file> | NONE\n", block)


class Verifier(Text):
    """M42-AC2"""

    def setUp(self):
        self.text = read("verifier.md")
        self.slow = section(self.text, "## Slow test files")

    def test_covers_what_the_worker_left(self):
        self.assert_says(self.text,
                         "Also run every test the worker named under `Slow Tests Left For The Verifier`.",
                         'Slow test files follow "Slow test files" below.',
                         "Tests Run, Slow Tests Left For The Verifier and Result>")
        self.assert_says(self.slow, *SHARED)

    def test_check_first_and_only_reuse_reuses(self):
        self.assert_says(
            self.slow,
            "Before each slow test, ask `check`. Only an answer starting `reuse:` allows reuse. Anything "
            "else, an error or no answer included, means run it through `run` as the verifier.",
            "A file with no recorded time goes straight to `run` as the verifier.")

    def test_reused_passes_are_listed_apart(self):
        self.assert_says(
            self.slow,
            "List each reused pass under `Reused Passes:`, copying what `check` printed after `reuse: `.",
            "It is never a test you ran: do not describe it as one or list it under `Command`.",
            "When every required test was reused, `Command` is the `check` command(s) you ran, with their "
            "exit status.")
        block = contract(self.text)
        names = fields(block)
        self.assertEqual(names[names.index("Validation Artifact") + 1], "Reused Passes")
        self.assertIn("Reused Passes:\n- <test file> passed: <command>; exit status 0; log <path>; "
                      "finished <time> by the <role>\n(NONE if none)\n", block)

    def test_only_reused_passes_are_reported_without_running(self):
        self.assert_says(
            section(self.text, "## Rules"),
            "**Never report a result for a command you did not run.**",
            "The one exception is a pass listed under `Reused Passes:`.")
        self.assertEqual(flat(self.text).count("exception is"), 1)
        description = re.search(r"^description: (.*)$", self.text, re.M).group(1)
        self.assertIn("never reports a result for a command it did not run itself, except a saved "
                      "slow-test pass listed under Reused Passes.", description)

    def test_other_statements_stay_true(self):
        self.assert_says(
            self.text,
            "just now* (for a slow test, a pass listed under `Reused Passes:` on this same code also counts).",
            "this evidence artifact is the only file you may write (`slow-tests.py` writes its own under "
            "`.harness/evidence/slow-tests/`)",
            "A test under `Reused Passes:` may be named, marked as reused.",
            "`PASS` requires all of: each required test either ran and exited zero or is listed under "
            "`Reused Passes:`,")


class Orchestrator(Text):
    """M42-AC3"""

    def setUp(self):
        self.text = read("orchestrator.md")
        self.verify = section(self.text, "### Verifying a task result")

    def test_accepts_a_complete_reused_pass(self):
        self.assert_says(
            self.verify,
            "Does `Command` include the packet's `Tests` (or `Reused Passes:`, for a slow one)?",
            "A pass under `Reused Passes:` is evidence for the packet's `Tests` only with all of: test "
            "file, command, exit status, log, time finished, who ran it. One missing any of those does "
            "not count.")

    def test_a_named_left_test_is_not_a_failure(self):
        self.assert_says(self.verify, "A slow test the worker left and named under `Slow Tests Left For "
                                      "The Verifier:` is not a failed attempt.")

    def test_implementation_loop_agrees(self):
        self.assert_says(section(self.text, "## Implementation loop"),
                         "the worker and the verifier each run it (a slow one as their own instructions say).")

    def test_line_cap(self):
        self.assertLessEqual(len(self.text.splitlines()), 720)


def commands(name):
    """action (list, check, run) -> the command line as written in the agent file."""
    found = {}
    for line in section(read(name), "## Slow test files").splitlines():
        if line.startswith("python3 ${CLAUDE_PLUGIN_ROOT}/scripts/slow-tests.py "):
            action = line.split()[2]
            assert action not in found, (name, action)
            found[action] = line
    return found


class CommandsAsWritten(unittest.TestCase):
    """M42-AC4"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.proj = Path(tmp.name).resolve()
        self.git("init", "-q", "-b", "main")
        (self.proj / ".gitignore").write_text("__pycache__/\n")
        (self.proj / "app.py").write_text("VALUE = 1\n")
        (self.proj / "slow_test.py").write_text("import app\nassert app.VALUE\n")
        self.git("add", "-A")
        self.git("-c", "user.name=T", "-c", "user.email=t@example.com", "commit", "-q", "-m", "c")
        spec = importlib.util.spec_from_file_location("slow_tests", SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.command = [sys.executable, "slow_test.py"]

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.proj, capture_output=True, check=True)

    def argv(self, line):
        for placeholder, value in (("${CLAUDE_PLUGIN_ROOT}", str(ROOT)), ("<test file>", "slow_test.py"),
                                   ("<milestone>", "M7"), ("<command>", shlex.join(self.command))):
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

    def test_bash_form_without_cd_runs_and_its_pass_is_reused(self):
        self.command = ["bash", "-c", "V=1 " + shlex.quote(sys.executable) + " slow_test.py"]
        verifier = commands("verifier.md")

        self.run_slow(verifier["run"])
        self.assertTrue(self.cli(verifier["check"]).startswith("reuse: "))

    def test_bash_form_with_cd_runs_and_is_never_reused(self):
        # Deliberate, not a gap: a command with `cd` is never reused, because a changed folder
        # makes the named paths unknowable (M41). The agent text steers away from `cd` for this.
        self.command = ["bash", "-c", "cd . && " + shlex.quote(sys.executable) + " slow_test.py"]
        verifier = commands("verifier.md")

        self.run_slow(verifier["run"])
        self.assertTrue(self.cli(verifier["check"]).startswith("run: "))

    def test_worker_then_verifier_then_second_verifier(self):
        worker, verifier = commands("worker.md"), commands("verifier.md")
        self.assertEqual(sorted(worker), ["list", "run"])
        self.assertEqual(sorted(verifier), ["check", "list", "run"])

        self.run_slow(worker["run"])
        for line in (worker["list"], verifier["list"]):
            self.assertTrue(self.cli(line).startswith("slow 75.0s slow_test.py "))
        self.assertTrue(self.cli(verifier["check"]).startswith("run: "))

        self.run_slow(verifier["run"])
        answer = self.cli(verifier["check"])
        self.assertTrue(answer.startswith("reuse: "), answer)
        (saved,) = (self.proj / ".harness/evidence/slow-tests").glob("*.pass.json")
        record = json.loads(saved.read_text())
        self.assertEqual((record["role"], record["exit_status"], record["test_file"], record["command"]),
                         ("verifier", 0, "slow_test.py", self.command))
        self.assertTrue((self.proj / record["log"]).is_file())
        self.assertEqual(answer, "reuse: slow_test.py passed: %s; exit status 0; log %s; finished %s by "
                         "the verifier" % (shlex.join(self.command), record["log"], record["finished"]))

        (self.proj / "app.py").write_text("VALUE = 2\n")
        self.assertTrue(self.cli(verifier["check"]).startswith("run: "))


if __name__ == "__main__":
    unittest.main()
