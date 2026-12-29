#!/usr/bin/env python3
"""Tests for the run review's comparison with the previous report (M37).

Run: python3 .harness-dev/test-review-compare.py
Uses the fixtures of test-review-runs.py: a temporary HOME and the fake Langfuse.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("test_review_runs",
                                               str(Path(__file__).resolve().parent / "test-review-runs.py"))
runs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runs)

BEFORE = ("--from", "2026-03-01", "--to", "2026-03-10")
AFTER = ("--from", "2026-03-11", "--to", "2026-03-20")
EMPTY = ("--from", "2026-01-01", "--to", "2026-01-02")
COMPARED = "## Compared with the previous report"
CHANGES = "## Harness changes since the previous report"
UNTIED = "Not tied to a requirements batch"
NO_HISTORY = "No change history is available."
LINE = re.compile(r"(?m)^<!-- review-runs: figures (.*) -->$")


def problems(w, session, day, checkout, project, verifier, cycles, blocked, continuations, retries,
             escalations, tools, guards):
    """That many of each problem in one session of milestone M1; `blocked` lists the blocked sessions."""
    for _ in range(verifier):
        w.event(session, day, "verifier-result", result="FAIL")
    for cycle in range(2, 2 + cycles):
        w.event(session, day, "review-verdict", milestone="M1", review_cycle=cycle, verdict="CHANGES_REQUIRED")
    for where, milestone in blocked:
        w.event(where, day, "status-change", milestone=milestone, new_status="BLOCKED")
    for number in range(continuations):
        span = w.agent(session, "%s-a%d" % (session, number), day, project=project, checkout=checkout,
                       milestone="M1", task_id="T1")
        w.call(session, day, 0.0, parent=span, text="Result: CONTINUE")
    for name, times in (("retry", retries), ("escalation", escalations)):
        for _ in range(times):
            w.event(session, day, name, task="M1-T9")
    for _ in range(tools):
        w.tool(session, day, "Bash", True)
    for _ in range(guards):
        w.event(session, day, "guard-block", guard="loop-git")


def two_projects():
    """beta, 2026-03-05: milestones M1 and M2. alpha, 2026-03-15: milestones M1 to M4."""
    w = runs.World()
    # beta: M1 3.00, M2 1.00, no milestone 0.50: spend 4.50, average (3 + 1) / 2 = 2.00
    for session, milestone, cost in (("p1", "M1", 3.00), ("p2", "M2", 1.00)):
        w.session(session, 5, project="beta", checkout="login", milestone=milestone, harness_version="aaa111")
        w.call(session, 5, cost)
    w.session("p3", 5, project="beta", checkout="login", harness_version="aaa111")
    w.call("p3", 5, 0.50)
    problems(w, "p1", 5, "login", "beta", verifier=1, cycles=2, blocked=[("p1", "M1")], continuations=1,
             retries=3, escalations=4, tools=5, guards=6)
    w.event("p1", 5, "usage-limit-wait")
    # alpha: M1 5.00, M2 3.00, M3 2.00, M4 unpriced, no milestone 2.00:
    #   spend 12.00, average (5 + 3 + 2) / 3 = 3.33 with 1 left out
    for session, milestone, cost, version in (("q1", "M1", 5.00, "bbb222"), ("q2", "M2", 3.00, "bbb222-dirty"),
                                              ("q3", "M3", 2.00, "bbb222")):
        w.session(session, 15, milestone=milestone, harness_version=version)
        w.call(session, 15, cost)
    w.session("q4", 15, milestone="M4")
    w.call("q4", 15, 0.0, unpriced=True)
    w.session("q5", 15)
    w.call("q5", 15, 2.00)
    problems(w, "q1", 15, "main", "alpha", verifier=3, cycles=1, blocked=[("q1", "M1"), ("q2", "M2")],
             continuations=2, retries=6, escalations=8, tools=10, guards=1)
    for session in ("q1", "q2", "q3"):
        w.event(session, 15, "usage-limit-wait")
    return w


def figures(**changes):
    record = {"format": 1, "period": ["a", "b"], "narrowed": "", "versions": ["v1"],
              "milestones": 2, "spend": 7.0, "cost_per_milestone": 3.5, "left_out": 0,
              "problems": {title: 1 for title in runs.KINDS}}
    record.update(changes)
    return record


def old_report(record):
    return "# Run review old\n\n<!-- review-runs: figures %s -->\n\ntext\n" % json.dumps(record)


class Compare(runs.Base):
    part = runs.Figures.part
    table = runs.Figures.table

    def place(self, name, content):
        self.reviews.mkdir(exist_ok=True)
        (self.reviews / name).write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))

    def previous_line(self, text):
        line, = [l for l in self.part(text, "## Period and coverage").splitlines()
                 if l.startswith("- Previous report:")]
        return line[len("- Previous report: "):]

    def record(self, text):
        lines = text.split("\n")
        self.assertEqual((lines[1], lines[3]), ("", ""))
        found = LINE.findall(text)
        self.assertEqual(len(found), 1)
        self.assertEqual(lines[2], "<!-- review-runs: figures %s -->" % found[0])
        for unsafe in ("<", ">", "--"):
            self.assertNotIn(unsafe, found[0])
        return json.loads(found[0])

    def versions(self, text):
        block = self.part(text, "## Period and coverage").split("- Harness versions covered:\n", 1)[1]
        return [l[4:] for l in re.match(r"(  - .*\n)*", block).group(0).splitlines()]


class Comparison(Compare):
    def test_figures_side_by_side_with_the_previous_report_of_another_project(self):
        self.deliver(*two_projects().events)
        first = self.report("--project", "beta", *BEFORE, cwd=self.worktree)
        self.assertEqual(self.previous_line(first), "none; this is the first review")
        self.assertNotIn(COMPARED, first)
        text = self.report("--project", "alpha", *AFTER, cwd=self.checkout)
        name = self.today() + ".md"
        self.assertEqual(self.previous_line(text), name)
        headings = re.findall(r"(?m)^## (.*)$", text)
        self.assertEqual(headings[headings.index("Recurring problems"):][:4],
                         ["Recurring problems", "Compared with the previous report", CHANGES[3:], "Most expensive"])
        section = self.part(text, COMPARED)
        self.assertIn(name, section)
        self.assertIn("2026-03-01 00:00 +0000 to 2026-03-11 00:00 +0000", section)
        self.assertIn("2026-03-11 00:00 +0000 to 2026-03-21 00:00 +0000", section)
        for narrowed in ("project beta; from 2026-03-01; to 2026-03-10",
                         "project alpha; from 2026-03-11; to 2026-03-20"):
            self.assertIn(narrowed, section)
        self.assertIn("total", section)
        self.assertIn("inside a milestone or not", section)
        self.assertIn("\n| Figure | Previous | This report |\n", section)
        # beta has 2 milestones and alpha has 4, so every rate is the raw count divided by 2 or by 4
        self.assertEqual(self.table(text, COMPARED), [
            ("Milestones", "2", "4"),
            ("Spend", "$4.50", "$12.00"),
            ("Cost per milestone", "$2.00", "$3.33 (1 milestone with only unpriced calls left out)"),
            ("Verifier failures per milestone", "0.50", "0.75"),
            ("Review cycles beyond the first per milestone", "1.00", "0.25"),
            ("BLOCKED milestones per milestone", "0.50", "0.50"),
            ("Continuations per milestone", "0.50", "0.50"),
            ("Worker retries per milestone", "1.50", "1.50"),
            ("Escalations per milestone", "2.00", "2.00"),
            ("Tool errors per milestone", "2.50", "2.50"),
            ("Guard blocks per milestone", "3.00", "0.25"),
            ("Usage-limit stops per milestone", "0.50", "0.75")])

        record = self.record(text)
        self.assertEqual(record, {
            "format": 1, "narrowed": "project alpha; from 2026-03-11; to 2026-03-20",
            "period": ["2026-03-11 00:00 +0000", "2026-03-21 00:00 +0000"],
            "versions": ["bbb222", "bbb222-dirty"], "milestones": 4, "spend": 12.0,
            "cost_per_milestone": 10.0 / 3, "left_out": 1,
            "problems": dict(zip(runs.KINDS, (3, 1, 2, 2, 6, 8, 10, 1, 3)))})
        self.assertIn("Average per milestone: $3.33 (1 milestone with only unpriced calls left out)", text)
        self.assertEqual(self.versions(first), ["aaa111: 3 sessions"])
        self.assertEqual(self.versions(text), ["bbb222: 2 sessions", "bbb222-dirty: 1 session",
                                               "unknown: 2 sessions"])

    def test_first_review_and_reports_without_data(self):
        first = self.report(*EMPTY)
        self.assertIn("There is no data in this period.", first)
        self.assertEqual(self.previous_line(first), "none; this is the first review")
        self.assertNotIn(COMPARED, first)
        self.assertNotIn("<!--", first)

        self.seed_one()
        today = self.today()
        second = self.report()
        line = self.previous_line(second)
        self.assertIn(today + ".md", line)
        self.assertIn("holds figures to compare with", line)
        self.assertIn("no comparison", line)
        self.assertNotIn("first review", line)
        self.assertNotIn(COMPARED, second)
        self.assertEqual(self.versions(second), ["unknown: 1 session"])

        third = self.report(*EMPTY)  # no data: the previous-report line, no comparison and no figures line
        self.assertEqual(self.previous_line(third), today + "-2.md")
        self.assertNotIn(COMPARED, third)
        self.assertNotIn("<!--", third)

        fourth = self.report("--from", "2026-01-01")  # the newer report without data is skipped, and named
        line = self.previous_line(fourth)
        self.assertTrue(line.startswith(today + "-2.md"), line)
        self.assertIn(today + "-3.md", line)
        self.assertIn("no figures to compare with", line)
        self.assertIn(today + "-2.md", self.part(fourth, COMPARED))
        # no milestones: no rate
        self.assertIn(("Verifier failures per milestone", "none", "none"), self.table(fourth, COMPARED))
        self.assertIn(("Cost per milestone", "none", "none"), self.table(fourth, COMPARED))

    def test_newest_is_latest_date_then_highest_number(self):
        self.seed_one()
        for name in ("2026-01-02.md", "2026-01-02-2.md", "2026-01-02-9.md", "2026-01-02-10.md",
                     "2026-01-01-30.md", "9999-01-01.md", "2026-01-02-11.txt", "2026-01-02-011.md",
                     "2026-01-03-1.md", "2026-01-03-notes.md"):
            self.place(name, old_report(figures()))
        self.assertEqual(self.previous_line(self.report()), "2026-01-02-10.md")

    def test_a_numbered_report_is_newer_than_the_plain_one(self):
        self.seed_one()
        for name in ("2026-01-02.md", "2026-01-02-2.md"):
            self.place(name, old_report(figures()))
        self.assertEqual(self.previous_line(self.report()), "2026-01-02-2.md")

    def test_reports_without_usable_figures_are_skipped(self):
        self.seed_one()
        self.place("2026-01-01.md", old_report(figures(
            spend=None, cost_per_milestone=None, left_out=2,
            problems={"Verifier failures": 3})))
        good = old_report(figures())
        bad = ["# Run review\n\nno figures line\n", "", "# Run review\n\n<!-- review-runs: figures {oops -->\n",
               "# t\n\n<!-- review-runs: figures [1] -->\n", "# t\n\n<!-- review-runs: figures %s -->\n" % ("[" * 100000),
               good.encode("utf-8") + b"\xff\xfe"]
        changes = [{"format": 2}, {"format": True}, {"period": ["a"]},
                   {"period": "ab"}, {"narrowed": None}, {"versions": [1]}, {"milestones": True},
                   {"milestones": -1}, {"milestones": 1.5}, {"milestones": 10 ** 400}, {"spend": "7"},
                   {"spend": float("nan")}, {"spend": -1}, {"cost_per_milestone": float("inf")},
                   {"cost_per_milestone": False}, {"left_out": None}, {"problems": []},
                   {"problems": {"Tool errors": "1"}}, {"problems": {"Tool errors": True}}]
        bad += [old_report(figures(**change)) for change in changes]
        missing = figures()
        del missing["spend"]
        bad.append(old_report(missing))
        names = ["2026-01-02-%d.md" % number for number in range(2, 2 + len(bad))]
        for name, content in zip(names, bad):
            self.place(name, content)
        (self.reviews / "2026-01-03.md").mkdir()
        text = self.report()
        line = self.previous_line(text)
        self.assertTrue(line.startswith("2026-01-01.md"), line)
        for name in names:
            self.assertIn(name, line)
        table = self.table(text, COMPARED)
        self.assertIn(("Spend", "unpriced", "$0.75"), table)
        self.assertIn(("Cost per milestone", "none (2 milestones with only unpriced calls left out)", "none"), table)
        self.assertIn(("Verifier failures per milestone", "1.50", "none"), table)
        self.assertIn(("Tool errors per milestone", "not recorded", "none"), table)

    def test_hostile_labels_cannot_close_the_figures_line(self):
        version, project = "v-->1<!--x---", "a --> <b>"
        self.deliver(runs.trace("s1", runs.ago(days=2), project, harness_version=version),
                     runs.generation("g1", "s1", runs.ago(days=2)))
        text = self.report("--project", project)
        record = self.record(text)
        self.assertEqual(record["versions"], [version])
        self.assertEqual(record["narrowed"], "project " + project)
        self.assertEqual(self.versions(text), [version + ": 1 session"])
        again = self.report()
        self.assertEqual(self.previous_line(again), self.today() + ".md")
        self.assertIn("project " + project, self.part(again, COMPARED))


class PluginRepo:
    """A git history in the plugin directory, with a fixed author and one day per commit."""

    def __init__(self, directory):
        self.directory = directory
        self.sha, self.subject, self.date = {}, {}, {}
        self.number = 0
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        self.number += 1
        day = "2026-02-%02dT12:00:00+00:00" % min(self.number, 28)
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
                   GIT_COMMITTER_EMAIL="t@example.invalid", GIT_AUTHOR_DATE=day, GIT_COMMITTER_DATE=day,
                   GIT_CONFIG_NOSYSTEM="1")
        return subprocess.run(["git", "-C", str(self.directory)] + list(args), env=env, check=True,
                              capture_output=True, text=True).stdout

    def commit(self, key, subject, state=None):
        """Commit every change; `state` is milestone -> its requirement ids, written as state.json."""
        if state is not None:
            path = self.directory / ".harness" / "state.json"
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps({
                "requirements": {r: m for m, ids in state.items() for r in ids},
                "milestones": {m: {"criteria": {m + "-AC1": "PENDING"}} for m in state}}, indent=2))
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", subject)
        self.note(key, subject)

    def note(self, key, subject):
        sha, date = self.git("log", "-1", "--format=%H %cs").split()
        self.sha[key], self.subject[key], self.date[key] = sha, subject, date


def history(directory):
    """Two batches, after an earlier plan whose milestone id M1 the first of them reuses."""
    repo = PluginRepo(directory)
    a = {"M1": ["FR10", "FR11"], "M2": ["FR12"]}
    both = dict(a, M3a=["FR20", "FR22"])
    repo.commit("start", "initial")
    repo.commit("oldplan", "harness: plan M1", {"M1": ["FR1"]})
    repo.commit("old", "M1: old work")
    repo.commit("tidy", "archive the old plan", {})
    repo.commit("plan_a", "Plan batch A", a)
    repo.commit("a1", "M1: first [part] | one")
    repo.commit("a2", "harness: baseline for M2")
    repo.commit("middle", "fix a | thing ] about M1 too")
    repo.commit("plan_b", "harness: plan M3a", both)
    repo.git("checkout", "-q", "-b", "side")
    repo.commit("side", "M3a: on a side branch")
    repo.git("checkout", "-q", "main")
    repo.commit("b1", "M3a: split work")
    repo.git("merge", "-q", "--no-ff", "-m", "Merge side", "side")
    repo.note("merge", "Merge side")
    repo.commit("never", "M9: never planned")
    repo.commit("a3", "M2: later")
    return repo


class Changes(Compare):
    def reviewed(self, previous, current):
        """The second report, after one of sessions labelled `previous` and then `current`."""
        w = runs.World()
        for day, versions in ((5, previous), (15, current)):
            for number, version in enumerate(versions):
                session = "s%d-%d" % (day, number)
                w.session(session, day, harness_version=version)
                w.call(session, day, 1.0)
        self.deliver(*w.events)
        first = self.report(*BEFORE)
        self.assertNotIn(CHANGES, first)
        return self.report(*AFTER)

    def repo(self):
        return history(self.plugin)

    def groups(self, text):
        """[(heading, commit lines)] of the changes section."""
        found = []
        for line in self.part(text, CHANGES).splitlines():
            if line.startswith("### "):
                found.append((line[4:], []))
            elif found and line:
                found[-1][1].append(line)
        return found

    def lines(self, repo, *keys):
        return ["- %s %s %s" % (repo.sha[k][:12], repo.date[k],
                                re.sub(r"([\\|\[\]])", r"\\\1", repo.subject[k])) for k in keys]

    def test_commits_are_grouped_by_requirements_batch(self):
        repo = self.repo()
        start, head = repo.sha["start"], repo.sha["a3"]
        w = runs.World()
        for session, day, version in (("p", 5, start), ("q", 15, head)):
            w.session(session, day, harness_version=version)
            w.call(session, day, 1.0)
        self.deliver(*w.events)
        self.report(*BEFORE)
        before = runs.snapshot(self.plugin)
        text = self.report(*AFTER)
        self.assertEqual(runs.snapshot(self.plugin), before)
        headings = re.findall(r"(?m)^## (.*)$", text)
        self.assertEqual(headings[headings.index("Compared with the previous report"):][:3],
                         ["Compared with the previous report", CHANGES[3:], "Most expensive"])
        section = self.part(text, CHANGES)
        self.assertIn(start, section)
        self.assertIn(head, section)
        for absent in (NO_HISTORY, "did not change", "add no commits", "uncommitted", "not in the plugin"):
            self.assertNotIn(absent, section.lower() if absent.islower() else section)

        def heading(requirements, milestones, key):
            return "%s; %s; planned in %s: %s" % (requirements, milestones, repo.sha[key][:12], repo.subject[key])

        groups = self.groups(text)
        self.assertEqual([g[0] for g in groups], [
            heading("FR10-FR12", "milestones M1, M2", "plan_a"),
            heading("FR20, FR22", "milestone M3a", "plan_b"),
            heading("FR1", "milestone M1", "oldplan"),
            UNTIED])
        self.assertEqual(groups[0][1], self.lines(repo, "a3", "a2", "a1", "plan_a"))
        self.assertEqual(groups[1][1], self.lines(repo, "b1", "side", "plan_b"))
        self.assertEqual(groups[2][1], self.lines(repo, "old", "oldplan"))
        self.assertEqual(groups[3][1], self.lines(repo, "never", "merge", "middle", "tidy"))

    def test_several_versions_on_each_side_and_an_unknown_one(self):
        repo = self.repo()
        unknown = "0" * 40
        previous = [repo.sha["old"], repo.sha["tidy"], unknown]
        text = self.reviewed(previous, [repo.sha["a1"], repo.sha["side"] + "-dirty"])
        section = self.part(text, CHANGES)
        self.assertIn("Not in the plugin's history: %s." % unknown, section)
        self.assertIn("uncommitted changes that no commit shows", section)
        listed = [line for _, lines in self.groups(text) for line in lines]
        self.assertEqual(sorted(listed), sorted(self.lines(repo, "plan_a", "a1", "a2", "middle", "plan_b", "side")))

    def test_only_uncommitted_changes_differ(self):
        head = self.repo().sha["a3"]
        section = self.part(self.reviewed([head], [head + "-dirty"]), CHANGES)
        self.assertIn(head + "-dirty", section)
        self.assertIn("This report's versions add no commits.", section)
        self.assertIn("uncommitted changes that no commit shows", section)
        self.assertNotIn("did not change", section)
        self.assertNotIn("###", section)

    def test_the_same_version(self):
        head = self.repo().sha["a3"]
        section = self.part(self.reviewed([head], [head]), CHANGES)
        self.assertIn("The harness version did not change.", section)
        for absent in ("add no commits", "###", "uncommitted", NO_HISTORY):
            self.assertNotIn(absent, section)

    def unavailable(self, previous, current):
        section = self.part(self.reviewed(previous, current), CHANGES)
        for version in previous + current:
            self.assertIn(version, section)
        self.assertIn(NO_HISTORY, section)
        self.assertNotIn("###", section)
        self.assertNotIn("add no commits", section)

    def test_a_plugin_that_is_not_a_git_repository_names_both_versions(self):
        self.unavailable(["1.0.0"], ["1.1.0"])

    def test_a_plugin_nested_in_another_repository_has_no_history(self):
        repo = history(self.plugin.parent)
        self.unavailable([repo.sha["start"]], [repo.sha["a3"]])

    def test_no_usable_version_on_one_side(self):
        head = self.repo().sha["a3"]
        self.unavailable(["0" * 40], [head])

    def test_git_missing_does_not_stop_the_review(self):
        repo = self.repo()
        saved = os.environ["PATH"]
        self.addCleanup(os.environ.__setitem__, "PATH", saved)
        os.environ["PATH"] = str(self.home)
        self.unavailable([repo.sha["start"]], [repo.sha["a3"]])

    def test_without_harness_state_every_commit_is_untied(self):
        repo = PluginRepo(self.plugin)
        repo.commit("start", "initial")
        repo.commit("one", "M1: work")
        repo.commit("two", "more")
        text = self.reviewed([repo.sha["start"]], [repo.sha["two"]])
        self.assertEqual(self.groups(text), [(UNTIED, self.lines(repo, "two", "one"))])


if __name__ == "__main__":
    unittest.main()
