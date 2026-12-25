"""Per-session files of the telemetry hook, and the sweep for sessions that were killed (M35).

In `sessions/`: `<session>.json` is the state, `<session>.lock` guards it, and `<session>.open` exists while
a tracked session has not ended. The hook and `status` both call `sweep`. An open session in which nothing
has been written for IDLE seconds was killed: what is left of it is collected and its trace marked
incomplete. A later hook of that session lifts the mark, so a wrong guess heals.
"""
import fcntl
import json
import os
import time
from pathlib import Path

import telemetry_outbox as box

IDLE = 3600  # seconds without a write before an open session counts as killed
KILLED = "session ended without its last hook"


def take_lock(path, seconds):
    fd = box.open_private(path, os.O_RDWR | os.O_CREAT)
    deadline = time.monotonic() + seconds
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        except OSError:
            if time.monotonic() >= deadline:
                os.close(fd)
                return None
            time.sleep(0.01)


def load_state(path):
    try:
        state = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def save_state(path, state):
    temp = path.with_name(path.name + ".tmp")
    fd = box.open_private(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    with os.fdopen(fd, "w") as f:
        json.dump(state, f)
    os.replace(str(temp), str(path))


def open_marker(sessions, session):
    return sessions / (session + ".open")


def mark_open(sessions, session):
    """Call under the session lock, as close_marker."""
    marker = open_marker(sessions, session)
    os.close(box.open_private(marker, os.O_WRONLY | os.O_CREAT))
    os.utime(str(marker))


def close_marker(sessions, session):
    try:
        open_marker(sessions, session).unlink()
    except FileNotFoundError:
        pass


def _idle(marker, main):
    """Whether the marker, the main transcript and the subagent transcripts are all older than IDLE."""
    limit = time.time() - IDLE
    if marker.stat().st_mtime > limit:
        return False
    if main is None:
        return True
    for path in [main] + list((main.with_suffix("") / "subagents").rglob("agent-*.jsonl")):
        try:
            if path.stat().st_mtime > limit:
                return False
        except FileNotFoundError:
            pass  # deleted: it cannot be growing
    return True


def _main_of(state):
    given = state.get("transcript")
    return Path(given) if isinstance(given, str) and given else None


def _sweep_one(sessions, session):
    """True when the session was marked."""
    marker = open_marker(sessions, session)
    if marker.stat().st_mtime > time.time() - IDLE:  # the cheap look first
        return False
    state_path = sessions / (session + ".json")
    if not _idle(marker, _main_of(load_state(state_path))):
        return False
    lock = take_lock(sessions / (session + ".lock"), 0)
    if lock is None:
        return False
    try:
        state = load_state(state_path)  # again: a hook may have run before the lock was ours
        main = _main_of(state)
        if not _idle(marker, main):
            return False
        marked = bool(main and state.get("trace") and not state.get("ended"))
        if marked:
            import telemetry_records
            state["killed"] = KILLED
            events, state = telemetry_records.collect(main, state, "all", state.get("facts"))
            box.append(events)  # before the state, as in the hook
            save_state(state_path, state)
        close_marker(sessions, session)
        return marked
    finally:
        os.close(lock)


def sweep():
    """Mark every killed session. True when one was marked, so there is something new to send."""
    sessions = box.folder() / "sessions"
    try:
        names = [name for name in os.listdir(str(sessions)) if name.endswith(".open")]
    except OSError:
        return False
    marked = False
    for name in names:
        session = name[:-len(".open")]
        try:
            if box.SESSION_ID.match(session):
                marked = _sweep_one(sessions, session) or marked
        except Exception:  # one bad session must not stop the others
            pass
    return marked
