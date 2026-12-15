#!/usr/bin/env python3
"""List the spare worktree copies of this repository and say which can be removed.

`tidy.py [--root DIR]` prints one line per linked worktree (every `git worktree
list` entry except the main checkout), in that order: its path, its branch or `no
branch`, and either `removable` or `kept: <plain reason>`. `--root` defaults to the
current directory and is the worktree the script runs from, which is never
removable. A worktree is removable only when its HEAD is already in the main
checkout's history, it has no uncommitted or untracked files (anything under
`.harness/loop/` is ignored), no implement loop is running in it and it is not
locked. A folder deleted outside git is listed as missing and is not pruned. With
no linked worktrees it prints that there are no spare copies. Listing changes
nothing and exits 0.

`tidy.py --remove PATH [PATH ...]` removes each named worktree with a plain `git
worktree remove PATH` (never forced; ignored files go with the folder, the branch is
kept). Each path is re-checked against the same rule first; a path that is the main
checkout, not a linked worktree, or not removable is refused and left, and a removal
git fails on is reported on one line with git's reason; the rest are still tried. It
never prompts: the caller passes only paths the owner said yes to. With no paths it
removes nothing. Exit 0 when every named path was removed, 1 when any was refused or
failed.
"""
import argparse
import importlib.util
import subprocess
from pathlib import Path


def git(cwd, *args, check=True):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=check)


def load_loop():
    spec = importlib.util.spec_from_file_location(
        "implement_loop", Path(__file__).resolve().parent / "implement-loop.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def loop_running(loop, worktree):
    """Read-only: never deletes a stale pid file."""
    pid = loop.read_pid(worktree)
    return pid is not None and loop.is_driver(pid)


def worktrees(root):
    """Return one dict per `git worktree list --porcelain` record: path, head, branch, locked."""
    found = []
    for block in git(root, "worktree", "list", "--porcelain").stdout.strip().split("\n\n"):
        entry = {"branch": None, "locked": False}
        for line in block.splitlines():
            key, _, value = line.partition(" ")
            if key == "worktree":
                entry["path"] = Path(value)
            elif key == "HEAD":
                entry["head"] = value
            elif key == "branch":
                entry["branch"] = value.removeprefix("refs/heads/")
            elif key == "locked":
                entry["locked"] = True
        found.append(entry)
    return found


def judge(main_head, entry, here, loop):
    """Return the plain reason a worktree is kept, or None when it is removable."""
    path = entry["path"]
    if not path.exists():
        return "folder is missing"
    if path.resolve() == here:
        return "this is the copy tidy is running from"
    if entry["locked"]:
        return "locked"
    if git(path, "merge-base", "--is-ancestor", entry["head"], main_head, check=False).returncode != 0:
        return "work not in main"
    if loop_running(loop, path):
        return "a loop is running in it"
    changes = [line for line in git(path, "status", "--porcelain", "-uall").stdout.splitlines()
               if not line[3:].split(" -> ")[-1].startswith(".harness/loop/")]
    if any(not line.startswith("??") for line in changes):
        return "has uncommitted changes"
    if changes:
        return "has untracked files"
    return None


def remove(main_checkout, linked, here, loop, paths):
    """Remove each named worktree that is still removable; return 0 when all went, else 1."""
    if not paths:
        print("nothing removed: no paths were given")
        return 0
    by_path = {entry["path"].resolve(): entry for entry in linked}
    status = 0
    for named in paths:
        entry = by_path.get(Path(named).resolve())
        reason = ("not a linked worktree of this repository" if entry is None
                  else judge(main_checkout["head"], entry, here, loop))
        if reason is not None:
            print(f"refused: {named} \u2014 {reason}")
            status = 1
            continue
        done = git(main_checkout["path"], "worktree", "remove", str(entry["path"]), check=False)
        if done.returncode == 0:
            print(f"removed: {named} (branch {entry['branch'] or 'none'} kept)")
        else:
            why = next((l.strip() for l in done.stderr.splitlines() if l.strip()), "git gave no reason")
            print(f"failed: {named} \u2014 {why}")
            status = 1
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".")
    parser.add_argument("--remove", nargs="*", metavar="PATH")
    args = parser.parse_args()
    root = Path(args.root)
    here = Path(git(root, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    main_checkout, *linked = worktrees(root)
    if args.remove is not None:
        return remove(main_checkout, linked, here, load_loop(), args.remove)
    if not linked:
        print("no spare copies: this repository has no linked worktrees")
        return 0
    loop = load_loop()
    for entry in linked:
        reason = judge(main_checkout["head"], entry, here, loop)
        verdict = "removable" if reason is None else f"kept: {reason}"
        print(f"{entry['path']}  {entry['branch'] or 'no branch'}  {verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
