#!/usr/bin/env python3
"""Short-lived telemetry sender (M29): replays the outbox to the local Langfuse, then exits.

Started detached by telemetry_outbox.ensure_sender(). The lock is the flock on
sender.lock, never the file's existence, so a killed sender leaves nothing stale.
"""
import base64
import fcntl
import http.client
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_outbox as box  # noqa: E402

MAX_EVENTS = 100
MAX_BYTES = 3_000_000
TIMEOUT = 10


def post(config, events):
    """POST a batch. Returns (status, parsed_json_or_None), or None when unreachable.

    http.client talks to the host directly: no proxy from the environment, no redirects.
    """
    parsed = urlparse(config["host"])
    connection_class = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
    token = base64.b64encode((config["public_key"] + ":" + config["secret_key"]).encode()).decode()
    body = json.dumps({"batch": events}).encode()
    try:
        connection = connection_class(parsed.hostname, parsed.port, timeout=TIMEOUT)
        try:
            connection.request(
                "POST",
                parsed.path.rstrip("/") + "/api/public/ingestion",
                body,
                {"Authorization": "Basic " + token, "Content-Type": "application/json"},
            )
            response = connection.getresponse()
            raw = response.read()
        finally:
            connection.close()
    except (OSError, http.client.HTTPException):
        return None
    try:
        reply = json.loads(raw)
    except ValueError:
        reply = None
    return response.status, reply


class Sender:
    def __init__(self):
        self.folder = box.ensure_folder()
        self.sending = self.folder / "sending.jsonl"
        self.sender_fd = None

    def reject(self, reason, record):
        fd = box.open_private(self.folder / "rejected.jsonl", os.O_WRONLY | os.O_CREAT | os.O_APPEND)
        try:
            box.write_all(fd, (json.dumps({"reason": reason, "record": record}) + "\n").encode())
        finally:
            os.close(fd)

    def read_events(self):
        events = []
        for line in self.sending.read_text(errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except ValueError:
                self.reject("not valid JSON", line)
                continue
            if not isinstance(event, dict):
                self.reject("not a JSON object", event)
                continue
            events.append(event)
        return events

    def rewrite(self, events):
        """Atomically replace sending.jsonl with what is left; delete it when nothing is."""
        if not events:
            self.sending.unlink()
            return
        temp = self.sending.with_name("sending.jsonl.tmp")
        fd = box.open_private(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
        try:
            box.write_all(fd, "".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events).encode())
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(str(temp), str(self.sending))

    def record_waiting(self, waiting):
        """Keep in state.json whether Langfuse is not taking the records; written only when that changes."""
        try:
            if (box.load_state().get("waiting") is True) != waiting:
                box.update_state(waiting=waiting)
        except OSError:
            pass  # never let a state-file problem stop delivery

    def record_sent(self):
        try:
            box.update_state(last_sent=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        except OSError:
            pass  # never let a state-file problem stop delivery

    def send(self, config, batch):
        """Send one batch. Returns (kept_events, stop). Refused events go to rejected.jsonl."""
        result = post(config, batch)
        if result is None:
            return batch, True
        status, reply = result
        if status in (200, 207):
            if not isinstance(reply, dict) or not isinstance(reply.get("errors"), list) \
                    or not isinstance(reply.get("successes"), list):
                return batch, True  # a malformed reply: undeliverable now
            by_id = {event.get("id"): event for event in batch}
            kept_ids, stop = set(), False
            for error in reply.get("errors", []):
                if not isinstance(error, dict) or error.get("id") not in by_id:
                    continue
                event, code = by_id[error["id"]], error.get("status")
                if isinstance(code, int) and 400 <= code <= 499:
                    self.reject(error.get("message") or error.get("error") or "status %s" % code, event)
                else:
                    kept_ids.add(id(event))  # a 5xx or odd status: keep it and stop
                    stop = True
            # events named in no error were delivered, those refused with 4xx are in rejected.jsonl
            failed = {error.get("id") for error in reply["errors"] if isinstance(error, dict)}
            if any(event.get("id") not in failed for event in batch):
                self.record_sent()
            return [event for event in batch if id(event) in kept_ids], stop
        if status in (400, 413):
            if len(batch) == 1:
                self.reject("refused with status %s" % status, batch[0])
                return [], False
            kept = []
            for index, event in enumerate(batch):
                left, stop = self.send(config, [event])
                kept += left
                if stop:
                    return kept + batch[index + 1:], True
            return kept, False
        return batch, True

    def deliver(self):
        """Send everything in sending.jsonl. Returns True when stopped before finishing."""
        events = self.read_events()
        self.rewrite(events)
        while events:
            config = box.load_config()
            if config is None:
                return True
            take, size = 0, 0
            while take < len(events) and take < MAX_EVENTS:
                size += len(json.dumps(events[take]))
                if take and size > MAX_BYTES:
                    break
                take += 1
            kept, stop = self.send(config, events[:take])
            self.record_waiting(stop)  # not stopped: Langfuse answered for every record of the batch
            events = kept + events[take:]
            self.rewrite(events)
            if stop:
                return True
        return False

    def take_next(self) -> bool:
        """Make the oldest waiting file sending.jsonl. False when none is left. Needs outbox.lock."""
        if self.sending.exists():
            return True
        for path in box.segments() + [self.folder / "outbox.jsonl"]:
            try:
                os.rename(str(path), str(self.sending))
                return True
            except FileNotFoundError:
                pass
        return False

    def run(self, held=None):
        """`held` is sender.lock already locked, as inherited from box.ensure_sender()."""
        self.sender_fd = box.lock_file("sender.lock", blocking=False) if held is None else held
        if self.sender_fd is None:
            return  # another sender is running
        try:
            stopped = False
            while True:
                outbox = box.lock_file("outbox.lock")
                try:
                    box.trim()  # for the hooks that could not while this sender held sender.lock
                    if stopped or not self.take_next():
                        self.release()
                        return
                finally:
                    os.close(outbox)
                stopped = self.deliver()
        finally:
            if self.sender_fd is not None:
                os.close(self.sender_fd)

    def release(self):
        """Release sender.lock while the caller still holds outbox.lock.

        A hook appends under outbox.lock and only then looks at sender.lock. So either
        its append came before the empty check (the sender saw it and keeps going), or
        it comes after this release (it finds the lock free and starts a new sender).
        No record is stranded between the two. After a failed delivery it is the same with
        the cap: a hook that found sender.lock held appended before the trim above.
        """
        fcntl.flock(self.sender_fd, fcntl.LOCK_UN)
        os.close(self.sender_fd)
        self.sender_fd = None


if __name__ == "__main__":
    try:
        Sender().run(int(sys.argv[1]) if len(sys.argv) > 1 else None)
    except OSError:
        pass
    sys.exit(0)
