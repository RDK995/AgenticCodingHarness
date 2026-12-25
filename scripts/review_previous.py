"""The earlier run reviews and the figures line each one carries (M37). Reads only; standard library only.

`find(folder, today)` says which earlier report the new review compares itself with, and reads that
report's suggestions.
"""
import json
import math
import re
from datetime import date

NAME = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})(?:-([2-9]|[1-9][0-9]+))?\.md")
PREFIX, SUFFIX = "<!-- review-runs: figures ", " -->"
FORMAT = 1
SUGGESTIONS = "## Suggested improvements"
# A suggestion's label, as hand-written reports may have it: after list, number or heading marks, maybe
# bold (the colon inside or outside), maybe numbered.
LABEL = re.compile(r"[ \t]*(?P<mark>(?:(?:[-*+]|#{1,6}|[0-9]+[.)])[ \t]+)*)(?P<bold>\*\*|__)?"
                   r"(?:[0-9]+[.)][ \t]*)?(?P<label>Suggestion|Evidence|Expected benefit|Risk)(?:[ \t]*#?[0-9]+)?"
                   r"(?P<end>[ \t]*(?:\*\*|__)?[ \t]*(?::(?:\*\*|__)?|$))(?P<rest>.*)", re.IGNORECASE)
HEADING = re.compile(r"[ \t]*#{1,6}[ \t]")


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


def _read_suggestions(lines):
    """[(suggestion, expected benefit)] of the lines of a report's suggestions; "" for what is not written."""
    found, field = [], None
    for text in lines:
        hit = LABEL.match(text)
        # a label without a colon counts only in a heading or in bold: a wrapped line may say just "risk"
        if hit and (":" in hit["end"] or hit["bold"] or "#" in hit["mark"]):
            name, rest = hit["label"].lower(), hit["rest"]
            if hit["bold"] and hit["bold"] not in hit["end"]:
                rest = rest.replace(hit["bold"], "", 1)
            if name == "suggestion":
                if found and found[-1]["title"]:  # "### Suggestion 1: a title" above its own Suggestion line
                    found.pop()
                found.append({"suggestion": [], "expected benefit": [], "title": "#" in hit["mark"]})
            elif found:
                found[-1]["title"] = False
            field = found[-1].get(name) if found else None
            if field is not None:
                field.append(rest)
        elif HEADING.match(text):
            field = None
        elif field is not None:
            field.append(text)
    pairs = [tuple("\n".join(one[key]).strip() for key in ("suggestion", "expected benefit")) for one in found]
    return [pair for pair in pairs if any(pair)]


def _suggestions(path):
    """The suggestions under the report's last suggestions heading."""
    try:
        lines = [text.rstrip("\r") for text in path.read_bytes().decode("utf-8").split("\n")]
    except (OSError, ValueError):
        return []
    starts = [number for number, text in enumerate(lines) if text == SUGGESTIONS]
    if not starts:
        return []
    section = lines[starts[-1] + 1:]
    end = next((number for number, text in enumerate(section) if text.startswith("## ")), len(section))
    return _read_suggestions(section[:end])


def line(record):
    """The report line holding `record`; no text in it can close the comment."""
    text = json.dumps(record)
    for plain, escaped in (("<", "\\u003c"), (">", "\\u003e"), ("--", "\\u002d\\u002d")):
        text = text.replace(plain, escaped)
    return PREFIX + text + SUFFIX


def find(folder, today):
    """{"newest": name or None, "name": the newest usable report's name or None, "figures": its figures or
    None, "suggestions": [(suggestion, expected benefit)] of that report, "skipped": the newer names that are
    not usable}."""
    names = _reports(folder, today)
    for position, name in enumerate(names):
        figures = _figures(folder / name)
        if figures:
            return {"newest": names[0], "name": name, "figures": figures,
                    "suggestions": _suggestions(folder / name), "skipped": names[:position]}
    return {"newest": names[0] if names else None, "name": None, "figures": None, "suggestions": [],
            "skipped": names}
