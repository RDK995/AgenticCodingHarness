#!/usr/bin/env python3
"""Combine two or more finished features into one branch for a joint review.

`combine-features.py [--root DIR] NAME NAME [NAME ...]` creates
`combine/<name>+<name>[+...]` from the main checkout's current HEAD, in the main
checkout itself, and merges `feature/<name>` into it one at a time, in the order
given. Each feature's `.harness/requirements.md`, `milestones.md`, `state.json`,
`evidence/`, `tasks/` and `reviews/` are not merged line by line: they are filed
byte for byte under `.harness/archive/features/<name>/`. A feature whose tip is
already contained in the combined branch is a no-op, and is recorded as one.
Once every feature is in, `.harness/combine.md` records the base, the order, each
merge and the conflicts, and is committed on top.

Refusals are one stderr line, exit 1, and create nothing: a named feature branch
is missing, the combined branch already exists, or a feature's archive folder
already exists. Fewer than two names exits 2. A conflict in code is not handled
yet: the merge is aborted, the files are named, and the combine stops with exit 1
(earlier merges stay committed).

The guard-test and page-test lists are combined as the union of the combined
branch's entries and every feature's entries, in merge order, without duplicate
lines (a placeholder `- None yet` is not an entry). The record commit also
writes the combined branch's `.harness/requirements.md`, which names the
features and their merge order and requires that every feature's
acceptance-criteria tests pass together.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

FILED = [".harness/requirements.md", ".harness/milestones.md", ".harness/state.json",
         ".harness/evidence", ".harness/tasks", ".harness/reviews"]
LIST_FILES = [".harness/guard-tests.md", ".harness/page-tests.md"]
OURS_ONLY = LIST_FILES + [".harness/combine.md"]


class Refused(Exception):
    pass


def git(cwd, *args, check=True):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=check)


def git_bytes(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, check=True).stdout


PLACEHOLDER = "- None yet"
NONE_YET = "- None yet."


def merge_list(ours: str | None, theirs: str | None) -> str | None:
    """Return the combined content of one list file (None means the file is absent).

    The list section is the lines after the last `## ` heading. The result keeps
    ours up to and including that heading, then a blank line, then ours' entries
    followed by theirs' entries not already present (compared with trailing
    whitespace stripped). Placeholders are not entries; with no entries the
    section is `- None yet.`. Non-entry lines in the section are dropped.
    """
    if ours is None or theirs is None:
        return ours if theirs is None else theirs

    def split(text):
        lines = text.splitlines()
        headings = [i for i, line in enumerate(lines) if line.startswith("## ")]
        cut = headings[-1] + 1 if headings else 0
        entries = [line.rstrip() for line in lines[cut:]
                   if line.startswith("- ") and not line.startswith(PLACEHOLDER)]
        return lines[:cut], entries

    head, entries = split(ours)
    seen = set()
    merged = []
    for entry in entries + split(theirs)[1]:
        if entry not in seen:
            seen.add(entry)
            merged.append(entry)
    section = merged or [NONE_YET]
    prefix = head + [""] if head else []
    return "\n".join(prefix + section) + "\n"


def combined_requirements(names, branch):
    joined = ", ".join(names)
    return "\n".join([
        "# Requirements", "",
        "## Goal", "",
        f"Combine the features {joined} on `{branch}`, merged in this order: {joined}. "
        "Each feature's own requirements, milestones and evidence are filed under "
        "`.harness/archive/features/<name>/`.", "",
        "## Functional Requirements", "",
        f"- [FR1] Every combined feature's acceptance-criteria tests pass together on `{branch}`: {joined}.", "",
        "## Acceptance Criteria", "",
        f"- AC1 (FR1): on `{branch}`, every test file each feature added or changed passes, "
        "together with the guard tests.", "",
        "## Open Questions", "",
        "None", "",
    ])


def branch_exists(root, branch):
    return git(root, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}", check=False).returncode == 0


def tree_files(root, rev, path):
    out = git_bytes(root, "ls-tree", "-r", "-z", "--name-only", rev, "--", path)
    return [p.decode() for p in out.split(b"\0") if p]


def show_text(root, rev, path):
    if not tree_files(root, rev, path):
        return None
    return git_bytes(root, "show", f"{rev}:{path}").decode()


def check(root, names):
    for name in names:
        if not branch_exists(root, f"feature/{name}"):
            raise Refused(f"branch feature/{name} does not exist")
    if branch_exists(root, "combine/" + "+".join(names)):
        raise Refused(f"branch combine/{'+'.join(names)} already exists")
    for name in names:
        if tree_files(root, "HEAD", f".harness/archive/features/{name}"):
            raise Refused(f".harness/archive/features/{name}/ already exists")


def restore_ours(root, paths):
    """Put each path back to the combined branch's version, resolving any conflict on it."""
    for path in paths:
        ours = set(tree_files(root, "HEAD", path))
        current = set(git(root, "ls-files", "--", path).stdout.splitlines())
        for p in sorted(current - ours):
            git(root, "rm", "-q", "-f", "--ignore-unmatch", "--", p)
            (root / p).unlink(missing_ok=True)
        if ours:
            git(root, "checkout", "-q", "HEAD", "--", *sorted(ours))


def file_state(root, name):
    dest = root / ".harness" / "archive" / "features" / name
    for path in FILED:
        for p in tree_files(root, f"feature/{name}", path):
            target = dest / p[len(".harness/"):]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(git_bytes(root, "cat-file", "blob", f"feature/{name}:{p}"))
    if dest.exists():
        git(root, "add", "--", str(dest.relative_to(root)))


def merge_lists(root, name):
    for path in LIST_FILES:
        result = merge_list(show_text(root, "HEAD", path), show_text(root, f"feature/{name}", path))
        if result is None:
            git(root, "rm", "-q", "-f", "--ignore-unmatch", "--", path)
            (root / path).unlink(missing_ok=True)
        else:
            (root / path).write_text(result)
            git(root, "add", "--", path)


def merge_feature(root, name):
    """Merge one feature; return False when it was a no-op."""
    ref = f"feature/{name}"
    if git(root, "merge-base", "--is-ancestor", ref, "HEAD", check=False).returncode == 0:
        return False
    # no-renames: main moved requirements.md into archive/; do not let a feature's edits follow it
    git(root, "merge", "--no-ff", "--no-commit", "-X", "no-renames", "-m", f"combine: merge {ref}", ref, check=False)
    if git(root, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).returncode != 0:
        raise Refused(f"git could not start the merge of {ref}: "
                      + (git(root, "status", "--porcelain").stdout.strip() or "unknown reason"))
    restore_ours(root, FILED + OURS_ONLY)
    file_state(root, name)
    merge_lists(root, name)
    unmerged = git(root, "diff", "--name-only", "--diff-filter=U").stdout.split()
    if unmerged:
        git(root, "merge", "--abort")
        raise Refused(f"merging {ref} conflicts in {', '.join(unmerged)}; "
                      "conflict handling is not supported yet")
    git(root, "commit", "-q", "--no-edit")
    return True


def record(root, branch, base, names, results):
    lines = [f"# Combine: {'+'.join(names)}", "", f"Branch: `{branch}`",
             f"Base: {base} (main checkout HEAD when the combine started)",
             f"Order: {', '.join(names)}", "", "## Merges", ""]
    for name, merged in results:
        if merged:
            tip = git(root, "rev-parse", f"feature/{name}").stdout.strip()
            lines.append(f"- `feature/{name}` — merged {tip}")
        else:
            lines.append(f"- `feature/{name}` — no-op: no commits beyond its starting point "
                         "(already contained in the combined branch)")
    lines += ["", "## Conflicts", "", "- None.", ""]
    (root / ".harness").mkdir(exist_ok=True)
    (root / ".harness" / "combine.md").write_text("\n".join(lines))
    (root / ".harness" / "requirements.md").write_text(combined_requirements(names, branch))
    git(root, "add", "--", ".harness/combine.md", ".harness/requirements.md")
    git(root, "commit", "-q", "-m", f"combine: record {'+'.join(names)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("names", nargs="*", help="feature names, in merge order")
    ap.add_argument("--root", default=".", help="main checkout (default: current directory)")
    args = ap.parse_args()
    if len(args.names) < 2:
        print("refused: name at least two features to combine", file=sys.stderr)
        return 2
    root = Path(args.root).resolve()
    names = args.names
    branch = "combine/" + "+".join(names)
    try:
        check(root, names)
        base = git(root, "rev-parse", "HEAD").stdout.strip()
        git(root, "checkout", "-q", "-b", branch)
        results = [(name, merge_feature(root, name)) for name in names]
        record(root, branch, base, names, results)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    print(branch)
    return 0


if __name__ == "__main__":
    sys.exit(main())
