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


def split_sections(text: str) -> tuple[str, list[dict]]:
    headings = list(HEADING.finditer(text))
    if not headings:
        return text, []
    sections = []
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        body = text[heading.start():end]
        status = STATUS.search(body[heading.end() - heading.start():])
        sections.append({
            "id": heading.group(1),
            "heading": heading.group(0),
            "text": body,
            "status": status.group(1) if status else None,
            "has_detail": re.search(
                r"(?m)^Detail:\s*`\.harness/archive/" + re.escape(heading.group(1)) + r"\.md`",
                body,
            ) is not None,
        })
    return text[:headings[0].start()], sections


def plan(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Return (new milestones text, [(milestone id, archive bytes as text)])."""
    preamble, sections = split_sections(text)
    settled = [i for i, s in enumerate(sections) if s["status"] in SETTLED_STATUSES]
    keep = settled[-1] if settled else None
    archives = []
    parts = [preamble]
    for index, section in enumerate(sections):
        if index in settled and index != keep and not section["has_detail"]:
            archives.append((section["id"], section["text"]))
            stub = (
                f"{section['heading']}\n\nStatus: {section['status']}\n\n"
                f"Detail: `.harness/archive/{section['id']}.md`\n"
            )
            if index + 1 < len(sections):
                stub += "\n"
            parts.append(stub)
        else:
            parts.append(section["text"])
    return "".join(parts), archives


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    harness = args.root / ".harness"
    milestones = harness / "milestones.md"
    archive_dir = harness / "archive"
    try:
        original = milestones.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as error:
        print(f"cannot read {milestones}: {error}", file=sys.stderr)
        return 1

    new_text, archives = plan(original)

    # Check everything before writing anything.
    writes = []
    for milestone_id, content in archives:
        target = archive_dir / f"{milestone_id}.md"
        data = content.encode("utf-8")
        if target.exists():
            if target.read_bytes() != data:
                print(
                    f"{target} already exists with different content; nothing changed",
                    file=sys.stderr,
                )
                return 1
        else:
            writes.append((target, data))

    if not archives:
        print("nothing to archive")
        return 0

    archive_dir.mkdir(parents=True, exist_ok=True)
    for target, data in writes:
        target.write_bytes(data)
    temp = milestones.with_name(milestones.name + ".tmp")
    temp.write_bytes(new_text.encode("utf-8"))
    os.replace(temp, milestones)
    for milestone_id, _ in archives:
        print(f"archived {milestone_id} -> .harness/archive/{milestone_id}.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
