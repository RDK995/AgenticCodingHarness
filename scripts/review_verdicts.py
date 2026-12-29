"""The run review's verdicts on the listed harness changes and on the previous report's suggestions (M38).
No network, file access or git.

`section(host, data, rows, changes, previous, current)` returns the lines of `## Verdicts`: `data` and
`rows` are the runs from the previous report's period on, `changes` is what review_changes.changes returned
about them, `previous` is what review_previous.find returned and `current` are this report's versions.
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
SHARED = ("The suggestion entries (S1, S2, ...) share their before/after split with everything else that changed "
          "between these versions, so a verdict shows what happened after the update and not which change "
          "caused it.")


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


def _quotes(quotes):
    lines = ["Intended effect, quoted:"]
    for quote in quotes:
        lines += ["", "From %s:" % quote["source"], ""] + _quoted(quote["text"])
    return lines


def _verdict(stated, label, sides):
    if not stated:
        return UNCLEAR
    before, after = (figures["milestones"] for figures, _, _ in sides)
    if min(before, after) < ENOUGH:
        return "%s (milestones before: %d, after: %d; each side needs %d)" % (FEW, before, after, ENOUGH)
    return "Verdict: <!-- review-runs: verdict %s -->" % label


def _entry(host, data, by_version, label, name, intent, stated, split):
    """One entry: `intent` are the lines before the sides, `stated` says an intended effect is written."""
    sides = [_side(data, [row for v in side for row in by_version.get(v, [])]) for side in split[:2]]
    lines = ["", "### %s: %s" % (label, name), ""] + intent + [""] + _split_lines(host, data, split, sides)
    return lines + ["", _verdict(stated, label, sides)]


def _change_entries(host, data, by_version, changes):
    lines, number = [], 0
    for update in _updates(changes):
        split = _split(update, sorted(by_version))
        entries = [e for e in ([c for c in update if c["intent"]], [c for c in update if not c["intent"]]) if e]
        numbers = ["C%d" % (number + i) for i in range(1, len(entries) + 1)]
        for entry in entries:
            number += 1
            label, notes = "C%d" % number, []
            if len(update) > 1:
                others = ", ".join(n for n in numbers if n != label)
                notes = [JOINT if len(entry) > 1 else OTHERS % others, ""]
            quotes = [quote for change in entry for quote in change["intent"]]
            intent = _quotes(quotes) if quotes else ["Nothing written states an intended effect."]
            lines += _entry(host, data, by_version, label, " + ".join(map(_name, entry)), notes + intent,
                            bool(quotes), split)
    return lines


def _suggestion_split(changes, previous, current, seen):
    """(before, after, neither) for every suggestion: before are the previous report's versions, after are
    this report's others. An older checkout still in use, which holds none of the listed commits, is before."""
    listed = changes["batches"] + changes["untied"]

    def older(version):
        return (changes["available"] and not version.endswith("-dirty") and version not in changes["unknown"]
                and all(change["holds"].get(version) == "none" for change in listed))

    new = set(current) - set(previous)
    before = set(previous) | {v for v in new if older(v)}
    after = new - before
    neither = [(v, "no version label" if v == "unknown" else "not a version of either side")
               for v in seen if v not in before | after]
    return sorted(before), sorted(after), neither


def _suggestion_entries(host, data, by_version, changes, previous, current):
    split = _suggestion_split(changes, previous["figures"]["versions"], current, sorted(by_version))
    lines = []
    for number, (suggestion, benefit) in enumerate(previous["suggestions"], 1):
        quotes = [{"source": "%s (report %s)" % (source, previous["name"]), "text": text}
                  for source, text in (("the suggestion", suggestion), ("its expected benefit", benefit)) if text]
        intent = _quotes(quotes) + ([] if benefit else ["", "No expected benefit is written."])
        name = report._plain(suggestion.split("\n")[0])
        lines += _entry(host, data, by_version, "S%d" % number, name, intent, bool(benefit), split)
    return lines


def section(host, data, rows, changes, previous, current):
    by_version = {}
    for row in rows:
        by_version.setdefault(report._version(data, row[0], row[2]), []).append(row)
    entries = _change_entries(host, data, by_version, changes)
    lines = ["## Verdicts"]
    if not entries:
        lines += ["", "There is no listed change to judge."]
    # what is said once stands before the first entry
    lines += ["", SHARED if previous["suggestions"] else
              "No suggestion could be read from the previous report (%s)." % previous["name"]]
    if previous["suggestions"]:
        entries += _suggestion_entries(host, data, by_version, changes, previous, current)
    return lines + entries
