#!/usr/bin/env python3
"""Start, report on, and stop the unattended implement loop's background driver.

`start` launches a detached driver process (its own session, not a child of the
caller) and returns. The driver keeps the Mac awake with `caffeinate -w <pid>`,
runs successive fresh `/harness:implement` steps, decides after each in `judge_step`
from the recorded state,
and ends with exactly one stop notification. `status` and `stop` find the driver
through `.harness/loop/driver.pid`.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import fcntl
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
import uuid
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True

SCRIPT = Path(__file__).resolve()
sys.path.insert(0, str(SCRIPT.parent))
from requirements_ids import functional_requirement_ids  # noqa: E402
HARNESS_ROOT = SCRIPT.parent.parent
STEP_PROMPT = "/harness:implement"
DEFAULT_GRACE = 20.0
DEFAULT_STEP_TIMEOUT = 3 * 60 * 60
# Builders run behind anything else on the machine (a live server, the owner's own work):
# the driver lowers its own priority to at least this niceness, and every step inherits it.
DEFAULT_NICE = 10
DEFAULT_BASH_MAX_TIMEOUT_MS = 30 * 60 * 1000  # longest one Bash command may run in a step session
START_WAIT = 4.0
STOP_EXTRA_WAIT = 45.0  # long enough for the stop notification to use every try
POLL = 0.1
WAIT_LIMIT = 12 * 3600  # a usage-limit reset further ahead than this still ends the loop
WAIT_MARGIN = 120  # the loop starts the next step this long after the reset
DEFAULT_ALERT_CONFIG = "~/.config/harness-e2e/alert.json"
NTFY_TIMEOUT = 10  # seconds one ntfy POST may take
NTFY_RETRY_DELAYS = (1, 3)  # seconds before each further try when the connection to ntfy fails
NETWORK_ERROR = "network error: "
NTFY_LIMIT = 4096  # largest message body ntfy accepts, in UTF-8 bytes
TRUNCATED_MARK = " … [truncated]"
CHECK_TIMEOUT = 120  # seconds the sign-in check session may run (2 minutes)
CHECK_OK = "HARNESS_LOOP_CHECK_OK"
CHECK_MISSING = "HARNESS_LOOP_CHECK_MISSING"
CHECK_PROMPT = (
    "If a skill named harness:implement is available to you, reply with exactly "
    f"{CHECK_OK}; otherwise reply with exactly {CHECK_MISSING}. Use no tools."
)

RESULT_MARKER = "HARNESS_LOOP_RESULT:"
RESULT_INSTRUCTION = (
    "When you finish, end your final message with exactly one line: "
    f"`{RESULT_MARKER} BOUNDARY` if you stopped at a normal milestone or phase boundary "
    "(for example a milestone set to REVIEW, DONE or SPLIT, or a phase handed off), or "
    f"`{RESULT_MARKER} HUMAN \u2014 <one plain sentence saying what the owner must decide or do>` "
    "if you stopped for the human for any other reason (a milestone BLOCKED, an escalation, "
    "a decision needed, an exhausted continuation, retry or review-cycle cap, a planning stop, "
    "or anything else). "
    "Planning is owner-run through /harness:plan: never generate milestones or add a "
    "batch in this session. "
    "Combining features is owner-run: never run /harness:combine-features or "
    "scripts/combine-features.py in this session. "
    "Tidying spare copies is owner-run: never run /harness:tidy or scripts/tidy.py in this session."
)
# The claude CLI's own account error lines. A session's output counts as an account
# stop only when the session exited non-zero and its last non-empty line starts with
# one of these, so a successful summary that merely mentions "usage limit" or
# "/login" (a project building those features) is never mistaken for one.
SIGNED_OUT_PATTERNS = (
    r"not logged in\b", r"invalid api key\b", r"oauth token has expired\b",
    r"api error: 401\b", r"api error\b.*\bauthentication_error\b",
)
USAGE_LIMIT_PATTERNS = (
    r"(?:claude ai )?usage limit reached\b", r"you've hit your limit\b", r"[\w-]+ limit reached\b",
)

# The only parent environment names a session may see. Each passes through only
# when set in the parent; GIT_TERMINAL_PROMPT is always forced to "0".
SESSION_ENV_NAMES = (
    "PATH",
    "HOME",
    "USER",
    "GIT_TERMINAL_PROMPT",
    "CLAUDE_CODE_OAUTH_TOKEN",
    "ANTHROPIC_API_KEY",
    "CLAUDE_CONFIG_DIR",
)

# Commands an unattended session must never run, in Claude Code permission-rule
# syntax. Passed both as --disallowedTools values and as --settings
# permissions.deny. Committing on the milestone branch stays allowed, so a commit
# on main is blocked by denying every way of moving onto main (checkout, switch,
# forced create-and-switch, forced branch moves and renames, ref rewrites); M3's
# start gate also refuses to run on main. History rewrites are denied too: every
# non-path reset (--soft, --mixed, --keep, --merge, HEAD~/HEAD^) and an amend
# wherever --amend appears on the line. A plain `git reset <path>` and ordinary
# commits stay allowed. "<prefix>:*" matches the prefix followed by a space or the
# end of the line; a bare "*" is a wildcard for any text, so HEAD~ and HEAD^ (whose
# count follows with no space) and the mid-line amend use "*".
DENY_RULES = (
    "Bash(git push:*)",
    "Bash(git merge:*)",
    "Bash(git pull:*)",
    "Bash(gh pr merge:*)",
    "Bash(git rebase:*)",
    "Bash(git reset --hard:*)",
    "Bash(git commit --amend:*)",
    "Bash(git filter-branch:*)",
    "Bash(git filter-repo:*)",
    "Bash(git checkout main:*)",
    "Bash(git checkout master:*)",
    "Bash(git switch main:*)",
    "Bash(git switch master:*)",
    "Bash(git branch -f:*)",
    "Bash(git update-ref:*)",
    "Bash(git branch -m:*)",
    "Bash(git branch -M:*)",
    "Bash(git branch --move:*)",
    "Bash(git branch --force:*)",
    "Bash(git checkout -B:*)",
    "Bash(git switch -C:*)",
    "Bash(git switch --force-create:*)",
    "Bash(git reset --soft:*)",
    "Bash(git reset --mixed:*)",
    "Bash(git reset --keep:*)",
    "Bash(git reset --merge:*)",
    "Bash(git reset HEAD~*)",
    "Bash(git reset HEAD^*)",
    "Bash(git commit * --amend*)",
)


def now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


# The driver's clock. Tests alone set HARNESS_LOOP_TEST_NOW (epoch seconds read at
# start) and HARNESS_LOOP_TEST_SCALE (clock seconds per real second); unset, it is the real clock.
CLOCK_START = time.monotonic()


def clock() -> float:
    test_now = os.environ.get("HARNESS_LOOP_TEST_NOW")
    if test_now is None:
        return time.time()
    scale = float(os.environ.get("HARNESS_LOOP_TEST_SCALE") or 1)
    return float(test_now) + (time.monotonic() - CLOCK_START) * scale


def state_dir(project: Path) -> Path:
    return project / ".harness" / "loop"


def write_atomic(path: Path, text: str) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text)
    os.replace(temporary, path)


def write_json(path: Path, value: dict) -> None:
    write_atomic(path, json.dumps(value, indent=2) + "\n")


def read_json(path: Path) -> dict | None:
    try:
        value = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def log(project: Path, message: str) -> None:
    """The single loop.log writer: one timestamped human-readable line per event."""
    with open(state_dir(project) / "loop.log", "a") as handle:
        handle.write(f"{now()} {message}\n")


def record_command(project: Path, pid: int, command: list[str]) -> None:
    """The single commands.log writer: one timestamped line per child process started."""
    with open(state_dir(project) / "commands.log", "a") as handle:
        handle.write(f"{now()} pid {pid}: {describe_command(command)}\n")


def describe_command(command: list[str]) -> str:
    """Render a child command line for the log, showing a prompt by length only."""
    shown = []
    for index, part in enumerate(command):
        if index > 0 and command[index - 1] == "-p":
            shown.append(f"<prompt: {len(part)} chars>")
        else:
            shown.append(part)
    return " ".join(shown)


def session_command(
    claude: str, prompt: str, parent_env=None, bash_max_timeout_ms: int = DEFAULT_BASH_MAX_TIMEOUT_MS
) -> tuple[list[str], dict[str, str]]:
    """Return the locked-down command line and minimal environment for one claude session."""
    parent = os.environ if parent_env is None else parent_env
    rules = list(DENY_RULES)
    command = [
        claude,
        "--permission-mode",
        "bypassPermissions",
        "--permission-prompts",
        "none",
        "--plugin-dir",
        str(HARNESS_ROOT),
        "--settings",
        json.dumps({"permissions": {"deny": rules}}),
        "--disallowedTools",
        *rules,
        "--append-system-prompt",
        RESULT_INSTRUCTION,
        "-p",
        prompt,
    ]
    env = {name: parent[name] for name in SESSION_ENV_NAMES if name in parent}
    env["GIT_TERMINAL_PROMPT"] = "0"
    # Print mode stops background tasks 10 minutes after the session's last turn,
    # which cut off subagents an orchestrator was waiting on (with a fallback
    # wake-up longer than 10 minutes) and was read as a human stop. "0" waits
    # indefinitely; the step time limit still bounds a hung step.
    env["CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS"] = "0"
    # Set here rather than in SESSION_ENV_NAMES so a parent value never overrides the configured one.
    env["BASH_MAX_TIMEOUT_MS"] = str(bash_max_timeout_ms)
    return command, env


# Telemetry (M34). The imports are inside the try blocks: nothing about telemetry may
# reach the driver, whose decisions, notifications and loop files do not depend on it.
def telemetry_session_id() -> str | None:
    """A session id for the next step when telemetry is on, else None."""
    try:
        import telemetry_outbox

        if telemetry_outbox.config_status()[0] == "on":
            return str(uuid.uuid4())
    except BaseException:
        pass
    return None


def telemetry_record(session: str | None, name: str, metadata) -> None:
    """One event on `session`'s trace; `metadata` is a function so building it cannot fail the driver either."""
    if session is None:
        return
    try:
        import telemetry_direct

        telemetry_direct.loop_event(session, name, metadata())
    except BaseException:
        pass


# Statuses that settle a milestone for the loop: never "the current one", never announced as starting.
SETTLED_STATUSES = {"DONE", "DEFERRED"}


def current_milestone(project: Path) -> str | None:
    """The milestone the next session works on.

    The state's own current_milestone wins while it names an unsettled milestone;
    otherwise the first milestone that is neither DONE nor DEFERRED (a DEFERRED
    milestone was set aside by the owner and is never picked up again).
    """
    state = read_json(project / ".harness" / "state.json")
    milestones = state.get("milestones") if state else None
    if not isinstance(milestones, dict):
        return None
    named = state.get("current_milestone")
    record = milestones.get(named) if isinstance(named, str) else None
    if isinstance(record, dict) and record.get("status") not in SETTLED_STATUSES:
        return named
    for identifier, milestone in milestones.items():
        if not isinstance(milestone, dict) or milestone.get("status") not in SETTLED_STATUSES:
            return identifier
    return None


# Notification seam: `notify` picks a sink from the persisted config.
def file_sink(path: str):
    def send(message: str) -> str:
        with open(path, "a") as handle:
            handle.write(f"{now()} {message}\n")
        return f"file {path}"

    return send


class NotSent(Exception):
    """An ntfy send that failed; carries only a sanitized reason, never the server or topic."""


def alert_config_path(option: str | None) -> str:
    """The alert config path: --alert-config, else $HARNESS_LOOP_ALERT_CONFIG, else the default."""
    chosen = option or os.environ.get("HARNESS_LOOP_ALERT_CONFIG") or DEFAULT_ALERT_CONFIG
    return os.path.abspath(os.path.expanduser(chosen))


def config_problem(text: str | None) -> tuple[str | None, str, str]:
    """Return (reason, server, topic) for the alert config text; reason is None when it is valid."""
    if text is None:
        return "alert config missing", "", ""
    try:
        value = json.loads(text)
    except ValueError:
        return "alert config is not valid JSON", "", ""
    if not isinstance(value, dict):
        return "alert config is not a JSON object", "", ""
    server, topic = value.get("ntfy_server"), value.get("ntfy_topic")
    if not (isinstance(server, str) and server.startswith(("http://", "https://"))):
        return "alert config has no valid ntfy_server", "", ""
    if not (isinstance(topic, str) and topic and not re.search(r"[/?#\s]", topic)):
        return "alert config has no valid ntfy_topic", "", ""
    return None, server, topic


def ntfy_sink(path: str, opener=urllib.request.urlopen):
    """POST the message to <ntfy_server>/<ntfy_topic>, reading the config file afresh on every send.

    Every reason is built from fixed text, status codes and class names, never from an
    exception's text or the URL, and is raised outside any except block so no chained
    exception (which would carry the URL) is attached.

    A failed connection is tried again after each of NTFY_RETRY_DELAYS; any answer from the
    server, and any config problem, is final. A timed-out try may still have been delivered,
    so a message can rarely arrive twice.
    """

    def attempt(message: str) -> tuple[str | None, str]:
        try:
            text = Path(path).read_text(encoding="utf-8")
        except FileNotFoundError:
            text = None
        except (OSError, ValueError):
            return "alert config unreadable", ""
        reason, server, topic = config_problem(text)
        if reason:
            return reason, topic
        request = urllib.request.Request(
            server.rstrip("/") + "/" + topic,
            data=message.encode("utf-8"),
            method="POST",
            headers={"Content-Type": "text/plain; charset=utf-8"},
        )
        try:
            with opener(request, timeout=NTFY_TIMEOUT) as response:
                status = getattr(response, "status", None)
        except urllib.error.HTTPError as error:
            code = error.code if isinstance(error.code, int) else "error"
            error.close()
            return f"HTTP {code}", topic
        except urllib.error.URLError as error:
            cause = error.reason if isinstance(error.reason, BaseException) else error
            return f"{NETWORK_ERROR}{type(cause).__name__}", topic
        except Exception as error:
            return f"{NETWORK_ERROR}{type(error).__name__}", topic
        if isinstance(status, int) and 200 <= status < 300:
            return None, f"ntfy HTTP {status}"
        return f"HTTP {status if isinstance(status, int) else 'status unknown'}", topic

    def send(message: str) -> str:
        reason, detail = attempt(message)
        tries = 1
        for delay in NTFY_RETRY_DELAYS:
            if reason is None or not reason.startswith(NETWORK_ERROR):
                break
            time.sleep(delay)
            reason, detail = attempt(message)
            tries += 1
        if reason is None:
            return detail if tries == 1 else f"{detail}, try {tries}"
        if detail:  # final guard: the topic never leaves the sink
            reason = reason.replace(detail, "<topic>")
        raise NotSent(reason) from None

    return send


def choose_sink(config: dict):
    if config.get("notify_file"):
        return file_sink(config["notify_file"])
    return ntfy_sink(config.get("alert_config") or alert_config_path(None))


def not_sent_reason(error: Exception) -> str:
    """The loggable reason for a failed send: the sink's own text, else only the class name."""
    return str(error) if isinstance(error, (NotSent, OSError)) else type(error).__name__


_LABELS: dict[Path, str] = {}


def project_label(project: Path) -> str:
    """`project` for a plain project, `project / feature` inside a feature worktree.

    A feature worktree is a linked worktree whose parent directory is the main checkout's
    `<name>.features`. Any failure to tell falls back to the directory name.
    """
    if project not in _LABELS:
        label = project.name
        try:
            out = subprocess.run(
                ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                cwd=project, text=True, capture_output=True, timeout=5, check=False,
            )
            common = Path(out.stdout.strip())
            if out.returncode == 0 and common.name == ".git":
                main = common.parent
                resolved = project.resolve()
                if main.resolve() != resolved and resolved.parent == main.resolve().parent / f"{main.name}.features":
                    label = f"{main.name} / {project.name}"
        except Exception:
            pass
        _LABELS[project] = label
    return _LABELS[project]


def prepare_message(project: Path, message: str) -> str:
    """Label a message with its project and cut it to the ntfy limit, marking any cut."""
    labelled = f"[{project_label(project)}] {message}"
    if len(labelled.encode("utf-8")) <= NTFY_LIMIT:
        return labelled
    budget = NTFY_LIMIT - len(TRUNCATED_MARK.encode("utf-8"))
    # Decoding drops only a trailing partial character, so the cut lands on a character boundary.
    return labelled.encode("utf-8")[:budget].decode("utf-8", errors="ignore") + TRUNCATED_MARK


def notify(project: Path, config: dict, message: str) -> None:
    message = prepare_message(project, message)
    try:
        where = choose_sink(config)(message)
    except Exception as error:
        log(project, f"notification not sent: {not_sent_reason(error)}: {message}")
        return
    log(project, f"notification sent ({where}): {message}")


MILESTONE_HEADING = re.compile(r"^## (\S+) (?:—|-) (.+?)\s*$")
CRITERION_ITEM = re.compile(r"^\s*- (?:\[[ xX]\] )?(.*)$")
TIERS = ("Cheap", "Mid", "Top")


def collapse(value) -> str:
    """Collapse every whitespace run to one space; anything that is not text becomes empty."""
    return " ".join(value.split()) if isinstance(value, str) else ""


def milestone_section(project: Path, identifier: str) -> tuple[str | None, list[str]]:
    """The name and body lines of the `## <identifier> — <name>` section in milestones.md, or (None, [])."""
    try:
        lines = (project / ".harness" / "milestones.md").read_text().splitlines()
    except (OSError, ValueError):
        return None, []
    for index, line in enumerate(lines):
        match = MILESTONE_HEADING.match(line)
        if match and match.group(1) == identifier:
            body = []
            for following in lines[index + 1:]:
                if following.startswith("## "):
                    break
                body.append(following)
            return match.group(2), body
    return None, []


def subsection(body: list[str], heading: str) -> list[str] | None:
    """The lines under `### <heading>` up to the next `### ` heading or the end, or None."""
    for index, line in enumerate(body):
        if line.strip() == f"### {heading}":
            lines = []
            for following in body[index + 1:]:
                if following.startswith("### "):
                    break
                lines.append(following)
            return lines
    return None


def milestone_record(project: Path, identifier: str) -> dict:
    """The state.json record for one milestone; empty when the file or the record is missing or malformed."""
    try:
        state = read_json(project / ".harness" / "state.json")
    except ValueError:
        return {}
    milestones = (state or {}).get("milestones")
    record = milestones.get(identifier) if isinstance(milestones, dict) else None
    return record if isinstance(record, dict) else {}


def state_criteria(record: dict) -> list[str]:
    """The `<id> <text>` criteria recorded in state.json, skipping entries without string id and text."""
    items = record.get("criteria")
    if not isinstance(items, list):
        return []
    criteria = []
    for item in items:
        if isinstance(item, dict) and isinstance(item.get("id"), str) and isinstance(item.get("text"), str):
            criteria.append(collapse(f"{item['id']} {item['text']}"))
    return [criterion for criterion in criteria if criterion]


def markdown_criteria(body: list[str]) -> list[str]:
    """The list items under `### Acceptance Criteria` in milestones.md, with any checkbox removed."""
    criteria = []
    for line in subsection(body, "Acceptance Criteria") or []:
        match = CRITERION_ITEM.match(line)
        if match and collapse(match.group(1)):
            criteria.append(collapse(match.group(1)))
    return criteria


def rewordings(body: list[str]) -> list[str]:
    """The `Reworded ...` items under `### Decisions` in milestones.md, without the leading `Reworded `."""
    items = []
    for line in subsection(body, "Decisions") or []:
        match = CRITERION_ITEM.match(line)
        text = collapse(match.group(1)) if match else ""
        if text.startswith("Reworded "):
            items.append(text[len("Reworded "):])
    return items


def milestone_start_summary(project: Path, identifier: str) -> str:
    """The notification sent before a session starts a milestone: id, name, goal and scope, criteria."""
    heading, body = milestone_section(project, identifier)
    record = milestone_record(project, identifier)
    name = collapse(heading) or collapse(record.get("outcome")) or identifier
    outcome_lines = subsection(body, "Outcome")
    goal = collapse("\n".join(outcome_lines)) if outcome_lines is not None else ""
    goal = goal or collapse(record.get("outcome"))
    criteria = state_criteria(record) or markdown_criteria(body)
    lines = [f"{identifier} starting — {name}"]
    if goal:
        lines.append(f"Goal and scope: {goal}")
    lines.append("Acceptance criteria:")
    if criteria:
        lines.extend(f"- {criterion}" for criterion in criteria)
    else:
        lines.append("(none recorded)")
    return "\n".join(lines)


def milestone_finish_report(project: Path, identifier: str) -> str:
    """The notification sent when a milestone reaches DONE: result, task count, tiers, and reviewers,
    then one `reworded:` line for each rewording recorded under the milestone's `### Decisions`."""
    heading, body = milestone_section(project, identifier)
    record = milestone_record(project, identifier)
    name = collapse(heading) or collapse(record.get("outcome")) or identifier
    result = collapse(record.get("status")) or "UNKNOWN"
    tasks = record.get("tasks") if isinstance(record.get("tasks"), list) else []
    counts = {tier: 0 for tier in TIERS}
    unrecorded = 0
    for task in tasks:
        routing = task.get("routing") if isinstance(task, dict) else None
        tier = routing.get("tier") if isinstance(routing, dict) else None
        if tier in TIERS:
            counts[tier] += 1
        else:
            unrecorded += 1
    reviews = record.get("reviews") if isinstance(record.get("reviews"), list) else []
    reviewers = []
    for review in reviews:
        tier = collapse(review.get("tier")) if isinstance(review, dict) else ""
        if tier and tier not in reviewers:
            reviewers.append(tier)
    tally = f"{len(tasks)} {'task' if len(tasks) == 1 else 'tasks'}: " + ", ".join(
        f"{counts[tier]} {tier}" for tier in TIERS)
    if unrecorded:
        tally += f", {unrecorded} unrecorded"
    review = f"reviewed by {' and '.join(reviewers)}" if reviewers else "no review recorded"
    first = f"{identifier} {result} — {name} — {tally}; {review}."
    return "\n".join([first, *(f"reworded: {item}" for item in rewordings(body))])


# Driver identity and liveness.
def read_pid(project: Path) -> int | None:
    try:
        return int((state_dir(project) / "driver.pid").read_text().strip())
    except (OSError, ValueError):
        return None


def is_driver(pid: int) -> bool:
    """True only for a live process that is this script's driver (a recycled pid is stale)."""
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return False
    command = subprocess.run(
        ["ps", "-o", "command=", "-p", str(pid)], text=True, capture_output=True, check=False
    ).stdout
    return "implement-loop" in command and " _driver" in command


def process_exists(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def group_exists(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def running_driver(project: Path) -> int | None:
    """Return the live driver's pid, removing a stale pid file."""
    pid = read_pid(project)
    pid_file = state_dir(project) / "driver.pid"
    if pid is not None and is_driver(pid):
        return pid
    if pid_file.exists():
        pid_file.unlink(missing_ok=True)
    return None


# The driver.
PROGRESS = "progress"
FINISHED = "finished: every milestone is DONE"
FAILED_STEP = "failed step: no state progress"
MILESTONE_CAP = 10
CAP_REACHED = f"cap: {MILESTONE_CAP} milestones reached DONE during this start"


def done_milestones(project: Path) -> set[str]:
    """Ids of the milestones whose status is DONE in state.json (empty without state)."""
    snapshot = take_snapshot(project)["statuses"] or {}
    return {identifier for identifier, status in snapshot.items() if status == "DONE"}


def take_snapshot(project: Path) -> dict:
    """Record what the judge compares: milestone statuses, current milestone, milestones.md hash."""
    state = read_json(project / ".harness" / "state.json")
    milestones = state.get("milestones") if state else None
    statuses = None
    if isinstance(milestones, dict):
        statuses = {
            identifier: milestone.get("status") if isinstance(milestone, dict) else None
            for identifier, milestone in milestones.items()
        }
    try:
        notes = hashlib.sha256((project / ".harness" / "milestones.md").read_bytes()).hexdigest()
    except OSError:
        notes = None
    requirements = state.get("requirements") if state else None
    return {
        "statuses": statuses,
        "current": state.get("current_milestone") if state else None,
        "notes": notes,
        "owned": sorted(requirements) if isinstance(requirements, dict) else None,
    }


def reset_time(output: str) -> str | None:
    """The usage-limit reset time the output gives (text after resets / reset at, or a |epoch suffix)."""
    found = re.search(r"resets?(?: at)?[ \t]+([^\n\u00b7|]*)", output, re.IGNORECASE)
    if found and found.group(1).strip():
        return found.group(1).strip()
    epoch = re.search(r"\|\s*(\d{9,11})\b", output)
    if epoch:
        return datetime.fromtimestamp(int(epoch.group(1))).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    return None


def reset_epoch(output: str, current: float) -> float | None:
    """The usage-limit reset as epoch seconds, or None when the output gives no readable time.

    Readable: a `|<epoch>` suffix, or a clock time (3pm, 3:30pm, 15:00) after resets / resets at,
    with an optional (Area/City) zone; a clock time is its next occurrence after `current`.
    """
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    if not lines:
        return None
    last = lines[-1]
    found = re.search(r"resets?(?: at)?[ \t]+([^\n\u00b7|]*)", last, re.IGNORECASE)
    if found and found.group(1).strip():
        text = re.fullmatch(
            r"(\d{1,2})(?::(\d{2}))?[ \t]*(am|pm)?(?:[ \t]*\(([^()]+)\))?",
            found.group(1).strip(), re.IGNORECASE,
        )
        if not text or not (text.group(2) or text.group(3)):
            return None
        hour, minute, meridian = int(text.group(1)), int(text.group(2) or 0), (text.group(3) or "").lower()
        if meridian:
            if not 1 <= hour <= 12:
                return None
            hour = hour % 12 + (12 if meridian == "pm" else 0)
        if hour > 23 or minute > 59:
            return None
        try:
            zone = ZoneInfo(text.group(4).strip()) if text.group(4) else datetime.fromtimestamp(current).astimezone().tzinfo
        except (ValueError, OSError, KeyError):  # an unknown zone name is unreadable
            return None
        at = datetime.fromtimestamp(current, zone).replace(hour=hour, minute=minute, second=0, microsecond=0)
        if at.timestamp() <= current:
            at = (at.replace(tzinfo=None) + timedelta(days=1)).replace(tzinfo=zone)
        return at.timestamp()
    epoch = re.search(r"\|\s*(\d{9,11})\b", last)
    return float(epoch.group(1)) if epoch else None


def account_stop(output: str, returncode: int | None) -> str | None:
    """Return the outcome when the CLI's error says Claude is signed out or the usage limit is reached.

    Only a failed session (non-zero exit) whose last non-empty line is a CLI account
    error counts; text anywhere else in a session's output never does.
    """
    if not returncode:
        return None
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    if not lines:
        return None
    last = lines[-1]

    def starts(patterns):
        return any(re.match(pattern, last, re.IGNORECASE) for pattern in patterns)

    if starts(SIGNED_OUT_PATTERNS):
        return "signed out of Claude"
    if starts(USAGE_LIMIT_PATTERNS):
        reset = reset_time(last)
        return "usage limit reached" + (f" (resets {reset})" if reset else "")
    return None


def human_stop(before: dict, after: dict, output: str) -> str | None:
    """Return the outcome when the session stopped for the human, from state first, then its result line."""
    # Only a milestone this step left BLOCKED counts; one already BLOCKED before the
    # step (a later milestone waiting on the owner) does not stop the loop.
    already = {name for name, status in (before["statuses"] or {}).items() if status == "BLOCKED"}
    for identifier, status in (after["statuses"] or {}).items():
        if status == "BLOCKED" and identifier not in already:
            return f"stopped for the human: milestone {identifier} is BLOCKED"
    if before["notes"] is None and after["notes"] is not None:
        return "stopped for the human: milestones planned; review the plan"
    # A batch added to an existing plan owns requirements nothing owned before; a
    # split only moves ownership between milestones, so it never matches.
    if set(after.get("owned") or ()) - set(before.get("owned") or ()) and before.get("notes") is not None:
        return "stopped for the human: milestones planned; review the plan"
    results = [line.strip() for line in output.splitlines() if line.strip().startswith(RESULT_MARKER)]
    if results:
        verdict = results[-1][len(RESULT_MARKER):].strip()
        if verdict.upper().startswith("HUMAN"):
            sentence = verdict[len("HUMAN"):].lstrip(" \t\u2014-\u2013:").strip()
            return f"stopped for the human: {sentence}" if sentence else "stopped for the human"
    return None


def judge_step(before: dict, after: dict, returncode: int | None, stopped: bool,
               timed_out: bool = False, step_timeout: float = DEFAULT_STEP_TIMEOUT,
               output: str = "") -> str:
    """Decide what follows a step from recorded state; the exit code never decides progress."""
    if stopped:
        return "stopped by owner"
    account = account_stop(output, returncode)
    if account:
        return account
    if timed_out:  # a step that overran its limit failed, whatever state it changed
        return f"failed step: time limit {step_timeout:g}s exceeded"
    statuses = after["statuses"]
    if statuses and all(status == "DONE" for status in statuses.values()):
        return FINISHED
    human = human_stop(before, after, output)
    if human:
        return human
    if before != after:
        return PROGRESS
    return FAILED_STEP


HUMAN_PREFIX = "stopped for the human"


def loop_result(output: str, outcome: str) -> tuple[str, str]:
    """The step's (result, sentence) for telemetry, from its last result line and the judged outcome."""
    results = [line.strip() for line in output.splitlines() if line.strip().startswith(RESULT_MARKER)]
    verdict = results[-1][len(RESULT_MARKER):].strip() if results else ""
    if verdict.upper().startswith("HUMAN"):
        return "HUMAN", verdict[len("HUMAN"):].lstrip(" \t\u2014-\u2013:").strip() or outcome
    if verdict.upper().startswith("BOUNDARY"):
        return "BOUNDARY", outcome
    return ("HUMAN" if outcome.startswith(HUMAN_PREFIX) else "NONE"), outcome


CONDITIONS = (  # (outcome prefix, condition code)
    ("finished", "finished"),
    ("cap:", "cap"),
    ("failed steps", "failed_steps"),
    (HUMAN_PREFIX, "human_stop"),
    ("signed out", "signed_out"),
    ("usage limit", "usage_limit"),
    ("stopped by owner", "owner_stop"),
)


def condition_for(outcome: str) -> str:
    """The condition code for a driver outcome string; anything unmapped is a driver error."""
    for prefix, condition in CONDITIONS:
        if outcome.startswith(prefix):
            return condition
    return "driver_error"


def ask_for(condition: str, outcome: str, milestone: str) -> str:
    """Plain words saying what the owner is asked to decide or do after this stop."""
    if condition == "human_stop":
        sentence = outcome[len(HUMAN_PREFIX):].lstrip(": ").strip()
        if re.fullmatch(r"milestone \S+ is BLOCKED|milestones planned; review the plan", sentence):
            sentence = ""  # the driver's own wording, not the session's sentence
        return sentence or f"Read {milestone}'s entry in .harness/milestones.md and decide what happens next."
    if condition == "usage_limit":
        reset = re.search(r"\(resets (.*)\)$", outcome)
        return "Wait for the usage limit to reset" + (f", at {reset.group(1)}" if reset else "") + ", then run start again."
    return {
        "finished": "Nothing to do: every milestone is done. Review the branch when you are ready.",
        "cap": "Check the work so far, then run start again to carry on.",
        "failed_steps": "Look at .harness/loop/loop.log and the last step's output, then run start again.",
        "signed_out": "Sign in to Claude again (run claude, then /login), then run start again.",
        "owner_stop": "Nothing: you stopped it. Run start again to carry on.",
    }.get(condition, "Look at .harness/loop/loop.log: the loop hit an unexpected error.")


def lower_priority(target: int) -> int:
    """Raise this process's niceness to at least target (never lower it); return the niceness now held."""
    current = os.getpriority(os.PRIO_PROCESS, 0)
    if target > current:
        try:
            os.setpriority(os.PRIO_PROCESS, 0, target)
        except OSError:
            pass
    return os.getpriority(os.PRIO_PROCESS, 0)


class Driver:
    def __init__(self, project: Path):
        self.project = project
        self.loop = state_dir(project)
        self.config = read_json(self.loop / "config.json") or {}
        self.grace = float(self.config.get("grace", DEFAULT_GRACE))
        self.step_timeout = float(self.config.get("step_timeout", DEFAULT_STEP_TIMEOUT))
        self.bash_max_timeout_ms = int(self.config.get("bash_max_timeout_ms", DEFAULT_BASH_MAX_TIMEOUT_MS))
        self.nice = int(self.config.get("nice", DEFAULT_NICE))
        self.stop_requested = False
        self.finished = False
        self.notified = False
        self.started: set[str] = set()
        self.finished_ids: set[str] = set()
        self.caffeinate: subprocess.Popen | None = None
        self.step: subprocess.Popen | None = None
        self.milestone: str | None = None
        self.output = ""
        self.number = 0
        self.session: str | None = None  # the current step's session id, only when telemetry is on

    def request_stop(self, signum, _frame) -> None:
        self.stop_requested = True

    def spawn(self, command: list[str], **options) -> subprocess.Popen:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, close_fds=True, **options)
        log(self.project, f"child started pid {process.pid}: {describe_command(command)}")
        record_command(self.project, process.pid, command)
        return process

    def start_caffeinate(self) -> None:
        binary = os.environ.get("HARNESS_LOOP_CAFFEINATE", "caffeinate")
        try:
            self.caffeinate = self.spawn(
                [binary, "-w", str(os.getpid())],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except OSError as error:
            log(self.project, f"caffeinate not started: {error}")

    def stop_caffeinate(self) -> None:
        if self.caffeinate is None or self.caffeinate.poll() is not None:
            return
        self.caffeinate.terminate()
        try:
            self.caffeinate.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.caffeinate.kill()
            self.caffeinate.wait()

    def terminate_step(self) -> None:
        """SIGTERM the step's process group, then SIGKILL it if still alive after the grace period."""
        step = self.step
        if step is None:
            return
        pgid = step.pid
        if step.poll() is not None and not group_exists(pgid):
            return  # leader exited and nothing it started survives
        log(self.project, f"stopping step group {pgid}: SIGTERM, grace {self.grace:g}s")
        try:
            os.killpg(pgid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + self.grace
        while time.monotonic() < deadline:
            step.poll()
            if not group_exists(pgid):
                break
            time.sleep(POLL)
        else:
            log(self.project, f"step group {pgid} still alive after grace: SIGKILL")
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        step.wait()

    def run_step(self, number: int, attempt: int) -> tuple[int | None, bool, bool]:
        self.milestone = current_milestone(self.project)
        claude = self.config.get("claude") or "claude"
        command, env = session_command(claude, STEP_PROMPT, bash_max_timeout_ms=self.bash_max_timeout_ms)
        log(self.project, f"step {number} started: milestone {self.milestone}, attempt {attempt}")
        self.number = number
        self.session = telemetry_session_id()
        if self.session:  # before -p, so it is not read as one of the --disallowedTools values
            at = command.index("-p")
            command[at:at] = ["--session-id", self.session]
        out_path = self.loop / f"step-{number}.out"
        offset = out_path.stat().st_size if out_path.exists() else 0  # an earlier start may have used this name
        with open(out_path, "ab") as output:
            self.step = self.spawn(
                command,
                cwd=self.project,
                env=env,
                stdout=output,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        deadline = time.monotonic() + self.step_timeout
        timed_out = False
        write_json(
            self.loop / "current-step.json",
            {
                "step": number,
                "milestone": self.milestone,
                "attempt": attempt,
                "pid": self.step.pid,
                "started": now(),
                "clock": clock(),
            },
        )
        while self.step.poll() is None:
            if self.stop_requested:
                self.terminate_step()
                break
            if time.monotonic() >= deadline:
                timed_out = True
                log(self.project, f"step {number} exceeded time limit {self.step_timeout:g}s: terminating")
                self.terminate_step()
                break
            time.sleep(POLL)
        returncode = self.step.returncode
        log(self.project, f"step {number} ended: exit {returncode}")
        if group_exists(self.step.pid):  # the session exited but processes it started did not
            log(self.project, f"step {number} left processes running in group {self.step.pid}")
            self.terminate_step()
        with open(out_path, "rb") as handle:
            handle.seek(offset)
            self.output = handle.read().decode("utf-8", errors="replace")
        return returncode, self.stop_requested, timed_out

    def wait_for_reset(self) -> bool:
        """Wait out a usage limit whose reset is readable and at most 12 hours ahead; False when there is none."""
        current = clock()
        reset = reset_epoch(self.output, current)
        if reset is None or reset - current > WAIT_LIMIT:
            return False
        resume = max(reset, current) + WAIT_MARGIN
        when = datetime.fromtimestamp(reset).astimezone().strftime("%Y-%m-%d %H:%M %Z")
        write_json(self.loop / "waiting.json", {"reset": when, "since": now()})
        log(self.project, f"usage limit wait: begins at clock {current:.3f}, resumes at clock {resume:.3f}")
        telemetry_record(self.session, "usage-limit-wait", lambda: {
            "reset": when,
            "reset_at": datetime.fromtimestamp(reset).astimezone().isoformat(timespec="seconds"),
            "step": self.number,
            "milestone": self.milestone,
        })
        notify(
            self.project, self.config,
            f"usage limit reached; the loop is waiting for it to reset at {when} and will then start the next step by itself.",
        )
        try:
            while not self.stop_requested and clock() < resume:
                time.sleep(POLL)
        finally:
            (self.loop / "waiting.json").unlink(missing_ok=True)
        return True

    def finish(self, outcome: str) -> None:
        if self.finished:
            return
        self.finished = True
        self.terminate_step()  # a no-op unless the step or anything it started is still alive
        self.stop_caffeinate()
        condition, milestone, branch, ask = "driver_error", self.milestone or "none", "unknown", ""
        try:
            condition = condition_for(outcome)
            milestone = self.milestone or current_milestone(self.project) or "none"
            branch = git_output(self.project, "rev-parse", "--abbrev-ref", "HEAD") or "unknown"
            ask = ask_for(condition, outcome, milestone)
        except Exception as error:  # still write what we can and still notify
            log(self.project, f"could not build the full outcome record: {error}")
        try:
            write_json(
                self.loop / "outcome.json",
                {
                    "outcome": outcome, "condition": condition, "time": now(),
                    "milestone": milestone, "branch": branch, "ask": ask,
                },
            )
        except OSError as error:
            log(self.project, f"could not write outcome.json: {error}")
        log(self.project, f"final outcome: {outcome}")
        if not self.notified:
            self.notified = True
            notify(
                self.project,
                self.config,
                f"implement loop stopped: {outcome}. Stopped on milestone {milestone}, "
                f"branch {branch}. {ask}".rstrip(),
            )
        pid_file = self.loop / "driver.pid"
        if read_pid(self.project) == os.getpid():
            pid_file.unlink(missing_ok=True)

    def announce(self, identifier: str, build) -> None:
        """Send one milestone announcement; a failure is logged and never stops the loop."""
        try:
            notify(self.project, self.config, build(self.project, identifier))
        except Exception as error:
            log(self.project, f"could not announce {identifier}: {error}")

    def announce_start(self, identifier: str) -> None:
        if identifier not in self.started:
            self.started.add(identifier)
            self.announce(identifier, milestone_start_summary)

    def announce_before_step(self) -> None:
        current = current_milestone(self.project)
        if current is not None:
            self.announce_start(current)

    def announce_after_step(self, before: dict, after: dict) -> None:
        """Announce milestones this step began (start) or completed (finish), in state order."""
        earlier = before["statuses"] or {}
        current = current_milestone(self.project)
        for identifier, status in (after["statuses"] or {}).items():
            if earlier.get(identifier) == "DONE":
                continue  # already DONE when this step began: never announced
            moved = earlier.get(identifier) != status
            # Begun = left TODO during this step, or is the milestone now being worked on.
            # An old milestone whose status did not change (e.g. one left DEFERRED or
            # BLOCKED months ago) is not news and is never announced as starting.
            if status not in ("TODO", "DEFERRED") and (moved or identifier == current):
                self.announce_start(identifier)
            if status == "DONE" and identifier not in self.finished_ids:
                self.finished_ids.add(identifier)
                self.announce(identifier, milestone_finish_report)

    def run(self) -> int:
        for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(signum, self.request_stop)
        write_atomic(self.loop / "driver.pid", f"{os.getpid()}\n")
        niceness = lower_priority(self.nice)
        log(self.project, f"driver started: pid {os.getpid()}, project {self.project}, niceness {niceness}")
        outcome = "driver error"
        try:
            self.start_caffeinate()
            done_before = done_milestones(self.project)
            failures = 0
            for number in itertools.count(1):
                if self.stop_requested:
                    outcome = "stopped by owner"
                    break
                self.announce_before_step()
                before = take_snapshot(self.project)
                attempt = failures + 1
                returncode, stopped, timed_out = self.run_step(number, attempt)
                after = take_snapshot(self.project)
                self.announce_after_step(before, after)
                outcome = judge_step(
                    before, after, returncode, stopped, timed_out, self.step_timeout,
                    self.output,
                )
                log(self.project, f"step {number} outcome: {outcome}")
                telemetry_record(self.session, "loop-step", lambda: {
                    "step": number,
                    "attempt": attempt,
                    "milestone": self.milestone,
                    "exit_status": returncode,
                    **dict(zip(("result", "sentence"), loop_result(self.output, outcome))),
                    "outcome": outcome,
                })
                if outcome == PROGRESS:
                    failures = 0
                    if len(done_milestones(self.project) - done_before) >= MILESTONE_CAP:
                        outcome = CAP_REACHED
                        break
                elif outcome.startswith("failed step"):
                    failures += 1
                    if failures >= 2:
                        outcome = f"failed steps: two in a row; last: {outcome}"
                        break
                elif outcome.startswith("usage limit") and self.wait_for_reset():
                    continue  # the next pass starts the next step, or ends the loop if stopped meanwhile
                else:
                    break
        except Exception as error:  # the driver must always end with its notification
            outcome = f"driver error: {error}"
            log(self.project, outcome)
        finally:
            self.finish(outcome)
        return 0


# Commands.
def resolve_claude(option: str | None) -> str | None:
    candidate = option or os.environ.get("HARNESS_LOOP_CLAUDE") or "claude"
    if os.sep in candidate:
        path = Path(candidate).expanduser().resolve()
        return str(path) if os.access(path, os.X_OK) else None
    return shutil.which(candidate)


def section_body(text: str, heading: str) -> str | None:
    """Return the stripped text under `## <heading>` up to the next `## ` heading, or None."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.strip() == f"## {heading}":
            body = []
            for following in lines[index + 1:]:
                if following.startswith("## "):
                    break
                body.append(following)
            return "\n".join(body).strip()
    return None


def not_planned(project: Path, requirements_text: str) -> bool:
    """True when milestones.md is missing or a requirement has no owning milestone in state.json."""
    if not (project / ".harness" / "milestones.md").exists():
        return True
    try:
        state = json.loads((project / ".harness" / "state.json").read_text())
    except (OSError, ValueError):
        return False  # the implement skill migrates a missing or unreadable state
    if not isinstance(state, dict):
        return False
    owned = state.get("requirements") or {}
    documented, _ = functional_requirement_ids(requirements_text)
    return not documented <= set(owned)


def check_documents(project: Path) -> str | None:
    requirements = project / ".harness" / "requirements.md"
    try:
        text = requirements.read_text()
    except OSError:
        return "requirements are missing; write them (roast-requirements) before starting"
    if section_body(text, "Open Questions") != "None":
        return "requirements have open questions; answer them (roast-requirements) before starting"
    if not_planned(project, text):
        return "the requirements are not planned yet; run /harness:plan first"
    architecture = project / ".harness" / "architecture.md"
    if architecture.exists():
        status = section_body(architecture.read_text(), "Status")
        first = status.splitlines()[0].strip() if status else ""
        if first != "AGREED":
            return "the architecture is not agreed; agree it before starting"
    return None


def git_output(project: Path, *args: str) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(project), *args], text=True, capture_output=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 else None


def check_branch(project: Path) -> str | None:
    branch = git_output(project, "rev-parse", "--abbrev-ref", "HEAD")
    if branch is None:  # not a git repository: implement handles that
        return None
    protected = {"main", "master"}
    default = git_output(project, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if default:
        protected.add(default.removeprefix("origin/"))
    if branch in protected:
        return f"on the {branch} branch; switch to a working branch first"
    return None


def check_sign_in(project: Path, claude: str) -> str | None:
    command, env = session_command(claude, CHECK_PROMPT)
    try:
        process = subprocess.Popen(
            command,
            cwd=project,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            close_fds=True,
            start_new_session=True,
        )
    except OSError as error:
        return f"Claude did not start the sign-in check: {error}"
    try:
        stdout, stderr = process.communicate(timeout=CHECK_TIMEOUT)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.communicate()
        return "the sign-in check did not finish within 2 minutes"
    if process.returncode != 0:
        lines = [line.strip() for line in (stdout + "\n" + stderr).splitlines() if line.strip()]
        first = lines[0][:200] if lines else ""
        return (
            f"Claude did not answer the sign-in check (exit {process.returncode}): {first}; "
            "sign in to Claude and try again"
        )
    if CHECK_OK not in stdout or CHECK_MISSING in stdout:
        return "Claude cannot see the harness:implement skill; check the harness plugin is installed"
    return None


def acquire_start_lock(project: Path) -> tuple[int | None, str | None]:
    """Take the project's exclusive start lock: (fd, None), (None, reason), or (None, None) without .harness.

    The lock is a flock on the .harness directory itself, so taking it writes nothing.
    `start` holds it through the pre-start checks and hands the descriptor to the
    driver, which keeps it until it exits; a second start meanwhile is refused.
    """
    try:
        fd = os.open(project / ".harness", os.O_RDONLY)
    except OSError:
        return None, None  # no .harness: the requirements check refuses the start
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        os.close(fd)
        pid = running_driver(project)
        if pid is not None:
            return None, f"a driver is already running (pid {pid}); run stop first, or wait for it to finish"
        return None, "another start is already in progress for this project; wait for it to finish"
    return fd, None


def pre_start_gate(project: Path, claude: str) -> str | None:
    """Run the pre-start checks in order and return the first failure reason, or None."""
    pid = running_driver(project)
    if pid is not None:
        return f"a driver is already running (pid {pid}); run stop first, or wait for it to finish"
    return check_documents(project) or check_branch(project) or check_sign_in(project, claude)


def refuse(project: Path, reason: str, notify_file: str | None, alert_config: str) -> int:
    """Refuse to start: say why on stderr, send one notification, write nothing under .harness/loop."""
    print(f"cannot start: {reason}", file=sys.stderr)
    message = prepare_message(project, f"loop did not start: {reason}")
    try:
        choose_sink({"notify_file": notify_file, "alert_config": alert_config})(message)
    except Exception as error:
        print(f"notification not sent: {not_sent_reason(error)}", file=sys.stderr)
    return 1


def command_start(args, project: Path) -> int:
    if not (math.isfinite(args.step_timeout) and args.step_timeout > 0):
        print("cannot start: --step-timeout must be a positive number of seconds", file=sys.stderr)
        return 2
    bash_max = args.bash_max_timeout_ms
    if not (bash_max.isascii() and bash_max.isdigit() and int(bash_max) > 0):
        print("cannot start: --bash-max-timeout-ms must be a positive whole number of milliseconds", file=sys.stderr)
        return 2
    if not 0 <= args.nice <= 20:
        print("cannot start: --nice must be a whole number from 0 to 20", file=sys.stderr)
        return 2
    claude = resolve_claude(args.claude)
    if claude is None:
        print("cannot start: claude executable not found", file=sys.stderr)
        return 2
    notify_file = str(Path(args.notify_file).expanduser().resolve()) if args.notify_file else None
    alert_config = alert_config_path(args.alert_config)
    lock_fd, reason = acquire_start_lock(project)
    if reason is None:
        reason = pre_start_gate(project, claude)
    if reason is not None:
        return refuse(project, reason, notify_file, alert_config)
    loop = state_dir(project)
    loop.mkdir(parents=True, exist_ok=True)
    (loop / ".gitignore").write_text("*\n")
    write_json(
        loop / "config.json",
        {
            "claude": claude, "notify_file": notify_file, "alert_config": alert_config,
            "grace": args.grace, "step_timeout": args.step_timeout, "nice": args.nice,
            "bash_max_timeout_ms": int(bash_max),
        },
    )
    for stale in ("current-step.json", "outcome.json", "waiting.json"):
        (loop / stale).unlink(missing_ok=True)

    driver = subprocess.Popen(  # inherits the start lock and holds it until it exits
        [sys.executable, str(SCRIPT), "_driver", "--project", str(project)],
        cwd=project,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        close_fds=True,
        pass_fds=() if lock_fd is None else (lock_fd,),
        start_new_session=True,
    )
    deadline = time.monotonic() + START_WAIT
    while time.monotonic() < deadline:
        if read_pid(project) == driver.pid or driver.poll() is not None:
            break
        time.sleep(0.05)
    if read_pid(project) == driver.pid or (loop / "outcome.json").exists():
        print(f"started (pid {driver.pid})")
        return 0
    print(f"driver (pid {driver.pid}) did not record its pid; see {loop / 'loop.log'}", file=sys.stderr)
    return 1


def command_check(args, project: Path) -> int:
    claude = resolve_claude(args.claude)
    if claude is None:
        print("cannot check: claude executable not found", file=sys.stderr)
        return 2
    command, _ = session_command(claude, CHECK_PROMPT)
    print(describe_command(command))
    reason = pre_start_gate(project, claude)
    if reason is not None:
        print(f"check failed: {reason}")
        return 1
    print("check passed: harness:implement is visible")
    return 0


def command_status(args, project: Path) -> int:
    pid = running_driver(project)
    if pid is None:
        print("not running")
        return 0
    step = read_json(state_dir(project) / "current-step.json") or {}
    print("running")
    print(f"pid: {pid}")
    print(f"step: {step.get('step', 'not started')}")
    print(f"milestone: {step.get('milestone') if step else current_milestone(project)}")
    waiting = read_json(state_dir(project) / "waiting.json")
    if waiting:
        print(f"waiting for the usage limit to reset at {waiting.get('reset')}")
    return 0


def command_stop(args, project: Path) -> int:
    pid = running_driver(project)
    if pid is None:
        print("not running")
        return 0
    config = read_json(state_dir(project) / "config.json") or {}
    limit = float(config.get("grace", DEFAULT_GRACE)) + STOP_EXTRA_WAIT
    os.kill(pid, signal.SIGTERM)
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        if not process_exists(pid):
            print(f"stopped (pid {pid})")
            return 0
        time.sleep(POLL)
    print(f"driver (pid {pid}) did not exit within {limit:g}s", file=sys.stderr)
    return 1


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start", help="launch the background driver")
    start.add_argument("--claude", help="claude executable (default: $HARNESS_LOOP_CLAUDE or claude on PATH)")
    start.add_argument("--notify-file", help="append notifications to this file instead of sending them to ntfy")
    start.add_argument(
        "--alert-config",
        help="ntfy alert config JSON, read at each send "
        "(default: $HARNESS_LOOP_ALERT_CONFIG or ~/.config/harness-e2e/alert.json)",
    )
    start.add_argument("--grace", type=float, default=DEFAULT_GRACE, help="seconds between SIGTERM and SIGKILL")
    start.add_argument(
        "--nice", type=int, default=DEFAULT_NICE,
        help="niceness the driver and every step run at, 0-20 (default: 10, behind other work on the machine)",
    )
    start.add_argument(
        "--step-timeout", type=float, default=DEFAULT_STEP_TIMEOUT, help="seconds a step may run (default: 10800)"
    )
    # Read as text and checked in command_start, so a bad value gets the one-line "cannot start:" refusal.
    start.add_argument(
        "--bash-max-timeout-ms",
        default=str(DEFAULT_BASH_MAX_TIMEOUT_MS),
        help="longest one Bash command may run in a step session, in milliseconds (default: 1800000)",
    )
    check = commands.add_parser("check", help="run the pre-start checks without starting")
    check.add_argument("--claude", help="claude executable (default: $HARNESS_LOOP_CLAUDE or claude on PATH)")
    commands.add_parser("status", help="report whether the driver is running")
    commands.add_parser("stop", help="stop the driver and its current step")
    commands.add_parser("_driver", help=argparse.SUPPRESS)
    for sub in commands.choices.values():
        sub.add_argument("--project", default=".", help="project directory (default: current directory)")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    project = Path(args.project).expanduser().resolve()
    if args.command == "_driver":
        return Driver(project).run()
    return {"start": command_start, "check": command_check, "status": command_status, "stop": command_stop}[args.command](args, project)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
