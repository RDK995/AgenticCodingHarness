#!/usr/bin/env python3
"""Move settled milestones (all but the most recently settled) into .harness/archive/."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True

SETTLED_STATUSES = {"DONE", "DEFERRED"}
HEADING = re.compile(r"(?m)^## (M[^ ]+)\s+—.*$")
STATUS = re.compile(r"(?m)^Status:\s*([A-Z_]+)\s*$")
OUTCOME = re.compile(r"(?m)^### Outcome\s*$")
CRITERIA = re.compile(r"(?m)^### Acceptance Criteria\s*$")


def split_sections(text: str) -> tuple[str, list[dict]]:
    headings = list(HEADING.finditer(text))
    if not headings:
        return text, []
    sections = []
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        body = text[heading.start():end]
        status = STATUS.search(body[heading.end() - heading.start():])
        detail = re.search(r"(?m)^Detail:\s*`\.harness/archive/(features/[^/`]+/archive/)?"
                           + re.escape(heading.group(1)) + r"\.md`", body)
        sections.append({
            "id": heading.group(1),
            "heading": heading.group(0),
            "text": body,
            "status": status.group(1) if status else None,
            "has_detail": detail is not None,
            # a combine filed its text under the feature that finished it: leave it as it is
            "filed": detail is not None and detail.group(1) is not None,
        })
    return text[:headings[0].start()], sections


def make_stub(section: dict, more_follows: bool) -> str:
    stub = (
        f"{section['heading']}\n\nStatus: {section['status']}\n\n"
        f"Detail: `.harness/archive/{section['id']}.md`\n"
    )
    return stub + ("\n" if more_follows else "")


def outcome_block(text: str) -> str:
    """The `### Outcome` line up to the `Detail:` line, trailing blanks dropped."""
    lines = text.splitlines()
    start = lines.index("### Outcome")
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("Detail:")), len(lines))
    block = lines[start:end]
    while block and not block[-1].strip():
        block.pop()
    return "\n".join(block) + "\n"


def plan(text: str, existing: dict[str, str]):
    """Return (new text, {id: archive text}, shrunk ids, copied ids, [(id, lost line)]).

    existing maps a milestone id to its current archive file text, if the file exists.
    """
    preamble, sections = split_sections(text)
    settled = [i for i, s in enumerate(sections) if s["status"] in SETTLED_STATUSES]
    keep = settled[-1] if settled else None
    archives: dict[str, str] = {}
    shrunk, copied, lost = [], [], []
    parts = [preamble]
    for index, section in enumerate(sections):
        mid = section["id"]
        candidate = index in settled and index != keep
        full = candidate and not section["has_detail"]
        longer = (
            candidate and section["has_detail"] and not section["filed"]
            and OUTCOME.search(section["text"]) is not None
            and CRITERIA.search(section["text"]) is None
        )
        if not (full or longer):
            parts.append(section["text"])
            continue
        new_stub = make_stub(section, index + 1 < len(sections))
        if full:
            archives[mid] = section["text"]
        else:
            current = existing.get(mid)
            block = outcome_block(section["text"])
            have = set((current or "").splitlines())
            if current is not None and all(l in have for l in block.splitlines() if l.strip()):
                archives[mid] = current
            else:
                base = current or ""
                if base and not base.endswith("\n"):
                    base += "\n"
                if base and not base.endswith("\n\n"):
                    base += "\n"
                archives[mid] = base + block
                copied.append(mid)
            shrunk.append(mid)
        have = set(archives[mid].splitlines())
        kept = set(new_stub.splitlines())
        for line in section["text"].splitlines():
            if line.strip() and line not in kept and line not in have:
                lost.append((mid, line))
                break
        parts.append(new_stub)
    return "".join(parts), archives, shrunk, copied, lost


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    harness = args.root / ".harness"
    milestones = harness / "milestones.md"
    archive_dir = harness / "archive"
    try:
        original = milestones.read_bytes().decode("utf-8")
        existing = {}
        if archive_dir.is_dir():
            for path in archive_dir.glob("*.md"):
                existing[path.stem] = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print(f"cannot read: {error}", file=sys.stderr)
        return 1

    new_text, archives, shrunk, copied, lost = plan(original, existing)

    # Check everything before writing anything.
    if lost:
        mid, line = lost[0]
        print(f"{mid}: would lose a line that is not in its archive file: {line}", file=sys.stderr)
        return 1
    writes = []
    for milestone_id, content in archives.items():
        target = archive_dir / f"{milestone_id}.md"
        if milestone_id in shrunk:
            if existing.get(milestone_id) != content:
                writes.append((target, content.encode("utf-8")))
        elif milestone_id in existing:
            if existing[milestone_id] != content:
                print(
                    f"{target} already exists with different content; nothing changed",
                    file=sys.stderr,
                )
                return 1
        else:
            writes.append((target, content.encode("utf-8")))

    before = original.count("\n")
    if not archives:
        print("nothing to archive")
        print(f".harness/milestones.md: {before} -> {before} lines (wc -l)")
        return 0

    archive_dir.mkdir(parents=True, exist_ok=True)
    for target, data in writes:
        target.write_bytes(data)
    temp = milestones.with_name(milestones.name + ".tmp")
    temp.write_bytes(new_text.encode("utf-8"))
    os.replace(temp, milestones)
    for milestone_id in archives:
        if milestone_id in shrunk:
            print(f"shrank stub {milestone_id}")
        else:
            print(f"archived {milestone_id} -> .harness/archive/{milestone_id}.md")
        if milestone_id in copied:
            print(f"copied Outcome of {milestone_id} into .harness/archive/{milestone_id}.md")
    after = new_text.count("\n")
    print(f".harness/milestones.md: {before} -> {after} lines (wc -l)")
    for target, data in writes:
        count = data.count(b"\n")
        print(f".harness/archive/{target.name}: {count} lines (wc -l)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
