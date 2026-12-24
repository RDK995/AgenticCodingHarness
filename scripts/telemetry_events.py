"""Harness events (M33): Langfuse events derived from what the harness already writes.

Pure functions: no network, no file writes. `harness_events(payload, project_dir, trace_id, hstate)`
returns `(events, new_hstate)`. `hstate` is kept by the telemetry hook under the session state key
"harness". Nothing here asks an agent to report anything.

Status changes: the milestone statuses in `<project>/.harness/state.json` are compared with the
snapshot kept in `hstate`. A difference seen on a PostToolUse(Failure) of a tool that can write is
attributed to this session. Ids are hashes of the inputs, so a repeated hook run cannot duplicate.

Subagent returns: a verifier's stop gives one `verifier-result`, a reviewer's one `review-verdict`,
read from the return contract in `last_assistant_message`. A return that does not parse gives nothing.

Dispatches: an Agent-tool dispatch of a worker for a task id already dispatched in this session gives a
`retry` (same tier) or an `escalation` (higher tier than any before). A first dispatch gives nothing.
"""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from telemetry_records import TIERS, _hash, _tier, observation_id

WRITERS = {"Write", "Edit", "MultiEdit", "NotebookEdit", "Bash"}
AFTER_TOOL = {"PostToolUse", "PostToolUseFailure"}


def _statuses(project_dir):
    try:
        data = json.loads((Path(project_dir) / ".harness" / "state.json").read_text())
        milestones = data["milestones"]
        found = {str(k): v["status"] for k, v in milestones.items() if isinstance(v.get("status"), str)}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    return found


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _event(payload, trace_id, name, key, metadata):
    stamp = _now()
    obs = _hash("harness-event", trace_id, name, *key)
    body = {"id": obs, "traceId": trace_id, "name": name, "startTime": stamp, "metadata": metadata}
    agent = payload.get("agent_id")
    if isinstance(agent, str) and agent:
        body["parentObservationId"] = observation_id(trace_id, agent)
    return {"id": _hash("event", obs), "type": "event-create", "timestamp": stamp, "body": body}


def _status_changes(payload, project_dir, trace_id, hstate):
    current = _statuses(project_dir)
    if current is None:
        return [], hstate
    before = hstate.get("statuses")
    events = []
    if isinstance(before, dict) and payload.get("hook_event_name") in AFTER_TOOL \
            and payload.get("tool_name") in WRITERS:
        used = payload.get("tool_use_id")
        used = used if isinstance(used, str) else ""
        for milestone, new in current.items():
            old = before.get(milestone)
            if old is not None and old != new:
                events.append(_event(payload, trace_id, "status-change", (used, milestone, old, new),
                                     {"milestone": milestone, "old_status": old, "new_status": new}))
    return events, dict(hstate, statuses=current)


VERIFIER_FIELDS = ("Command", "Exit Status", "Output", "Validation Artifact", "Files Changed", "Tests Weakened",
                   "Criteria Exercised", "Result", "Discrepancies With The Worker's Claim", "Discrepancies")
REVIEWER_FIELDS = ("Verdict", "Report", "Per-Criterion", "Findings", "Scope", "Result")


def _fields(text, names, last=()):
    """Field name -> value text. The value is the rest of the line plus following lines up to a blank line
    or the next field. First occurrence wins, except the names in `last`."""
    pattern = re.compile(r"^[\s>\-*#]*\**\s*(%s)\s*\**\s*:\s*\**\s*(.*?)\s*$"
                         % "|".join(re.escape(n) for n in names), re.I)
    found, current = {}, None
    for line in text.splitlines():
        hit = pattern.match(line)
        if hit:
            name = next(n for n in names if n.lower() == hit.group(1).lower())
            current = name if (name not in found or name in last) else None
            if current:
                found[current] = [hit.group(2)] if hit.group(2) else []
        elif not line.strip():
            current = None
        elif current:
            found[current].append(line.strip())
    return {k: "\n".join(v).strip() for k, v in found.items()}


def _meta_type(payload):
    path = payload.get("agent_transcript_path")
    if isinstance(path, str) and path:
        try:
            return json.loads(Path(path).with_suffix(".meta.json").read_text()).get("agentType")
        except (OSError, ValueError, AttributeError):
            pass
    return None


def _role(payload):
    kind = payload.get("agent_type")
    if not (isinstance(kind, str) and kind):
        kind = _meta_type(payload)
    return kind.split(":")[-1].strip().lower() if isinstance(kind, str) else None


def _task_from_transcript(payload):
    path = payload.get("agent_transcript_path")
    try:
        with open(path) as handle:
            for raw in handle:
                try:
                    record = json.loads(raw)
                except ValueError:
                    continue
                if record.get("type") != "user":
                    continue
                content = (record.get("message") or {}).get("content")
                if isinstance(content, list):
                    content = " ".join(b.get("text", "") for b in content if isinstance(b, dict))
                found = re.search(r"\.harness/tasks/([\w.\-]+?)\.md", content) if isinstance(content, str) else None
                return found.group(1) if found else None
    except (OSError, TypeError):
        pass
    return None


def _verifier_result(payload, trace_id):
    fields = _fields(payload["last_assistant_message"], VERIFIER_FIELDS, last=("Result",))
    word = re.match(r"\W*(PASS|FAIL|BLOCKED)\b", fields.get("Result", ""), re.I)
    if not word:
        return []
    result = word.group(1).upper()
    status = fields.get("Exit Status", "").strip("` ")
    task = re.search(r"([\w.\-]+?)-verifier\.log", fields.get("Validation Artifact", ""))
    task = task.group(1) if task else _task_from_transcript(payload)
    metadata = {"task": task, "command": fields.get("Command", "").strip("`\n "),
                "exit_status": int(status) if re.fullmatch(r"-?\d+", status) else None,
                "result": result, "passed": result == "PASS"}
    return [_event(payload, trace_id, "verifier-result", (str(payload.get("agent_id")),), metadata)]


def _review_verdict(payload, trace_id):
    fields = _fields(payload["last_assistant_message"], REVIEWER_FIELDS, last=("Verdict",))
    verdict = fields.get("Verdict", "").strip("* ")
    if not verdict:
        return []
    counts = [int(n) for n in re.findall(r"\d+", fields.get("Findings", ""))][:3]
    counts += [0] * (3 - len(counts))
    report = re.search(r"([\w.\-]+?)-cycle(\d+)\.md", fields.get("Report", ""))
    metadata = {"verdict": verdict, "findings": sum(counts), "blocker": counts[0], "important": counts[1],
                "optional": counts[2], "review_cycle": int(report.group(2)) if report else None,
                "milestone": report.group(1) if report else None}
    return [_event(payload, trace_id, "review-verdict", (str(payload.get("agent_id")),), metadata)]


def _subagent_returns(payload, trace_id):
    if payload.get("hook_event_name") != "SubagentStop" or not isinstance(payload.get("last_assistant_message"), str):
        return []
    role = _role(payload)
    if role == "verifier":
        return _verifier_result(payload, trace_id)
    if role == "reviewer":
        return _review_verdict(payload, trace_id)
    return []


WORKERS = {"harness:worker", "worker"}
RANKS = [tier for _, tier in TIERS]


def _dispatches(payload, trace_id, hstate):
    if payload.get("hook_event_name") != "PostToolUse" or payload.get("tool_name") not in ("Agent", "Task"):
        return [], hstate
    given = payload.get("tool_input")
    if not isinstance(given, dict) or given.get("subagent_type") not in WORKERS:
        return [], hstate
    found = re.search(r"\.harness/tasks/([\w.\-]+?)\.md", given.get("prompt") if isinstance(given.get("prompt"), str) else "")
    model = given.get("model")
    tier = _tier(model) if model else "Cheap"
    if not found or tier is None:
        return [], hstate
    used = payload.get("tool_use_id")
    used = used if isinstance(used, str) else ""
    seen = list(hstate.get("seen_dispatches") or [])
    if used and used in seen:
        return [], hstate
    task = found.group(1)
    table = dict(hstate.get("dispatches") or {})
    before = table.get(task)
    count = (before["count"] if before else 0) + 1
    highest = tier
    events = []
    if before:
        highest = max(before["tier"], tier, key=RANKS.index)
        name = "escalation" if RANKS.index(tier) > RANKS.index(before["tier"]) else "retry"
        events.append(_event(payload, trace_id, name, (used, task, str(count)),
                             {"task": task, "tier": tier, "previous_tier": before["tier"],
                              "model": model if model else None, "dispatch": count}))
    table[task] = {"count": count, "tier": highest}
    return events, dict(hstate, dispatches=table, seen_dispatches=(seen + [used] if used else seen)[-200:])


def harness_events(payload, project_dir, trace_id, hstate):
    hstate = hstate if isinstance(hstate, dict) else {}
    events, hstate = _status_changes(payload, project_dir, trace_id, hstate)
    try:
        events = events + _subagent_returns(payload, trace_id)
    except Exception:
        pass
    try:
        more, hstate = _dispatches(payload, trace_id, hstate)
        events = events + more
    except Exception:
        pass
    return events, hstate
