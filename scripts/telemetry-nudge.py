#!/usr/bin/env python3
"""Suggest a run review when a milestone becomes DONE (M39).

Usage, from the project root: python3 telemetry-nudge.py <milestone id>

Prints one line when a review is due, at most once per local day, and otherwise nothing.
Keeps `nudge_done` (the milestones since the last review) and `nudge_day` in the per-user
state.json. Always exits 0; any error prints nothing. Standard library only.
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import telemetry_outbox as box
from telemetry_events import _statuses
from telemetry_read import iso, parse_time

MILESTONES = 10
AGE = timedelta(days=7)


def recorded(state, last):
    """The well-formed entries of `nudge_done` that are later than the last review."""
    entries = state.get("nudge_done")
    return [e for e in (entries if isinstance(entries, list) else [])
            if isinstance(e, dict) and isinstance(e.get("project"), str) and isinstance(e.get("milestone"), str)
            and parse_time(e.get("at")) and (last is None or parse_time(e["at"]) > last)]


def reason(entries, last, now):
    """Why a review is due, as text, or None when it is not."""
    since = last or min((parse_time(e["at"]) for e in entries), default=now)
    count = len(entries)
    if count >= MILESTONES:
        if last:
            return "%d milestones have become DONE since the last review" % count
        return "your runs have never been reviewed and %d milestones have become DONE" % count
    if now - since >= AGE:
        days = (now - since).days
        if last:
            return "%d days have passed since the last review" % days
        return "your runs have never been reviewed and the first recorded milestone was %d days ago" % days
    return None


def nudge(milestone, now):
    """Record the DONE milestone and return the line to print, or None."""
    if box.config_status()[0] != "on":
        return None
    project = Path.cwd().resolve()
    if (_statuses(project) or {}).get(milestone) != "DONE":
        return None
    lock = box.lock_file("nudge.lock")  # two projects may finish at the same moment
    try:
        path = box.folder() / "state.json"
        # A broken state.json is left as it is: writing would lose the review's keys.
        state = json.loads(path.read_text()) if path.exists() else {}
        if not isinstance(state, dict):
            return None
        last = parse_time(state.get("last_review"))
        entries = recorded(state, last)
        if not any(e["project"] == str(project) and e["milestone"] == milestone for e in entries):
            entries.append({"at": iso(now), "project": str(project), "milestone": milestone})
            entries = recorded({"nudge_done": entries}, last)
        changes = {"nudge_done": entries}
        today = now.astimezone().strftime("%Y-%m-%d")
        why = reason(entries, last, now) if state.get("nudge_day") != today else None
        if why:
            changes["nudge_day"] = today
        box.update_state(**changes)  # saved before printing: a failed save prints nothing
    finally:
        os.close(lock)
    return "Consider running /harness:review-runs: %s." % why if why else None


def main(argv=None, now=None):
    try:
        args = sys.argv[1:] if argv is None else argv
        line = nudge(args[0], now or datetime.now(timezone.utc))
        if line:
            print(line)
    except Exception:  # a nudge must never disturb the milestone's DONE step
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
