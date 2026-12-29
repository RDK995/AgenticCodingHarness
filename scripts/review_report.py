"""The run review's figures and report text (M36, M37). No network and no file access.

`build(...)` takes what telemetry_read.gather returned and returns the whole report as text.
Standard library only.
"""
import re
from collections import Counter
from urllib.parse import quote

import review_previous
from telemetry_read import flag, is_verdict, parse_time

CAUSES_MARKER = "<!-- review-runs: causes -->"
SUGGESTIONS_MARKER = "<!-- review-runs: suggestions -->"
ROWS, LINKS, TOP = 10, 5, 5  # rows of a problem list, trace links of a row, entries of a "most expensive" list


def escape(text):
    """Text that goes into a list line, table cell or link label."""
    return re.sub(r"([\\|\[\]])", r"\\\1", re.sub(r"[\r\n]+", " ", str(text)))


def link(host, trace, identifier, text):
    path = trace.get("path") if trace else None
    if not path:
        return "%s (trace %s)" % (escape(text), escape(identifier))
    return "[%s](%s%s)" % (escape(text), host.rstrip("/"), quote(path, safe="/%?=&-._~:"))


def labelled(data, records=None):
    """(record, subagent span or None, labels) for every record of the period, or of `records`. The labels
    are the record's own when it is a subagent's span, else the direct parent subagent span's, else the
    trace's."""
    for record in (data["records"] if records is None else records).values():
        span = record if "agent_id" in record["meta"] else None
        if span is None:
            parent = data["records"].get(record["parent"]) or data["parents"].get(record["parent"])
            span = parent if parent and "agent_id" in parent["meta"] else None
        trace = data["traces"].get(record["trace"])
        yield record, span, (span or trace or {"meta": {}})["meta"]


def _project(labels):
    return labels.get("project") or "unknown"


def _count(number, word):
    return "%d %s%s" % (number, word, "" if number == 1 else "s")


def _gaps(host, data, rows):
    """reason -> links of the covered sessions and subagents marked incomplete."""
    sessions = {record["trace"] for record, _, _ in rows if record["trace"] in data["traces"]}
    marked = [(t, data["traces"][t]["meta"], None) for t in sorted(sessions)]
    agents = {span["id"]: span for _, span, _ in rows if span}
    marked += [(span["trace"], span["meta"], span["meta"].get("agent_role") or span["name"] or "subagent")
               for _, span in sorted(agents.items())]
    reasons = {}
    for identifier, meta, role in marked:
        if flag(meta.get("incomplete")):
            name = "session %s" % str(identifier)[:8]
            name = "%s in %s" % (role, name) if role else name
            reasons.setdefault(meta.get("incomplete_reason") or "no reason given", []).append(
                link(host, data["traces"].get(identifier), identifier, name))
    return reasons


def _narrowed(narrowed):
    return escape(narrowed) if narrowed else "nothing (every project)"


def _listed(title, lines):
    if not lines:
        return ["- %s: none" % title]
    return ["- %s:" % title] + ["  - " + line for line in lines]


def _version(data, record, labels):
    """The harness version of one record, or "unknown"."""
    trace = data["traces"].get(record["trace"]) or {"meta": {}}
    return labels.get("harness_version") or trace["meta"].get("harness_version") or "unknown"


def _versions(data, rows):
    """harness version (in full) -> the ids of its sessions."""
    versions = {}
    for record, _, labels in rows:
        versions.setdefault(_version(data, record, labels), set()).add(record["trace"])
    return versions


def _previous_report(previous):
    if previous["newest"] is None:
        return "none; this is the first review"
    if previous["name"] is None:
        return ("%s is the newest, but none of the earlier reports holds figures to compare with, so there "
                "is no comparison" % previous["newest"])
    if previous["skipped"]:
        return "%s; skipped as newer but holding no figures to compare with: %s" % (
            previous["name"], ", ".join(previous["skipped"]))
    return previous["name"]


def _coverage(host, data, rows, narrowed, period, previous, versions, refused, waiting, read_again, dropped):
    every = " (all projects)" if narrowed else ""
    projects = {}
    for record, _, labels in rows:
        projects.setdefault(_project(labels), set()).add(record["trace"])
    unpriced = Counter(r["model"] or r["name"] or "unknown" for r, _, _ in rows if r["unpriced"])
    lines = ["## Period and coverage", "",
             "- Period: %s to %s (local time)" % period,
             "- Narrowed to: %s" % _narrowed(narrowed),
             "- Previous report: %s" % _previous_report(previous)]
    lines += _listed("Projects covered", ["%s: %s" % (escape(name), _count(len(ids), "session"))
                                          for name, ids in sorted(projects.items())])
    lines.append("- Sessions covered: %d" % len({record["trace"] for record, _, _ in rows}))
    lines += _listed("Harness versions covered", ["%s: %s" % (escape(version), _count(len(ids), "session"))
                                                  for version, ids in sorted(versions.items())])
    lines += _listed("Gaps (incomplete sessions and subagents)",
                     ["%s (%d): %s" % (escape(reason), len(links), ", ".join(links))
                      for reason, links in sorted(_gaps(host, data, rows).items())])
    lines += _listed("Unpriced model calls", ["%s: %d" % (escape(model), count)
                                              for model, count in sorted(unpriced.items())])
    lines.append("- Records Langfuse refused since telemetry was set up%s: %d" % (every, sum(refused.values())))
    lines += ["  - %s: %d" % (escape(reason[:200]), count) for reason, count in sorted(refused.items())]
    lines.append("- Records waiting in the outbox%s: %d. They are not in the figures.%s" % (
        every, waiting, " The next full review covers this period again." if read_again else ""))
    lines.append("- Records dropped since telemetry was set up%s: %d" % (every, dropped))
    return lines


def _money(amount):
    return "under $0.01" if 0 < amount < 0.00999999 else "$%.2f" % amount


def _meta(data, record, span, key):
    """The record's own metadata value, else its parent subagent's, else its trace's."""
    for holder in (record, span, data["traces"].get(record["trace"])):
        if holder and holder["meta"].get(key):
            return holder["meta"][key]
    return None


def _milestone(data, record, span, labels, identifier=None):
    """(project, checkout name, id), since feature checkouts number their own; None without a milestone."""
    identifier = identifier or _meta(data, record, span, "milestone")
    return (_project(labels), labels.get("checkout_name") or "unknown", identifier) if identifier else None


def _named(milestone):
    if milestone is None:
        return "no milestone"
    return "%s (%s, checkout %s)" % (milestone[2], milestone[0], milestone[1])


def _session(host, data, identifier):
    return link(host, data["traces"].get(identifier), identifier, "session %s" % str(identifier)[:8])


def _calls(data, rows):
    """One dict per model call: who spent what. An unpriced call costs nothing."""
    return [{"project": _project(labels), "role": (span["meta"].get("agent_role") or "subagent") if span else "main",
             "model": record["model"] or record["name"] or "unknown", "cost": record["cost"],
             "unpriced": bool(record["unpriced"]),
             "milestone": _milestone(data, record, span, labels), "trace": record["trace"]}
            for record, span, labels in rows if record["type"] == "GENERATION"]


def _totals(calls, key):
    """[(value of `key`, cost, number of calls, number of unpriced calls)]."""
    totals = {}
    for call in calls:
        total = totals.setdefault(call[key], [0, 0, 0])
        total[0] += call["cost"]
        total[1] += 1
        total[2] += call["unpriced"]
    return [(value, cost, number, unpriced) for value, (cost, number, unpriced) in totals.items()]


def _table(title, column, totals, name):
    """A row whose calls are all unpriced shows `unpriced` in place of a cost (FR75: never priced silently)."""
    lines = ["", "### %s" % title, "", "| %s | Cost | Model calls |" % column, "|---|---|---|"]
    lines += ["| %s | %s | %d |" % (escape(name(value)), "unpriced" if unpriced == number else _money(cost), number)
              for value, cost, number, unpriced in sorted(totals, key=lambda t: (-t[1], name(t[0])))]
    return lines


def _average(milestones):
    """(cost per milestone or None, milestones left out of it) of the per-milestone totals. A milestone
    whose calls are all unpriced costs nothing that is known, so it is not averaged."""
    costs = [cost for milestone, cost, number, unpriced in milestones
             if milestone is not None and unpriced < number]
    left_out = sum(1 for milestone, _, number, unpriced in milestones
                   if milestone is not None and unpriced == number)
    return (sum(costs) / len(costs) if costs else None), left_out


def _per_milestone(cost, left_out):
    note = " (%s with only unpriced calls left out)" % _count(left_out, "milestone") if left_out else ""
    return ("none" if cost is None else _money(cost)) + note


def _spend(calls, figures):
    lines = ["## Spend", "",
             "Every amount is a list-price estimate in US dollars. Unpriced calls are not in any amount, "
             "though they are counted as model calls."]
    for title, key in (("By project", "project"), ("By role", "role"), ("By model", "model")):
        lines += _table(title, key.capitalize(), _totals(calls, key), str)
    lines += _table("Cost per milestone", "Milestone", _totals(calls, "milestone"), _named)
    lines += ["", "Average per milestone: %s" % _per_milestone(figures["cost_per_milestone"],
                                                              figures["left_out"])]
    return lines


def _continuations(data, rows):
    """The (record, span, labels) of each worker or orchestrator subagent whose final answer says CONTINUE:
    its latest hand-back message, else the text of its last model call."""
    answers = {}
    for record, span, labels in rows:
        if record["type"] == "GENERATION" and span and span["meta"].get("agent_role") in ("worker", "orchestrator"):
            answers.setdefault(span["id"], (span, labels, []))[2].append(record)
    found = []
    for span, labels, calls in answers.values():
        calls.sort(key=lambda r: (str(r["start"]), str(r["end"]), r["id"]))
        handed = [r["handback_continue"] for r in calls if r["handback_continue"] is not None]
        if handed[-1] if handed else calls[-1]["says_continue"]:
            found.append((calls[-1], span, labels))
    return found


def _retries(rows, continuations):
    """The retry events that are real retries: a hand-off's follow-up dispatch is also sent as `retry`,
    so each worker continuation of the same task in the same trace takes one away."""
    handed_off = Counter((record["trace"], "%s-%s" % (span["meta"].get("milestone"), span["meta"].get("task_id")))
                         for record, span, _ in continuations if span["meta"].get("agent_role") == "worker")
    found = []
    for row in sorted(rows, key=lambda row: (str(row[0]["start"]), row[0]["id"])):
        record = row[0]
        if record["type"] == "EVENT" and record["name"] == "retry":
            task = (record["trace"], record["meta"].get("task"))
            if handed_off[task]:
                handed_off[task] -= 1
            else:
                found.append(row)
    return found


def _review_cycles(data, rows):
    """(row, cycle) for each review verdict of `rows`. A verdict without a cycle of its own (a PASS writes
    no report) is one more than its milestone's previous verdict if that one required changes, else 1.
    The previous verdict may be before the period or not in `rows`."""
    wanted = {row[0]["id"] for row in rows}
    verdicts = [row for row in labelled(data) if is_verdict(row[0])]
    verdicts += list(labelled(data, data["earlier_verdicts"]))
    failed, found = {}, []  # failed: milestone -> cycle of its last verdict, if that required changes
    for row in sorted(verdicts, key=lambda row: (str(row[0]["start"]), row[0]["id"])):
        record, milestone = row[0], _milestone(data, *row)
        try:
            cycle = int(record["meta"].get("review_cycle"))
        except (TypeError, ValueError):
            cycle = failed.get(milestone, 0) + 1
        if milestone:
            words = re.findall(r"[A-Z]+", str(record["meta"].get("verdict")).upper())
            failed[milestone] = cycle if words == ["CHANGES", "REQUIRED"] else 0
        if record["id"] in wanted:
            found.append((row, cycle))
    return found


def _problems(data, rows):
    """[(title, [(where, trace)])]: one entry per occurrence of each kind of problem."""
    events = {}
    for row in sorted(rows, key=lambda row: (str(row[0]["start"]), row[0]["id"])):
        if row[0]["type"] == "EVENT":
            events.setdefault(row[0]["name"], []).append(row)

    def placed(found):
        return [(_named(_milestone(data, *row)), row[0]["trace"]) for row in found]

    def first_of_each(found, key):
        kept = {}
        for row in found:
            kept.setdefault(key(row), row)
        return placed(kept.values())

    def by_name(found, key):
        return [(str(row[0]["meta"].get(key) or "unknown"), row[0]["trace"]) for row in found]

    failures = [r for r in events.get("verifier-result", []) if r[0]["meta"].get("result") != "PASS"]
    cycles = [(row, cycle) for row, cycle in _review_cycles(data, rows) if cycle > 1]
    beyond = {(_milestone(data, *row), cycle): row for row, cycle in reversed(cycles)}  # the first of each
    blocked = [r for r in events.get("status-change", []) if r[0]["meta"].get("new_status") == "BLOCKED"]
    continuations = _continuations(data, rows)
    stops = events.get("usage-limit-wait", []) + [
        r for r in events.get("loop-step", []) if str(r[0]["meta"].get("outcome")).startswith("usage limit")]
    errors = [(str(r["name"] or "unknown"), r["trace"]) for r, _, _ in rows
              if r["type"] == "SPAN" and r["meta"].get("kind") == "tool" and flag(r["meta"].get("is_error"))]
    return [
        ("Verifier failures", placed(failures)),
        ("Review cycles beyond the first", placed(beyond.values())),
        ("BLOCKED milestones", first_of_each(blocked, lambda r: _milestone(data, *r))),
        ("Continuations", placed(continuations)),
        ("Worker retries", placed(_retries(rows, continuations))),
        ("Escalations", placed(events.get("escalation", []))),
        ("Tool errors", errors),
        ("Guard blocks", by_name(events.get("guard-block", []), "guard")),
        ("Usage-limit stops", first_of_each(stops, lambda r: r[0]["trace"])),
    ]


def _linked(links):
    """At most LINKS of the links, then how many more there are."""
    more = [", and %d more" % (len(links) - LINKS)] if len(links) > LINKS else []
    return ", ".join(links[:LINKS]) + "".join(more)


def _recurring(host, data, problems):
    lines = ["## Recurring problems", "", "| Problem | Count |", "|---|---|"]
    lines += ["| %s | %d |" % (title, len(found)) for title, found in problems]
    for title, found in problems:
        if not found:
            continue
        places = {}
        for where, trace in found:
            places.setdefault(where, []).append(trace)
        ordered = sorted(places.items(), key=lambda p: (-len(p[1]), p[0]))
        lines += ["", "### %s" % title, ""]
        lines += ["- %s: %d; %s" % (escape(where), len(traces),
                                    _linked([_session(host, data, t) for t in sorted(set(traces))]))
                  for where, traces in ordered[:ROWS]]
        if len(ordered) > ROWS:
            lines.append("- %s not shown." % _count(len(ordered) - ROWS, "more row"))
        if title == "Guard blocks":
            lines += ["", "A blocked call may also appear as a tool error."]
    return lines


def _costliest(costs, name=str):
    """[(key, cost)] of what cost something, the most expensive first."""
    return sorted(((k, c) for k, c in costs.items() if c > 0), key=lambda p: (-p[1], name(p[0])))


def _most_expensive(host, data, rows, calls):
    milestones, sessions = {}, Counter()
    for call in calls:
        sessions[call["trace"]] += call["cost"]
        if call["milestone"] is not None:
            milestones.setdefault(call["milestone"], Counter())[call["trace"]] += call["cost"]
    totals = {milestone: sum(traces.values()) for milestone, traces in milestones.items()}
    lines = ["## Most expensive", "", "### Milestones", ""]
    top = _costliest(totals, _named)[:TOP]
    lines += ["- %s: %s; %s" % (escape(_named(milestone)), _money(cost), _linked(
        ["%s %s" % (_session(host, data, trace), _money(part))
         for trace, part in _costliest(milestones[milestone])]))
        for milestone, cost in top] or ["- none"]

    lines += ["", "### Sessions", ""]
    projects = {record["trace"]: _project(labels) for record, _, labels in rows}
    entries = []
    for identifier, cost in _costliest(sessions)[:TOP]:
        trace = data["traces"].get(identifier) or {"meta": {}, "time": None}
        meta, started = trace["meta"], parse_time(trace["time"])
        entries.append("- %s: %s, %s, started %s; %s" % (
            _money(cost), escape(meta.get("project") or projects[identifier]),
            escape(meta.get("milestone") or meta.get("skill") or "no milestone or skill"),
            started.astimezone().strftime("%Y-%m-%d %H:%M %z") if started else "at an unknown time",
            _session(host, data, identifier)))
    return lines + (entries or ["- none"])


def _figures(data, rows, calls, problems, period, narrowed, versions):
    """The headline figures, as the report's figures line records them."""
    cost, left_out = _average(_totals(calls, "milestone"))
    milestones = {_milestone(data, *row) for row in rows} - {None}
    unpriced = bool(calls) and all(call["unpriced"] for call in calls)
    return {"format": review_previous.FORMAT, "period": list(period), "narrowed": narrowed,
            "versions": sorted(set(versions) - {"unknown"}), "milestones": len(milestones),
            "spend": None if unpriced else sum(call["cost"] for call in calls),
            "cost_per_milestone": cost, "left_out": left_out,
            "problems": {title: len(found) for title, found in problems}}


def _rate(figures, title):
    if title not in figures["problems"]:
        return "not recorded"
    if not figures["milestones"]:
        return "none"
    return "%.2f" % (figures["problems"][title] / figures["milestones"])


def _figure_rows(titles):
    """[(title, how a period's or a side's figures are worded)] of the figures other than spend."""
    rows = [("Milestones", lambda f: "%d" % f["milestones"]),
            ("Cost per milestone", lambda f: _per_milestone(f["cost_per_milestone"], f["left_out"]))]
    return rows + [(title + " per milestone", lambda f, title=title: _rate(f, title)) for title in titles]


def _comparison(previous, figures):
    name, old = previous["name"], previous["figures"]
    lines = ["## Compared with the previous report", "", "Previous report: %s" % name, ""]
    lines += ["- %s: %s to %s (local time); narrowed to: %s" % (
        title, escape(one["period"][0]), escape(one["period"][1]), _narrowed(one["narrowed"]))
        for title, one in (("Previous period", old), ("This period", figures))]
    lines += ["", "Spend is the total of each period, and a rate is every occurrence in the period, inside a "
              "milestone or not, divided by that period's milestones.",
              "", "| Figure | Previous | This report |", "|---|---|---|"]
    table = _figure_rows(figures["problems"])
    table.insert(1, ("Spend", lambda f: "unpriced" if f["spend"] is None else _money(f["spend"])))
    return lines + ["| %s | %s | %s |" % (title, shown(old), shown(figures)) for title, shown in table]


def _ranges(identifiers):
    """"FR1-FR3, FR7" for FR7, FR2, FR1, FR3."""
    numbered, others = [], []
    for identifier in identifiers:
        hit = re.fullmatch(r"([A-Za-z]+)([0-9]+)", identifier)
        if hit:
            numbered.append((hit.group(1), int(hit.group(2))))
        else:
            others.append(identifier)
    runs = []  # [prefix, first, last]
    for prefix, number in sorted(numbered):
        if runs and runs[-1][0] == prefix and number == runs[-1][2] + 1:
            runs[-1][2] = number
        else:
            runs.append([prefix, number, number])
    return ", ".join(["%s%d" % (p, a) if a == b else "%s%d-%s%d" % (p, a, p, b) for p, a, b in runs]
                     + sorted(others))


def _plain(text):
    """`escape` for text from the plugin's history, which must not open an HTML comment either."""
    return escape(text).replace("<", "&lt;")


def _commit_lines(commits):
    return ["- %s %s %s" % (c["sha"][:12], c["date"], _plain(c["subject"])) for c in commits]


def _batch_name(batch):
    """A batch's requirement ranges, milestones and planning commit."""
    milestones = sorted(batch["milestones"], key=lambda m: [int(n) for n in re.findall(r"[0-9]+", m)] + [m])
    requirements = _ranges(batch["requirements"]) or "no requirement ids recorded"
    named = "%s %s" % ("milestone" if len(milestones) == 1 else "milestones",
                       ", ".join(milestones) or "not recorded")
    return "%s; %s; planned in %s" % (_plain(requirements), _plain(named), batch["planning"]["sha"][:12])


def _batch(batch):
    heading = "### %s: %s" % (_batch_name(batch), _plain(batch["planning"]["subject"]))
    return ["", heading, ""] + _commit_lines(batch["commits"])


def _changes(changes):
    previous, current = changes["previous"], changes["current"]
    lines = ["## Harness changes since the previous report", ""]
    lines += ["- %s versions: %s" % (title, ", ".join(escape(v) for v in versions) or "none recorded")
              for title, versions in (("Previous report's", previous), ("This report's", current))]
    same = bool(previous) and set(previous) == set(current)
    if same:
        lines += ["", "The harness version did not change."]
    if any(v.endswith("-dirty") for v in previous + current):
        lines += ["", "A `-dirty` version had uncommitted changes that no commit shows."]
    if not changes["available"]:
        return lines + ["", "No change history is available."]
    if changes["unknown"]:
        lines += ["", "Not in the plugin's history: %s." % ", ".join(escape(v) for v in changes["unknown"])]
    if not (changes["batches"] or changes["untied"] or same):
        lines += ["", "This report's versions add no commits."]
    for batch in changes["batches"]:
        lines += _batch(batch)
    if changes["untied"]:
        lines += ["", "### Not tied to a requirements batch", ""] + _commit_lines(changes["untied"])
    return lines


def build(date, host, data, project, period, since_last_review, narrowed, previous, refused, waiting, read_again,
          dropped, history, reread, verdicts):
    """The report text.

    `project` keeps one project (None: all); `period` is (start, end) as shown; `since_last_review` says
    the period starts at the last review; `narrowed` says what was asked for, or is empty; `previous` is
    what review_previous.find returned; `refused` counts Langfuse's refusals by reason;
    `read_again` says the next full review starts where this one did, because of the `waiting` records;
    `history(previous_versions, current_versions, seen_versions)` is review_changes.changes for the plugin;
    `reread(previous_start)` gathers the runs from the previous report's period start on, and
    `verdicts(host, data, rows, changes, previous, current_versions)` is the Verdicts section about those
    runs.
    """
    rows = [row for row in labelled(data) if project is None or _project(row[2]) == project]
    calls, problems, versions = _calls(data, rows), _problems(data, rows), _versions(data, rows)
    figures = _figures(data, rows, calls, problems, period, narrowed, versions) if rows else None
    lines = ["# Run review %s" % date, ""]
    if figures:  # a report without data carries no figures, so a later review skips it
        lines += [review_previous.line(figures), ""]
    lines += _coverage(host, data, rows, narrowed, period, previous, versions, refused, waiting, read_again,
                       dropped)
    if rows:
        lines += [""] + _spend(calls, figures) + [""] + _recurring(host, data, problems)
        if previous["name"]:
            lines += [""] + _comparison(previous, figures)
            wider = reread(previous["figures"]["period"][0])
            seen = [row for row in labelled(wider) if project is None or _project(row[2]) == project]
            changes = history(previous["figures"]["versions"], figures["versions"], sorted(_versions(wider, seen)))
            lines += [""] + _changes(changes)
        lines += [""] + _most_expensive(host, data, rows, calls)
        if previous["name"]:
            lines += [""] + verdicts(host, wider, seen, changes, previous, figures["versions"])
        lines += ["", "## Causes", "", CAUSES_MARKER, "", "## Suggested improvements", "", SUGGESTIONS_MARKER]
    else:
        when = "since the last review" if since_last_review else "in this period"
        lines += ["", "There is no data %s." % when, "", "## Suggested improvements", "",
                  "There are none, because there is no data."]
    return "\n".join(lines) + "\n"
