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

With no names it only lists every feature worktree (a worktree on a branch
`feature/<name>`), one line each: name, worktree path, branch, milestones DONE out
of total (from the worktree's `.harness/state.json`) and `loop running` or `no
loop`. It changes nothing.

Before anything is created, with names, these pre-checks run in order; each
refusal is one stderr line `refused: ...` naming the feature and the reason, exit
1, and creates nothing: fewer than two names; a named feature with no
`feature/<name>` branch or no worktree on it; a named feature with a loop running;
a named feature's worktree with uncommitted changes outside `.harness/loop/`; the
main checkout with uncommitted changes; the combined branch already exists; a
feature's archive folder already exists. When a named feature has milestones not
DONE they are listed on stderr and the script exits 3 (needs the owner's yes)
without creating anything; `--yes` continues. Exit codes: 0 done or listed, 1
refusal, 3 needs the owner's yes. A conflict in code is not handled yet: the merge
is aborted, the files are named, and the combine stops with exit 1 (earlier merges
stay committed).

The guard-test and page-test lists are combined as the union of the combined
branch's entries and every feature's entries, in merge order, without duplicate
lines (a placeholder `- None yet` is not an entry). The record commit also
writes the combined branch's `.harness/requirements.md`, which names the
features and their merge order and requires that every feature's
acceptance-criteria tests pass together.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

FILED = [".harness/requirements.md", ".harness/milestones.md", ".harness/state.json",
         ".harness/evidence", ".harness/tasks", ".harness/reviews"]
LIST_FILES = [".harness/guard-tests.md", ".harness/page-tests.md"]
OURS_ONLY = LIST_FILES + [".harness/combine.md"]


class Refused(Exception):
    pass


class NeedsYes(Exception):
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


def feature_worktrees(root):
    """Return [(name, path)] for every worktree on a `feature/<name>` branch, in `git worktree list` order."""
    found, path = [], None
    for line in git(root, "worktree", "list", "--porcelain").stdout.splitlines():
        if line.startswith("worktree "):
            path = Path(line[len("worktree "):])
        elif line.startswith("branch refs/heads/feature/"):
            found.append((line[len("branch refs/heads/feature/"):], path))
    return found


def load_loop():
    spec = importlib.util.spec_from_file_location(
        "implement_loop", Path(__file__).resolve().parent / "implement-loop.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def loop_running(loop, worktree):
    """Read-only: unlike the loop's own running_driver, never deletes a stale pid file."""
    pid = loop.read_pid(worktree)
    return pid is not None and loop.is_driver(pid)


def milestones(worktree):
    """Return {id: status} from the worktree's .harness/state.json; empty when absent or unreadable."""
    try:
        found = json.loads((worktree / ".harness" / "state.json").read_text()).get("milestones")
        return {k: v.get("status") for k, v in found.items()}
    except (OSError, ValueError, AttributeError):
        return {}


def list_features(root):
    loop = load_loop()
    rows = feature_worktrees(root)
    if not rows:
        print("no feature worktrees")
    for name, path in rows:
        found = milestones(path)
        done = sum(1 for status in found.values() if status == "DONE")
        state = "loop running" if loop_running(loop, path) else "no loop"
        print(f"{name}  {path}  feature/{name}  {done}/{len(found)} milestones DONE  {state}")


def dirty_outside_loop(worktree):
    out = git(worktree, "status", "--porcelain", "-uall").stdout.splitlines()
    return any(not line[3:].split(" -> ")[-1].startswith(".harness/loop/") for line in out)


def unfinished(worktree):
    return [(m, s) for m, s in milestones(worktree).items() if s != "DONE"]


def check(root, names, yes=False):
    if len(names) < 2:
        raise Refused("at least two features are needed to combine")
    worktrees = dict(feature_worktrees(root))
    for name in names:
        if not branch_exists(root, f"feature/{name}"):
            raise Refused(f"feature {name} has no branch feature/{name}.")
        if name not in worktrees:
            raise Refused(f"feature {name} has no worktree.")
    loop = load_loop()
    for name in names:
        if loop_running(loop, worktrees[name]):
            raise Refused(f"feature {name} has a loop running; stop it before combining.")
    for name in names:
        if dirty_outside_loop(worktrees[name]):
            raise Refused(f"feature {name} has uncommitted changes in its worktree.")
    if git(root, "status", "--porcelain").stdout.strip():
        raise Refused("the main checkout has uncommitted changes.")
    if branch_exists(root, "combine/" + "+".join(names)):
        raise Refused(f"branch combine/{'+'.join(names)} already exists")
    for name in names:
        if tree_files(root, "HEAD", f".harness/archive/features/{name}"):
            raise Refused(f".harness/archive/features/{name}/ already exists")
    pending = [(name, unfinished(worktrees[name])) for name in names]
    pending = [(name, items) for name, items in pending if items]
    if pending and not yes:
        for name, items in pending:
            listed = ", ".join(f"{m} ({s})" for m, s in items)
            print(f"feature {name} has milestones not DONE: {listed}.", file=sys.stderr)
        print("rerun with --yes only if the owner says yes.", file=sys.stderr)
        raise NeedsYes()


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
    ap.add_argument("--yes", action="store_true",
                    help="the owner said yes to combining features with milestones not DONE")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not args.names:
        list_features(root)
        return 0
    names = args.names
    branch = "combine/" + "+".join(names)
    try:
        check(root, names, args.yes)
        base = git(root, "rev-parse", "HEAD").stdout.strip()
        git(root, "checkout", "-q", "-b", branch)
        results = [(name, merge_feature(root, name)) for name in names]
        record(root, branch, base, names, results)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    except NeedsYes:
        return 3
    print(branch)
    return 0


if __name__ == "__main__":
    sys.exit(main())
