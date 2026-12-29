#!/usr/bin/env python3
"""Telemetry hook (M29): turn what is new in a session's transcripts into outbox records.

Runs on several Claude Code events. It reads stdin, then forks (M35). The child detaches with setsid
and does all the work: config (off means exit, touching nothing), project check, collect, append to
the outbox, save state, make sure a sender is running. The parent only waits, until the child is done
or PARENT_WAIT has passed, so the hook returns within 1 second; a slower child carries on alone.

Whatever happens it exits 0. The only output is at most one systemMessage, once per session each:
telemetry is off because its host is not local, or records are waiting for Langfuse. The child sends
it down a pipe and the parent alone writes it to stdout, whole or not at all. Anything missed is
caught up by the next hook.

Busy per-session lock: an ordinary event exits (the next one catches up). Stop, SubagentStop and
SessionEnd wait up to 5 s instead, since a lost close would strand the session's last message, and a
SessionEnd that gave up would leave the session looking killed. The child is detached, so the wait
does not delay the hook. We chose the wait over a pending-close file because it is far less code, and
the lock is only held for one collect and append. The child gives itself CHILD_LIMIT seconds in all.

While sending is on, each hook of a session keeps `sessions/<session>.open` touched until SessionEnd;
after its own append the child marks the sessions left open and idle as incomplete (telemetry_sessions).
"""
import json
import os
import select
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

CLOSING = {"Stop", "SubagentStop", "SessionEnd"}
PARENT_WAIT = 0.6  # leaves room for Python to start within the 1 second
CHILD_LIMIT = 60  # seconds; a stuck lock must not leave hook processes behind
MESSAGES = None  # in the child: the pipe to the parent


def subagent_transcript(main, payload):
    from telemetry_outbox import SESSION_ID
    agent = payload.get("agent_id")
    given = payload.get("agent_transcript_path")
    if isinstance(given, str) and given:
        return Path(given)
    if isinstance(agent, str) and SESSION_ID.match(agent):
        found = sorted((main.with_suffix("") / "subagents").rglob("agent-%s.jsonl" % agent))
        return found[0] if found else None
    return None


def is_helper(main, payload):
    """Whether this SubagentStop is for one of Claude Code's own helpers: an empty agent type, and neither
    a transcript nor a sidecar was ever written. A payload without the key is an ordinary subagent."""
    if payload.get("agent_type") != "":
        return False
    folder, agent = main.with_suffix("") / "subagents", payload["agent_id"]
    names = {"agent-%s.jsonl" % agent, "agent-%s.meta.json" % agent}
    return not any(path.name in names for path in folder.rglob("agent-*"))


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


def run(data):
    payload = json.loads(data)
    if not isinstance(payload, dict):
        return
    import telemetry_outbox as box
    kind, config = box.config_status()
    if kind is None or box.project_dir(payload) is None:
        return
    event = payload.get("hook_event_name")
    session = payload.get("session_id")
    given = payload.get("transcript_path")
    if not isinstance(session, str) or not box.SESSION_ID.match(session) or not isinstance(given, str) or not given:
        return
    if kind == "not-local":
        stop_tracking(box, session)
        say_not_local(box, session, config["host"])
        return
    if kind == "on" and event != "SessionEnd":  # nobody would see it at SessionEnd
        try:  # before the slow work, while the parent is still listening
            say_waiting(box, session, config["host"])
        except Exception:
            pass  # the records still get collected
    main = box.main_transcript(Path(given))
    if not main.is_file() and not (box.folder() / "sessions" / (session + ".json")).is_file():
        if kind == "on" and sweep():
            box.ensure_sender()
        return
    wait_for_last_message(event, main, payload)

    import telemetry_records
    close = set()
    if event == "Stop":
        close = {""}
    elif event == "SubagentStop" and isinstance(payload.get("agent_id"), str):
        close = set() if is_helper(main, payload) else {payload["agent_id"]}
    elif event == "SessionEnd":
        close = "all"

    import telemetry_sessions as files
    folder = box.ensure_folder()
    sessions = folder / "sessions"
    sessions.mkdir(mode=0o700, exist_ok=True)
    lock = files.take_lock(sessions / (session + ".lock"), 5 if event in CLOSING else 0.4)
    if lock is None:
        return
    try:
        state_path = sessions / (session + ".json")
        state = files.load_state(state_path)
        # A slow child can finish after SessionEnd's: only these two open an ended session again.
        if event == "SessionEnd":
            state["ended"] = True
        elif event in ("SessionStart", "UserPromptSubmit"):
            state.pop("ended", None)
        tracked = kind == "on" and not state.get("ended")
        if tracked:
            files.mark_open(sessions, session)
        if kind == "on":
            state.pop("killed", None)  # it is alive after all: collect sends the trace again without the mark
        state["transcript"] = str(main)
        events = []
        if kind == "on":  # switched off: the transcripts are not read, and later the off periods are left out
            try:
                import telemetry_labels
                facts = telemetry_labels.session_facts(box.project_dir(payload),
                                                       Path(__file__).resolve().parent.parent, state.get("facts"))
            except Exception:
                facts = state.get("facts")  # send without the labels that failed
            events, state = telemetry_records.collect(main, state, close, facts, box.off_periods(box.load_state()))
            if facts is not None:
                state["facts"] = facts
        try:  # its own guard: a failure here never loses the transcript records (FR77)
            import telemetry_events
            more, state["harness"] = telemetry_events.harness_events(payload, box.project_dir(payload), main.stem,
                                                                     state.get("harness"))
            events = list(events) + more
        except Exception:
            pass
        if kind == "on":
            box.append(events)  # before the state: a crash between them repeats events with the same ids
        files.save_state(state_path, state)
        if not tracked:  # ended, or sending is off: nothing for a sweep to find
            files.close_marker(sessions, session)
    finally:
        os.close(lock)
    if kind == "on":
        sweep()
        box.ensure_sender()


def sweep():
    """Mark killed sessions; True when one was. Its own guard: a failure never stops the sending."""
    try:
        import telemetry_sessions
        return telemetry_sessions.sweep()
    except Exception:
        return False


def stop_tracking(box, session):
    """Sending is off (not-local): this session is not tracked."""
    import telemetry_sessions as files
    sessions = box.folder() / "sessions"
    if not files.open_marker(sessions, session).exists():
        return
    lock = files.take_lock(sessions / (session + ".lock"), 0.4)
    if lock is None:
        return
    try:
        files.close_marker(sessions, session)
    finally:
        os.close(lock)


def say_not_local(box, session, host):
    """Once per session: one systemMessage saying nothing is sent."""
    say_once(box, session, "not-local",
             "Harness telemetry is off: its settings point at %s, which is not on this computer, so nothing is sent. "
             "Run /harness:telemetry start to set it up locally." % host)


def say_waiting(box, session, host):
    """Once per session, when the sender last found Langfuse not taking records and some are waiting."""
    if box.load_state().get("waiting") is not True or not any(size for _, size in box.waiting_files()):
        return
    say_once(box, session, "waiting",
             "Harness telemetry is waiting: Langfuse at %s is not taking records right now, so they are kept on this "
             "computer and sent when it is back. Your work is not affected." % host)


def say_once(box, session, marker, message):
    """Send one systemMessage to the parent, unless the session's marker file shows it was said."""
    sessions = box.ensure_folder() / "sessions"
    sessions.mkdir(mode=0o700, exist_ok=True)
    try:
        os.close(box.open_private(sessions / (session + "." + marker), os.O_WRONLY | os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        return
    os.write(MESSAGES, (json.dumps({"systemMessage": message}) + "\n").encode())


def relay(pipe):
    """What the child said by the time it finished or PARENT_WAIT passed; whole lines or nothing."""
    received = b""
    deadline = time.monotonic() + PARENT_WAIT
    while True:
        left = deadline - time.monotonic()
        if left <= 0 or not select.select([pipe], [], [], left)[0]:
            break
        chunk = os.read(pipe, 65536)
        if not chunk:
            break
        received += chunk
    return received if received.endswith(b"\n") else b""


def main():
    global MESSAGES
    try:
        stdout = os.dup(1)
        devnull = os.open(os.devnull, os.O_RDWR)
        os.dup2(devnull, 1)
        os.dup2(devnull, 2)
        data = sys.stdin.read()
        read_end, write_end = os.pipe()
        if os.fork() == 0:
            # The child keeps none of the hook's stdin, stdout or stderr: Claude Code would wait for them.
            os.close(stdout)
            os.close(read_end)
            os.dup2(devnull, 0)
            os.setsid()
            signal.signal(signal.SIGALRM, signal.SIG_DFL)
            signal.alarm(CHILD_LIMIT)
            MESSAGES = write_end
            run(data)
        else:
            os.close(write_end)
            said = relay(read_end)
            if said:
                os.write(stdout, said)
    except BaseException:
        pass
    os._exit(0)


if __name__ == "__main__":
    main()
