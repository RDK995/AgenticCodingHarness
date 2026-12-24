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
"""
import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PUBLIC_KEY = "pk-test"
SECRET_KEY = "sk-test"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body=None, headers=()):
        data = json.dumps(body).encode() if body is not None else b""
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
        if self.path != "/api/public/health":
            return self.reply(404, {"message": "not found"})
        self.reply(server.status or 200, {"status": "OK", "version": "fake"})

    def do_POST(self):
        server = self.server.fake
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        expected = "Basic " + base64.b64encode((PUBLIC_KEY + ":" + SECRET_KEY).encode()).decode()
        if self.headers.get("Authorization") != expected:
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
