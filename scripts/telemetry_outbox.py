#!/usr/bin/env python3
"""Per-user telemetry outbox (M29): config, append, and starting the detached sender.

Everything lives in ~/.config/harness/telemetry/, resolved from HOME at call time.

Waiting records, oldest first: sending.jsonl (the file the sender works on), the full
segments outbox-<number>.jsonl by number, then outbox.jsonl (the file being appended to).
A file only ever moves towards the old end, by a rename under outbox.lock. Together they
are capped (M35): beyond the cap the oldest files are deleted and their records counted.

Locks, always taken in this order: sender.lock, outbox.lock, state.lock. Code that holds
outbox.lock may only try sender.lock, never wait for it.
Standard library only.
"""
import errno
import fcntl
import ipaddress
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

SENDER = Path(__file__).resolve().with_name("telemetry-send.py")
SESSION_ID = re.compile(r"[A-Za-z0-9_-]+\Z")
SEGMENT = re.compile(r"outbox-([0-9]+)\.jsonl")
CAP = 1_000_000_000  # bytes over all waiting files
SEGMENT_SIZE = 4_000_000
CAP_OVERRIDE = "HARNESS_TELEMETRY_TEST_OUTBOX_CAP"  # for tests only


def folder() -> Path:
    return Path.home() / ".config" / "harness" / "telemetry"


def ensure_folder() -> Path:
    path = folder()
    for part in [path.parent.parent, path.parent, path]:
        part.mkdir(mode=0o700, exist_ok=True)
    os.chmod(str(path), 0o700)
    return path


def open_private(path: Path, flags: int) -> int:
    """Open a file for this user only (0600)."""
    return os.open(str(path), flags | os.O_CLOEXEC, 0o600)


def write_all(fd: int, data: bytes) -> None:
    """Write the data, or raise when only a part fitted (a full disk)."""
    if os.write(fd, data) != len(data):
        raise OSError(errno.ENOSPC, "short write")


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


def is_loopback(host) -> bool:
    try:
        parsed = urlparse(host)
        name = parsed.hostname
        parsed.port  # raises ValueError on a bad port
    except (ValueError, AttributeError):
        return False
    if parsed.scheme not in ("http", "https") or not name:
        return False
    if name == "localhost":
        return True
    try:
        address = ipaddress.ip_address(name)
    except ValueError:
        return False
    if address.version == 4:
        return address in ipaddress.ip_network("127.0.0.0/8")
    return address == ipaddress.ip_address("::1")


def config_status():
    """(kind, config): "on", "off" (switched off, M31), "not-local" (host not on this computer), or (None, None)."""
    try:
        config = json.loads((folder() / "config.json").read_text())
    except (OSError, ValueError):
        return None, None
    if not isinstance(config, dict) or config.get("enabled") is not True:
        return None, None
    for key in ("host", "public_key", "secret_key"):
        if not isinstance(config.get(key), str) or not config[key]:
            return None, None
    if not is_loopback(config["host"]):
        return "not-local", config
    if load_state().get("sending") == "off":
        return "off", config
    return "on", config


def load_config():
    """The config dict, or None when telemetry is off (silently)."""
    kind, config = config_status()
    return config if kind == "on" else None


def lock_file(name: str, blocking: bool = True):
    """Open the named lock file and flock it. Returns the fd, or None if not blocking and held."""
    fd = open_private(ensure_folder() / name, os.O_RDWR | os.O_CREAT)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
    except OSError:
        os.close(fd)
        return None
    return fd


def load_state() -> dict:
    """The per-user state (state.json), or {} when it is missing or unreadable."""
    try:
        state = json.loads((folder() / "state.json").read_text())
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def dropped_records(state) -> int:
    """How many records the cap has dropped so far."""
    count = state.get("dropped")
    return count if type(count) is int and count > 0 else 0


def update_state(add_dropped=0, edit=None, **changes) -> None:
    """Merge changes into state.json under state.lock; written atomically, mode 0600.

    `add_dropped` is added to the running total `dropped`. `edit` is called with the state first.
    """
    lock = lock_file("state.lock")
    try:
        state = load_state()
        if edit:
            edit(state)
        state.update(changes)
        if add_dropped:
            state["dropped"] = dropped_records(state) + add_dropped
        path = folder() / "state.json"
        temp = path.with_name("state.json.tmp")
        fd = open_private(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
        try:
            write_all(fd, (json.dumps(state, indent=2) + "\n").encode())
        finally:
            os.close(fd)
        os.chmod(str(temp), 0o600)
        os.replace(str(temp), str(path))
    finally:
        os.close(lock)


def now_stamp() -> str:
    """The present moment as transcripts write it, so that the two compare as text."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def off_periods(state):
    """When sending was off: [[start, end]], as text; start "" is the beginning, end None is still off.
    Nothing written in a session during one is ever recorded, whichever hook reads it later."""
    periods = state.get("off_periods")
    return [p for p in periods if isinstance(p, list) and len(p) == 2 and isinstance(p[0], str)
            and (p[1] is None or isinstance(p[1], str))] if isinstance(periods, list) else []


def set_up() -> None:
    """Telemetry is about to get its first working config: everything before now is an off period."""
    def edit(state):
        state["off_periods"] = [["", None if state.get("sending") == "off" else now_stamp()]]
    update_state(edit=edit)


def switch_sending(value) -> None:
    """Switch sending "on" or "off" and keep the off periods."""
    def edit(state):
        periods, was_off = off_periods(state), state.get("sending") == "off"
        is_open = bool(periods) and periods[-1][1] is None
        if was_off and not is_open:  # switched off before off periods were kept: since when is unknown
            periods, is_open = [["", None]], True
        if value == "off" and not is_open:
            periods.append([now_stamp(), None])
        elif value == "on" and is_open:
            periods[-1][1] = now_stamp()
        state.update(sending=value, off_periods=periods)
    update_state(edit=edit)


def cap() -> int:
    value = os.environ.get(CAP_OVERRIDE, "")
    return int(value) if re.fullmatch(r"0*[1-9][0-9]{0,17}", value) else CAP


def segment_size() -> int:
    return min(SEGMENT_SIZE, cap() // 16)


def segments():
    """The full segments, oldest first."""
    try:
        names = [name for name in os.listdir(str(folder())) if SEGMENT.fullmatch(name)]
    except OSError:
        return []
    return [folder() / name for name in sorted(names, key=segment_number)]


def segment_number(name) -> int:
    return int(SEGMENT.fullmatch(name).group(1))


def waiting_files():
    """(path, size) of every waiting file, oldest first.

    Looked up newest first: files move towards the old end, so a caller without
    outbox.lock cannot miss one that moves meanwhile.
    """
    found = []

    def look(path):
        try:
            found.append((path, path.stat().st_size))
        except OSError:
            pass

    look(folder() / "outbox.jsonl")
    for path in reversed(segments()):
        look(path)
    look(folder() / "sending.jsonl")
    return found[::-1]


def count_lines(path: Path) -> int:
    """The number of records (non-blank lines) in a file, read line by line."""
    with open(str(path), "rb") as handle:
        return sum(1 for line in handle if line.strip())


def over_cap() -> bool:
    return sum(size for _, size in waiting_files()) > cap()


def trim() -> None:
    """Delete the oldest waiting files until the rest fits the cap, and count their records.

    The caller holds sender.lock and outbox.lock and has no records of sending.jsonl in
    memory. An error never reaches it: what could not be deleted is tried again next time.
    """
    files = waiting_files()
    total, dropped = sum(size for _, size in files), 0
    try:
        for path, size in files:
            if total <= cap():
                break
            records = count_lines(path)
            path.unlink()
            total -= size
            dropped += records
    except OSError:
        pass
    if dropped:
        try:
            update_state(add_dropped=dropped)
        except OSError:
            pass


def roll() -> None:
    """Make outbox.jsonl the newest segment. The caller holds outbox.lock."""
    existing = segments()
    number = segment_number(existing[-1].name) + 1 if existing else 1
    os.rename(str(folder() / "outbox.jsonl"), str(folder() / ("outbox-%08d.jsonl" % number)))


def write_lines(lines) -> None:
    """Add the lines to outbox.jsonl, starting a new file between lines at each segment size.

    The caller holds outbox.lock.
    """
    limit = segment_size()
    done = 0
    while done < len(lines):
        fd = open_private(folder() / "outbox.jsonl", os.O_RDWR | os.O_CREAT | os.O_APPEND)
        try:
            start = size = os.fstat(fd).st_size
            chunk = []
            if 0 < size < limit and os.pread(fd, 1, size - 1) != b"\n":
                chunk.append(b"\n")  # a crash left a partial line; do not glue onto it
                size += 1
            while done < len(lines) and (size < limit or size == 0):
                chunk.append(lines[done])
                size += len(lines[done])
                done += 1
            try:
                write_all(fd, b"".join(chunk))
            except OSError:
                os.ftruncate(fd, start)  # leave no part of a line behind
                raise
        finally:
            os.close(fd)
        if size >= limit:
            roll()


def append(events, wait=None) -> None:
    """Append one JSON line per event to the outbox, under outbox.lock, and keep it within the cap.

    `wait` bounds the wait for the lock in seconds (None: wait for it). Past it, nothing is appended.
    Call ensure_sender() afterwards: trimming holds sender.lock for a moment, and a sender
    that found it held has given up.
    """
    if not events:
        return
    lines = [(json.dumps(event, separators=(",", ":")) + "\n").encode() for event in events]
    if wait is None:
        lock = lock_file("outbox.lock")
    else:
        deadline = time.monotonic() + wait
        lock = lock_file("outbox.lock", blocking=False)
        while lock is None and time.monotonic() < deadline:
            time.sleep(0.01)
            lock = lock_file("outbox.lock", blocking=False)
        if lock is None:
            return
    try:
        write_lines(lines)
        if over_cap():
            # Held: a sender is running, may have sending.jsonl in memory, and trims by itself.
            sender = lock_file("sender.lock", blocking=False)
            if sender is not None:
                try:
                    trim()
                finally:
                    os.close(sender)
    finally:
        os.close(lock)


def ensure_sender():
    """Start a detached sender unless one holds sender.lock or there is nothing to send.

    The sender inherits the lock taken here, so a caller at the same moment cannot start a second one.
    Returns the Popen (for tests) or None. Never waits.
    """
    if not any(size for _, size in waiting_files()):
        return None
    fd = lock_file("sender.lock", blocking=False)
    if fd is None:
        return None
    try:
        return subprocess.Popen(
            [sys.executable, str(SENDER), str(fd)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            pass_fds=(fd,),
            start_new_session=True,
            cwd="/",
        )
    finally:
        os.close(fd)  # closing, not unlocking: the lock stays with the sender's copy
