"""A fake local Langfuse for tests (M29). Loopback only, standard library only.

    with FakeLangfuse() as server:
        server.host           # "http://127.0.0.1:<port>"
        server.events         # every event received, in arrival order
        server.batches        # every batch received, in arrival order
        server.reject = {"id": 422}      # events answered with an error entry in the 207
        server.refuse_whole = {"id"}     # a request holding one of these ids gets a whole-request 400
        server.status = 503              # answer every request with this status
        server.delay = 0.5               # seconds to wait before answering
        server.delay_once = 5            # delay only the next request
        server.redirect_to = "http://..."  # answer 302
        server.arrived                   # threading.Event set when a request arrives

The read API (M36) serves what was ingested, as the pinned Langfuse 3.29.0 does:
GET /api/public/traces, /traces/<id>, /observations and /observations/<id>.
        server.gets                      # path and query of every read request
        server.get_body = b"..."         # answer every read with this body instead
        server.model_prices = {model: {"input": 1.0}}  # costs Langfuse fills in for models it knows
"""
import base64
import json
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlsplit

PUBLIC_KEY = "pk-test"
SECRET_KEY = "sk-test"
TYPES = {"span-create": "SPAN", "generation-create": "GENERATION", "event-create": "EVENT"}


def authorization():
    return "Basic " + base64.b64encode((PUBLIC_KEY + ":" + SECRET_KEY).encode()).decode()


def when(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def came_out(value):
    """A metadata value as Langfuse 3 returns it: stored as a string, JSON-parsed on the way out."""
    stored = value if isinstance(value, str) else json.dumps(value)
    try:
        return json.loads(stored)
    except ValueError:
        return stored


def stored_records(events, model_prices):
    """(traces, observations) by id: upsert by body id in event time order, metadata merged."""
    traces, observations = {}, {}
    for event in sorted(events, key=lambda e: e.get("timestamp") or ""):
        kind, body = event.get("type"), event.get("body")
        if kind != "trace-create" and kind not in TYPES:
            continue
        table = traces if kind == "trace-create" else observations
        record = table.setdefault(body["id"], {"metadata": {}})
        metadata = dict(record["metadata"], **(body.get("metadata") or {}))
        record.update(body, metadata=metadata)
        if kind != "trace-create":
            record["type"] = TYPES[kind]
    for record in list(traces.values()) + list(observations.values()):
        record["metadata"] = {k: came_out(v) for k, v in record["metadata"].items()}
    for identifier, record in traces.items():
        record.update(htmlPath="/project/harness/traces/" + identifier, scores=[],
                      observations=[o["id"] for o in observations.values() if o.get("traceId") == identifier])
    for record in observations.values():
        record.setdefault("level", "DEFAULT")
        cost = record.get("costDetails") or model_prices.get(record.get("model"))
        if cost:
            record["costDetails"] = dict(cost, total=sum(v for k, v in cost.items() if k != "total"))
    return traces, observations


def listing(records, query, time_key, from_key, to_key):
    """(status, body) of a list request: newest first, from inclusive, to exclusive, paged."""
    try:
        page, limit = int(query.get("page", 1)), int(query.get("limit", 50))
        if page < 1 or not 1 <= limit <= 100:
            raise ValueError("limit")
        if from_key in query:
            records = [r for r in records if when(r[time_key]) >= when(query[from_key])]
        if to_key in query:
            records = [r for r in records if when(r[time_key]) < when(query[to_key])]
    except ValueError:
        return 400, {"message": "bad request"}
    records = sorted(records, key=lambda r: (when(r[time_key]), r["id"]), reverse=True)
    meta = {"page": page, "limit": limit, "totalItems": len(records), "totalPages": -(-len(records) // limit)}
    return 200, {"data": records[(page - 1) * limit:page * limit], "meta": meta}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body=None, headers=()):
        self.reply_bytes(status, json.dumps(body).encode() if body is not None else b"", headers)

    def reply_bytes(self, status, data, headers=()):
        try:
            self.send_response(status)
            for key, value in headers:
                self.send_header(key, value)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            pass  # the sender went away

    def do_GET(self):
        server = self.server.fake
        if self.path == "/api/public/health":
            return self.reply(server.status or 200, {"status": "OK", "version": "fake"})
        url = urlsplit(self.path)
        parts = url.path.split("/")
        if parts[:3] != ["", "api", "public"] or len(parts) not in (4, 5) or parts[3] not in ("traces", "observations"):
            return self.reply(404, {"message": "not found"})
        with server.lock:
            server.gets.append(self.path)
            events = list(server.events)
        if self.headers.get("Authorization") != authorization():
            return self.reply(401, {"message": "Unauthorized"})
        if server.redirect_to:
            return self.reply(302, None, [("Location", server.redirect_to)])
        if server.status:
            return self.reply(server.status, {"message": "forced"})
        if server.get_body is not None:
            return self.reply_bytes(200, server.get_body)
        traces, observations = stored_records(events, server.model_prices)
        table = traces if parts[3] == "traces" else observations
        if len(parts) == 5:
            record = table.get(unquote(parts[4]))
            if record is None:
                return self.reply(404, {"message": "not found"})
            if parts[3] == "traces":
                record = dict(record, observations=[observations[i] for i in record["observations"]])
            return self.reply(200, record)
        query = {key: values[0] for key, values in parse_qs(url.query).items()}
        keys = ("timestamp", "fromTimestamp", "toTimestamp") if table is traces \
            else ("startTime", "fromStartTime", "toStartTime")
        if table is traces and query.get("orderBy", "timestamp.desc") != "timestamp.desc":
            return self.reply(400, {"message": "unsupported order"})
        self.reply(*listing(list(table.values()), query, *keys))

    def do_POST(self):
        server = self.server.fake
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.headers.get("Authorization") != authorization():
            return self.reply(401, {"message": "Unauthorized"})
        server.arrived.set()
        delay, server.delay_once = server.delay_once or server.delay, 0
        if delay:
            threading.Event().wait(delay)
        if server.redirect_to:
            return self.reply(302, None, [("Location", server.redirect_to)])
        if server.status:
            return self.reply(server.status, {"message": "forced"})
        try:
            batch = json.loads(body)["batch"]
        except (ValueError, KeyError, TypeError):
            return self.reply(400, {"message": "bad body"})
        if self.path != "/api/public/ingestion":
            return self.reply(404, {"message": "not found"})
        ids = {event.get("id") for event in batch}
        with server.lock:
            server.requests.append({"path": self.path, "ids": [event.get("id") for event in batch]})
            if ids & server.refuse_whole:
                return self.reply(400, {"message": "refused"})
            server.batches.append(batch)
            successes, errors = [], []
            for event in batch:
                code = server.reject.get(event.get("id"))
                if code:
                    errors.append({"id": event.get("id"), "status": code, "message": "rejected", "error": "x"})
                else:
                    server.events.append(event)
                    successes.append({"id": event.get("id"), "status": 201})
        self.reply(207, {"successes": successes, "errors": errors})


class FakeLangfuse:
    def __init__(self):
        self.lock = threading.Lock()
        self.events, self.batches, self.requests = [], [], []
        self.reject, self.refuse_whole = {}, set()
        self.status = 0
        self.delay = 0
        self.delay_once = 0
        self.redirect_to = None
        self.arrived = threading.Event()
        self.gets, self.get_body, self.model_prices = [], None, {}
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.httpd.daemon_threads = True
        self.httpd.fake = self
        self.host = "http://127.0.0.1:%d" % self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def ids(self):
        with self.lock:
            return [event.get("id") for event in self.events]

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.httpd.shutdown()
        self.httpd.server_close()
