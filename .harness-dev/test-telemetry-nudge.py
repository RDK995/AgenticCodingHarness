#!/usr/bin/env python3
"""Tests for scripts/telemetry-nudge.py (M39) and the DONE step of skills/implement/SKILL.md.

Run: python3 .harness-dev/test-telemetry-nudge.py
Every test runs against a temporary HOME.
"""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
SCRIPT = ROOT / "scripts" / "telemetry-nudge.py"
SKILL = ROOT / "skills" / "implement" / "SKILL.md"
CONFIG = {"enabled": True, "host": "http://127.0.0.1:3000", "public_key": "pk", "secret_key": "sk"}
# Noon local time, so that hours either side stay on the same calendar day.
NOON = datetime(2026, 6, 10, 12, 0).astimezone()


def stamp(moment):
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_script():
    spec = importlib.util.spec_from_file_location("telemetry_nudge", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.top = Path(self.tmp.name).resolve()
        self.home = self.top / "home"
        self.home.mkdir()
        saved = os.environ.get("HOME")
        self.addCleanup(os.environ.__setitem__, "HOME", saved)
        os.environ["HOME"] = str(self.home)
        self.addCleanup(os.chdir, os.getcwd())
        self.folder = self.home / ".config" / "harness" / "telemetry"
        self.state_file = self.folder / "state.json"

    def configure(self, **changes):
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "config.json").write_text(json.dumps(dict(CONFIG, **changes)))

    def set_state(self, **state):
        self.folder.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(json.dumps(state))

    def state(self):
        return json.loads(self.state_file.read_text())

    def project(self, name, *done, **others):
        path = self.top / name
        (path / ".harness").mkdir(parents=True, exist_ok=True)
        milestones = {m: {"status": "DONE"} for m in done}
        milestones.update({m: {"status": s} for m, s in others.items()})
        (path / ".harness" / "state.json").write_text(json.dumps({"milestones": milestones}))
        return path

    def start(self, project, milestone):
        return subprocess.Popen([sys.executable, str(SCRIPT), milestone], cwd=str(project),
                                env={"HOME": str(self.home)}, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, universal_newlines=True)

    def run_nudge(self, project, milestone):
        process = self.start(project, milestone)
        out, err = process.communicate(timeout=60)
        self.assertEqual((process.returncode, err), (0, ""))
        return out

    def call(self, project, milestone, now):
        os.chdir(str(project))
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(load_script().main([milestone], now=now), 0)
        self.assertEqual(err.getvalue(), "")
        return out.getvalue()

    def finish(self, count, run):
        """`count` milestones spread over three projects; the output of each."""
        outputs = []
        for number in range(1, count + 1):
            name = "p%d" % (number % 3)
            done = ["M%d" % n for n in range(1, number + 1)]
            outputs.append(run(self.project(name, *done), "M%d" % number))
        return outputs

    def assert_line(self, out, *parts):
        self.assertEqual(out.count("\n"), 1, repr(out))
        for part in ("/harness:review-runs",) + parts:
            self.assertIn(part, out)


class Due(Base):
    def setUp(self):
        super().setUp()
        self.configure()

    def test_tenth_milestone_since_the_review_prints_the_line(self):
        self.set_state(last_review=stamp(datetime.now(timezone.utc) - timedelta(days=6)))
        outputs = self.finish(10, self.run_nudge)
        self.assertEqual(outputs[:9], [""] * 9)
        self.assert_line(outputs[9], "10 milestones", "since the last review")

    def test_seven_days_with_one_milestone(self):
        now = datetime.now(timezone.utc)
        self.set_state(last_review=stamp(now - timedelta(days=7, hours=-1)))
        self.assertEqual(self.run_nudge(self.project("a", "M1"), "M1"), "")
        self.set_state(last_review=stamp(now - timedelta(days=7, hours=1)))
        self.assert_line(self.run_nudge(self.project("a", "M1"), "M1"), "7 days", "since the last review")

    def test_milestones_from_before_the_review_do_not_count_and_a_review_resets(self):
        self.set_state(last_review=stamp(NOON - timedelta(days=1)))
        self.finish(9, lambda p, m: self.call(p, m, NOON))
        self.set_state(**dict(self.state(), last_review=stamp(NOON + timedelta(hours=1))))
        later = NOON + timedelta(days=1)
        self.assertEqual(self.call(self.project("b", "M1"), "M1", later), "")
        self.assertEqual([e["project"] for e in self.state()["nudge_done"]], [str(self.top / "b")])

    def test_never_reviewed_first_and_tenth(self):
        outputs = self.finish(10, self.run_nudge)
        self.assertEqual(outputs[:9], [""] * 9)
        self.assert_line(outputs[9], "10 milestones", "never")
        self.assertNotIn("since the last review", outputs[9])

    def test_never_reviewed_seven_days_after_the_first(self):
        for last_review in ({}, {"last_review": "not a time"}):
            self.set_state(**last_review)
            self.assertEqual(self.call(self.project("a", "M1", "M2", "M3"), "M1", NOON), "")
            almost = NOON + timedelta(days=7, hours=-1)
            self.assertEqual(self.call(self.top / "a", "M2", almost), "")
            out = self.call(self.top / "a", "M3", NOON + timedelta(days=7))
            self.assert_line(out, "7 days", "never")
            self.assertNotIn("since the last review", out)

    def test_same_milestone_counts_once_and_another_checkout_counts_again(self):
        one, two = self.project("one", "M1"), self.project("two", "M1")
        for project in (one, one, two):
            self.run_nudge(project, "M1")
        self.assertEqual([(e["project"], e["milestone"]) for e in self.state()["nudge_done"]],
                         [(str(one), "M1"), (str(two), "M1")])

    def test_once_a_day(self):
        self.set_state(last_review=stamp(NOON - timedelta(days=8)))
        a = self.project("a", "M1", "M2")
        b = self.project("b", "M1")
        self.assert_line(self.call(a, "M1", NOON), "8 days")
        self.assertEqual(self.call(b, "M1", NOON + timedelta(hours=2)), "")
        self.assertEqual(len(self.state()["nudge_done"]), 2)
        self.assert_line(self.call(a, "M2", NOON + timedelta(days=1)), "9 days")

    def test_other_state_keys_are_kept(self):
        kept = {"last_review": stamp(NOON - timedelta(days=8)), "reviewed_to": "x", "dropped": 3,
                "sending": "on"}
        self.set_state(**kept)
        self.assert_line(self.call(self.project("a", "M1"), "M1", NOON))
        state = self.state()
        self.assertEqual({key: state[key] for key in kept}, kept)

    def test_two_processes_at_once_print_one_line(self):
        for attempt in range(10):
            self.set_state(last_review=stamp(datetime.now(timezone.utc) - timedelta(days=8)))
            projects = [self.project(name, "M%d" % attempt) for name in ("a", "b")]
            processes = [self.start(p, "M%d" % attempt) for p in projects]
            results = [p.communicate(timeout=60) for p in processes]
            self.assertEqual([err for _, err in results], ["", ""])
            self.assertEqual(sum(out.count("\n") for out, _ in results), 1, results)
            self.assertEqual(len(self.state()["nudge_done"]), 2)


class Silent(Base):
    OLD = {"last_review": "2020-01-01T00:00:00Z"}

    def assert_silent_and_unwritten(self, project, milestone="M1"):
        before = self.state_file.read_bytes() if self.state_file.exists() else None
        self.assertEqual(self.run_nudge(project, milestone), "")
        self.assertEqual(self.state_file.read_bytes() if self.state_file.exists() else None, before)

    def test_no_config_creates_nothing(self):
        self.assert_silent_and_unwritten(self.project("a", "M1"))
        self.assertFalse((self.home / ".config").exists())

    def test_off_and_not_local(self):
        for changes, state in (({"enabled": False}, self.OLD),
                               ({}, dict(self.OLD, sending="off")),
                               ({"host": "http://example.com"}, self.OLD)):
            self.configure(**changes)
            self.set_state(**state)
            self.assert_silent_and_unwritten(self.project("a", "M1"))

    def test_milestone_not_done(self):
        self.configure()
        self.set_state(**self.OLD)
        project = self.project("a", "M2", M1="REVIEW")
        self.assert_silent_and_unwritten(project, "M1")
        self.assert_silent_and_unwritten(project, "M9")
        (project / ".harness" / "state.json").write_text("{")
        self.assert_silent_and_unwritten(project, "M2")
        self.assert_silent_and_unwritten(self.top, "M2")

    def test_broken_state_is_left_alone(self):
        self.configure()
        for text in ("{", "[1]"):
            self.state_file.write_text(text)
            self.assert_silent_and_unwritten(self.project("a", "M1"))

    def test_odd_entries_are_ignored(self):
        self.configure()
        for value in (5, [1, {"at": 2}, {"at": "2026-01-01T00:00:00Z", "project": []}]):
            self.set_state(nudge_done=value)
            self.assertEqual(self.run_nudge(self.project("a", "M1"), "M1"), "")
            self.assertEqual(len(self.state()["nudge_done"]), 1)

    def test_failed_save_prints_nothing(self):
        self.configure()
        self.set_state(**self.OLD)
        (self.folder / "state.json.tmp").mkdir()
        self.assert_silent_and_unwritten(self.project("a", "M1"))

    def test_no_argument(self):
        self.configure()
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=str(self.top), env={"HOME": str(self.home)},
                                capture_output=True, text=True, timeout=60)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))


class DoneStep(unittest.TestCase):
    def section(self, heading):
        text = SKILL.read_text().split("\n## %s\n" % heading, 1)[1].split("\n## ", 1)[0]
        return " ".join(text.split())

    def test_finalising_runs_the_nudge_after_the_commit_and_before_stopping(self):
        text = self.section("Finalising a passing milestone")
        command = "python3 ${CLAUDE_PLUGIN_ROOT}/scripts/telemetry-nudge.py M<n>"
        commit = text.index("Close the milestone branch")
        nudge = text.index(command)
        stop = text.index("Stop this invocation")
        self.assertTrue(commit < nudge < stop, text)
        step = text[commit:stop]
        for part in ("From the project root", "closing message includes that line word for word on its own line",
                     "before any result line", "If it prints nothing, do not mention it",
                     "Never run what the line suggests"):
            self.assertIn(part, step)

    def test_hand_back_report_includes_the_line(self):
        text = self.section("Closing the milestone branch")
        report = text[text.index("Report the branch name when you hand back"):]
        self.assertIn("line the nudge step printed", report)


if __name__ == "__main__":
    unittest.main()
