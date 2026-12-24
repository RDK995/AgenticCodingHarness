"""Turn what is new in a Claude Code session's transcripts into Langfuse ingestion events.

`collect(transcript_path, state, close)` reads the main transcript and every subagent transcript
under `<transcript>/subagents/`, and returns `(events, new_state)`. No network, no files written.

One Langfuse trace per session (its id is the session id). Langfuse cannot nest a trace in a trace,
so a subagent is a `span-create` in the same trace, parented to the tool call that dispatched it;
its model calls (`generation-create`) and tool calls (`span-create`) hang under that span.

Transcripts grow while we read. Only complete lines are used. A model call is one API message, written
as several lines sharing `message.id`; it is emitted once a line of another message follows it, or once
`close` covers its transcript. Per transcript the state keeps a byte offset at the start of the last
emitted message (so its late lines and pending tool results stay in view) plus the little needed to
avoid repeats. Ids are hashes, so the same input and state always give the same events.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_prices  # noqa: E402

TOOL_RESULT = "tool_result"


def _hash(*parts):
    return hashlib.sha256("\0".join(parts).encode()).hexdigest()[:32]


def observation_id(trace_id, key):
    """Id of the observation for a message id, tool_use id or agent id."""
    return _hash("observation", trace_id, key)


def _event(kind, obs, extra, timestamp, body):
    return {"id": _hash("event", obs, extra), "type": kind, "timestamp": timestamp, "body": body}


def _millis(start, end):
    try:
        parse = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731
        return int(round((parse(end) - parse(start)).total_seconds() * 1000))
    except (ValueError, AttributeError):
        return None


def _text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict))
    return json.dumps(content)


def _read(path, offset, own=None):
    """[(start byte, parsed line)] for each complete, valid user/assistant line from `offset`. With `own`
    (this session's id), lines up to the last assistant line that another session's request wrote are a
    forked session's copied history and are left out."""
    with open(path, "rb") as f:
        f.seek(offset)
        data = f.read()
    entries, pos, cut = [], offset, 0
    for raw in data.split(b"\n")[:-1]:
        start, pos = pos, pos + len(raw) + 1
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        message = d.get("message") if isinstance(d, dict) else None
        if not isinstance(d, dict):
            continue
        if own and d.get("type") == "assistant" and d.get("requestSessionId") not in (None, "", own):
            cut = len(entries) + (isinstance(message, dict) and message.get("model") != "<synthetic>")
        if d.get("type") not in ("user", "assistant") or not isinstance(message, dict):
            continue
        if d["type"] == "assistant" and message.get("model") == "<synthetic>":
            continue
        entries.append({"pos": start, "type": d["type"], "ts": d.get("timestamp"), "d": d, "message": message,
                        "top": d.get("toolUseResult")})
    return entries[cut:]


def _input(entry):
    return {"role": "user", "content": entry["message"].get("content")}


def _blocks(entry):
    content = entry["message"].get("content")
    return [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []


def _output_blocks(lines):
    out = []
    for e in lines:
        for b in _blocks(e):
            if b.get("type") == "text":
                out.append({"type": "text", "text": b.get("text", "")})
            elif b.get("type") == "tool_use":
                out.append({"type": "tool_use", "id": b.get("id"), "name": b.get("name"), "input": b.get("input")})
            elif b.get("type") == "thinking" and b.get("thinking"):
                out.append({"type": "thinking", "thinking": b["thinking"]})
    return out


def _generation(trace, parent, group, new_input, start, resend):
    last = group["lines"][-1]
    message = last["message"]
    usage = message.get("usage")
    cost, reason = telemetry_prices.price(message.get("model"), usage)
    usage = usage if isinstance(usage, dict) else {}
    metadata = {"message_id": group["id"]}
    if cost:
        metadata.update(cost_basis="list-price estimate", price_table_date=telemetry_prices.PRICES["date"])
    else:
        metadata.update(unpriced=True, unpriced_reason=reason)
    if isinstance(usage.get("cache_creation"), dict):
        metadata["cache_creation"] = usage["cache_creation"]
    obs = observation_id(trace, group["id"])
    body = {
        "id": obs, "traceId": trace, "name": message.get("model"), "model": message.get("model"),
        "startTime": start, "endTime": last["ts"], "output": _output_blocks(group["lines"]),
        "usageDetails": {"input": usage.get("input_tokens", 0), "output": usage.get("output_tokens", 0),
                         "cache_read_input_tokens": usage.get("cache_read_input_tokens", 0),
                         "cache_creation_input_tokens": usage.get("cache_creation_input_tokens", 0)},
        "metadata": metadata,
    }
    if cost:
        body["costDetails"] = cost
    if not resend:  # the new input is gone from view by then; Langfuse keeps what it has
        body["input"] = new_input
    if parent:
        body["parentObservationId"] = parent
    return _event("generation-create", obs, str(len(group["lines"])), last["ts"], body)


def _full_output(block, entry, only_block):
    top = entry["top"]
    if only_block and isinstance(top, dict) and top.get("persistedOutputPath"):
        try:
            return Path(top["persistedOutputPath"]).read_text()
        except (OSError, ValueError):
            pass
    return block.get("content")


def _tool_span(trace, parent, use, block, entry, only_block):
    obs = observation_id(trace, block["tool_use_id"])
    error = bool(block.get("is_error"))
    output = _full_output(block, entry, only_block)
    body = {"id": obs, "traceId": trace, "name": use["name"], "input": use["input"], "output": output,
            "startTime": use["time"], "endTime": entry["ts"],
            "metadata": {"kind": "tool", "duration_ms": _millis(use["time"], entry["ts"]), "is_error": error}}
    if error:
        body.update(level="ERROR", statusMessage=_text_of(output))
    if parent:
        body["parentObservationId"] = parent
    return _event("span-create", obs, "tool", entry["ts"], body)


def _groups(entries):
    groups = {}
    for i, e in enumerate(entries):
        if e["type"] != "assistant":
            continue
        mid = e["message"].get("id") or e["d"].get("uuid") or "line-%d" % e["pos"]
        g = groups.setdefault(mid, {"id": mid, "first": i, "lines": []})
        g["lines"].append(e)
        g["last"] = i
    return list(groups.values())


def _process(trace, parent, st, path, closing, own=None):
    """Events for one transcript; updates `st` in place."""
    size = path.stat().st_size
    if size < st.get("offset", 0):
        st.clear()
    if st.get("size") == size and not (closing and st.get("open")):
        return []
    entries = _read(path, st.get("offset", 0), own)
    st["size"] = size
    if "started" not in st and entries:
        st["started"] = entries[0]["ts"]
    groups = _groups(entries)
    open_group = groups[-1] if groups and not closing else None
    finished = [g for g in groups if g is not open_group]
    st["open"] = open_group is not None
    previous = st.get("last")

    found = []  # (entry index, event), sent in transcript order
    uses = dict(st.get("pending", {}))
    for e in entries:
        for b in _blocks(e):
            if b.get("type") == "tool_use" and e["type"] == "assistant":
                uses[b.get("id")] = {"name": b.get("name"), "input": b.get("input"), "time": e["ts"], "pos": e["pos"]}
    done = dict(st.get("tools_done", {}))
    for i, e in enumerate(entries):
        results = [b for b in _blocks(e) if b.get("type") == TOOL_RESULT]
        for b in results:
            use = uses.get(b.get("tool_use_id"))
            if e["type"] == "user" and use and b["tool_use_id"] not in done:
                found.append((i, _tool_span(trace, parent, use, b, e, len(results) == 1)))
                done[b["tool_use_id"]] = e["pos"]

    for n, g in enumerate(finished):
        again = previous and n == 0 and g["id"] == previous["id"]
        if again and previous["lines"] == len(g["lines"]):
            continue
        before = finished[n - 1]["first"] if n else -1
        new_in = [] if again else [e for e in entries[before + 1:g["first"]] if e["type"] == "user"]
        start = previous["start"] if again else (new_in[-1]["ts"] if new_in else g["lines"][0]["ts"])
        g["start"] = start
        found.append((g["first"], _generation(trace, parent, g, [_input(e) for e in new_in], start, again)))
    events = [ev for _, ev in sorted(found, key=lambda x: x[0])]

    if finished:
        g = finished[-1]
        g.setdefault("start", previous["start"] if previous and previous["id"] == g["id"] else g["lines"][0]["ts"])
        st["last"] = {"id": g["id"], "lines": len(g["lines"]), "start": g["start"]}
        st["offset"] = g["lines"][0]["pos"]
    offset = st.get("offset", 0)
    st["tools_done"] = {k: v for k, v in done.items() if v >= offset}
    st["pending"] = {k: {f: u[f] for f in ("name", "input", "time")} for k, u in uses.items()
                     if k not in done and u.get("pos", -1) < offset}
    return events


def _meta(path):
    try:
        meta = json.loads(path.with_suffix(".meta.json").read_text())
        return meta if isinstance(meta, dict) else None
    except (OSError, ValueError):
        return None


def _agent_span(trace, agent, meta, started):
    obs = observation_id(trace, agent)
    meta = meta or {}
    metadata = {"agent_id": agent, "agent_type": meta.get("agentType"), "description": meta.get("description")}
    body = {"id": obs, "traceId": trace, "name": meta.get("agentType") or "subagent", "startTime": started,
            "metadata": metadata}
    if meta.get("toolUseId"):
        body["parentObservationId"] = observation_id(trace, meta["toolUseId"])
    else:
        metadata["dispatch"] = "unknown"
    return _event("span-create", obs, "agent", started, body)


def collect(transcript_path, state, close):
    """(events, new_state) for what is new since `state` ({} the first time). `close` is a set of agent
    keys ("" is the main session) whose last message counts as finished, or "all". `state` is not changed."""
    path = Path(transcript_path)
    trace = path.stem
    state = json.loads(json.dumps(state or {}))
    files = state.setdefault("files", {})
    closing = lambda key: close == "all" or key in close  # noqa: E731

    def run(key, source, parent):
        old = json.loads(json.dumps(files.get(key, {})))
        files[key] = st = files.get(key, {})
        try:
            return st, _process(trace, parent, st, source, closing(key), trace if key == "" else None)
        except Exception:  # one bad transcript must not stop the others
            files[key] = old
            return old, []

    st, main_events = run("", path, None)
    if not st.get("started"):
        return [], state
    events = []
    if not state.get("trace"):
        state["trace"] = True
        events.append(_event("trace-create", trace, "trace", st["started"],
                             {"id": trace, "name": "session " + trace[:8], "sessionId": trace,
                              "timestamp": st["started"]}))
    events += main_events
    for source in sorted((path.with_suffix("") / "subagents").rglob("agent-*.jsonl")):
        agent = source.stem[len("agent-"):]
        meta = _meta(source)
        if meta is None and not closing(agent):
            continue  # hold back until the sidecar appears
        st, found = run(agent, source, observation_id(trace, agent))
        if st.get("started") and not st.get("span"):
            st["span"] = True
            events.append(_agent_span(trace, agent, meta, st["started"]))
        events += found
    return events, state
