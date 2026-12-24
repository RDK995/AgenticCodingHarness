"""The run review's verdicts on the listed harness changes (M38). No network, file access or git.

`section(host, data, rows, changes)` returns the lines of `## Verdicts`: `data` and `rows` are the runs
from the previous report's period on, `changes` is what review_changes.changes returned about them.
Every entry ends with one verdict line: decided here, or a marker the review skill replaces.
Standard library only.
"""
import re
from collections import Counter

import review_report as report

ENOUGH = 5  # milestones each side needs for a verdict
TRACES = 5  # example sessions of a side
UNCLEAR, FEW = "Verdict: **intent unclear**", "Verdict: **too little data**"
JOINT = "These changes arrived in one harness update: this is a joint verdict and their effects cannot be told apart."
OTHERS = "Arrived in one harness update with the changes of entry %s: their effects cannot be told apart."


def _name(change):
    if "planning" in change:
        return report._batch_name(change)
    return "%s %s" % (change["sha"][:12], report._plain(change["subject"]))


def _quoted(text):
    """Blockquote lines that can add no heading, table or HTML comment to the report."""
    lines = []
    for line in text.splitlines():
        line = line.replace("\\", "\\\\").replace("|", "\\|").replace("#", "\\#").replace("<", "&lt;")
        if re.fullmatch(r"[\s>]*:?[=-][=\s:-]*", line):  # would make the line above a heading or a table
            line = re.sub(r"([=-])", r"\\\1", line, count=1)
        lines.append(("> " + line).rstrip())
    return lines


def _updates(changes):
    """The changes of each harness update: those with the same versions holding all of them. A change no
    seen version holds all of is alone."""
    updates = {}
    for number, change in enumerate(changes["batches"] + changes["untied"]):
        after = frozenset(v for v, held in change["holds"].items() if held == "all")
        updates.setdefault(after or number, []).append(change)
    return list(updates.values())


def _split(update, versions):
    """(before, after, neither: [(version, why)]) of the seen `versions`."""
    before, after, neither = [], [], []
    for version in versions:
        held = {change["holds"].get(version) for change in update}
        if held == {"none"}:
            before.append(version)
        elif held == {"all"}:
            after.append(version)
        elif None in held:
            neither.append((version, "not in the plugin's history"))
        else:
            neither.append((version, "holds only part of these changes"))
    return before, after, neither


def _side(data, rows):
    """(figures, milestones, costliest sessions) of one side's rows alone."""
    calls = report._calls(data, rows)
    figures = report._figures(data, rows, calls, report._problems(data, rows), ("", ""), "", {})
    milestones = {report._milestone(data, *row) for row in rows} - {None}
    costs = Counter({record["trace"]: 0 for record, _, _ in rows if record["trace"]})
    for call in calls:
        if call["trace"]:
            costs[call["trace"]] += call["cost"]
    sessions = sorted(costs, key=lambda trace: (-costs[trace], trace))[:TRACES]
    return figures, milestones, sessions


def _listed(versions):
    return ", ".join(report._plain(v) for v in versions) or "none"


def _split_lines(host, data, split, sides):
    before, after, neither = split
    (old, old_milestones, old_sessions), (new, new_milestones, new_sessions) = sides
    lines = ["- Before versions: " + _listed(before), "- After versions: " + _listed(after)]
    if neither:
        lines.append("- On neither side: " + ", ".join("%s (%s)" % (report._plain(v), why) for v, why in neither))
    lines.append("- Milestones with runs on both sides, counted on both: %d" % len(old_milestones & new_milestones))
    lines += ["", "| Figure | Before | After |", "|---|---|---|"]
    lines += ["| %s | %s | %s |" % (title, worded(old), worded(new))
              for title, worded in report._figure_rows(new["problems"])]
    lines.append("")
    lines += ["- Example traces %s: %s" % (title, ", ".join(report._session(host, data, t) for t in sessions)
                                           or "none")
              for title, sessions in (("before", old_sessions), ("after", new_sessions))]
    return lines


def _intent(entry):
    quotes = [quote for change in entry for quote in change["intent"]]
    if not quotes:
        return ["Nothing written states an intended effect."]
    lines = ["Intended effect, quoted:"]
    for quote in quotes:
        lines += ["", "From %s:" % quote["source"], ""] + _quoted(quote["text"])
    return lines


def _verdict(entry, number, sides):
    if not entry[0]["intent"]:
        return UNCLEAR
    before, after = (figures["milestones"] for figures, _, _ in sides)
    if min(before, after) < ENOUGH:
        return "%s (milestones before: %d, after: %d; each side needs %d)" % (FEW, before, after, ENOUGH)
    return "Verdict: <!-- review-runs: verdict C%d -->" % number


def section(host, data, rows, changes):
    by_version = {}
    for row in rows:
        by_version.setdefault(report._version(data, row[0], row[2]), []).append(row)
    lines, number = ["## Verdicts"], 0
    for update in _updates(changes):
        split = _split(update, sorted(by_version))
        sides = [_side(data, [row for v in side for row in by_version[v]]) for side in split[:2]]
        entries = [e for e in ([c for c in update if c["intent"]], [c for c in update if not c["intent"]]) if e]
        numbers = ["C%d" % (number + i) for i in range(1, len(entries) + 1)]
        for entry in entries:
            number += 1
            lines += ["", "### C%d: %s" % (number, " + ".join(map(_name, entry))), ""]
            if len(update) > 1:
                others = ", ".join(n for n in numbers if n != "C%d" % number)
                lines += [JOINT if len(entry) > 1 else OTHERS % others, ""]
            lines += _intent(entry) + [""] + _split_lines(host, data, split, sides)
            lines += ["", _verdict(entry, number, sides)]
    if not number:
        lines += ["", "There is no listed change to judge."]
    return lines
