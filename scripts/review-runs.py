#!/usr/bin/env python3
"""Owner-run review of the telemetry in the local Langfuse (M36), behind /harness:review-runs.

Writes a dated report into ~/.config/harness/telemetry/run-reviews/ and records the review date in the
per-user state. It changes nothing else. `--trace ID` prints one trace's full text and changes nothing
at all. Standard library only.
"""
import argparse
import functools
import itertools
import json
import os
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True  # a review leaves no __pycache__ behind
sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_changes  # noqa: E402
import review_previous  # noqa: E402
import review_report  # noqa: E402
import review_verdicts  # noqa: E402
import telemetry  # noqa: E402
import telemetry_outbox as box  # noqa: E402
import telemetry_read  # noqa: E402
import telemetry_sessions  # noqa: E402


def local_day(text):
    """The start of a local day given as YYYY-MM-DD."""
    try:
        day = datetime.strptime(text, "%Y-%m-%d")
        if day.strftime("%Y-%m-%d") != text:
            raise ValueError(text)
        return day.astimezone()
    except (ValueError, OverflowError):
        raise argparse.ArgumentTypeError("%r is not a date written YYYY-MM-DD" % text) from None


def day_after(day):
    """The start of the next local day (which is not always 24 hours later)."""
    return (day.replace(tzinfo=None) + timedelta(days=1)).astimezone()


def choose_period(args, now):
    """(start, end, since_last_review); start None means the beginning."""
    end = min(now, day_after(args.to_day)) if args.to_day else now
    if args.from_day:
        return args.from_day, end, False
    last = telemetry_read.parse_time(box.load_state().get("reviewed_to"))
    if last is None or (args.to_day and last >= end):  # a --to before the last review starts at the beginning
        return None, end, False
    return last, end, True


def shown(moment):
    return moment.astimezone().strftime("%Y-%m-%d %H:%M %z") if moment else "the beginning"


def unshown(text):
    """The moment `shown` wrote, or None for the beginning and for what cannot be read."""
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M %z")
    except ValueError:
        return None


def refused_records():
    """How many records Langfuse (or the sender) refused, by reason, from rejected.jsonl."""
    reasons = Counter()
    try:
        with open(str(box.folder() / "rejected.jsonl"), errors="replace") as handle:
            for line in handle:
                if not line.strip():
                    continue
                try:
                    reasons[str(json.loads(line)["reason"])] += 1
                except (ValueError, KeyError, TypeError):
                    reasons["unreadable entry"] += 1
    except FileNotFoundError:
        pass
    return reasons


def write_report(date, text):
    """Create <date>.md, or -2, -3, ... when taken; never overwrites. Returns its path."""
    folder = box.folder() / "run-reviews"
    try:
        folder.mkdir(mode=0o700)
        os.chmod(str(folder), 0o700)
    except FileExistsError:
        pass
    for number in itertools.count(1):
        path = folder / ("%s.md" % date if number == 1 else "%s-%d.md" % (date, number))
        try:
            fd = box.open_private(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
            break
        except FileExistsError:
            pass
    try:
        with os.fdopen(fd, "wb") as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.write(text.encode("utf-8", "backslashreplace"))
    except OSError:
        path.unlink()
        raise
    return path


def review(client, args):
    now = datetime.now(timezone.utc)
    now = now.replace(microsecond=now.microsecond // 1000 * 1000)  # as sent to Langfuse and stored
    start, end, since_last_review = choose_period(args, now)
    # Looked at before reading: what is sent meanwhile may be missing from the figures.
    waiting, backlog = telemetry.count_records(), any(size for _, size in box.waiting_files())
    unsent = telemetry_read.parse_time(telemetry_sessions.unsent_since())
    data = telemetry_read.gather(client, start, end)
    narrowed = "; ".join("%s %s" % (name, value) for name, value in (
        ("project", args.project),
        ("from", args.from_day and args.from_day.strftime("%Y-%m-%d")),
        ("to", args.to_day and args.to_day.strftime("%Y-%m-%d"))) if value is not None)
    full = args.project is None and args.from_day is None and args.to_day is None
    date = now.astimezone().strftime("%Y-%m-%d")
    previous = review_previous.find(box.folder() / "run-reviews", date)  # before the new one is there

    def reread(previous_start):
        """The runs from the previous report's period start, or this period's if that is earlier."""
        since = unshown(previous_start)
        return telemetry_read.gather(client, since and start and min(since, start), end)

    text = review_report.build(date, client.host, data, args.project, (shown(start), shown(end)),
                               since_last_review, narrowed, previous, refused_records(), waiting, full and backlog,
                               box.dropped_records(box.load_state()),
                               functools.partial(review_changes.changes, Path(__file__).resolve().parent.parent),
                               reread, review_verdicts.section)
    print(write_report(date, text))
    changes = {"last_review": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
    # A narrowed review must not skip the rest, nor a full one the waiting records, which keep their old dates.
    # Work under way in an open session is sent later with an earlier start, so the next one starts there.
    if full and not backlog:
        changes["reviewed_to"] = telemetry_read.iso(min(end, unsent) if unsent else end)
    box.update_state(**changes)


def print_trace(client, identifier):
    """The full text of one trace, in time order, with nothing cut."""
    found = client.one("traces", identifier)
    if found is None:
        raise telemetry_read.ReadError("Langfuse has no trace with the id %s." % identifier)
    observations = found.get("observations")
    if not isinstance(observations, list) or not all(isinstance(o, dict) for o in observations):
        raise client.malformed()

    def text(value):
        return value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False)

    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    print("Trace %s (%s)\nMetadata: %s" % (found["id"], found.get("name"), text(found.get("metadata"))))
    for item in sorted(observations, key=lambda o: (str(o.get("startTime")), str(o.get("id")))):
        print("\n=== %s %s: %s\nStart: %s\nEnd: %s" % (item.get("type"), item.get("id"), item.get("name"),
                                                    item.get("startTime"), item.get("endTime")))
        for title, key in (("Input", "input"), ("Output", "output"), ("Status message", "statusMessage")):
            if item.get(key) is not None:
                print("--- %s\n%s" % (title, text(item[key])))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="review-runs.py",
                                     description="Review the runs recorded in the local Langfuse.")
    parser.add_argument("--project", metavar="NAME", help="keep one project")
    parser.add_argument("--from", dest="from_day", type=local_day, metavar="YYYY-MM-DD", help="first local day")
    parser.add_argument("--to", dest="to_day", type=local_day, metavar="YYYY-MM-DD", help="last local day")
    parser.add_argument("--trace", metavar="ID", help="print one trace's full text and write nothing")
    args = parser.parse_args(argv)
    if args.from_day and args.to_day and args.from_day > args.to_day:
        parser.error("--from is after --to")

    kind, config = box.config_status()
    refusal = None
    if kind is None:
        refusal = ("Telemetry is not set up on this computer, so there is nothing to review; "
                   "run /harness:telemetry start first.")
    elif kind == "not-local":
        refusal = ("The telemetry settings point at %s, which is not on this computer, so nothing is read."
                   % config["host"])
    if refusal:
        print(refusal, file=sys.stderr)
        return 1
    client = telemetry_read.Client(config)
    try:
        if args.trace is not None:
            print_trace(client, args.trace)
        else:
            review(client, args)
    except telemetry_read.ReadError as error:
        print(error, file=sys.stderr)
        return 1
    except OSError as error:
        print("The review could not be saved: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
