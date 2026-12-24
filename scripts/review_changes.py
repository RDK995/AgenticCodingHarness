"""The harness's own commits between two reviews' versions (M37). Reads git only; standard library only.

`changes(plugin_root, previous_versions, current_versions)` returns
{"previous": [version], "current": [version], "available": bool, "unknown": [version not in the history],
 "batches": [{"planning": {sha, date, subject}, "requirements": [id], "milestones": [id],
              "commits": [{sha, date, subject}]}],
 "untied": [{sha, date, subject}]}
with commits newest first and batches ordered by their newest commit. A batch is the milestones one
commit planned together.
"""
import json
import os
import re
import subprocess
from pathlib import Path

TIMEOUT = 60  # seconds for each git call
STATE = ".harness/state.json"
SHA = re.compile(r"[0-9a-f]{40}")
MILESTONE = re.compile(r"(?:harness: (?:baseline for|plan) )?(M[0-9]+)([a-z]?)(?![A-Za-z0-9])")


class _GitError(Exception):
    pass


def _runner(root):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def run(*args, stdin=""):
        """The stdout bytes of a read-only `git <args>`; _GitError on any failure."""
        try:
            done = subprocess.run(["git", "--no-optional-locks", "-c", "log.showRoot=true", "-C", str(root), *args],
                                  input=stdin.encode("ascii"), capture_output=True, env=env, timeout=TIMEOUT)
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            raise _GitError(str(error)) from None
        if done.returncode != 0:
            raise _GitError("git %s failed" % args[0])
        return done.stdout

    return run


def _text(data):
    return data.decode("utf-8", "replace")


def _is_top_level(root, run):
    if not (root / ".git").exists() and not (root / ".git").is_symlink():
        return False
    return Path(_text(run("rev-parse", "--show-toplevel")).rstrip("\n")).resolve() == root


def _commit_of(version):
    """The commit a version names, or None for a version string."""
    sha = version[:-len("-dirty")] if version.endswith("-dirty") else version
    return sha if SHA.fullmatch(sha) else None


def _existing(run, shas):
    """The `shas` that are commits of the repository."""
    if not shas:
        return set()
    out = run("cat-file", "--batch-check", stdin="".join(sha + "\n" for sha in shas))
    return {words[0] for words in (line.split() for line in _text(out).splitlines())
            if len(words) == 3 and words[1] == "commit"}


def _log(run, *args):
    fields = _text(run("log", "--date-order", "--no-show-signature", "--no-color", "--encoding=UTF-8", "-z",
                       "--format=%H%x00%cs%x00%s", *args, "--")).split("\0")
    return [{"sha": fields[i], "date": fields[i + 1], "subject": fields[i + 2]}
            for i in range(0, len(fields) - 2, 3)]


class _History:
    """What the batches are read from; each thing is asked of git once."""

    def __init__(self, run, heads):
        self.run, self.heads = run, heads
        self.parents = {words[0]: words[1:] for words in
                        (line.split() for line in _text(run("rev-list", "--parents", *heads, "--")).splitlines())}
        self.added, self.ancestors, self.states = {}, {}, {}

    def state_text(self, commit):
        """The commit's state.json, or "" when it has none."""
        if commit not in self.states:
            out = self.run("cat-file", "--batch", stdin="%s:%s\n" % (commit, STATE))
            header, _, body = out.partition(b"\n")
            words = header.split()
            found = len(words) == 3 and words[1] == b"blob"
            self.states[commit] = _text(body[:int(words[2])]) if found else ""
        return self.states[commit]

    def state(self, commit, key):
        try:
            value = json.loads(self.state_text(commit))[key]
        except (ValueError, KeyError, TypeError, RecursionError):
            return {}
        return value if isinstance(value, dict) else {}

    def _ancestors(self, commit):
        """The commit and everything before it."""
        if commit not in self.ancestors:
            seen, todo = set(), [commit]
            while todo:
                one = todo.pop()
                if one not in seen:
                    seen.add(one)
                    todo += self.parents.get(one, [])
            self.ancestors[commit] = seen
        return self.ancestors[commit]

    def _adding(self, text):
        """The commits that changed how often state.json says `text`, newest first."""
        if text not in self.added:
            self.added[text] = _text(self.run(
                "log", "--date-order", "--full-history", "--no-show-signature", "--no-textconv", "--no-ext-diff",
                "--format=%H", "-S" + text, *self.heads, "--", STATE)).split()
        return self.added[text]

    def planning(self, commit, subject):
        """The commit that planned the milestone the subject starts with, at or before `commit`, or None."""
        hit = MILESTONE.match(subject)
        if not hit:
            return None
        number, letter = hit.groups()
        for identifier in [number, number + letter] if letter else [number]:
            text = '"%s-AC1"' % identifier
            found = next((sha for sha in self._adding(text) if sha in self._ancestors(commit)), None)
            if found and text in self.state_text(found):
                return found
        return None

    def batch(self, planning):
        parents = self.parents.get(planning)
        before = self.state(parents[0], "milestones") if parents else {}
        milestones = [m for m in self.state(planning, "milestones") if m not in before]
        requirements = [r for r, m in self.state(planning, "requirements").items() if m in milestones]
        return {"milestones": milestones, "requirements": requirements}


def _grouped(run, previous, current):
    """(batches, untied commits) of what `current` reaches and `previous` does not."""
    commits = _log(run, *current, "--not", *previous)
    if not commits:
        return [], []
    history = _History(run, current)
    keys = {c["sha"]: history.planning(c["sha"], c["subject"]) for c in commits}
    listed = set(keys.values()) - {None}
    groups = {}
    for commit in commits:  # a planning commit belongs to its own batch whatever its subject says
        key = commit["sha"] if commit["sha"] in listed else keys[commit["sha"]]
        groups.setdefault(key, []).append(commit)
    untied = groups.pop(None, [])
    batches = []
    for planning, members in groups.items():
        described, = _log(run, "--max-count=1", planning)
        batches.append(dict(history.batch(planning), planning=described, commits=members))
    return batches, untied


def changes(plugin_root, previous_versions, current_versions):
    result = {"previous": list(previous_versions), "current": list(current_versions), "available": False,
              "unknown": [], "batches": [], "untied": []}
    try:
        root = Path(plugin_root).resolve()
        run = _runner(root)
        if not _is_top_level(root, run):
            return result
        versions = result["previous"] + result["current"]
        existing = _existing(run, sorted({_commit_of(v) for v in versions} - {None}))
        previous, current = (sorted({_commit_of(v) for v in side} & existing)
                             for side in (result["previous"], result["current"]))
        if not previous or not current:
            return result
        batches, untied = _grouped(run, previous, current)
    except Exception:  # git trouble never stops the review
        return result
    result.update(available=True, batches=batches, untied=untied,
                  unknown=sorted({v for v in versions if _commit_of(v) not in existing}))
    return result
