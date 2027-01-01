#!/usr/bin/env python3
"""Labels that tell telemetry traces apart: checkout, harness version, milestone, session.

Pure helpers for the telemetry hook; nothing here writes anything or raises.

checkout_labels(project_dir) -> dict
  project        the main checkout's directory name (also from a linked worktree); a
                 project folder inside a repository uses its own name; outside git, the
                 directory's name.
  checkout_kind  "combined" (branch combine/<x>), "feature" (a linked worktree directly
                 inside <main>.features/, or a branch feature/<x>), else "main".
  checkout_name  <x> for combined and feature/<x>; the worktree directory's name for a
                 feature worktree; "main" in the main checkout and outside git; the
                 worktree directory's name in any other linked worktree.
  git_branch     the branch name; left out when detached or not a git repository.

checkout_status(project_dir) -> (dict, bool)
  The same labels, and whether they can be trusted: False only when a .git entry exists at or
  above the directory but git gave no answer (failed, timed out). Then the dict is the non-git one.

harness_version(plugin_root) -> str | None
  The plugin directory's full git commit when it is itself the top level of a git
  repository, with "-dirty" added when files under .claude-plugin, agents, hooks,
  scripts or skills are changed, staged, deleted or untracked-and-not-ignored. None
  when a git call fails inside the plugin's own repository.
  Without a .git entry of its own (including a plugin nested in another repository):
  for an installed copy, <plugins>/cache/<marketplace>/<plugin>/<folder>, the full
  commit <plugins>/installed_plugins.json records for exactly this folder (it must
  start with <folder> when that is a commit), else <folder> when it is a commit; then
  the version string of .claude-plugin/plugin.json. None when it cannot be told.

current_milestone(project_dir) -> str | None
  The milestone the next session works on (same rule as implement-loop.py).

session_group(labels) -> str
  The Langfuse session id: <project>/<checkout_name>/<milestone, else skill, else
  "other">. Printable US-ASCII of at most 200 characters, else a trimmed ASCII form
  ending in a short hash of the plain value.
"""
import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path

BUDGET = 0.28  # seconds of git time per public call; hooks have 1 s in all
SETTLED_STATUSES = {"DONE", "DEFERRED"}
PLUGIN_DIRS = [".claude-plugin", "agents", "hooks", "scripts", "skills"]
MAX_ID = 200
FULL_COMMIT = re.compile(r"[0-9a-f]{40}")
FOLDER_COMMIT = re.compile(r"[0-9a-f]{12,40}")  # Claude Code names an installed copy's folder with 12


def _git_runner(directory):
    start = time.monotonic()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def run(*args, codes=False):
        """Stdout of `git <args>`, or None on any failure or when the budget is spent.
        With codes=True: (exit status, stdout) for any exit, or None when git gave no answer."""
        left = BUDGET - (time.monotonic() - start)
        if left <= 0:
            return None
        try:
            done = subprocess.run(["git", "--no-optional-locks", "-C", str(directory), *args],
                                  capture_output=True, text=True, env=env, timeout=left)
        except (OSError, subprocess.SubprocessError, ValueError):
            return None
        if codes:
            return done.returncode, done.stdout
        return done.stdout if done.returncode == 0 else None

    return run


def _non_git(directory):
    return {"project": directory.name, "checkout_kind": "main", "checkout_name": "main"}


def _checkout(directory):
    """The labels from git, or None when git does not answer."""
    try:
        run = _git_runner(directory)
        paths = run("rev-parse", "--path-format=absolute", "--git-dir", "--git-common-dir", "--show-toplevel")
        lines = paths.splitlines() if paths else []
        if len(lines) != 3:
            return None
        git_dir, common, top = (Path(line).resolve() for line in lines)
        head = run("symbolic-ref", "-q", "--short", "HEAD", codes=True)
        if head is None:
            return None  # git gave no answer (failed or timed out): unknown, not detached
        status, out = head
        if status == 1:
            branch = None  # detached: symbolic-ref -q exits 1 with no output
        elif status == 0 and out.strip():
            branch = out.strip()
        else:
            return None
        linked = git_dir != common
        main = common.parent if common.name == ".git" else top
        project = directory.name if directory != top else main.name
        if branch and branch.startswith("combine/") and len(branch) > 8:
            kind, name = "combined", branch[8:]
        elif linked and common.name == ".git" and top.parent == main.parent / f"{main.name}.features":
            kind, name = "feature", top.name
        elif branch and branch.startswith("feature/") and len(branch) > 8:
            kind, name = "feature", branch[8:]
        else:
            kind, name = "main", (top.name if linked else "main")
        labels = {"project": project, "checkout_kind": kind, "checkout_name": name}
        if branch:
            labels["git_branch"] = branch
        return labels
    except Exception:
        return None


def checkout_labels(project_dir):
    directory = Path(project_dir).resolve()
    return _checkout(directory) or _non_git(directory)


def checkout_status(project_dir):
    directory = Path(project_dir).resolve()
    got = _checkout(directory)
    if got:
        return got, True
    in_repository = any((d / ".git").exists() or (d / ".git").is_symlink() for d in [directory, *directory.parents])
    return _non_git(directory), not in_repository


def _plugin_version(root):
    try:
        version = json.loads((root / ".claude-plugin" / "plugin.json").read_text()).get("version")
    except (OSError, ValueError, AttributeError):
        return None
    return version if isinstance(version, str) and version else None


def _installed_commit(root):
    """The commit of an installed copy (no git history of its own), or None when root is not one
    or neither Claude Code's list of installed plugins nor the folder name tells."""
    if len(root.parents) < 4 or root.parents[2].name != "cache":
        return None
    folder = root.name if FOLDER_COMMIT.fullmatch(root.name) else None
    try:
        path = root.parents[3] / "installed_plugins.json"
        plugins = json.loads(path.read_text(encoding="utf-8"))["plugins"] if path.is_file() else {}
        entries = [entry for group in plugins.values() if isinstance(group, list) for entry in group]
    except Exception:
        entries = []
    for entry in entries:
        try:
            sha = entry["gitCommitSha"]
            if (FULL_COMMIT.fullmatch(sha) and sha.startswith(folder or "")
                    and Path(entry["installPath"]).resolve() == root):
                return sha
        except Exception:
            continue
    return folder


def harness_version(plugin_root):
    try:
        root = Path(plugin_root).resolve()
        if not (root / ".git").exists() and not (root / ".git").is_symlink():
            return _installed_commit(root) or _plugin_version(root)
        run = _git_runner(root)
        out = run("rev-parse", "--show-toplevel", "HEAD")
        lines = out.splitlines() if out else []
        if len(lines) != 2 or Path(lines[0]).resolve() != root or len(lines[1].strip()) != 40:
            return None
        status = run("status", "--porcelain", "--untracked-files=normal", "--", *PLUGIN_DIRS)
        if status is None:
            return None
        return lines[1].strip() + ("-dirty" if status.strip() else "")
    except Exception:
        return None


def current_milestone(project_dir):
    try:
        state = json.loads((Path(project_dir) / ".harness" / "state.json").read_text())
        milestones = state.get("milestones")
        if not isinstance(milestones, dict):
            return None
        named = state.get("current_milestone")
        record = milestones.get(named) if isinstance(named, str) else None
        if isinstance(record, dict) and record.get("status") not in SETTLED_STATUSES:
            return named
        for identifier, milestone in milestones.items():
            if not isinstance(milestone, dict) or milestone.get("status") not in SETTLED_STATUSES:
                return identifier
    except Exception:
        pass
    return None


def session_group(labels):
    last = labels.get("milestone") or labels.get("skill") or "other"
    plain = f"{labels.get('project', '')}/{labels.get('checkout_name', '')}/{last}"
    if len(plain) <= MAX_ID and all(32 <= ord(c) < 127 for c in plain):
        return plain
    digest = hashlib.sha256(plain.encode("utf-8")).hexdigest()[:12]
    ascii_part = "".join(c if 32 <= ord(c) < 127 else "_" for c in plain)
    return ascii_part[:MAX_ID - 13] + "-" + digest


def session_facts(project_dir, plugin_root, previous):
    """What a session's labels need from git and the project, given the facts of its earlier hooks
    (`previous`, or None): the project and checkout labels are fixed at the first good look, the branch
    is the newest, the harness version is read until it is known, the milestone is today's. Save the
    result as it is for the next call. Never raises."""
    facts = dict(previous) if isinstance(previous, dict) else {}
    try:
        got, known = checkout_status(project_dir)
        if known:
            for key in ("project", "checkout_kind", "checkout_name"):
                facts.setdefault(key, got[key])
            facts.pop("git_branch", None)
            facts.update({k: v for k, v in got.items() if k == "git_branch"})
    except Exception:
        pass
    if facts.get("harness_version") is None:
        facts["harness_version"] = harness_version(plugin_root)
    facts["milestone"] = current_milestone(project_dir)
    return {k: v for k, v in facts.items() if v is not None}
