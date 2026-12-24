"""Events sent straight to the outbox (M34) by code that is not the telemetry hook.

Nothing here raises or prints: the caller's own behaviour must not depend on telemetry.
Standard library only.
"""
import uuid
from pathlib import Path

import telemetry_outbox as box

LOCK_WAIT = 0.3


def send(events):
    """Append the events when telemetry is on, then make sure a sender is running."""
    try:
        if box.config_status()[0] != "on":
            return
        box.append(events, wait=LOCK_WAIT)
        box.ensure_sender()
    except BaseException:
        pass


def loop_event(session, name, metadata):
    """One event of the unattended loop on the trace of the step session `session`."""
    try:
        from telemetry_events import _event

        send([_event({}, session, name, (), metadata)])
    except BaseException:
        pass


def guard_block(payload, guard, reason):
    """One `guard-block` event on the session's trace for a tool call a guard denied."""
    try:
        session = payload.get("session_id")
        given = payload.get("transcript_path")
        if not isinstance(session, str) or not box.SESSION_ID.match(session) \
                or not isinstance(given, str) or not given or box.project_dir(payload) is None:
            return
        from telemetry_events import _event

        used = payload.get("tool_use_id")
        if not isinstance(used, str) or not used:
            used = uuid.uuid4().hex  # two separate blocks never merge
        trace_id = box.main_transcript(Path(given)).stem
        metadata = {"guard": guard, "reason": reason, "tool": payload.get("tool_name")}
        send([_event(payload, trace_id, "guard-block", (guard, used), metadata)])
    except BaseException:
        pass
