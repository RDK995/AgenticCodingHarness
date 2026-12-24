#!/usr/bin/env python3
"""Telemetry hook (M29): turn what is new in a session's transcripts into outbox records.

Runs on several Claude Code events. Order: read stdin, config (off means exit, touching nothing),
project check, collect, append to the outbox, save state, make sure a sender is running.
Whatever happens it exits 0 and prints nothing; the next hook catches up on anything missed.

Busy per-session lock: an ordinary event exits (the next one catches up). Stop, SubagentStop and
SessionEnd wait up to 0.8 s instead, since a lost close would strand the session's last message.
We chose the wait over a pending-close file because it is far less code, and the lock is only held
for one collect and append.
"""
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

SESSION_ID = re.compile(r"[A-Za-z0-9_-]+\Z")
CLOSING = {"Stop", "SubagentStop", "SessionEnd"}


def project_dir(payload):
    start = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd")
    if not isinstance(start, str) or not start:
        return None
    home = Path.home()
    here = Path(start)
    while True:
        if (here / ".harness").is_dir():
            return here
        if (here / ".git").exists() or here == home or here.parent == here:
            return None
        here = here.parent


def main_transcript(path):
    """The main session's transcript, given a path that may point inside <session>/subagents/."""
    for parent in path.parents:
        if parent.name == "subagents":
            return parent.parent.parent / (parent.parent.name + ".jsonl")
    return path


def subagent_transcript(main, payload):
    agent = payload.get("agent_id")
    given = payload.get("agent_transcript_path")
    if isinstance(given, str) and given:
        return Path(given)
    if isinstance(agent, str) and SESSION_ID.match(agent):
        found = sorted((main.with_suffix("") / "subagents").rglob("agent-%s.jsonl" % agent))
        return found[0] if found else None
    return None


def wait_for_last_message(event, main, payload):
    """Give a lagging transcript up to 0.4 s to show the assistant's last message."""
    message = payload.get("last_assistant_message")
    if event not in ("Stop", "SubagentStop") or not isinstance(message, str) or not message.strip():
        return
    target = main if event == "Stop" else subagent_transcript(main, payload)
    if target is None:
        return
    needles = [json.dumps(message, ensure_ascii=a)[1:-1] for a in (False, True)]
    deadline = time.monotonic() + 0.4
    while True:
        try:
            with open(str(target), "rb") as f:
                f.seek(0, 2)
                f.seek(max(0, f.tell() - 262144))
                tail = f.read().decode("utf-8", "replace")
        except OSError:
            tail = ""
        if any(n in tail for n in needles) or time.monotonic() >= deadline:
            return
        time.sleep(0.05)


def take_lock(path, seconds):
    import fcntl
    from telemetry_outbox import open_private
    fd = open_private(path, os.O_RDWR | os.O_CREAT)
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
    from telemetry_outbox import open_private
    temp = path.with_name(path.name + ".tmp")
    fd = open_private(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
    with os.fdopen(fd, "w") as f:
        json.dump(state, f)
    os.replace(str(temp), str(path))


def run():
    payload = json.loads(sys.stdin.read())
    if not isinstance(payload, dict):
        return
    import telemetry_outbox as box
    kind, config = box.config_status()
    if kind is None or project_dir(payload) is None:
        return
    event = payload.get("hook_event_name")
    session = payload.get("session_id")
    given = payload.get("transcript_path")
    if not isinstance(session, str) or not SESSION_ID.match(session) or not isinstance(given, str) or not given:
        return
    if kind == "not-local":
        say_not_local(box, session, config["host"])
        return
    main = main_transcript(Path(given))
    if not main.is_file():
        return
    wait_for_last_message(event, main, payload)

    import telemetry_records
    close = set()
    if event == "Stop":
        close = {""}
    elif event == "SubagentStop" and isinstance(payload.get("agent_id"), str):
        close = {payload["agent_id"]}
    elif event == "SessionEnd":
        close = "all"

    folder = box.ensure_folder()
    sessions = folder / "sessions"
    sessions.mkdir(mode=0o700, exist_ok=True)
    lock = take_lock(sessions / (session + ".lock"), 0.8 if event in CLOSING else 0.4)
    if lock is None:
        return
    try:
        state_path = sessions / (session + ".json")
        state = load_state(state_path)
        try:
            import telemetry_labels
            facts = telemetry_labels.session_facts(project_dir(payload), Path(__file__).resolve().parent.parent,
                                                   state.get("facts"))
        except Exception:
            facts = state.get("facts")  # send without the labels that failed
        events, state = telemetry_records.collect(main, state, close, facts)
        if facts is not None:
            state["facts"] = facts
        try:  # its own guard: a failure here never loses the transcript records (FR77)
            import telemetry_events
            more, state["harness"] = telemetry_events.harness_events(payload, project_dir(payload), main.stem,
                                                                     state.get("harness"))
            events = list(events) + more
        except Exception:
            pass
        if kind == "on":  # switched off: the offsets still advance, so nothing is backfilled after on
            box.append(events)  # before the state: a crash between them repeats events with the same ids
        save_state(state_path, state)
    finally:
        os.close(lock)
    if kind == "on":
        box.ensure_sender()


def say_not_local(box, session, host):
    """Once per session: one systemMessage on the real stdout saying nothing is sent."""
    sessions = box.ensure_folder() / "sessions"
    sessions.mkdir(mode=0o700, exist_ok=True)
    try:
        os.close(box.open_private(sessions / (session + ".not-local"), os.O_WRONLY | os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        return
    message = ("Harness telemetry is off: its settings point at %s, which is not on this computer, so nothing is sent. "
               "Run /harness:telemetry start to set it up locally." % host)
    os.write(REAL_STDOUT, (json.dumps({"systemMessage": message}) + "\n").encode())


REAL_STDOUT = None


def main():
    global REAL_STDOUT
    try:
        REAL_STDOUT = os.dup(1)
        devnull = os.open(os.devnull, os.O_RDWR)
        os.dup2(devnull, 1)
        os.dup2(devnull, 2)
        run()
    except BaseException:
        pass
    os._exit(0)


if __name__ == "__main__":
    main()
