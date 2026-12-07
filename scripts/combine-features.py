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
main checkout with uncommitted changes; a feature's archive folder already
exists. When a named feature has milestones not
DONE they are listed on stderr and the script exits 3 (needs the owner's yes)
without creating anything; `--yes` continues. Exit codes: 0 done or listed, 1
refusal, 3 needs the owner's yes, 4 stopped on conflicts, 5 tests failed (fix
milestone added), 6 needs the owner's choice: update or start fresh.

When `combine/<names>` already exists the script changes nothing, prints one stderr
line `exists: ...` naming `--update` and `--fresh`, and exits 6 (this check comes
after the main-checkout check and before the archive-folder check). `--fresh NAME
NAME [...]` is the owner's "start fresh": with the main checkout on its main branch
(not on a `combine/` branch) it creates `combine/<names>-<n>`, `n` the smallest
integer from 2 for which no such branch exists, from the main checkout's current
HEAD and merges into it exactly like a first combine. It renames, deletes and moves
nothing, and it refuses when `combine/<names>` does not exist. No merge is ever run
unless a `combine/` branch is checked out.

`--update NAME NAME [...]` is the owner's "update it": it needs `combine/<names>` to
exist (else refuses, exit 1) and targets the highest-numbered such branch
(`combine/<names>-<n>`, else `combine/<names>`). The pre-checks are those of a first
combine except the exists stop and the archive-folder check (the archive folders are
already on the combined branch). It checks that branch out in the main checkout and
merges each named feature's newer commits, in the given order, exactly as a first
combine does (a feature with nothing newer is a no-op), with the same conflict steps
below. `.harness/combine.md` keeps its `Base:` line and its conflicts, shows each
feature's current merged tip under `## Merges`, and gains one `### Update <n>` entry
under `## Updates` per completed update: each feature `merged <tip>` or `no newer
commits`. An update is a record written on a branch whose `.harness/combine.md`
already has a `Base:` line, so `--continue` finishes an update too. It prints the
branch name; `--test` then tests it. `--update` and `--fresh` are mutually exclusive. The feature names of a combined branch
are its `combine/` stem, with a trailing `-<n>` stripped when `combine/<stem>`
exists, so `--continue`, `--abort`, `--record-conflict` and `--test` work on
`combine/<names>-<n>` too.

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

`--test [--full-suite]` (on a finished `combine/...` branch) tests the combined
branch. It runs every test file each feature added or changed (from the diff between
the feature's starting commit and `feature/<name>`), the guard tests, and the
project's `build_command` and `typecheck_command` where `.harness/settings.json`
has them; each command's output goes to `.harness/evidence/combine-tests/` with a
`results.md` listing command, exit status, origin and log. The whole browser suite
(`scripts/full-suite.py`) runs only with `--full-suite`, which means the owner said
yes. All pass: it commits the record and evidence and prints `ready: <branch>`
(exit 0). Any failure: it adds one fix milestone to `.harness/milestones.md` and
`.harness/state.json` (built as `/harness:full-suite` builds its own), commits, and
exits 5. It refuses (exit 1, nothing changed) off a `combine/` branch, mid-merge,
with uncommitted changes, with no `Base:` line in `.harness/combine.md`, or while a
combine fix milestone is IN_PROGRESS, REVIEW or BLOCKED.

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
import fnmatch
import json
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from requirements_ids import functional_requirement_ids  # noqa: E402

FILED = [".harness/requirements.md", ".harness/milestones.md", ".harness/state.json",
         ".harness/evidence", ".harness/tasks", ".harness/reviews"]
LIST_FILES = [".harness/guard-tests.md", ".harness/page-tests.md"]
OURS_ONLY = LIST_FILES + [".harness/combine.md"]


class Refused(Exception):
    pass


class NeedsYes(Exception):
    pass


class Exists(Exception):
    """The combined branch already exists; the owner chooses update or start fresh."""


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


def next_free(root, stem):
    n = 2
    while branch_exists(root, f"{stem}-{n}"):
        n += 1
    return f"{stem}-{n}"


def combine_names(root, branch):
    """Feature names of a combined branch: its stem, minus a trailing -<n> when combine/<stem> exists."""
    stem = branch[len("combine/"):]
    m = re.fullmatch(r"(.+)-\d+", stem)
    if m and branch_exists(root, "combine/" + m.group(1)):
        stem = m.group(1)
    return stem.split("+")


def latest_branch(root, stem):
    """The existing `stem` or `stem-<n>` branch with the largest n (plain `stem` counts as 1), or None."""
    best, found = 0, None
    for line in git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/combine/").stdout.split():
        if line == stem:
            n = 1
        else:
            m = re.fullmatch(re.escape(stem) + r"-(\d+)", line)
            n = int(m.group(1)) if m else 0
        if n > best:
            best, found = n, line
    return found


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


def check(root, names, yes=False, fresh=False, update=False):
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
    stem = "combine/" + "+".join(names)
    if update:
        if not branch_exists(root, stem):
            raise Refused(f"--update needs {stem} to exist; run without --update for a first combine.")
    elif fresh:
        if not branch_exists(root, stem):
            raise Refused(f"--fresh needs {stem} to exist; run without --fresh for a first combine.")
        current = git(root, "branch", "--show-current").stdout.strip()
        if current.startswith("combine/"):
            raise Refused(f"the main checkout is on {current}; check out the main branch first, "
                          "so the fresh combine starts from current main.")
    elif branch_exists(root, stem):
        raise Exists(f"exists: {stem} already exists; rerun with --update to update it "
                     f"or --fresh to start fresh on {next_free(root, stem)}.")
    for name in ([] if update else names):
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


def keep_ours_files(root, path):
    """Put back every file the combined branch already has under path, leaving the
    feature's new files there alone. Guards main's filed requirements against a git
    that follows main's move of requirements.md into the archive despite no-renames."""
    ours = tree_files(root, "HEAD", path)
    if ours:
        git(root, "checkout", "-q", "HEAD", "--", *ours)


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
    current = git(root, "branch", "--show-current").stdout.strip()
    if not current.startswith("combine/"):
        raise Refused(f"will not merge {ref} with {current or 'a detached HEAD'} checked out; "
                      "merges only happen on a combine/ branch.")
    if git(root, "merge-base", "--is-ancestor", ref, "HEAD", check=False).returncode == 0:
        return False
    # no-renames: main moved requirements.md into archive/; do not let a feature's edits follow it
    git(root, "merge", "--no-ff", "--no-commit", "-X", "no-renames", "-m", f"combine: merge {ref}", ref, check=False)
    if merge_head(root) is None:
        raise Refused(f"git could not start the merge of {ref}: "
                      + (git(root, "status", "--porcelain").stdout.strip() or "unknown reason"))
    restore_ours(root, FILED + OURS_ONLY)
    keep_ours_files(root, ".harness/archive")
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


def update_entries(text):
    """The `### Update <n>` blocks under `## Updates` (verbatim lines), or []."""
    lines = text.splitlines()
    if "## Updates" not in lines:
        return []
    out = []
    for line in lines[lines.index("## Updates") + 1:]:
        if line.startswith("## "):
            break
        out.append(line)
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out


def merged_since_record(root, names):
    """Names of the features merged on the combined branch after its latest record commit."""
    found = set()
    for line in git(root, "log", "--first-parent", "--format=%s").stdout.splitlines():
        if line.startswith("combine: record "):
            break
        found.update(n for n in names if line == f"combine: merge feature/{n}")
    return found


def record(root, branch, base, names, results, updated=None):
    path = root / ".harness" / "combine.md"
    text = path.read_text() if path.exists() else ""
    kept = conflict_entries(text)
    updates = update_entries(text)
    if updated is not None:
        number = sum(1 for l in updates if l.startswith("### Update ")) + 1
        updates += ([""] if updates else []) + [f"### Update {number}", ""]
        for name in names:
            if name in updated:
                tip = git(root, "rev-parse", f"feature/{name}").stdout.strip()
                updates.append(f"- `feature/{name}` \u2014 merged {tip}")
            else:
                updates.append(f"- `feature/{name}` \u2014 no newer commits")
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
    if updates:
        lines += ["## Updates", ""] + updates + [""]
    (root / ".harness").mkdir(exist_ok=True)
    path.write_text("\n".join(lines))
    (root / ".harness" / "requirements.md").write_text(combined_requirements(names, branch))
    git(root, "add", "--", ".harness/combine.md", ".harness/requirements.md")
    git(root, "commit", "-q", "-m", f"combine: record {'+'.join(names)}")


def recorded_base(root):
    """The base sha in the working tree's .harness/combine.md, or None without a `Base:` line."""
    path = root / ".harness" / "combine.md"
    m = re.search(r"(?m)^Base:\s*([0-9a-f]{7,64})\b", path.read_text()) if path.exists() else None
    return m.group(1) if m else None


def merge_all(root, branch, names, base=None):
    # a combine.md that already has a Base: line means this run updates a finished combined branch
    prior = None if base else recorded_base(root)
    for name in names:
        merge_feature(root, name)
    found, merged = combine_history(root, names)
    record(root, branch, base or prior or found, names, [(n, merged[n]) for n in names],
           merged_since_record(root, names) if prior else None)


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
    names = combine_names(root, branch)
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


FIX_OUTCOME = "The combined features' tests pass together"
OPEN_STATUSES = ("IN_PROGRESS", "REVIEW", "BLOCKED")
EVIDENCE = ".harness/evidence/combine-tests"
TEST_NAMES = ["test_*", "test-*", "*_test.*", "*.test.*", "*.spec.*"]
TEST_DIRS = {"tests", "test", "__tests__"}


class TestsFailed(Exception):
    pass


def looks_like_test(path):
    parts = PurePosixPath(path).parts
    return (any(part in TEST_DIRS for part in parts[:-1])
            or any(fnmatch.fnmatch(parts[-1], pattern) for pattern in TEST_NAMES))


def load_settings(root):
    try:
        data = json.loads((root / ".harness" / "settings.json").read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def milestone_headings(text):
    """[(id, start, end)] of each `## M<n> — ...` section in a milestones.md text."""
    found = list(re.finditer(r"(?m)^## (M[^ ]+)\s+—.*$", text))
    return [(m.group(1), m.start(), found[i + 1].start() if i + 1 < len(found) else len(text))
            for i, m in enumerate(found)]


def read_state(root):
    path = root / ".harness" / "state.json"
    if not path.exists():
        return None
    try:
        state = json.loads(path.read_text())
    except ValueError:
        raise Refused(".harness/state.json is not valid JSON.")
    if not isinstance(state, dict) or not isinstance(state.get("milestones"), dict):
        raise Refused(".harness/state.json has no milestones object.")
    return state


def combine_fix_milestones(state, md):
    """{id: status} of every combine fix milestone found in state.json or milestones.md."""
    found = {}
    for mid, m in ((state or {}).get("milestones") or {}).items():
        if isinstance(m, dict) and m.get("outcome") == FIX_OUTCOME:
            found[mid] = m.get("status")
    for mid, start, end in milestone_headings(md):
        if mid not in found and md[start:end].splitlines()[0].endswith(f"— {FIX_OUTCOME}"):
            status = re.search(r"(?m)^Status:\s*([A-Z_]+)\s*$", md[start:end])
            found[mid] = status.group(1) if status else None
    return found


def run_logged(root, command, log):
    out = subprocess.run(command, shell=True, cwd=root, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, errors="replace")
    log.write_text(out.stdout)
    return out.returncode


NOT_RUN = ('no "test_file_command" in .harness/settings.json and this file only defines test '
           'functions (pytest style, no `if __name__ == "__main__":`), so running it directly '
           'would run none of them; set "test_file_command" (for example "python3 -m pytest {file}")')


def runs_itself(root, path):
    """False for a pytest-style Python file: `python3 <path>` would define its `test_`
    functions without calling them and exit 0. Plain scripts and files with a
    __main__ guard (unittest.main and the like) do run their checks."""
    if not path.endswith(".py"):
        return True
    try:
        text = (root / path).read_text(errors="replace")
    except OSError:
        return True
    defines_tests = re.search(r"(?m)^\s*(?:async\s+)?def\s+test", text) is not None
    has_main = re.search(r"""(?m)^if\s+__name__\s*==\s*['"]__main__['"]\s*:""", text) is not None
    return has_main or not defines_tests


def feature_test_files(root, base, names):
    """({file: [feature, ...]} of test files, {file: [feature, ...]} of every added/changed file)."""
    tests, changed = {}, {}
    for name in names:
        start = git(root, "merge-base", base, f"feature/{name}").stdout.strip()
        out = git_bytes(root, "diff", "--name-only", "-z", "--diff-filter=AMR", start, f"feature/{name}")
        for path in sorted(p.decode() for p in out.split(b"\0") if p):
            if path.startswith(".harness/") or not tree_files(root, "HEAD", path):
                continue
            changed.setdefault(path, []).append(name)
            if looks_like_test(path):
                tests.setdefault(path, []).append(name)
    return tests, changed


def guard_files(root):
    path = root / ".harness" / "guard-tests.md"
    if not path.exists():
        return []
    lines = path.read_text().splitlines()
    headings = [i for i, line in enumerate(lines) if line.startswith("## ")]
    files = []
    for line in lines[(headings[-1] + 1 if headings else 0):]:
        m = re.match(r"- `([^`]+)`", line)
        if m:
            f = m.group(1).split("::")[0]
            if f not in files and (root / f).is_file():
                files.append(f)
    return files


def origin_text(owners):
    if not owners:
        return "main"
    return ("feature " if len(owners) == 1 else "features ") + ", ".join(owners)


def criterion_text(subject, kind, owners):
    if kind == "test":
        if not owners:
            return f"`{subject}` passes (from main)"
        word = "feature" if len(owners) == 1 else "features"
        return f"`{subject}` passes (from {word} " + ", ".join(f"`{o}`" for o in owners) + ")"
    return f"`{subject}` passes ({kind})"


def full_suite_failures(root, report, tests):
    """[(test name, owners)] from the full-suite report's `## Failing tests` section."""
    text = report.read_text() if report and report.is_file() else ""
    section = re.search(r"(?ms)^## Failing tests\s*\n(.*?)(?=^## |\Z)", text)
    names = [l[2:].strip() for l in (section.group(1).splitlines() if section else []) if l.startswith("- ")]
    names = [n for n in names if not n.startswith("None identified")]
    out = []
    for name in names:
        owners = []
        for f, who in tests.items():
            if f in name:
                owners += [w for w in who if w not in owners]
        out.append((name, owners))
    return out


def fix_milestone_text(mid, criteria):
    lines = "\n".join(f"- [ ] {mid}-AC{n}: {text}" for n, text in enumerate(criteria, 1))
    return (f"## {mid} — {FIX_OUTCOME}\n\nStatus: TODO\n\n### Outcome\n"
            f"{FIX_OUTCOME}; failures are listed in `{EVIDENCE}/results.md`.\n\n"
            "### Architecture\nN/A\n\n### As-Built\nN/A\n\n### Acceptance Criteria\n"
            f"{lines}\n\n### Baseline\n\n### Evidence\n\n### Validation\n\n### Review\n\n"
            "### Review Cycles\n0\n\n### Decisions\n\n### Follow-ups\n")


def fix_milestone_state(criteria_json):
    return {"outcome": FIX_OUTCOME, "status": "TODO", "review_cycles": 0, "review_override": None,
            "baseline": {"commit": "", "branch": ""}, "as_built": {"artifact": None, "result": "N/A"},
            "criteria": criteria_json, "tasks": [], "reviews": [], "findings": [], "validation": [],
            "follow_ups": []}


def insert_section(md, section, anchor, after):
    """Insert a milestone section before/after the section of `anchor` (None: at the end)."""
    heads = {mid: (start, end) for mid, start, end in milestone_headings(md)}
    if anchor in heads:
        pos = heads[anchor][1] if after else heads[anchor][0]
        if pos < len(md):
            head = md[:pos].rstrip("\n") + "\n\n"
            return head + section + "\n" + md[pos:]
    return md.rstrip("\n") + "\n\n" + section


def write_fix_milestone(root, criteria):
    """Add (or, when one is TODO, update) the combine fix milestone; return its id."""
    h = root / ".harness"
    state = read_state(root)
    md_path = h / "milestones.md"
    md = md_path.read_text() if md_path.exists() else "# Milestones\n\n"
    existing = [mid for mid, status in combine_fix_milestones(state, md).items() if status == "TODO"]
    criteria_json = lambda mid: [{"id": f"{mid}-AC{n}", "status": "PENDING", "text": text, "evidence": []}
                                 for n, text in enumerate(criteria, 1)]
    if state is None:
        state = {"schema_version": 1, "current_milestone": None, "requirements": {}, "milestones": {}}
    milestones = state["milestones"]
    if existing:
        mid = existing[0]
        if mid in milestones:
            milestones[mid]["criteria"] = criteria_json(mid)
        for found, start, end in milestone_headings(md):
            if found == mid:
                md = md[:start] + fix_milestone_text(mid, criteria).rstrip("\n") + "\n\n" + md[end:].lstrip("\n")
                md = md.rstrip("\n") + "\n"
    else:
        numbers = [int(n) for key in list(milestones) + [m for m, _, _ in milestone_headings(md)]
                   for n in re.findall(r"\d+", key)[:1]]
        mid = f"M{max(numbers, default=0) + 1}"
        current = state.get("current_milestone")
        if current in milestones and milestones[current].get("status") in OPEN_STATUSES:
            anchor, after, new_current = current, True, current
        else:
            anchor = next((k for k, v in milestones.items() if v.get("status") == "TODO"), None)
            after, new_current = False, mid
        md = insert_section(md, fix_milestone_text(mid, criteria), anchor, after)
        entry = fix_milestone_state(criteria_json(mid))
        order = list(milestones)
        at = (order.index(anchor) + (1 if after else 0)) if anchor in order else len(order)
        order.insert(at, mid)
        milestones[mid] = entry
        state["milestones"] = {k: milestones[k] for k in order}
        state["current_milestone"] = new_current
    req = h / "requirements.md"
    ids = sorted(functional_requirement_ids(req.read_text())[0]) if req.exists() else []
    state["requirements"] = {i: mid for i in ids}
    md_path.write_text(md)
    (h / "state.json").write_text(json.dumps(state, indent=2) + "\n")
    return mid


def write_tests_section(root, passed, suite_ran, fix_id):
    path = root / ".harness" / "combine.md"
    text = path.read_text()
    m = re.search(r"(?ms)^## Tests\s*\n.*?(?=^## |\Z)", text)
    if m:
        text = text[:m.start()] + text[m.end():]
    section = ["## Tests", "", f"- Result: {'PASS' if passed else 'FAIL'}",
               f"- Results: `{EVIDENCE}/results.md`",
               "- Full browser suite: " + ("run (owner said yes)" if suite_ran else "not run (no owner yes)")]
    if fix_id:
        section.append(f"- Fix milestone: {fix_id}")
    path.write_text(text.rstrip("\n") + "\n\n" + "\n".join(section) + "\n")


def test_combined(root, full_suite):
    branch = combine_branch(root)
    if merge_head(root) is not None:
        raise Refused(f"a merge is in progress on {branch}.")
    if git(root, "status", "--porcelain").stdout.strip():
        raise Refused("the tree has uncommitted changes.")
    record_path = root / ".harness" / "combine.md"
    base = re.search(r"(?m)^Base:\s*([0-9a-f]{7,64})\b", record_path.read_text()) if record_path.exists() else None
    if not base:
        raise Refused(".harness/combine.md is missing or has no Base: line.")
    state = read_state(root)
    md_path = root / ".harness" / "milestones.md"
    open_ones = [m for m, s in combine_fix_milestones(state, md_path.read_text() if md_path.exists() else "").items()
                 if s in OPEN_STATUSES]
    if open_ones:
        raise Refused(f"combine fix milestone {open_ones[0]} is still open; finish it first.")
    settings = load_settings(root)
    if full_suite and not str(settings.get("full_suite_command") or "").strip():
        raise Refused('--full-suite needs "full_suite_command" in .harness/settings.json.')
    names = combine_names(root, branch)
    tests, changed = feature_test_files(root, base.group(1), names)
    configured = str(settings.get("test_file_command") or "").strip()
    template = configured or "python3 {file}"

    # (kind, command, origin, subject, owners); kind is test / build check / type check / full browser suite
    checks = [("test", template.replace("{file}", shlex.quote(f)), origin_text(o), f, o) for f, o in tests.items()]
    for f in guard_files(root):
        if f not in tests:
            owners = changed.get(f, [])
            checks.append(("test", template.replace("{file}", shlex.quote(f)), origin_text(owners), f, owners))
    skipped = []
    for key, kind, slug in (("build_command", "build check", "build"), ("typecheck_command", "type check", "typecheck")):
        command = str(settings.get(key) or "").strip()
        if command:
            checks.append((kind, command, kind, command, []))
        else:
            skipped.append(f"- {kind}: not configured")

    evidence = root / EVIDENCE
    shutil.rmtree(evidence, ignore_errors=True)
    evidence.mkdir(parents=True)
    rows, failing = [], []

    def record_run(kind, command, origin, subject, owners, slug):
        log = evidence / f"{len(rows) + 1:02d}-{re.sub(r'[^A-Za-z0-9]+', '-', slug).strip('-')[:60] or 'check'}.log"
        if kind == "test" and not configured and not runs_itself(root, subject):
            # Running a pytest-style module directly defines its tests without running them
            # and exits 0, so its exit status proves nothing.
            log.write_text(NOT_RUN + "\n")
            rows.append(f"- `{command}` — not run: {NOT_RUN} — origin: {origin} — log: `{log.relative_to(root)}`")
            failing.append(criterion_text(subject, kind, owners))
            return
        status = run_logged(root, command, log)
        rows.append(f"- `{command}` — exit {status} — origin: {origin} — log: `{log.relative_to(root)}`")
        if status != 0:
            failing.append(criterion_text(subject, kind, owners))

    for kind, command, origin, subject, owners in checks:
        record_run(kind, command, origin, subject, owners, subject if kind == "test" else kind)
    if full_suite:
        script = Path(__file__).resolve().parent / "full-suite.py"
        log = evidence / f"{len(rows) + 1:02d}-full-suite.log"
        command = f"{shlex.quote(sys.executable)} {shlex.quote(str(script))} --root {shlex.quote(str(root))}"
        out = subprocess.run(command, shell=True, cwd=root, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, errors="replace")
        log.write_text(out.stdout)
        shown = f"python3 scripts/full-suite.py --root {root}"
        rows.append(f"- `{shown}` — exit {out.returncode} — origin: full browser suite — log: `{log.relative_to(root)}`")
        if out.returncode != 0:
            m = re.search(r"report (\S.*)$", out.stdout, re.M)
            names_failed = full_suite_failures(root, Path(m.group(1).strip()) if m else None, tests)
            for name, owners in names_failed:
                word = "from main" if not owners else "from feature" + ("s " if len(owners) > 1 else " ") + ", ".join(f"`{o}`" for o in owners)
                failing.append(f"`{name}` passes (full browser suite, {word})")
            if not names_failed:
                failing.append("`scripts/full-suite.py` passes (full browser suite, from main)")
    passed = not failing
    (evidence / "results.md").write_text("\n".join(
        [f"# Combine tests: {branch}", "", f"Result: {'PASS' if passed else 'FAIL'}", "", "## Commands", ""]
        + rows + skipped) + "\n")

    add = [".harness/combine.md", EVIDENCE] + ([".harness/full-suite"] if full_suite else [])
    if passed:
        write_tests_section(root, True, full_suite, None)
        message = f"combine: tests pass on {branch}"
    else:
        fix_id = write_fix_milestone(root, failing)
        write_tests_section(root, False, full_suite, fix_id)
        add += [".harness/milestones.md", ".harness/state.json"]
        message = f"combine: tests fail on {branch}; fix milestone {fix_id}"
    git(root, "add", "--", *add)
    if git(root, "diff", "--cached", "--quiet", check=False).returncode != 0:
        git(root, "commit", "-q", "-m", message)
    if passed:
        print(f"ready: {branch}")
        return
    print(f"fix milestone: {fix_id}")
    for text in failing:
        print(f"failing: {text}")
    raise TestsFailed()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("names", nargs="*", help="feature names, in merge order")
    ap.add_argument("--root", default=".", help="main checkout (default: current directory)")
    ap.add_argument("--yes", action="store_true",
                    help="the owner said yes to combining features with milestones not DONE")
    ap.add_argument("--record-conflict", action="store_true", help="record a settled conflict in .harness/combine.md")
    ap.add_argument("--continue", dest="resume", action="store_true", help="continue after the conflicts are settled")
    ap.add_argument("--abort", action="store_true", help="abort the merge in progress")
    ap.add_argument("--test", action="store_true", help="test the finished combined branch")
    ap.add_argument("--fresh", action="store_true",
                    help="with names: combine/<names> exists and the owner chose to start fresh on combine/<names>-<n>")
    ap.add_argument("--update", action="store_true",
                    help="with names: combine/<names> exists and the owner chose to update it with the features' newer commits")
    ap.add_argument("--full-suite", action="store_true",
                    help="with --test: the owner said yes to the whole browser suite")
    for field in ("file", "ours", "theirs", "resolution", "decided-by"):
        ap.add_argument(f"--{field}")
    args = ap.parse_args()
    if sum([args.record_conflict, args.resume, args.abort, args.test, bool(args.names)]) > 1:
        ap.error("--record-conflict, --continue, --abort, --test and feature names are mutually exclusive")
    if args.fresh and not args.names:
        ap.error("--fresh is only valid with feature names")
    if args.update and not args.names:
        ap.error("--update is only valid with feature names")
    if args.update and args.fresh:
        ap.error("--update and --fresh are mutually exclusive")
    if args.full_suite and not args.test:
        ap.error("--full-suite is only valid with --test")
    root = Path(args.root).resolve()
    if not (args.names or args.record_conflict or args.resume or args.abort or args.test):
        list_features(root)
        return 0
    names = args.names
    branch = "combine/" + "+".join(names)
    try:
        if args.record_conflict:
            record_conflict(root, args)
            return 0
        if args.test:
            test_combined(root, args.full_suite)
            return 0
        if args.abort:
            abort_combine(root)
            return 0
        if args.resume:
            branch = continue_combine(root)
        else:
            check(root, names, args.yes, args.fresh, args.update)
            if args.update:
                branch = latest_branch(root, branch)
                git(root, "checkout", "-q", branch)
                merge_all(root, branch, names)
            else:
                if args.fresh:
                    branch = next_free(root, branch)
                base = git(root, "rev-parse", "HEAD").stdout.strip()
                git(root, "checkout", "-q", "-b", branch)
                merge_all(root, branch, names, base)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    except Exists as exc:
        print(exc, file=sys.stderr)
        return 6
    except NeedsYes:
        return 3
    except TestsFailed:
        return 5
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
