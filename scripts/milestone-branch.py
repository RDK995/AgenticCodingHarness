#!/usr/bin/env python3
"""Decide the branch a milestone works on when its first phase opens.

`milestone-branch.py <milestone-id> <slug>`, run inside the project (main checkout or
a linked worktree). In a feature worktree (a linked worktree whose parent directory is
the main checkout's `<main>.features`) on `feature/<name>`, or on a `combine/...`
branch, it creates nothing and prints that branch name. In a feature worktree on any
other branch, or detached, it changes nothing, prints one sentence saying where it is
and how `feature/<name>` relates, and exits 1. Everywhere else it runs
`git checkout -b m<n>-<slug>` and prints the new name. Usage errors exit 2.
"""
import subprocess
import sys
from pathlib import Path


def git(*args):
    return subprocess.run(["git", *args], text=True, capture_output=True)


def feature_name():
    """The feature name when the current directory is in a feature worktree, else None."""
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())
    if common.name != ".git":
        return None
    main = common.parent.resolve()
    top = Path(git("rev-parse", "--show-toplevel").stdout.strip()).resolve()
    if top != main and top.parent == main.parent / f"{main.name}.features":
        return top.name
    return None


def stop_sentence(name, current):
    feature = f"feature/{name}"
    where = current or "detached HEAD"
    if git("rev-parse", "--verify", "-q", f"refs/heads/{feature}").returncode != 0:
        return f"This feature worktree is on {where}, but {feature} does not exist, so there is no feature branch to commit to or catch up."
    if git("merge-base", "--is-ancestor", f"refs/heads/{feature}", "HEAD").returncode == 0:
        n = git("rev-list", "--count", f"refs/heads/{feature}..HEAD").stdout.strip()
        relation = f"{feature} is {n} behind it"
    else:
        relation = f"{feature} has diverged from it"
    return f"This feature worktree is on {where}, not {feature}: {relation}, and /harness:combine-features can catch it up."


def main():
    if len(sys.argv) != 3:
        print("usage: milestone-branch.py <milestone-id> <slug>", file=sys.stderr)
        return 2
    mid, slug = sys.argv[1:]
    current = git("symbolic-ref", "-q", "--short", "HEAD").stdout.strip()
    name = feature_name()
    if name is not None:
        if current == f"feature/{name}":
            print(current)
            return 0
        print(stop_sentence(name, current))
        return 1
    if current.startswith("combine/"):
        print(current)
        return 0
    branch = f"{mid.lower()}-{slug}"
    out = git("checkout", "-b", branch)
    if out.returncode != 0:
        sys.stderr.write(out.stderr)
        return out.returncode
    print(branch)
    return 0


if __name__ == "__main__":
    sys.exit(main())
