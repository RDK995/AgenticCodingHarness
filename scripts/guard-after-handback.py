#!/usr/bin/env python3
"""Stop a harness worker or verifier from acting after it has reported back.

A subagent that has handed back its report can still be woken by a background
command finishing. It then carries on editing and running tests while its caller
has already started the next agent on the same tree. This hook records the
hand-back and afterwards denies Bash, Edit, Write and NotebookEdit for that agent.

The hand-back is recorded on either signal: PostToolUse on SubagentHandback (a
tool Claude Code provides only in auto mode) or SubagentStop (every mode,
including the bypassPermissions mode the implement loop runs its sessions in). It covers only harness:worker and
harness:verifier, which are never resumed: every attempt is a new invocation.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

GUARDED_TYPES = {"harness:worker", "harness:verifier", "worker", "verifier"}
ACTING_TOOLS = {"Bash", "Edit", "Write", "NotebookEdit", "MultiEdit"}


def marker(payload: dict) -> Path:
    root = Path(
        os.environ.get(
            "HARNESS_GUARD_STATE_DIR",
            str(Path(tempfile.gettempdir()) / "claude-harness-wait-guard"),
        )
    )
    identity = "\0".join(str(payload.get(k, "")) for k in ("session_id", "agent_id"))
    return root / ("handback-" + hashlib.sha256(identity.encode()).hexdigest())


def evaluate(payload: dict) -> dict | None:
    if payload.get("agent_type") not in GUARDED_TYPES or not payload.get("agent_id"):
        return None
    tool = payload.get("tool_name")
    event = payload.get("hook_event_name")
    if event == "SubagentStop" or (event == "PostToolUse" and tool == "SubagentHandback"):
        try:
            path = marker(payload)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("handed back\n")
        except OSError:
            pass
        return None
    if event == "PreToolUse" and tool in ACTING_TOOLS and marker(payload).exists():
        return {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    "You have already reported back, so your task is over. Another "
                    "agent may now be working on this tree. Run no command and edit "
                    "no file; end your turn. If something changed, the next "
                    "attempt will find it."
                ),
            }
        }
    return None


def main() -> None:
    payload = None
    try:
        payload = json.load(sys.stdin)
        result = evaluate(payload) if isinstance(payload, dict) else None
    except (json.JSONDecodeError, OSError, ValueError, TypeError):
        result = None
    if result:
        sys.stdout.write(json.dumps(result, separators=(",", ":")) + "\n")
        sys.stdout.flush()  # the decision is out before telemetry is touched
        try:  # evaluate only ever returns a deny
            import telemetry_direct

            reason = result["hookSpecificOutput"]["permissionDecisionReason"]
            telemetry_direct.guard_block(payload, "guard-after-handback", reason)
        except BaseException:
            pass


if __name__ == "__main__":
    main()
