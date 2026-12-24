"""The earlier run reviews and the figures line each one carries (M37). Reads only; standard library only.

`find(folder, today)` says which earlier report the new review compares itself with.
"""
import json
import math
import re
from datetime import date

NAME = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})(?:-([2-9]|[1-9][0-9]+))?\.md")
PREFIX, SUFFIX = "<!-- review-runs: figures ", " -->"
FORMAT = 1


def _reports(folder, today):
    """The names of the reports dated `today` or earlier, newest first."""
    found = []
    try:
        for path in folder.iterdir():
            hit = NAME.fullmatch(path.name)
            if not hit or not path.is_file():
                continue
            try:
                date.fromisoformat(hit.group(1))
            except ValueError:
                continue
            if hit.group(1) <= today:
                found.append((hit.group(1), int(hit.group(2) or 1), path.name))
    except OSError:
        pass
    return [name for _, _, name in sorted(found, reverse=True)]


def _number(value):
    try:
        return type(value) in (int, float) and math.isfinite(value) and value >= 0
    except OverflowError:  # a whole number too large to divide
        return False


def _whole(value):
    return type(value) is int and _number(value)


def _texts(value):
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _usable(record):
    return (isinstance(record, dict)
            and type(record.get("format")) is int and record["format"] == FORMAT
            and _texts(record.get("period")) and len(record["period"]) == 2
            and isinstance(record.get("narrowed"), str)
            and _texts(record.get("versions"))
            and _whole(record.get("milestones")) and _whole(record.get("left_out"))
            and all(key in record and (record[key] is None or _number(record[key]))
                    for key in ("spend", "cost_per_milestone"))
            and isinstance(record.get("problems"), dict)
            and all(map(_whole, record["problems"].values())))


def _figures(path):
    """The figures of a report's third line (title, blank line, figures), or None when not usable."""
    try:
        line = path.read_bytes().decode("utf-8").split("\n")[2].rstrip("\r")
        if not (line.startswith(PREFIX) and line.endswith(SUFFIX)):
            return None
        record = json.loads(line[len(PREFIX):-len(SUFFIX)])
    except (OSError, ValueError, IndexError, RecursionError):
        return None
    return record if _usable(record) else None


def line(record):
    """The report line holding `record`; no text in it can close the comment."""
    text = json.dumps(record)
    for plain, escaped in (("<", "\\u003c"), (">", "\\u003e"), ("--", "\\u002d\\u002d")):
        text = text.replace(plain, escaped)
    return PREFIX + text + SUFFIX


def find(folder, today):
    """{"newest": name or None, "name": the newest usable report's name or None, "figures": its figures or
    None, "skipped": the newer names that are not usable}."""
    names = _reports(folder, today)
    for position, name in enumerate(names):
        figures = _figures(folder / name)
        if figures:
            return {"newest": names[0], "name": name, "figures": figures, "skipped": names[:position]}
    return {"newest": names[0] if names else None, "name": None, "figures": None, "skipped": names}
