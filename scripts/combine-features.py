#!/usr/bin/env python3
"""Combine two or more finished features into one branch for a joint review.

`combine-features.py [--root DIR] NAME NAME [NAME ...]` creates
`combine/<name>+<name>[+...]` from the main checkout's current HEAD, in the main
checkout itself, and merges `feature/<name>` into it one at a time, in the order
given. Each feature's `.harness/requirements.md`, `milestones.md`, `state.json`,
`evidence/`, `tasks/` and `reviews/` are not merged line by line: they are filed
byte for byte under `.harness/archive/features/<name>/` (its requirement changes are
also merged into the combined document, see below). A feature whose tip is
already contained in the combined branch is a no-op, and is recorded as one.
Once every feature is in, `.harness/combine.md` records the base, the order, each
merge and the conflicts, and is committed on top.

With no names it only lists every feature worktree (a worktree on a branch
`feature/<name>`), one line each: name, worktree path, branch, milestones DONE out
of total (from the worktree's `.harness/state.json`) and `loop running` or `no
loop`. It also lists, after those, every left-behind feature worktree (a worktree at
`<main>.features/<name>` whose branch `feature/<name>` exists but is not checked out
there), marked `on <branch>, feature/<name> <N> behind`, `... has diverged`, or with
`detached HEAD` for the branch. It changes nothing.

Before anything is created, with names, these pre-checks run in order; each
refusal is one stderr line `refused: ...` naming the feature and the reason, exit
1, and creates nothing: fewer than two names; a named feature with no
`feature/<name>` branch or no worktree on it (a left-behind worktree, see below, is
refused saying it can be caught up unless `--catch-up` is given and it is safe); a
named feature with a loop running;
a named feature's worktree with uncommitted changes outside `.harness/loop/`; the
main checkout with uncommitted changes; a feature's archive folder already
exists. When a named feature has milestones not
DONE they are listed on stderr and the script exits 3 (needs the owner's yes)
without creating anything; `--yes` continues. Exit codes: 0 done or listed, 1
refusal, 3 needs the owner's yes, 4 stopped on conflicts, 5 tests failed (fix
milestone added), 6 needs the owner's choice: update or start fresh, 7 the combined plan has
problems.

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

`--catch-up` is the owner's "yes" to a left-behind feature named in the combine (its
worktree is on another branch or a detached HEAD, `feature/<name>` exists). It is
separate from `--yes`. Only when `feature/<name>` is an ancestor of the worktree's HEAD,
its loop is not running and its worktree has no uncommitted changes outside
`.harness/loop/` (else refused naming the condition, `diverged` included), and only after
every other pre-check and the `--yes` stop have passed, is `feature/<name>` fast-forwarded
to that HEAD and the worktree switched back onto it, before any `combine/` branch is
created. The branch the worktree was on is kept. This owner-approved fast-forward is the
one exception to never moving a feature branch; without `--catch-up` nothing moves.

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
branch. It runs the project's `build_command` first and `typecheck_command` next,
where `.harness/settings.json` has them, then every test file each feature added or
changed (from the diff between the feature's starting commit and `feature/<name>`)
and the guard tests; when the build fails no test runs, so browser tests never serve
a stale build. Each test file runs with the command of the first `test_file_commands`
entry (`[{"glob": ..., "command": ...}]`, `**/` any directories) whose glob matches,
else `test_file_command`; files sharing a configured command run in one process with
all of them in place of `{file}`. Only a `.py` file falls back to `python3 {file}`,
one process per file. It refuses before running anything when a test file has no
command, or a tracked `package.json` has a `build` script and `build_command` is not
set. When two or more test runs fail and every failure is the same runner error
(same exit status, last line a `SyntaxError`, `command not found` and the like) it
refuses with `test command misconfigured` and commits nothing. Each command's output
goes to `.harness/evidence/combine-tests/` with a `results.md` listing command, exit
status, origin and log. The whole browser suite
(`scripts/full-suite.py`) runs only with `--full-suite`, which means the owner said
yes. All pass: it commits the record and evidence and prints `ready: <branch>`
(exit 0). Any failure: it adds one fix milestone to `.harness/milestones.md` and
`.harness/state.json` (built as `/harness:full-suite` builds its own), commits, and
exits 5. Its id is one past every milestone id in the combined branch's state, the
features' branches and everything under `.harness/archive/`, and is no prefix of
any of them; the requirements-to-milestone map is left as it is. It refuses (exit 1, nothing changed) off a `combine/` branch, mid-merge,
with uncommitted changes, with no `Base:` line in `.harness/combine.md`, or while a
combine fix milestone is IN_PROGRESS, REVIEW or BLOCKED.

The guard-test and page-test lists are combined as the union of the combined
branch's entries and every feature's entries, in merge order, without duplicate
lines (a placeholder `- None yet` is not an entry). `.harness/requirements.md` on
the combined branch is main's document (or, when the split filed all of it under
`.harness/archive/feature-split*/`, that whole document), with each feature's
requirement changes merged in: items it changed, added or removed since its share
was written (or since its last merge, on an update), and the items the split took out
put back where they stood. An item or section both sides changed is a conflict in
that file, settled like any other. The combine's own goal, that every feature's
acceptance-criteria tests pass together, is in `.harness/combine.md`, never in
`.harness/requirements.md`.

Each merge also records the feature in the combined plan: one `Built on
feature/<name>` milestone in `.harness/milestones.md` and `.harness/state.json`, with
a fresh id (features plan apart and may number alike), owning each of the feature's
requirement ids no milestone owns yet (existing ownership is never rewritten). It is
DONE when every one of the feature's own milestones is DONE, else DEFERRED; an update
refreshes it. The feature's own plan stays filed in the archive. `--adopt-plans`
does the same, on the current branch, for every feature filed under
`.harness/archive/features/` (a branch combined before this existed), and commits.

A feature may have been branched from a plan that already held its milestones. Such a
milestone (same id and outcome as where the two branches met) that is DONE on the
feature and not on the combined branch takes the feature's record, its artifact paths
pointed at the archive; one the combined branch has DONE is never changed.

A feature's archived milestones (`.harness/archive/M<n>.md`) stay at that path only when
the combined plan points there and the combined branch has no file of its own there;
otherwise they are filed unchanged under `.harness/archive/features/<name>/archive/`, and
the feature's filed milestones.md points to them there, so they never take a number the
combined plan uses for other work. A milestone that took the feature's DONE record points
there too.

Last, the combined plan is checked: `check-state.py`, plus every shared milestone a
feature finished or replaced that is still open here. Each problem the base commit did
not already have is one stderr line `plan: ...`, and the script exits 7 with the merges
and the record committed. `--test` makes the same check first and exits 7 before running
anything, so the plan is put right before the branch is tested or built on.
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
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from requirements_ids import functional_requirement_ids  # noqa: E402
from requirements_doc import merge_feature as merge_requirement_changes  # noqa: E402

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


class PlanProblems(Exception):
    """The combined plan contradicts itself or has lost finished work."""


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


def left_behind(root):
    """Records for linked worktrees at `<root>.features/<name>` whose `feature/<name>` branch exists
    but is not checked out there, in `git worktree list` order. Read-only git commands only."""
    features_dir = root.resolve().parent / f"{root.resolve().name}.features"
    blocks, cur = [], None
    for line in git(root, "worktree", "list", "--porcelain").stdout.splitlines():
        if line.startswith("worktree "):
            cur = {"path": Path(line[len("worktree "):]), "head": None, "branch": None, "skip": False}
            blocks.append(cur)
        elif cur is None:
            continue
        elif line.startswith("HEAD "):
            cur["head"] = line[len("HEAD "):]
        elif line.startswith("branch "):
            cur["branch"] = line[len("branch "):].removeprefix("refs/heads/")
        elif line == "prunable" or line.startswith("prunable "):
            cur["skip"] = True
    found = []
    for b in blocks:
        path, name = b["path"], b["path"].name
        if b["skip"] or not path.is_dir() or path.parent.resolve() != features_dir:
            continue
        if b["branch"] == f"feature/{name}" or not b["head"]:
            continue
        feature = f"feature/{name}"
        if git(root, "rev-parse", "-q", "--verify", f"refs/heads/{feature}", check=False).returncode != 0:
            continue
        ancestor = git(root, "merge-base", "--is-ancestor", feature, b["head"], check=False).returncode == 0
        ahead = git(root, "rev-list", "--count", f"{feature}..{b['head']}").stdout.strip()
        found.append({"name": name, "path": path, "branch": b["branch"], "head": b["head"],
                      "ancestor": ancestor, "ahead": int(ahead)})
    return found


def left_behind_marker(rec):
    """`on <branch>, feature/<name> <N> behind` or `... has diverged`; `detached HEAD` when no branch."""
    where = rec["branch"] or "detached HEAD"
    tail = f"{rec['ahead']} behind" if rec["ancestor"] else "has diverged"
    return f"on {where}, feature/{rec['name']} {tail}"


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
    rows = [(name, path, f"feature/{name}") for name, path in feature_worktrees(root)]
    rows += [(r["name"], r["path"], left_behind_marker(r)) for r in left_behind(root)]
    if not rows:
        print("no feature worktrees")
    for name, path, label in rows:
        found = milestones(path)
        done = sum(1 for status in found.values() if status == "DONE")
        state = "loop running" if loop_running(loop, path) else "no loop"
        print(f"{name}  {path}  {label}  {done}/{len(found)} milestones DONE  {state}")


def dirty_outside_loop(worktree):
    out = git(worktree, "status", "--porcelain", "-uall").stdout.splitlines()
    return any(not line[3:].split(" -> ")[-1].startswith(".harness/loop/") for line in out)


def unfinished(worktree):
    return [(m, s) for m, s in milestones(worktree).items() if s != "DONE"]


def catch_up_candidate(rec, loop, allowed):
    """Refuse (one sentence) unless left-behind `rec` may be caught up with the owner's yes."""
    name, where = rec["name"], rec["branch"] or "detached HEAD"
    if not rec["ancestor"]:
        raise Refused(f"feature {name}'s worktree is on {where} and feature/{name} has diverged from it; "
                      "it cannot be caught up.")
    if not allowed:
        raise Refused(f"feature {name}'s worktree is on {where}, not feature/{name} "
                      f"(feature/{name} {rec['ahead']} behind); it can be caught up with the owner's yes.")
    if loop_running(loop, rec["path"]):
        raise Refused(f"feature {name} has a loop running; stop it before catching it up.")
    if dirty_outside_loop(rec["path"]):
        raise Refused(f"feature {name} has uncommitted changes in its worktree; it cannot be caught up.")


def catch_up(rec):
    """The one owner-approved move of a feature branch (FR41/FR42): fast-forward `feature/<name>` to the
    worktree's HEAD and switch the worktree back onto it. The branch it was on is left where it is."""
    git(rec["path"], "checkout", "-q", f"feature/{rec['name']}")
    git(rec["path"], "merge", "-q", "--ff-only", rec["head"])


def check(root, names, yes=False, fresh=False, update=False, allow_catch_up=False):
    """Run the FR8 pre-checks; return the left-behind records to catch up (moved by the caller)."""
    if len(names) < 2:
        raise Refused("at least two features are needed to combine")
    worktrees = dict(feature_worktrees(root))
    loop = load_loop()
    behind = {r["name"]: r for r in left_behind(root)}
    catching = []
    for name in names:
        if not branch_exists(root, f"feature/{name}"):
            raise Refused(f"feature {name} has no branch feature/{name}.")
        if name not in worktrees:
            if name not in behind:
                raise Refused(f"feature {name} has no worktree.")
            catch_up_candidate(behind[name], loop, allow_catch_up)
            worktrees[name] = behind[name]["path"]
            catching.append(behind[name])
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
    return catching


def restore_ours(root, paths):
    """Put each path back to the combined branch's version, resolving any conflict on it."""
    for path in paths:
        ours = set(tree_files(root, "HEAD", path))
        current = set(git(root, "ls-files", "--", path).stdout.splitlines())
        for p in sorted(current - ours):
            git(root, "rm", "-q", "-f", "--ignore-unmatch", "--", p)
            (root / p).unlink(missing_ok=True)
        if ours:
            # name the path, not every file under it: a long list overflows the OS argument limit
            git(root, "checkout", "-q", "HEAD", "--", path)


def keep_ours_files(root, path):
    """Put back every file the combined branch already has under path, leaving the
    feature's new files there alone. Guards main's filed requirements against a git
    that follows main's move of requirements.md into the archive despite no-renames."""
    if tree_files(root, "HEAD", path):
        # name the folder, not every file in it: thousands of names overflow the OS argument limit
        git(root, "checkout", "-q", "HEAD", "--", path)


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


REQUIREMENTS = ".harness/requirements.md"


def split_requirements(root, name):
    """The whole requirements document as it was before the split that started
    `name`, when the split filed all of it under `.harness/archive/feature-split*/`."""
    for path in tree_files(root, "HEAD", ".harness/archive"):
        if PurePosixPath(path).name != "feature-split.md":
            continue
        note = show_text(root, "HEAD", path) or ""
        if re.search(rf"(?m)\u2192 {re.escape(name)}$", note):
            return show_text(root, "HEAD", str(PurePosixPath(path).parent / "requirements.md"))
    return None


def from_holding_file(root, start, name):
    """Whether `name`'s requirements were written for it in the holding file (`--held`)."""
    notes = [p for p in tree_files(root, start, ".harness/archive")
             if re.fullmatch(r"\.harness/archive/held-[^/]+/feature-split\.md", p)]
    return any(re.search(rf"(?m)\u2192 {re.escape(name)}$", show_text(root, start, p) or "") for p in notes)


def merge_requirements(root, name):
    """Bring feature `name`'s requirement changes into the combined branch's document.

    The combined branch keeps main's document (or, when the split filed all of it
    under the archive, that whole document). The feature's changes since its share
    was written (or since its last merge, on an update) are applied to it, and items
    the split took out go back where they stood before the split. Returns the paths
    left with conflict markers (unstaged), or [] once the result is staged."""
    ref = f"feature/{name}"
    path = root / REQUIREMENTS
    ours = path.read_text() if path.exists() else split_requirements(root, name)
    theirs = show_text(root, ref, REQUIREMENTS)
    if theirs is None:
        result, conflicted = ours, False
    elif ours is None:
        result, conflicted = theirs, False
    else:
        log = git(root, "log", "--format=%H", "-F", f"--grep=start {name}: requirements for this feature",
                  ref).stdout.split()
        start = log[-1] if log else None
        base = reference = None
        held = False
        if start:
            reference = show_text(root, f"{start}^", REQUIREMENTS)
            if git(root, "merge-base", "--is-ancestor", start, "HEAD", check=False).returncode == 0:
                base = show_text(root, git(root, "merge-base", "HEAD", ref).stdout.strip(), REQUIREMENTS)
            else:
                base = show_text(root, start, REQUIREMENTS)
                held = from_holding_file(root, start, name)
        result, conflicted = merge_requirement_changes(ours, base, theirs, reference, ref, held)
    if result is None:
        return []
    path.parent.mkdir(exist_ok=True)
    path.write_text(result)
    if conflicted:
        return [REQUIREMENTS]
    git(root, "add", "--", REQUIREMENTS)
    return []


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
    restored = bring_back_finished(root, name)
    file_archived_milestones(root, name, restored)
    staged = [".harness/milestones.md", ".harness/state.json"] if restored else []
    unmerged = git(root, "diff", "--name-only", "--diff-filter=U").stdout.split() + merge_requirements(root, name)
    staged += adopt_feature_plan(root, name, f"combined on `{current}`")
    if staged:
        git(root, "add", "--", *staged)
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
             f"Order: {', '.join(names)}", "", "## Goal", "",
             f"Every combined feature's acceptance-criteria tests pass together on `{branch}`: "
             f"{', '.join(names)}. Each feature's own requirements, milestones and evidence are "
             "filed under `.harness/archive/features/<name>/`; `.harness/requirements.md` is "
             "main's document with each feature's requirement changes merged in.", "",
             "## Merges", ""]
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
    git(root, "add", "--", ".harness/combine.md")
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
    base = base or prior or found
    record(root, branch, base, names, [(n, merged[n]) for n in names],
           merged_since_record(root, names) if prior else None)
    check_plan(root, base, names)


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
        unstaged = [p for p in git(root, "diff", "--name-only").stdout.split() if p in paths]
        if unstaged:
            raise Refused(f"not staged: {', '.join(unstaged)}; settle and `git add` each file.")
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


def glob_regex(pattern):
    """A path glob where `**/` matches any number of directories, `*` and `?` stay within one."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z")


def file_command_rules(settings):
    """[(glob, command)] from "test_file_commands", checked in order; refuses a malformed list."""
    rules = settings.get("test_file_commands") or []
    if not isinstance(rules, list) or not all(
            isinstance(r, dict) and str(r.get("glob") or "").strip() and str(r.get("command") or "").strip()
            for r in rules):
        raise Refused('"test_file_commands" in .harness/settings.json must be a list of '
                      '{"glob": ..., "command": ...} entries, each with both fields set.')
    return [(str(r["glob"]).strip(), str(r["command"]).strip()) for r in rules]


FALLBACK = "python3 {file}"


def command_for(path, rules, single):
    """The command template for one test file: the first matching "test_file_commands" glob,
    else "test_file_command", else `python3 {file}` for a .py file only; None when there is none."""
    for pattern, command in rules:
        if glob_regex(pattern).match(path):
            return command
    if single:
        return single
    return FALLBACK if path.endswith(".py") else None


NO_COMMAND = ('no test command for {files}: add "test_file_commands" to .harness/settings.json, '
              'for example [{{"glob": "**/*.test.ts*", "command": "npx vitest run {{file}}"}}], '
              'or a single "test_file_command"; only .py files fall back to "python3 {{file}}".')


def build_scripts(root):
    """Tracked package.json files (outside node_modules) whose "scripts" has a "build" entry."""
    found = []
    for path in git(root, "ls-files", "--", "package.json", "*/package.json").stdout.splitlines():
        if "node_modules/" in path:
            continue
        try:
            scripts = json.loads((root / path).read_text()).get("scripts")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(scripts, dict) and "build" in scripts:
            found.append(path)
    return found


RUNNER_ERRORS = re.compile(r"\bSyntaxError\b|command not found|No such file or directory|not recognized as")


def runner_error(log):
    """The runner error a test log ends in (the matched words), or None."""
    lines = [l.strip() for l in log.read_text(errors="replace").splitlines() if l.strip()]
    m = RUNNER_ERRORS.search(lines[-1]) if lines else None
    return m.group(0) if m else None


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
    if kind == "test batch":
        return f"`{subject}` passes (test files from {origin_text(owners)})"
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


def next_milestone_id(root, milestones, md, names):
    """One past every milestone id the plan, the archive and the features' branches use,
    and no prefix of any of them (M209 must not be taken while M209a exists)."""
    known = set(milestones) | {m for m, _, _ in milestone_headings(md)} | known_milestone_ids(root, names)
    numbers = [int(n) for key in known for n in re.findall(r"\d+", key)[:1]]
    number = max(numbers, default=0) + 1
    while any(k.startswith(f"M{number}") for k in known):
        number += 1
    return f"M{number}"


def fix_milestone_state(criteria_json, outcome=FIX_OUTCOME, status="TODO"):
    return {"outcome": outcome, "status": status, "review_cycles": 0, "review_override": None,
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


def ids_in(state_text, md_text):
    """Milestone ids in a state.json text (its milestones keys) and a milestones.md text (its headings)."""
    found = set(re.findall(r"(?m)^## (M[^ ]+)\s+—", md_text or ""))
    try:
        found |= set((json.loads(state_text).get("milestones") or {}) if state_text else ())
    except (ValueError, AttributeError, TypeError):
        pass
    return found


def known_milestone_ids(root, names):
    """Milestone ids a new fix milestone's id must not clash with: every state.json and
    milestones.md under .harness/archive/ (each merged feature's, under features/<name>/,
    included), archived milestone files named M<id>.md, and each feature branch's own state."""
    found = set()
    archive = root / ".harness" / "archive"
    if archive.is_dir():
        for f in archive.rglob("*"):
            if not f.is_file():
                continue
            if f.name == "state.json":
                found |= ids_in(f.read_text(errors="replace"), "")
            elif f.name == "milestones.md":
                found |= ids_in("", f.read_text(errors="replace"))
            elif re.fullmatch(r"M\d+\w*\.md", f.name):
                found.add(f.name[:-3])
    for name in names:
        ref = f"feature/{name}"
        if branch_exists(root, ref):
            found |= ids_in(show_text(root, ref, ".harness/state.json"), show_text(root, ref, ".harness/milestones.md"))
    return found


def write_fix_milestone(root, criteria, names=()):
    """Add (or, when one is TODO, update) the combine fix milestone; return its id.

    The requirements-to-milestone map is never touched: a fix milestone owns no
    requirement, and existing entries stay as they are."""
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
        mid = next_milestone_id(root, milestones, md, names)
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
    md_path.write_text(md)
    (h / "state.json").write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n")
    return mid


def built_milestone_text(mid, name, where, listed, status, criterion):
    mark = "x" if status == "DONE" else " "
    return (f"## {mid} — Built on feature/{name}\n\nStatus: {status}\n\n### Outcome\n"
            f"`feature/{name}` was built on its own branch and {where}. Its own plan ({listed}), "
            f"evidence and reviews are filed under `.harness/archive/features/{name}/`.\n\n"
            "### Architecture\nN/A\n\n### As-Built\nN/A\n\n### Acceptance Criteria\n"
            f"- [{mark}] {mid}-AC1: {criterion}\n\n### Baseline\n\n### Evidence\n\n### Validation\n\n"
            "### Review\n\n### Review Cycles\n0\n\n### Decisions\n\n### Follow-ups\n")


def plan_at(root, rev):
    """The milestones in `.harness/state.json` at a commit, or {}."""
    try:
        found = json.loads(show_text(root, rev, ".harness/state.json") or "{}").get("milestones")
    except (ValueError, AttributeError):
        return {}
    return found if isinstance(found, dict) else {}


def same_work(*entries):
    """Whether milestone entries are copies of one milestone; an id alone proves nothing,
    since features plan apart and may number alike."""
    return all(isinstance(e, dict) for e in entries) and len({e.get("outcome") for e in entries}) == 1


def bring_back_finished(root, name):
    """Give a milestone planned before the feature branched its DONE record from the
    feature, when the combined branch still has an open copy. Returns their ids."""
    ref, h = f"feature/{name}", root / ".harness"
    state = read_state(root)
    shared = plan_at(root, git(root, "merge-base", "HEAD", ref).stdout.strip())
    theirs = plan_at(root, ref)
    ours = (state or {}).get("milestones") or {}
    done = [m for m in shared if same_work(shared[m], ours.get(m), theirs.get(m))
            and theirs[m].get("status") == "DONE" and ours[m].get("status") != "DONE"]
    if not done:
        return []

    def moved(match):
        path = match.group(0)
        filed = f".harness/archive/features/{name}/" + path[len(".harness/"):]
        # the feature's own copy, even where the combined branch has a file of that name
        return filed if (root / filed.rstrip(".")).exists() else path

    def repoint(text):
        return re.sub(r"\.harness/(?:evidence|tasks|reviews)/[\w./+-]+", moved, text)

    md_path = h / "milestones.md"
    md = md_path.read_text() if md_path.exists() else "# Milestones\n"
    feature_md = show_text(root, ref, ".harness/milestones.md") or ""
    sections = {m: feature_md[a:b] for m, a, b in milestone_headings(feature_md)}
    for mid in done:
        ours[mid] = json.loads(repoint(json.dumps(theirs[mid], ensure_ascii=False)))
        if mid not in sections:
            continue  # the plan check reports the index mismatch
        a, b = next(((a, b) for m, a, b in milestone_headings(md) if m == mid), (len(md), len(md)))
        after = md[b:].lstrip("\n")
        md = (md[:a].rstrip("\n") + "\n\n" + repoint(sections[mid]).rstrip("\n") + "\n"
              + ("\n" + after if after else ""))
    if state.get("current_milestone") in done:
        state["current_milestone"] = next((m for m, e in ours.items() if isinstance(e, dict)
                                           and e.get("status") not in ("DONE", "DEFERRED")), None)
    md_path.write_text(md)
    (h / "state.json").write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n")
    return done


def file_archived_milestones(root, name, restored):
    """File the milestones the feature archived itself under the feature's own folder,
    unless the combined plan points at them where they are. A milestone in `restored`
    (its record is the feature's) whose path holds the combined branch's older copy is
    pointed at the filed one."""
    ref, archive = f"feature/{name}", root / ".harness" / "archive"
    base = git(root, "merge-base", "HEAD", ref).stdout.strip()
    md_path = root / ".harness" / "milestones.md"
    md = md_path.read_text() if md_path.exists() else ""
    for path in tree_files(root, ref, ".harness/archive"):
        if not re.fullmatch(r"\.harness/archive/M[^/]+\.md", path):
            continue
        text = show_text(root, ref, path)
        ours = show_text(root, "HEAD", path)
        if text in (show_text(root, base, path), ours):
            continue  # nothing new from the feature
        if ours is None and f"Detail: `{path}`" in md:
            continue  # the combined plan's own milestone, finished on the feature
        filed = archive / "features" / name / "archive" / PurePosixPath(path).name
        filed.parent.mkdir(parents=True, exist_ok=True)
        filed.write_text(text)
        if ours is None:
            git(root, "rm", "-q", "-f", "--ignore-unmatch", "--", path)
            (root / path).unlink(missing_ok=True)
        elif filed.stem in restored:
            a, b = next((a, b) for m, a, b in milestone_headings(md) if m == filed.stem)
            md = (md[:a] + md[a:b].replace(f"Detail: `{path}`", f"Detail: `{filed.relative_to(root)}`")
                  + md[b:])
            md_path.write_text(md)
    folder = archive / "features" / name
    index = folder / "milestones.md"
    if not (folder / "archive").is_dir():
        return
    if index.exists():
        plan = index.read_text()
        for filed in (folder / "archive").glob("M*.md"):
            plan = plan.replace(f"Detail: `.harness/archive/{filed.name}`",
                                f"Detail: `.harness/archive/features/{name}/archive/{filed.name}`")
        index.write_text(plan)
    git(root, "add", "--", str(folder.relative_to(root)))


PLAN_FILES = (("state.json", None), ("milestones.md", "--milestones"), ("requirements.md", "--requirements"))


def check_state_errors(folder):
    """check-state.py's errors for the plan in `folder`/.harness, one per id where it lists
    ids. Requirements no milestone owns are left out: each combined feature's own are given
    an owner, so the rest are unplanned, or belong to a feature that is not in this combine."""
    h = folder / ".harness"
    if not (h / "state.json").exists():
        return []
    command = [sys.executable, str(Path(__file__).resolve().parent / "check-state.py")]
    for name, flag in PLAN_FILES:
        if (h / name).exists():
            command += ([flag] if flag else []) + [str(h / name)]
    run = subprocess.run(command, capture_output=True, text=True)
    out = []
    for line in run.stderr.splitlines():
        line = line.removeprefix("ERROR: ")
        head, _, ids = line.partition(": ")
        if head == "state maps requirements absent from document":
            out += [f"{head}: {i}" for i in ids.split(", ")]
        elif head != "requirements missing milestone ownership":
            out.append(line)
    if run.returncode and not run.stderr.strip():
        out.append(f"check-state.py exited {run.returncode}")
    return out


def plan_problems(root, base, names):
    """What is wrong with the combined plan that was not already wrong at `base`."""
    found = check_state_errors(root)
    if found:
        with tempfile.TemporaryDirectory() as tmp:
            for name, _ in PLAN_FILES:
                text = show_text(root, base, f".harness/{name}")
                if text is not None:
                    (Path(tmp) / ".harness").mkdir(exist_ok=True)
                    (Path(tmp) / ".harness" / name).write_text(text)
            known = check_state_errors(Path(tmp))
        # only the plan was copied out, so an artifact "missing" there may well exist at base
        known = {e for e in known if " names missing artifact " not in e
                 or not tree_files(root, base, e.split(" names missing artifact ")[1])}
        found = [e for e in found if e not in known]
    ours = plan_at(root, "HEAD")
    for name in names:
        ref = f"feature/{name}"
        shared = plan_at(root, git(root, "merge-base", base, ref).stdout.strip())
        shared = {m: e for m, e in shared.items() if same_work(e, ours.get(m))}
        theirs = plan_at(root, ref)
        if not any(same_work(e, theirs.get(m)) for m, e in shared.items()):
            continue  # the feature started with a plan of its own
        for mid, entry in shared.items():
            status = ours[mid].get("status")
            if status in ("DONE", "DEFERRED"):
                continue
            if mid not in theirs:
                found.append(f"{mid} is {status} here but {ref} replaced it (split or renumbered)")
            elif same_work(entry, theirs[mid]) and theirs[mid].get("status") == "DONE":
                found.append(f"{mid} is {status} here but DONE on {ref}")
    return found


def check_plan(root, base, names):
    problems = plan_problems(root, base, names)
    if problems:
        raise PlanProblems(problems)


def adopt_feature_plan(root, name, where):
    """Record a combined feature in the combined branch's plan as one milestone.

    The feature's own plan stays filed under `.harness/archive/features/<name>/`; the
    combined plan gains one `Built on feature/<name>` milestone (a fresh id, so features
    that numbered their milestones alike never clash) owning each of the feature's
    requirement ids that no milestone owns yet. Existing ownership is never rewritten.
    DONE when every one of the feature's milestones is DONE, else DEFERRED (the owner
    combined it unfinished). Run again (an update), it refreshes the same milestone.
    Returns the paths it wrote."""
    h = root / ".harness"
    archived = h / "archive" / "features" / name
    try:
        own = json.loads((archived / "state.json").read_text())
    except (OSError, ValueError):
        own = {}
    own = own if isinstance(own, dict) else {}
    own_miles = own.get("milestones") if isinstance(own.get("milestones"), dict) else {}
    ids = set(own.get("requirements") or {}) if isinstance(own.get("requirements"), dict) else set()
    if (archived / "requirements.md").exists():
        ids |= functional_requirement_ids((archived / "requirements.md").read_text())[0]
    if not ids and not own_miles:
        return []
    state = read_state(root) or {"schema_version": 1, "current_milestone": None, "requirements": {}, "milestones": {}}
    if not isinstance(state.get("requirements"), dict):
        state["requirements"] = {}
    md_path = h / "milestones.md"
    md = md_path.read_text() if md_path.exists() else "# Milestones\n\n"
    done = bool(own_miles) and all(isinstance(m, dict) and m.get("status") == "DONE" for m in own_miles.values())
    status = "DONE" if done else "DEFERRED"
    listed = ", ".join(own_miles) or "no milestones recorded"
    tag = f"feature/{name}"
    milestones = state["milestones"]
    mid = next((k for k, v in milestones.items() if isinstance(v, dict) and v.get("built_on") == tag), None)
    if mid is None:
        mid = next_milestone_id(root, milestones, md, [name])
    criterion = f"every `{tag}` milestone is DONE ({listed})"
    entry = fix_milestone_state([{"id": f"{mid}-AC1", "status": "PASS" if done else "DEFERRED",
                                  "text": criterion, "evidence": []}], f"Built on {tag}", status)
    entry["built_on"] = tag
    milestones[mid] = entry
    section = built_milestone_text(mid, name, where, listed, status, criterion)
    heads = {m: (a, b) for m, a, b in milestone_headings(md)}
    if mid in heads:
        a, b = heads[mid]
        md = md[:a] + section.rstrip("\n") + "\n\n" + md[b:].lstrip("\n")
        md = md.rstrip("\n") + "\n"
    else:
        md = md.rstrip("\n") + "\n\n" + section
    for i in sorted(ids):
        state["requirements"].setdefault(i, mid)
    md_path.write_text(md)
    (h / "state.json").write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n")
    return [".harness/milestones.md", ".harness/state.json"]


def adopt_plans(root):
    """`--adopt-plans`: on the current branch, give every feature filed under
    `.harness/archive/features/` its `Built on` milestone (for a branch combined before
    the combine did this itself), and commit."""
    if merge_head(root) is not None:
        raise Refused("a merge is in progress.")
    if git(root, "status", "--porcelain").stdout.strip():
        raise Refused("the tree has uncommitted changes.")
    base = root / ".harness" / "archive" / "features"
    names = sorted(p.name for p in base.iterdir() if p.is_dir()) if base.is_dir() else []
    if not names:
        raise Refused("no feature is filed under .harness/archive/features/.")
    record = root / ".harness" / "combine.md"
    m = re.search(r"(?m)^Branch: `([^`]+)`", record.read_text()) if record.exists() else None
    where = f"combined on `{m.group(1)}`" if m else "combined earlier"
    paths = set()
    for name in names:
        paths.update(adopt_feature_plan(root, name, where))
    if paths:
        git(root, "add", "--", *sorted(paths))
    if git(root, "diff", "--cached", "--quiet", check=False).returncode != 0:
        git(root, "commit", "-q", "-m", f"combine: record the plans of {', '.join(names)}")
    state = read_state(root) or {"milestones": {}}
    for mid, m in state["milestones"].items():
        if isinstance(m, dict) and m.get("built_on"):
            print(f"{m['built_on']}: {mid} {m.get('status')}")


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
    check_plan(root, base.group(1), names)
    tests, changed = feature_test_files(root, base.group(1), names)
    rules = file_command_rules(settings)
    single = str(settings.get("test_file_command") or "").strip()

    files = dict(tests)
    for f in guard_files(root):
        files.setdefault(f, changed.get(f, []))
    # Every test file needs a command before anything runs: a .ts file run by `python3`
    # fails with a SyntaxError that says nothing about the code.
    templates = {f: command_for(f, rules, single) for f in files}
    missing = [f for f, t in templates.items() if t is None]
    if missing:
        shown = ", ".join(missing[:3]) + (f" and {len(missing) - 3} more" if len(missing) > 3 else "")
        raise Refused(NO_COMMAND.format(files=shown))
    build = str(settings.get("build_command") or "").strip()
    if not build and build_scripts(root):
        raise Refused(f'{build_scripts(root)[0]} has a "build" script but .harness/settings.json has no '
                      '"build_command"; set it (for example "npm run build"), so tests never run '
                      'against a stale build.')

    # (kind, command, origin, subject, owners, slug); the python3 fallback runs one file per
    # process, a configured command once with every file it matches in place of {file}.
    # an unconfigured fallback cannot run pytest-style files (see runs_itself)
    fallback = FALLBACK not in {single} | {c for _, c in rules}
    test_checks, batches = [], {}
    for f, owners in files.items():
        template = templates[f]
        if template == FALLBACK:  # python3 runs only the first file it is given
            test_checks.append(("test", template.replace("{file}", shlex.quote(f)), origin_text(owners), f, owners, f))
        else:
            batches.setdefault(template, []).append(f)
    for template, batch in batches.items():
        owners = []
        for f in batch:
            owners += [o for o in files[f] if o not in owners]
        command = template.replace("{file}", " ".join(shlex.quote(f) for f in batch))
        subject = batch[0] if len(batch) == 1 else command
        test_checks.append(("test" if len(batch) == 1 else "test batch", command, origin_text(owners),
                            subject, owners, template.split("{file}")[0] or "tests"))
    skipped = [] if build else ["- build check: not configured"]
    typecheck = str(settings.get("typecheck_command") or "").strip()
    if not typecheck:
        skipped.append("- type check: not configured")

    evidence = root / EVIDENCE
    shutil.rmtree(evidence, ignore_errors=True)
    evidence.mkdir(parents=True)
    rows, failing, runner_errors = [], [], []

    def record_run(kind, command, origin, subject, owners, slug):
        log = evidence / f"{len(rows) + 1:02d}-{re.sub(r'[^A-Za-z0-9]+', '-', slug).strip('-')[:60] or 'check'}.log"
        if (kind == "test" and fallback and command == FALLBACK.replace("{file}", shlex.quote(subject))
                and not runs_itself(root, subject)):
            # Running a pytest-style module directly defines its tests without running them
            # and exits 0, so its exit status proves nothing.
            log.write_text(NOT_RUN + "\n")
            rows.append(f"- `{command}` — not run: {NOT_RUN} — origin: {origin} — log: `{log.relative_to(root)}`")
            failing.append(criterion_text(subject, kind, owners))
            return True
        status = run_logged(root, command, log)
        rows.append(f"- `{command}` — exit {status} — origin: {origin} — log: `{log.relative_to(root)}`")
        if status != 0:
            failing.append(criterion_text(subject, kind, owners))
            if kind.startswith("test"):
                runner_errors.append((status, runner_error(log)))
        return status == 0

    # The build runs before every test file, so browser tests never serve a stale build;
    # when it fails, no test runs.
    built = record_run("build check", build, "build check", build, [], "build") if build else True
    if typecheck:
        record_run("type check", typecheck, "type check", typecheck, [], "typecheck")
    if built:
        for check in test_checks:
            record_run(*check)
    else:
        rows += [f"- `{c[1]}` — not run: the build check failed — origin: {c[2]}" for c in test_checks]
    if (len(runner_errors) >= 2 and len(runner_errors) == len(failing)
            and len(set(runner_errors)) == 1 and runner_errors[0][1]):
        # Every failure is the same runner error: the command is wrong, not the code.
        status, error = runner_errors[0]
        shutil.rmtree(evidence, ignore_errors=True)
        git(root, "checkout", "-q", "HEAD", "--", EVIDENCE, check=False)
        raise Refused(f"test command misconfigured: all {len(failing)} test runs exited {status} with "
                      f'"{error}" from the runner; check "test_file_commands" / "test_file_command" in '
                      ".harness/settings.json. Nothing was committed.")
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
        fix_id = write_fix_milestone(root, failing, names)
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
    ap.add_argument("--catch-up", action="store_true",
                    help="the owner said yes to fast-forwarding a left-behind feature branch to its worktree's HEAD")
    ap.add_argument("--record-conflict", action="store_true", help="record a settled conflict in .harness/combine.md")
    ap.add_argument("--continue", dest="resume", action="store_true", help="continue after the conflicts are settled")
    ap.add_argument("--abort", action="store_true", help="abort the merge in progress")
    ap.add_argument("--test", action="store_true", help="test the finished combined branch")
    ap.add_argument("--adopt-plans", action="store_true",
                    help="give every feature filed under .harness/archive/features/ its Built-on milestone")
    ap.add_argument("--fresh", action="store_true",
                    help="with names: combine/<names> exists and the owner chose to start fresh on combine/<names>-<n>")
    ap.add_argument("--update", action="store_true",
                    help="with names: combine/<names> exists and the owner chose to update it with the features' newer commits")
    ap.add_argument("--full-suite", action="store_true",
                    help="with --test: the owner said yes to the whole browser suite")
    for field in ("file", "ours", "theirs", "resolution", "decided-by"):
        ap.add_argument(f"--{field}")
    args = ap.parse_args()
    if sum([args.record_conflict, args.resume, args.abort, args.test, args.adopt_plans, bool(args.names)]) > 1:
        ap.error("--record-conflict, --continue, --abort, --test, --adopt-plans and feature names "
                 "are mutually exclusive")
    if args.fresh and not args.names:
        ap.error("--fresh is only valid with feature names")
    if args.catch_up and not args.names:
        ap.error("--catch-up is only valid with feature names")
    if args.update and not args.names:
        ap.error("--update is only valid with feature names")
    if args.update and args.fresh:
        ap.error("--update and --fresh are mutually exclusive")
    if args.full_suite and not args.test:
        ap.error("--full-suite is only valid with --test")
    root = Path(args.root).resolve()
    if not (args.names or args.record_conflict or args.resume or args.abort or args.test or args.adopt_plans):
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
        if args.adopt_plans:
            adopt_plans(root)
            return 0
        if args.abort:
            abort_combine(root)
            return 0
        if args.resume:
            branch = continue_combine(root)
        else:
            catching = check(root, names, args.yes, args.fresh, args.update, args.catch_up)
            # Every pre-check, the --yes / exit-3 stop included, has passed: only now may a feature
            # branch move, and before any combine/ branch is created or checked out. A later
            # refusal therefore leaves every feature branch and worktree untouched.
            for rec in catching:
                catch_up(rec)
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
    except PlanProblems as exc:
        for problem in exc.args[0]:
            print(f"plan: {problem}", file=sys.stderr)
        print("the features are combined, but the combined plan has these problems; put them right "
              "in .harness/ and commit before --test.", file=sys.stderr)
        return 7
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
