#!/usr/bin/env python3
"""Record milestone facts in .harness/state.json and .harness/milestones.md together.

Usage: state.py [--harness DIR] <command> ...   (DIR defaults to .harness)

Every command reads both files, changes the named milestone in both, writes each
through a temporary file and os.replace, then validates the pair exactly as
scripts/check-state.py does. If validation fails (or anything raises), both files
are put back byte-for-byte, a plain "state.py: ..." message goes to stderr, and the
exit status is 1. Nothing is written when a precheck refuses the command.

A milestone's markdown section is "## <id> — ..." up to the next "## " heading;
subsections are "### <Name>" lines running to the next "### " or "## " line.
Nothing outside the lines named below is rewritten.

Commands and their exact effect:

  status <M> <STATUS>
    state:    milestones[M].status = STATUS
    markdown: the section's "Status: <old>" line becomes "Status: <STATUS>".

  task <M> <T> --tier T --model M --reason-code C [--detail D] [--title X]
       [--packet P] [--attempt N:TIER:RESULT ...] [--evidence PATH ...] [--verifier TEXT]
    state:    milestones[M].tasks: the entry with id T is replaced (else appended) by
              {id, title?, packet?, status "ACCEPTED", routing {tier, model, reason_code,
              detail}, attempts [{attempt, tier, result}], evidence [...], verifier?}.
    markdown: under "### Evidence" the line starting "- <T> — " is replaced, else one
              line is appended after the subsection's last non-blank line:
              "- <T> — <title>: <tier> (<model>), attempt N TIER RESULT; ... — routed
              <tier>: <reason_code>." plus " Verifier: <TEXT>." and " Logs: `a`, `b`."
              when given. Refused unless tier (Cheap/Mid/Top), model and reason_code are
              given, and tier Top has a detail.

  evidence <M> <CRITERION-ID> <TEXT>
    state:    TEXT is appended to that criterion's "evidence" list (created if absent).
    markdown: the line "- <CRITERION-ID>: <TEXT>" is appended under "### Evidence".

  baseline <M> <SHA> <BRANCH>   |   baseline <M> --not-git
    state:    milestones[M].baseline = {"commit": SHA, "branch": BRANCH}
              (or {"commit": "", "branch": "", "note": "not a git repository"}).
    markdown: the "### Baseline" body becomes the one line "<SHA> on <BRANCH>"
              (or "not a git repository") followed by one blank line.

  handoff <M> --accepted A --remaining R --next TEXT --baseline TEXT
    (A and R are comma-separated task ids; empty or "none" means no tasks)
    state:    milestones[M].handoff = {accepted, remaining, next, baseline}.
    markdown: a block
                ### Handoff
                Accepted: T1, T2        ("none" when empty)
                Remaining: T3
                Next: <next action>
                Baseline: <baseline text>
                <blank line>
              replaces an existing "### Handoff" block in place, else goes just before
              "### Decisions", else at the end of the section.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.dont_write_bytecode = True

_spec = importlib.util.spec_from_file_location(
    "check_state", Path(__file__).resolve().parent / "check-state.py"
)
check_state = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_state)


class Refusal(Exception):
    pass


def section_span(text: str, mid: str) -> tuple[int, int]:
    headings = list(re.finditer(r"(?m)^## (M[^ ]+)\s+—.*$", text))
    for index, heading in enumerate(headings):
        if heading.group(1) == mid:
            nxt = re.compile(r"(?m)^## ").search(text, heading.end())
            return heading.start(), nxt.start() if nxt else len(text)
    raise Refusal(f"milestones.md has no '## {mid} — ' section")


def subsection_span(section: str, name: str) -> tuple[int, int, int] | None:
    """(heading start, body start, body end) of '### name' inside a section."""
    heading = re.search(rf"(?m)^### {re.escape(name)}[ \t]*$\n?", section)
    if not heading:
        return None
    nxt = re.compile(r"(?m)^#{2,3} ").search(section, heading.end())
    return heading.start(), heading.end(), nxt.start() if nxt else len(section)


def append_line(section: str, name: str, line: str, replace_prefix: str | None = None) -> str:
    span = subsection_span(section, name)
    if span is None:
        raise Refusal(f"milestone section has no '### {name}' subsection")
    _, start, end = span
    body = section[start:end]
    if replace_prefix is not None:
        found = re.search(rf"(?m)^{re.escape(replace_prefix)}.*$", body)
        if found:
            return section[:start + found.start()] + line + section[start + found.end():]
    stripped = body.rstrip()
    if not stripped:
        if start > 0 and not section[:start].endswith("\n"):
            line = "\n" + line
        return section[:start] + line + "\n" + section[start:]
    cut = start + len(stripped)
    # insert after the last non-blank line
    cut = start + len(stripped)
    return section[:cut] + "\n" + line + section[cut:]


def csv(value: str) -> list[str]:
    return [p.strip() for p in value.split(",") if p.strip() and p.strip().lower() != "none"]


def apply(args, state: dict, text: str) -> tuple[str, str]:
    """Return (message, new markdown). Mutates state. Raises Refusal before any write."""
    mid = args.milestone
    milestones = state.get("milestones")
    if not isinstance(milestones, dict) or mid not in milestones or not isinstance(milestones[mid], dict):
        raise Refusal(f"unknown milestone {mid}")
    record = milestones[mid]
    start, end = section_span(text, mid)
    section = text[start:end]
    cmd = args.command

    if cmd == "status":
        if args.value not in check_state.STATUSES:
            raise Refusal(f"unknown status {args.value}")
        record["status"] = args.value
        new, count = re.subn(r"(?m)^Status:[ \t]*[A-Z_]+[ \t]*$", f"Status: {args.value}", section, count=1)
        if not count:
            raise Refusal(f"{mid} section has no Status: line")
        section, message = new, f"{mid} status {args.value}"

    elif cmd == "task":
        missing = [n for n, v in (("tier", args.tier), ("model", args.model),
                                  ("reason-code", args.reason_code)) if not v]
        if missing:
            raise Refusal("accepted task needs structured routing: missing " + ", ".join(missing))
        if args.tier not in check_state.TIERS:
            raise Refusal(f"routing tier must be one of {', '.join(sorted(check_state.TIERS))}")
        if args.tier == "Top" and not args.detail:
            raise Refusal("Top routing requires --detail")
        attempts = []
        for raw in args.attempt:
            parts = raw.split(":", 2)
            if len(parts) != 3 or not parts[0].isdigit() or not parts[1] or not parts[2]:
                raise Refusal(f"attempt must look like N:TIER:RESULT, got {raw!r}")
            attempts.append({"attempt": int(parts[0]), "tier": parts[1], "result": parts[2]})
        entry = {"id": args.task}
        if args.title:
            entry["title"] = args.title
        if args.packet:
            entry["packet"] = args.packet
        entry["status"] = "ACCEPTED"
        entry["routing"] = {"tier": args.tier, "model": args.model,
                            "reason_code": args.reason_code, "detail": args.detail or ""}
        entry["attempts"] = attempts
        entry["evidence"] = list(args.evidence)
        if args.verifier:
            entry["verifier"] = args.verifier
        tasks = record.setdefault("tasks", [])
        for index, old in enumerate(tasks):
            if isinstance(old, dict) and old.get("id") == args.task:
                tasks[index] = entry
                break
        else:
            tasks.append(entry)
        line = f"- {args.task} — {args.title or ''}: {args.tier} ({args.model})"
        if attempts:
            line += ", " + "; ".join(f"attempt {a['attempt']} {a['tier']} {a['result']}" for a in attempts)
        line += f" — routed {args.tier}: {args.reason_code}."
        if args.verifier:
            line += f" Verifier: {args.verifier}."
        if args.evidence:
            line += " Logs: " + ", ".join(f"`{p}`" for p in args.evidence) + "."
        section = append_line(section, "Evidence", line, f"- {args.task} — ")
        message = f"{mid} task {args.task} accepted"

    elif cmd == "evidence":
        criteria = record.get("criteria")
        found = [c for c in criteria if isinstance(c, dict) and c.get("id") == args.criterion] \
            if isinstance(criteria, list) else []
        if not found:
            raise Refusal(f"{mid} has no criterion {args.criterion}")
        found[0].setdefault("evidence", []).append(args.text)
        section = append_line(section, "Evidence", f"- {args.criterion}: {args.text}")
        message = f"{mid} {args.criterion} evidence recorded"

    elif cmd == "baseline":
        if args.not_git == bool(args.sha or args.branch) or (not args.not_git and not (args.sha and args.branch)):
            raise Refusal("baseline needs either <SHA> <BRANCH> or --not-git")
        if args.not_git:
            record["baseline"] = {"commit": "", "branch": "", "note": "not a git repository"}
            body = "not a git repository"
        else:
            record["baseline"] = {"commit": args.sha, "branch": args.branch}
            body = f"{args.sha} on {args.branch}"
        span = subsection_span(section, "Baseline")
        if span is None:
            raise Refusal("milestone section has no '### Baseline' subsection")
        section = section[:span[1]] + body + "\n\n" + section[span[2]:]
        message = f"{mid} baseline recorded"

    else:  # handoff
        accepted, remaining = csv(args.accepted), csv(args.remaining)
        record["handoff"] = {"accepted": accepted, "remaining": remaining,
                             "next": args.next, "baseline": args.baseline}
        block = (f"### Handoff\nAccepted: {', '.join(accepted) or 'none'}\n"
                 f"Remaining: {', '.join(remaining) or 'none'}\n"
                 f"Next: {args.next}\nBaseline: {args.baseline}\n\n")
        span = subsection_span(section, "Handoff")
        if span:
            section = section[:span[0]] + block + section[span[2]:]
        else:
            decisions = re.search(r"(?m)^### Decisions[ \t]*$", section)
            if decisions:
                section = section[:decisions.start()] + block + section[decisions.start():]
            else:
                lead = "" if section.endswith("\n\n") else ("\n" if section.endswith("\n") else "\n\n")
                section = section + lead + block
        message = f"{mid} handoff recorded"

    return message, text[:start] + section + text[end:]


def write_atomic(path: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="state.py", description="Record milestone facts in both state files.")
    parser.add_argument("--harness", type=Path, default=Path(".harness"))
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("status")
    p.add_argument("milestone")
    p.add_argument("value", metavar="STATUS")
    p = sub.add_parser("task")
    p.add_argument("milestone")
    p.add_argument("task")
    p.add_argument("--tier")
    p.add_argument("--model")
    p.add_argument("--reason-code")
    p.add_argument("--detail")
    p.add_argument("--title")
    p.add_argument("--packet")
    p.add_argument("--attempt", action="append", default=[])
    p.add_argument("--evidence", action="append", default=[])
    p.add_argument("--verifier")
    p = sub.add_parser("evidence")
    p.add_argument("milestone")
    p.add_argument("criterion")
    p.add_argument("text")
    p = sub.add_parser("baseline")
    p.add_argument("milestone")
    p.add_argument("sha", nargs="?")
    p.add_argument("branch", nargs="?")
    p.add_argument("--not-git", action="store_true")
    p = sub.add_parser("handoff")
    p.add_argument("milestone")
    p.add_argument("--accepted", required=True)
    p.add_argument("--remaining", required=True)
    p.add_argument("--next", required=True)
    p.add_argument("--baseline", required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    state_path = args.harness / "state.json"
    milestones_path = args.harness / "milestones.md"
    requirements = args.harness / "requirements.md"
    requirements_path = requirements if requirements.exists() else None
    try:
        original = (state_path.read_bytes(), milestones_path.read_bytes())
    except OSError as error:
        print(f"state.py: cannot read state files: {error}", file=sys.stderr)
        return 1
    try:
        state = json.loads(original[0].decode("utf-8"))
        message, markdown = apply(args, state, original[1].decode("utf-8"))
    except Refusal as error:
        print(f"state.py: {error}", file=sys.stderr)
        return 1
    except (ValueError, TypeError, AttributeError) as error:
        print(f"state.py: cannot update records: {error}", file=sys.stderr)
        return 1
    try:
        write_atomic(state_path, (json.dumps(state, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
        write_atomic(milestones_path, markdown.encode("utf-8"))
        errors = check_state.validate(check_state.load(state_path), state_path, milestones_path,
                                      False, None, requirements_path)
    except BaseException as error:  # restore whatever was written, then report
        errors = [f"write failed: {error}"]
    if errors:
        for path, data in zip((state_path, milestones_path), original):
            write_atomic(path, data)
        for error in errors:
            print(f"state.py: {error}", file=sys.stderr)
        return 1
    print(f"state.py: {message}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
