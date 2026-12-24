"""The harness's own commits between two reviews' versions (M37). Reads git only; standard library only.

`changes(plugin_root, previous_versions, current_versions, seen_versions)` returns
{"previous": [version], "current": [version], "available": bool, "unknown": [version not in the history],
 "batches": [{"planning": {sha, date, subject}, "requirements": [id], "milestones": [id],
              "commits": [{sha, date, subject}]}],
 "untied": [{sha, date, subject}]}
with commits newest first and batches ordered by their newest commit. A batch is the milestones one
commit planned together. A batch also holds the commit that introduced its requirements, when that is
listed and tied to nothing else.

For the verdicts (M38) each batch and each untied commit also has
"intent": [{"source": what is quoted, "text": the quote}], empty when nothing written states one, and
"holds": {seen version in the history: "all", "some" or "none" of its commits}.
"""
import json
import os
import re
import subprocess
from pathlib import Path

TIMEOUT = 60  # seconds for each git call
STATE = ".harness/state.json"
REQUIREMENTS = ".harness/requirements.md"
SHA = re.compile(r"[0-9a-f]{40}")
MILESTONE = re.compile(r"(?:harness: (?:baseline for|plan) )?(M[0-9]+)([a-z]?)(?![A-Za-z0-9])")
# What a commit message may hold without stating an intent.
PREFIX = re.compile(r"\s*(?:harness: (?:baseline for|plan) M[0-9]+[a-z]?(?:-M[0-9]+[a-z]?)?"
                    r"|M[0-9]+[a-z]?(?:,? T[0-9]+)*:)")
BOOKKEEPING = re.compile(r"implementation phase complete|fix cycle [0-9]+ complete", re.IGNORECASE)
TRAILER = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+:\s")  # Co-Authored-By: and its like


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

    def __init__(self, run, heads, others):
        """`heads` are the current versions' commits; `others` are only asked about their ancestors."""
        self.run, self.heads = run, heads
        listed = _text(run("rev-list", "--parents", *heads, *others, "--")).splitlines()
        self.parents = {words[0]: words[1:] for words in (line.split() for line in listed)}
        self.added, self.ancestors, self.files = {}, {}, {}

    def file_text(self, commit, path):
        """The file as the commit has it, or "" when it has none."""
        if (commit, path) not in self.files:
            out = self.run("cat-file", "--batch", stdin="%s:%s\n" % (commit, path))
            header, _, body = out.partition(b"\n")
            words = header.split()
            found = len(words) == 3 and words[1] == b"blob"
            self.files[commit, path] = _text(body[:int(words[2])]).replace("\r\n", "\n") if found else ""
        return self.files[commit, path]

    def _before(self, commit, path):
        """The file as the commit's first parent has it."""
        parents = self.parents.get(commit)
        return self.file_text(parents[0], path) if parents else ""

    def state(self, commit, key):
        try:
            value = json.loads(self.file_text(commit, STATE))[key]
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

    def _adding(self, text, path):
        """The commits that changed how often the file says `text`, newest first."""
        if (text, path) not in self.added:
            self.added[text, path] = _text(self.run(
                "log", "--date-order", "--full-history", "--no-show-signature", "--no-textconv", "--no-ext-diff",
                "--format=%H", "-S" + text, *self.heads, "--", path)).split()
        return self.added[text, path]

    def planning(self, commit, subject):
        """The commit that planned the milestone the subject starts with, at or before `commit`, or None."""
        hit = MILESTONE.match(subject)
        if not hit:
            return None
        number, letter = hit.groups()
        for identifier in [number, number + letter] if letter else [number]:
            text, split = '"%s-AC1"' % identifier, '"%sa-AC1"' % identifier
            for found in self._adding(text, STATE):
                if found not in self._ancestors(commit):
                    continue
                if text in self.file_text(found, STATE):
                    return found
                # removed: go on to the planning commit only when the milestone was split, not archived
                if split not in self.file_text(found, STATE) or split in self._before(found, STATE):
                    break
        return None

    def batch(self, planning):
        parents = self.parents.get(planning)
        before = self.state(parents[0], "milestones") if parents else {}
        milestones = [m for m in self.state(planning, "milestones") if m not in before]
        requirements = [r for r, m in self.state(planning, "requirements").items() if m in milestones]
        return {"milestones": milestones, "requirements": requirements}

    def goal(self, planning, requirements):
        """(commit, the Goal paragraphs it added) of the commit that brought the batch's requirements."""
        first = min(requirements, key=lambda r: [int(n) for n in re.findall(r"[0-9]+", r)] + [r])
        text = "- [%s]" % first
        for sha in self._adding(text, REQUIREMENTS):
            if (sha in self._ancestors(planning) and text in self.file_text(sha, REQUIREMENTS)
                    and text not in self._before(sha, REQUIREMENTS)):
                old = _goal_paragraphs(self._before(sha, REQUIREMENTS))
                new = _goal_paragraphs(self.file_text(sha, REQUIREMENTS))
                return sha, "\n\n".join(p for p in new if p not in old)
        return None, ""

    def intent(self, planning, requirements):
        """The batch's goal and requirements, quoted."""
        if not requirements:
            return []
        found = []
        sha, goal = self.goal(planning, requirements)
        if goal:
            found.append({"source": "the goal (commit %s)" % sha[:12], "text": goal})
        document = self.file_text(planning, REQUIREMENTS)
        for identifier in requirements:
            text = _requirement(document, identifier)
            if text:
                found.append({"source": "%s (commit %s)" % (identifier, planning[:12]), "text": text})
        return found

    def holds(self, commits, seen):
        """{version: how many of the commits it holds: "all", "some" or "none"}; `seen` is version -> sha."""
        found = {}
        for version, head in seen.items():
            number = sum(c["sha"] in self._ancestors(head) for c in commits)
            found[version] = "all" if number == len(commits) else "some" if number else "none"
        return found


def _goal_paragraphs(document):
    hit = re.search(r"(?ms)^## Goal[ \t]*$(.*?)(?=^## |\Z)", document)
    return [p.strip("\n") for p in re.split(r"\n[ \t]*\n", hit.group(1)) if p.strip()] if hit else []


def _requirement(document, identifier):
    """The requirement's line with its indented continuation lines, or ""."""
    found = []
    for line in document.split("\n"):
        if found and line.strip() and line[0] not in " \t":
            break
        if found or line.startswith("- [%s]" % identifier):
            found.append(line)
    return "\n".join(found).rstrip()


def _messages(run, previous, current):
    """sha -> (is a merge, message without its trailers) of what `current` reaches and `previous` does not."""
    fields = _text(run("log", "--no-show-signature", "--no-color", "--encoding=UTF-8", "-z",
                       "--format=%H%x00%P%x00%B", *current, "--not", *previous, "--")).split("\0")
    found = {}
    for i in range(0, len(fields) - 2, 3):
        paragraphs = re.split(r"\n[ \t]*\n", fields[i + 2].strip())
        if len(paragraphs) > 1:  # trailers are in the last paragraph, never in the subject
            paragraphs[-1] = "\n".join(l for l in paragraphs[-1].splitlines() if not TRAILER.match(l))
        found[fields[i]] = (len(fields[i + 1].split()) > 1, "\n\n".join(paragraphs).strip())
    return found


def _quoted_messages(commits, messages):
    """The messages of `commits` that state an intent."""
    found = []
    for commit in commits:
        merge, message = messages[commit["sha"]]
        words = BOOKKEEPING.sub(" ", PREFIX.sub("", message, count=1)).split()
        if not merge and sum(any(c.isalnum() for c in word) for word in words) >= 3:
            found.append({"source": "commit %s" % commit["sha"][:12], "text": message})
    return found


def _grouped(run, previous, current, seen):
    """(batches, untied commits) of what `current` reaches and `previous` does not."""
    commits = _log(run, *current, "--not", *previous)
    if not commits:
        return [], []
    history = _History(run, current, sorted(set(seen.values())))
    messages = _messages(run, previous, current)
    keys = {c["sha"]: history.planning(c["sha"], c["subject"]) for c in commits}
    listed = set(keys.values()) - {None}
    # the commit that brought a batch's requirements names no milestone; the older-planned batch gets it first
    for planning in sorted(listed, key=lambda sha: (len(history._ancestors(sha)), sha)):
        requirements = history.batch(planning)["requirements"]
        source = history.goal(planning, requirements)[0] if requirements else None
        if source in keys and keys[source] is None and source not in listed:
            keys[source] = planning
    groups = {}
    for commit in commits:  # a planning commit belongs to its own batch whatever its subject says
        key = commit["sha"] if commit["sha"] in listed else keys[commit["sha"]]
        groups.setdefault(key, []).append(commit)
    untied = groups.pop(None, [])
    batches = []
    for planning, members in groups.items():
        described, = _log(run, "--max-count=1", planning)
        batch = dict(history.batch(planning), planning=described, commits=members)
        batch["intent"] = (history.intent(planning, batch["requirements"])
                           or _quoted_messages([c for c in members if c["sha"] != planning], messages))
        batch["holds"] = history.holds(members, seen)
        batches.append(batch)
    for commit in untied:
        commit.update(intent=_quoted_messages([commit], messages), holds=history.holds([commit], seen))
    return batches, untied


def changes(plugin_root, previous_versions, current_versions, seen_versions):
    result = {"previous": list(previous_versions), "current": list(current_versions), "available": False,
              "unknown": [], "batches": [], "untied": []}
    try:
        root = Path(plugin_root).resolve()
        run = _runner(root)
        if not _is_top_level(root, run):
            return result
        versions = result["previous"] + result["current"]
        existing = _existing(run, sorted({_commit_of(v) for v in versions + list(seen_versions)} - {None}))
        previous, current = (sorted({_commit_of(v) for v in side} & existing)
                             for side in (result["previous"], result["current"]))
        if not previous or not current:
            return result
        seen = {v: _commit_of(v) for v in seen_versions if _commit_of(v) in existing}
        batches, untied = _grouped(run, previous, current, seen)
    except Exception:  # git trouble never stops the review
        return result
    result.update(available=True, batches=batches, untied=untied,
                  unknown=sorted({v for v in versions if _commit_of(v) not in existing}))
    return result
