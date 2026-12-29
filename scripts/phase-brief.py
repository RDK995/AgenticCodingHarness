#!/usr/bin/env python3
"""Print everything an orchestrator phase needs to start, for one milestone (read-only).

Usage: python3 phase-brief.py <milestone-id>   (run from the project root)

On inconsistent state, prints nothing to stdout, one plain line to stderr, exits 1.
"""

from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True

BULKY_FIELDS = ("tasks", "reviews", "findings", "validation")
HEADING = re.compile(r"(?m)^## (M[^ ]+)\s+—.*$")
ANY_H2 = re.compile(r"(?m)^## ")


class Refusal(Exception):
    pass


def read(path: str, what: str) -> str:
    try:
        with open(path, encoding="utf-8", newline="") as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError) as error:
        raise Refusal(f"phase-brief: cannot read {what} ({path}): {error}")


def milestone_section(text: str, mid: str) -> str | None:
    for heading in HEADING.finditer(text):
        if heading.group(1) == mid:
            following = ANY_H2.search(text, heading.end())
            return text[heading.start():following.start() if following else len(text)]
    return None


def requirement_bullet(text: str, fid: str) -> str | None:
    section = re.search(r"(?ms)^## Functional Requirements[^\n]*\n(.*?)(?=^## |\Z)", text)
    if not section:
        return None
    lines = section.group(1).split("\n")
    bullet = re.compile(r"^(\s*)-\s+(.+)$")
    label = re.compile(r"(?:\[(FR\d+)\]|\*\*(FR\d+)\*\*|(FR\d+)\s*[:—-])", re.IGNORECASE)
    number = 0
    for index, line in enumerate(lines):
        match = bullet.match(line)
        if not match:
            continue
        # Same id rule as requirements_ids.functional_requirement_ids: an explicit
        # label wins, otherwise FR<n> by bullet order.
        number += 1
        explicit = label.match(match.group(2).strip())
        ident = next(g for g in explicit.groups() if g).upper() if explicit else f"FR{number}"
        if ident != fid.upper():
            continue
        width = len(match.group(1))
        block = [line]
        for follow in lines[index + 1:]:
            if follow.strip() and len(follow) - len(follow.lstrip()) <= width:
                break  # a sibling bullet, or text no longer indented under this one
            block.append(follow)
        while block and not block[-1].strip():
            block.pop()
        return "\n".join(block)
    return None


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "--no-optional-locks", *args], capture_output=True, text=True)


def git_facts(recorded_baseline: str) -> str:
    try:
        inside = git("rev-parse", "--is-inside-work-tree")
    except OSError:
        return "not a git repository\n"
    if inside.returncode != 0:
        return "not a git repository\n"
    branch = git("symbolic-ref", "--short", "-q", "HEAD").stdout.strip() or "detached"
    head = git("rev-parse", "HEAD")
    status = git("status", "--porcelain").stdout
    return (f"Branch: {branch}\n"
            f"HEAD: {head.stdout.strip() if head.returncode == 0 else 'none'}\n"
            f"Baseline commit: {recorded_baseline or 'none recorded'}\n"
            "Uncommitted changes:\n" + (status if status else "none\n"))


def build(mid: str) -> str:
    state_text = read(".harness/state.json", ".harness/state.json")
    try:
        state = json.loads(state_text)
        record = state["milestones"].get(mid) if isinstance(state["milestones"], dict) else None
        owners = state.get("requirements", {})
    except (json.JSONDecodeError, KeyError, AttributeError, TypeError):
        raise Refusal("phase-brief: .harness/state.json is not valid harness state")
    if not isinstance(record, dict):
        raise Refusal(f"phase-brief: milestone {mid} not found in .harness/state.json")
    milestones = read(".harness/milestones.md", ".harness/milestones.md")
    section = milestone_section(milestones, mid)
    if section is None:
        raise Refusal(f"phase-brief: milestone {mid} has no section in .harness/milestones.md")

    stub = re.search(r"(?m)^Detail:\s*`([^`]+)`", section)
    archive = stub.group(1) if stub and "### Acceptance Criteria" not in section else None
    cited_text = section
    if archive and os.path.isfile(archive):
        cited_text += read(archive, "the archive file")
    # A file name under .harness/ may carry an old requirement's id; that is not a citation.
    prose = re.sub(r"\.harness/[^\s`]*", " ", cited_text)
    cited = set(re.findall(r"\bFR\d+\b", prose))
    owned = sorted((k for k, v in owners.items() if v == mid), key=lambda k: int(re.sub(r"\D", "", k) or 0))
    not_cited = [k for k in owned if k not in cited]
    unmapped = sorted((k for k in cited if k not in owners), key=lambda k: int(k[2:]))
    if not_cited or unmapped:
        parts = []
        if not_cited:
            parts.append("owned in state.json but not cited in milestones.md: " + ", ".join(not_cited))
        if unmapped:
            parts.append("cited in milestones.md but owned by no milestone in state.json: " + ", ".join(unmapped))
        raise Refusal(f"phase-brief: requirement ids differ for {mid}: " + "; ".join(parts))

    bullets = []
    if owned:
        requirements = read(".harness/requirements.md", ".harness/requirements.md")
        for fid in owned:
            text = requirement_bullet(requirements, fid)
            if text is None:
                raise Refusal(f"phase-brief: {fid} has no bullet in .harness/requirements.md")
            bullets.append(text)

    status = record.get("status")
    reviews = record.get("reviews") or []
    latest = max(reviews, key=lambda r: r.get("cycle", 0)) if reviews and all(
        isinstance(r, dict) and isinstance(r.get("cycle", 0), int) for r in reviews) else (reviews[-1] if reviews else {})
    artifact = latest.get("artifact") if isinstance(latest, dict) else None
    if status in ("TODO", "IN_PROGRESS"):
        phase = "implementation"
    elif status == "REVIEW" and isinstance(artifact, str) and artifact.startswith(".harness/reviews/"):
        phase = f"fix cycle\nReview report: {artifact}"
    elif status == "REVIEW":
        phase = "review (not an orchestrator phase)"
    else:
        phase = str(status)

    handoff = None
    for heading in re.finditer(r"(?m)^### Handoff.*$", section):
        end = re.compile(r"(?m)^##+ ").search(section, heading.end())
        handoff = section[heading.start():end.start() if end else len(section)]

    baseline = (record.get("baseline") or {}).get("commit") or ""
    if not baseline:
        found = re.search(r"(?m)^### Baseline[^\n]*\n(.*)$", section)
        baseline = found.group(1).strip() if found else ""

    tasks = [t for t in (record.get("tasks") or []) if isinstance(t, dict)]
    accepted = [t for t in tasks if t.get("status") == "ACCEPTED" or t.get("commit")]
    remaining = [t for t in tasks if t not in accepted]

    def label(t):
        return f"{t.get('id', '?')} — {t.get('title') or t.get('scope') or ''}"

    packets = {t["packet"] for t in tasks if t.get("packet")}
    packets.update(glob.glob(f".harness/tasks/{mid}-*.md"))

    out = ["== Phase ==\n" + phase + "\n"]
    body = section if section.endswith("\n") else section + "\n"
    if archive:
        body += f"Archive path: {archive}\n"
    out.append("== Milestone section ==\n" + body)
    shown = {k: v for k, v in record.items() if k not in BULKY_FIELDS}
    out.append("== State record ==\n" + json.dumps(shown, indent=2) + "\n"
               + "left out as bulky history: " + ", ".join(BULKY_FIELDS) + "\n")
    out.append("== Owned requirements ==\n" + ("\n".join(bullets) + "\n" if bullets
               else f"{mid} owns no requirement ids\n"))
    out.append("== Git ==\n" + git_facts(baseline))
    lines = ["Accepted:"] + [f"  {label(t)}" for t in accepted] + (["  none"] if not accepted else [])
    lines += ["Remaining:"] + [f"  {label(t)}" for t in remaining] + (["  none"] if not remaining else [])
    if handoff:
        rem = re.search(r"(?m)^Remaining:[ \t]*(.*)$", handoff)
        if rem:
            lines.append(f"Handoff remaining tasks: {rem.group(1).strip()}")
    out.append("== Tasks ==\n" + "\n".join(lines) + "\n")
    out.append("== Task packets ==\n" + ("\n".join(sorted(packets)) + "\n" if packets else "none\n"))
    out.append("== Handoff ==\n" + ((handoff if handoff.endswith("\n") else handoff + "\n")
               if handoff else "no handoff recorded\n"))
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("phase-brief: usage: phase-brief.py <milestone-id>", file=sys.stderr)
        return 1
    try:
        text = build(argv[1])
    except Refusal as refusal:
        print(" ".join(str(refusal).split("\n")), file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
