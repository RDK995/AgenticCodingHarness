"""Read-only client of the local Langfuse public API (M36): GET requests only, and no file access.

`gather(client, start, end)` returns what the report's figures need for one period, and `Client.one`
returns one trace or observation as Langfuse has it. Every failure is a ReadError holding one plain
sentence, which never contains the keys. Standard library only.
"""
import base64
import http.client
import itertools
import json
import re
from datetime import datetime, timezone
from urllib.parse import quote, urlencode, urlparse

TIMEOUT = 60
LIMIT = 100  # the server's maximum page size


class ReadError(Exception):
    pass


def iso(moment):
    return moment.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def parse_time(stamp):
    """The aware datetime of an ISO 8601 text, or None."""
    try:
        moment = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except (ValueError, TypeError, AttributeError):
        return None
    return moment if moment.tzinfo else moment.replace(tzinfo=timezone.utc)


def label(value):
    """A metadata value as text. Langfuse stores text and JSON-parses it on the way out, so a label
    may come back as a number or a boolean."""
    if value is None or isinstance(value, str):
        return value
    return json.dumps(value)


def flag(value):
    return str(value).lower() == "true"


def _metadata(item):
    given = item.get("metadata")
    return {k: label(v) for k, v in given.items()} if isinstance(given, dict) else {}


def says_continue(text):
    """Whether an answer says CONTINUE, either of two ways. Its first non-empty line starts with the word
    CONTINUE, after Markdown emphasis and any leading #, >, - or + marks are removed (an orchestrator's
    hand-back: "CONTINUE: M15 ..."). Or its last "Result:" or "Status:" line has CONTINUE as its value, on
    that line or the next non-empty one (a worker's answer). Markdown emphasis does not count."""
    lines = [line.strip() for line in re.sub(r"[*_`]", "", text).splitlines() if line.strip()]
    if lines and re.match(r"[\s#>+-]*CONTINUE\b", lines[0]):
        return True
    found = False
    for number, line in enumerate(lines):
        hit = re.match(r"(?:[#>+-]+\s*)?(?:Result|Status)\s*:\s*(.*)$", line)
        if hit:
            value = hit.group(1) or "".join(lines[number + 1:number + 2])
            found = bool(re.match(r"CONTINUE\b", value))
    return found


def _answer(output):
    """(whether the call's text says CONTINUE, the same of its SubagentHandback message or None if it
    made no hand-back). A subagent that hands back gives its final answer in that message."""
    if isinstance(output, str):
        return says_continue(output), None
    blocks = [b for b in output if isinstance(b, dict)] if isinstance(output, list) else []
    text = "\n".join(str(b.get("text", "")) for b in blocks if b.get("type") == "text")
    handed = [str(b["input"].get("message", "")) for b in blocks if b.get("type") == "tool_use"
              and b.get("name") == "SubagentHandback" and isinstance(b.get("input"), dict)]
    return says_continue(text), says_continue(handed[-1]) if handed else None


def observation(item):
    """What the figures need of one observation; its input and output are not kept, only whether a model
    call's answer says CONTINUE."""
    meta = _metadata(item)
    unpriced = item.get("type") == "GENERATION" and flag(meta.get("unpriced"))
    costs = item.get("costDetails")
    cost = 0
    if not unpriced and isinstance(costs, dict):  # Langfuse prices models it knows, unpriced or not
        cost = sum(v for k, v in costs.items() if k != "total" and isinstance(v, (int, float)))
    says, handback = _answer(item.get("output")) if item.get("type") == "GENERATION" else (False, None)
    return {"end": item.get("endTime"), "says_continue": says, "handback_continue": handback,
            "id": item["id"], "trace": item.get("traceId"), "type": item.get("type"), "name": item.get("name"),
            "model": item.get("model"), "start": item.get("startTime"), "level": item.get("level"),
            "parent": item.get("parentObservationId"), "meta": meta, "cost": cost, "unpriced": unpriced}


def trace_facts(item):
    return {"id": item["id"], "time": item.get("timestamp"), "meta": _metadata(item), "path": item.get("htmlPath")}


def is_verdict(item):
    """Of an observation, as Langfuse has it or as `observation` keeps it."""
    return item.get("type") == "EVENT" and item.get("name") == "review-verdict"


def _is_record(item):
    return isinstance(item, dict) and isinstance(item.get("id"), str)


class Client:
    def __init__(self, config):
        self.config = config
        self.host = config["host"]

    def get(self, path, params=None, missing_ok=False):
        """The JSON object at `path`; None for a 404 when `missing_ok`.

        http.client talks to the host directly: no proxy from the environment, no redirects.
        """
        parsed = urlparse(self.host)
        cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
        token = base64.b64encode((self.config["public_key"] + ":" + self.config["secret_key"]).encode()).decode()
        target = parsed.path.rstrip("/") + path + ("?" + urlencode(params) if params else "")
        try:
            connection = cls(parsed.hostname, parsed.port, timeout=TIMEOUT)
            try:
                connection.request("GET", target, headers={"Authorization": "Basic " + token})
                response = connection.getresponse()
                status, raw = response.status, response.read()
            finally:
                connection.close()
        except (OSError, ValueError, http.client.HTTPException):
            # no detail from the exception: it can quote the request headers
            raise ReadError("Langfuse at %s could not be reached; is it running? "
                            "(/harness:telemetry status)" % self.host) from None
        if status == 404 and missing_ok:
            return None
        if status != 200:
            raise ReadError("Langfuse at %s answered with status %d, so nothing could be read." % (self.host, status))
        try:
            body = json.loads(raw)
        except ValueError:
            body = None
        if not isinstance(body, dict):
            raise self.malformed()
        return body

    def malformed(self):
        return ReadError("Langfuse at %s sent an answer that could not be understood." % self.host)

    def pages(self, path, params):
        """The records of a list request, one page at a time."""
        for page in itertools.count(1):
            body = self.get(path, dict(params, page=page, limit=LIMIT))
            data, meta = body.get("data"), body.get("meta")
            total = meta.get("totalPages") if isinstance(meta, dict) else None
            if not isinstance(data, list) or type(total) is not int or not all(map(_is_record, data)):
                raise self.malformed()
            yield data
            if page >= total or not data:
                return

    def one(self, kind, identifier):
        """One trace or observation by id, or None when there is none."""
        body = self.get("/api/public/%s/%s" % (kind, quote(identifier, safe="")), missing_ok=True)
        if body is not None and not _is_record(body):
            raise self.malformed()
        return body


def gather(client, start, end):
    """{"records", "earlier_verdicts", "parents", "traces"} for the period from `start` (None: the
    beginning) to before `end`.

    records           id -> observation that started in the period
    earlier_verdicts  id -> review-verdict event from before the period; read only when one of the period's
                      has no review cycle of its own, and part of no figure by itself
    parents           id -> direct parent of one of those two that is not itself in the period
    traces            id -> trace of those two
    """
    params = {"toStartTime": iso(end)}
    if start:
        params["fromStartTime"] = iso(start)
    records = {}
    for page in client.pages("/api/public/observations", params):
        for item in page:
            records[item["id"]] = observation(item)

    earlier = {}
    if start and any(is_verdict(r) and not r["meta"].get("review_cycle") for r in records.values()):
        asked = {"toStartTime": iso(start), "type": "EVENT", "name": "review-verdict"}
        for page in client.pages("/api/public/observations", asked):
            for item in page:
                if is_verdict(item) and item["id"] not in records:
                    earlier[item["id"]] = observation(item)
    read = list(records.values()) + list(earlier.values())

    wanted = {r["trace"] for r in read if r["trace"]}
    traces = {}
    if wanted:  # newest first, and not from `start` on: a session may have begun before the period
        for page in client.pages("/api/public/traces", {"orderBy": "timestamp.desc", "toTimestamp": iso(end)}):
            for item in page:
                if item["id"] in wanted:
                    traces[item["id"]] = trace_facts(item)
            oldest = parse_time(page[-1].get("timestamp")) if page else None
            if wanted <= set(traces) and (start is None or (oldest and oldest < start)):
                break

    parents = {}
    # A subagent's own span carries its labels; anything else takes them from its parent.
    missing = {r["parent"] for r in read if r["parent"] and "agent_id" not in r["meta"]}
    for identifier in sorted(missing - set(records)):
        item = client.one("observations", identifier)
        if item is not None:
            parents[identifier] = observation(item)
    return {"records": records, "earlier_verdicts": earlier, "parents": parents, "traces": traces}
