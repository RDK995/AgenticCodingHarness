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
refusal, 3 needs the owner's yes, 4 stopped on conflicts.

A conflict in code does not abort the combine. The merge of `feature/<name>` is left
in progress (`.harness/` already settled and staged), stderr names each conflicted
file as `conflict: <path>` and what to do next, and the script exits 4. Earlier
merges stay committed. Three steps take it from there:

- `--record-conflict --file PATH --ours TEXT --theirs TEXT --resolution TEXT
  --decided-by {skill,owner}` appends one entry under `## Conflicts` in
  `.harness/combine.md` and stages it, so it is committed with the merge. It refuses
  (exit 1) with no combine merge in progress or with any field empty.
- `--continue` (on the `combine/...` branch) refuses (exit 1) while a file is still
  unmerged, still holds conflict markers, or has no recorded entry; otherwise it
  commits the merge, merges the remaining features (exit 4 again on a new conflict)
  and writes the record commit.
- `--abort` aborts the merge in progress, leaving the branch with the merges already
  committed and nothing half-merged. With no merge in progress it says so, exit 0.

The three steps and feature names are mutually exclusive.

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


class Stopped(Exception):
    """A merge stopped on conflicts and was left in progress."""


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


def merge_head(root):
    out = git(root, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False)
    return out.stdout.strip() if out.returncode == 0 else None


def conflict_state(root):
    """Path of the file that remembers which files a stopped merge conflicted in."""
    return Path(git(root, "rev-parse", "--path-format=absolute", "--git-path", "COMBINE_CONFLICTS").stdout.strip())


def merging_feature(root):
    """Name of the feature whose merge is in progress, or None."""
    head = merge_head(root)
    for line in git(root, "for-each-ref", "--format=%(objectname) %(refname:short)", "refs/heads/feature/").stdout.splitlines():
        sha, ref = line.split(" ", 1)
        if sha == head:
            return ref[len("feature/"):]
    return None


def merge_feature(root, name):
    """Merge one feature; return False when it was a no-op. Raise Stopped on code conflicts."""
    ref = f"feature/{name}"
    if git(root, "merge-base", "--is-ancestor", ref, "HEAD", check=False).returncode == 0:
        return False
    # no-renames: main moved requirements.md into archive/; do not let a feature's edits follow it
    git(root, "merge", "--no-ff", "--no-commit", "-X", "no-renames", "-m", f"combine: merge {ref}", ref, check=False)
    if merge_head(root) is None:
        raise Refused(f"git could not start the merge of {ref}: "
                      + (git(root, "status", "--porcelain").stdout.strip() or "unknown reason"))
    restore_ours(root, FILED + OURS_ONLY)
    file_state(root, name)
    merge_lists(root, name)
    unmerged = git(root, "diff", "--name-only", "--diff-filter=U").stdout.split()
    if unmerged:
        conflict_state(root).write_text("\n".join(unmerged) + "\n")
        raise Stopped(unmerged)
    git(root, "commit", "-q", "--no-edit")
    return True


def conflict_entries(text):
    """The bullet lines under `## Conflicts` (a `- None.` placeholder is not an entry)."""
    lines = text.splitlines()
    if "## Conflicts" not in lines:
        return []
    out = []
    for line in lines[lines.index("## Conflicts") + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("- ") and line.strip() != "- None.":
            out.append(line)
    return out


def combine_history(root, names):
    """Return (base, {name: merged}) read from the combined branch's first-parent history."""
    log = git(root, "log", "--first-parent", "--format=%H %s").stdout.splitlines()
    base = git(root, "rev-parse", "HEAD").stdout.strip()
    merged = {}
    for line in log:
        sha, subject = line.split(" ", 1)
        for name in names:
            if subject == f"combine: merge feature/{name}":
                merged[name] = True
                base = git(root, "rev-parse", f"{sha}^1").stdout.strip()
    return base, {name: merged.get(name, False) for name in names}


def record(root, branch, base, names, results):
    path = root / ".harness" / "combine.md"
    kept = conflict_entries(path.read_text()) if path.exists() else []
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
    lines += ["", "## Conflicts", ""] + (kept or ["- None."]) + [""]
    (root / ".harness").mkdir(exist_ok=True)
    path.write_text("\n".join(lines))
    (root / ".harness" / "requirements.md").write_text(combined_requirements(names, branch))
    git(root, "add", "--", ".harness/combine.md", ".harness/requirements.md")
    git(root, "commit", "-q", "-m", f"combine: record {'+'.join(names)}")


def merge_all(root, branch, names, base=None):
    for name in names:
        merge_feature(root, name)
    found, merged = combine_history(root, names)
    record(root, branch, base or found, names, [(n, merged[n]) for n in names])


def combine_branch(root):
    branch = git(root, "branch", "--show-current").stdout.strip()
    if not branch.startswith("combine/"):
        raise Refused("not on a combine/ branch.")
    return branch


def record_conflict(root, args):
    branch = combine_branch(root)
    fields = {"file": args.file, "ours": args.ours, "theirs": args.theirs, "resolution": args.resolution}
    for key, value in fields.items():
        if not (value or "").strip():
            raise Refused(f"--{key} must not be empty.")
    if args.decided_by not in ("skill", "owner"):
        raise Refused("--decided-by must be skill or owner.")
    if merge_head(root) is None:
        raise Refused(f"no merge is in progress on {branch}.")
    name = merging_feature(root)
    if name is None:
        raise Refused("the merge in progress is not a feature/<name> merge.")
    clean = {k: " ".join(v.split()) for k, v in fields.items()}
    entry = (f"- `{clean['file']}` (merging `feature/{name}`) — ours: {clean['ours']}; "
             f"theirs: {clean['theirs']}; resolved: {clean['resolution']}; decided by: {args.decided_by}")
    path = root / ".harness" / "combine.md"
    lines = path.read_text().splitlines() if path.exists() else ["# Combine", ""]
    if "## Conflicts" not in lines:
        lines += ["", "## Conflicts", ""] if lines and lines[-1] else ["## Conflicts", ""]
    at = lines.index("## Conflicts") + 1
    end = next((i for i in range(at, len(lines)) if lines[i].startswith("## ")), len(lines))
    section = [l for l in lines[at:end] if l.strip() and l.strip() != "- None."]
    lines[at:end] = [""] + section + [entry] + ([""] if end < len(lines) else [])
    (root / ".harness").mkdir(exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
    git(root, "add", "--", ".harness/combine.md")


def continue_combine(root):
    branch = combine_branch(root)
    names = branch[len("combine/"):].split("+")
    if merge_head(root) is not None:
        state = conflict_state(root)
        paths = state.read_text().split() if state.exists() else []
        paths = sorted(set(paths + git(root, "diff", "--name-only", "--diff-filter=U").stdout.split()))
        unmerged = git(root, "diff", "--name-only", "--diff-filter=U").stdout.split()
        if unmerged:
            raise Refused(f"still unmerged: {', '.join(unmerged)}; settle and `git add` each file.")
        marked = []
        for p in paths:
            f = root / p
            if f.is_file() and any(l.startswith(("<<<<<<< ", ">>>>>>> "))
                                   for l in f.read_text(errors="replace").splitlines()):
                marked.append(p)
        if marked:
            raise Refused(f"conflict markers remain in {', '.join(marked)}.")
        name = merging_feature(root)
        path = root / ".harness" / "combine.md"
        entries = conflict_entries(path.read_text()) if path.exists() else []
        unrecorded = [p for p in paths if not any(e.startswith(f"- `{p}` (merging `feature/{name}`)") for e in entries)]
        if unrecorded:
            raise Refused(f"no recorded entry for {', '.join(unrecorded)}; run --record-conflict for each.")
        git(root, "commit", "-q", "--no-edit")
        state.unlink(missing_ok=True)
    merge_all(root, branch, names)
    return branch


def abort_combine(root):
    branch = combine_branch(root)
    head = merge_head(root)
    if head is None:
        print(f"no merge is in progress on {branch}; nothing to abort.")
        return
    name = merging_feature(root)
    git(root, "merge", "--abort")
    conflict_state(root).unlink(missing_ok=True)
    print(f"abandoned the merge of feature/{name or head}; {branch} keeps the merges already committed.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("names", nargs="*", help="feature names, in merge order")
    ap.add_argument("--root", default=".", help="main checkout (default: current directory)")
    ap.add_argument("--yes", action="store_true",
                    help="the owner said yes to combining features with milestones not DONE")
    ap.add_argument("--record-conflict", action="store_true", help="record a settled conflict in .harness/combine.md")
    ap.add_argument("--continue", dest="resume", action="store_true", help="continue after the conflicts are settled")
    ap.add_argument("--abort", action="store_true", help="abort the merge in progress")
    for field in ("file", "ours", "theirs", "resolution", "decided-by"):
        ap.add_argument(f"--{field}")
    args = ap.parse_args()
    if sum([args.record_conflict, args.resume, args.abort, bool(args.names)]) > 1:
        ap.error("--record-conflict, --continue, --abort and feature names are mutually exclusive")
    root = Path(args.root).resolve()
    if not (args.names or args.record_conflict or args.resume or args.abort):
        list_features(root)
        return 0
    names = args.names
    branch = "combine/" + "+".join(names)
    try:
        if args.record_conflict:
            record_conflict(root, args)
            return 0
        if args.abort:
            abort_combine(root)
            return 0
        if args.resume:
            branch = continue_combine(root)
        else:
            check(root, names, args.yes)
            base = git(root, "rev-parse", "HEAD").stdout.strip()
            git(root, "checkout", "-q", "-b", branch)
            merge_all(root, branch, names, base)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    except NeedsYes:
        return 3
    except Stopped as stop:
        for path in stop.args[0]:
            print(f"conflict: {path}", file=sys.stderr)
        print("settle each file, record it with --record-conflict, then run --continue; "
              "or run --abort.", file=sys.stderr)
        return 4
    print(branch)
    return 0


if __name__ == "__main__":
    sys.exit(main())
