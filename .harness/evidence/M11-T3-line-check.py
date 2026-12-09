#!/usr/bin/env python3
"""Check the M11-T3 migration of .harness/milestones.md.

Usage: M11-T3-line-check.py <before-copy-of-milestones.md>

Compares the before copy with the current .harness/milestones.md and the
.harness/archive/M*.md files, section by section. Standard library only.
Prints LINE CHECK PASS or LINE CHECK FAIL: <reason>; exits 0 or 1.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HEADING = re.compile(r"(?m)^## (M[^ ]+)\s+—.*$")
ROOT = Path(".")
MILESTONES = ROOT / ".harness" / "milestones.md"
ARCHIVE = ROOT / ".harness" / "archive"
MIGRATED = [f"M{n}" for n in range(1, 10)]
UNCHANGED = ["M10", "M11", "M12"]


def split(text: str):
    """Return (preamble, {id: section text}, [ids in order]). Fails on duplicates."""
    headings = list(HEADING.finditer(text))
    preamble = text[: headings[0].start()] if headings else text
    sections: dict[str, str] = {}
    order: list[str] = []
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        mid = heading.group(1)
        if mid in sections:
            raise SystemExit(f"LINE CHECK FAIL: duplicate section {mid}")
        sections[mid] = text[heading.start():end]
        order.append(mid)
    return preamble, sections, order


def nonblank(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.strip()]


def fail(reason: str) -> int:
    print(f"LINE CHECK FAIL: {reason}")
    return 1


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: M11-T3-line-check.py <before-copy>", file=sys.stderr)
        return 2
    before_text = Path(sys.argv[1]).read_text(encoding="utf-8")
    after_text = MILESTONES.read_text(encoding="utf-8")
    before_pre, before, before_order = split(before_text)
    after_pre, after, after_order = split(after_text)

    if set(before_order) != set(after_order) or before_order != after_order:
        return fail(f"section order or set changed: {before_order} -> {after_order}")

    archive_lines: dict[str, set[str]] = {}
    for mid in MIGRATED:
        path = ARCHIVE / f"{mid}.md"
        archive_lines[mid] = set(path.read_text(encoding="utf-8").splitlines()) if path.exists() else set()

    print("per-milestone removed lines (non-blank, present in before section but not after):")
    total_removed = 0
    for mid in before_order:
        removed = [l for l in nonblank(before[mid]) if l not in set(nonblank(after[mid]))]
        if mid in MIGRATED:
            found = [l for l in removed if l in archive_lines[mid]]
            print(f"  {mid}: removed={len(removed)} present_in_archive={len(found)}")
            total_removed += len(removed)
            for line in removed:
                if line not in archive_lines[mid]:
                    return fail(f"{mid}: removed line not present in .harness/archive/{mid}.md: {line!r}")
        elif removed:
            return fail(f"{mid}: lost lines but is outside M1-M9: {removed[0]!r}")

    for mid in MIGRATED:
        if mid not in after:
            return fail(f"{mid}: section missing from milestones.md")
        heading = after[mid].splitlines()[0]
        if not re.fullmatch(rf"## {re.escape(mid)}\s+—.*", heading):
            return fail(f"{mid}: unexpected heading {heading!r}")
        expected = [
            heading,
            "Status: DONE",
            f"Detail: `.harness/archive/{mid}.md`",
        ]
        if nonblank(after[mid]) != expected:
            return fail(f"{mid}: section is not exactly heading, Status: DONE, Detail stub: {nonblank(after[mid])!r}")

    for mid in UNCHANGED:
        if after[mid] != before[mid]:
            return fail(f"{mid}: section bytes changed")
    if after_pre != before_pre:
        return fail("preamble bytes changed")

    print(f"total removed non-blank lines: {total_removed}")
    print("LINE CHECK PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
