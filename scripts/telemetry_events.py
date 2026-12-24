"""Harness events (M33): Langfuse events derived from what the harness already writes.

Pure functions: no network, no file writes. `harness_events(payload, project_dir, trace_id, hstate)`
returns `(events, new_hstate)`. `hstate` is kept by the telemetry hook under the session state key
"harness". Nothing here asks an agent to report anything.

Status changes: the milestone statuses in `<project>/.harness/state.json` are compared with the
snapshot kept in `hstate`. A difference seen on a PostToolUse(Failure) of a tool that can write is
attributed to this session. Ids are hashes of the inputs, so a repeated hook run cannot duplicate.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

from telemetry_records import _hash, observation_id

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


def harness_events(payload, project_dir, trace_id, hstate):
    hstate = hstate if isinstance(hstate, dict) else {}
    return _status_changes(payload, project_dir, trace_id, hstate)
