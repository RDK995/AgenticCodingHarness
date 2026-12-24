#!/usr/bin/env python3
"""Per-user telemetry outbox (M29): config, append, and starting the detached sender.

Everything lives in ~/.config/harness/telemetry/, resolved from HOME at call time.
Standard library only.
"""
import fcntl
import ipaddress
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

SENDER = Path(__file__).resolve().with_name("telemetry-send.py")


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


def update_state(**changes) -> None:
    """Merge changes into state.json under state.lock; written atomically, mode 0600."""
    lock = lock_file("state.lock")
    try:
        state = load_state()
        state.update(changes)
        path = folder() / "state.json"
        temp = path.with_name("state.json.tmp")
        fd = open_private(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
        try:
            os.write(fd, (json.dumps(state, indent=2) + "\n").encode())
        finally:
            os.close(fd)
        os.chmod(str(temp), 0o600)
        os.replace(str(temp), str(path))
    finally:
        os.close(lock)


def append(events) -> None:
    """Append one JSON line per event to outbox.jsonl, under outbox.lock."""
    if not events:
        return
    data = "".join(json.dumps(event, separators=(",", ":")) + "\n" for event in events).encode()
    lock = lock_file("outbox.lock")
    try:
        fd = open_private(folder() / "outbox.jsonl", os.O_RDWR | os.O_CREAT | os.O_APPEND)
        try:
            size = os.fstat(fd).st_size
            if size and os.pread(fd, 1, size - 1) != b"\n":
                data = b"\n" + data  # a crash left a partial line; do not glue onto it
            os.write(fd, data)
        finally:
            os.close(fd)
    finally:
        os.close(lock)


def ensure_sender():
    """Start a detached sender unless one holds sender.lock or there is nothing to send.

    Returns the Popen (for tests) or None. Never waits.
    """
    path = folder()
    pending = [path / name for name in ("outbox.jsonl", "sending.jsonl")]
    if not any(item.exists() and item.stat().st_size for item in pending):
        return None
    fd = lock_file("sender.lock", blocking=False)
    if fd is None:
        return None
    os.close(fd)  # free: release it, the sender takes it for itself
    return subprocess.Popen(
        [sys.executable, str(SENDER)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        close_fds=True,
        start_new_session=True,
        cwd="/",
    )
