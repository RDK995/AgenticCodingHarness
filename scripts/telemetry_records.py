"""Turn what is new in a Claude Code session's transcripts into Langfuse ingestion events.

`collect(transcript_path, state, close)` reads the main transcript and every subagent transcript
under `<transcript>/subagents/`, and returns `(events, new_state)`. No network, no files written.

One Langfuse trace per session (its id is the session id). Langfuse cannot nest a trace in a trace,
so a subagent is a `span-create` in the same trace, parented to the tool call that dispatched it;
its model calls (`generation-create`) and tool calls (`span-create`) hang under that span.
A harness subagent working on a milestone hangs under made-up "folder" spans instead, stage (build, fix,
review) and then task, so that the tree reads by milestone, stage and task; the tool call that dispatched
it is then in its metadata as `dispatched_by`.

Transcripts grow while we read. Only complete lines are used. A model call is one API message, written
as several lines sharing `message.id`; it is emitted once a line of another message follows it, or once
`close` covers its transcript. Per transcript the state keeps a byte offset at the start of the last
emitted message (so its late lines and pending tool results stay in view) plus the little needed to
avoid repeats. Ids are hashes, so the same input and state always give the same events.

A trace or subagent span can be marked incomplete (M35), in its metadata only: the trace when the caller
puts `killed` (the reason) in the state or a subagent is incomplete; a subagent when its transcript, once
closed, is missing or cut short. A lifted mark is sent as `incomplete: false`.

Lines written while sending was off are `hidden`: they are read for labels and to tell how a transcript
ended, but never recorded. `unsent` is the earliest start a record still to come can have, among what was
read; a review uses it to come back for that record.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import telemetry_labels  # noqa: E402
import telemetry_prices  # noqa: E402

TOOL_RESULT = "tool_result"
MISSING = "subagent transcript missing"
CUT_SHORT = "subagent transcript cut short"
MARK_KEYS = ("cut", "flips", "span", "sent", "sent_cut", "sidecar", "newest")
SIDECAR_KEYS = ("agentType", "description", "toolUseId", "parentAgentId", "model")
AGENT_ID = re.compile(r"[A-Za-z0-9_-]+\Z")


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
    """([line], cut): each complete, valid user/assistant line from `offset`. With `own` (this session's
    id), the first `cut` lines, up to the last assistant line that another session's request wrote, are a
    forked session's copied history: nothing is recorded from them, but they may still be read for labels."""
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
    return entries, cut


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


def _in_periods(stamp, periods):
    return isinstance(stamp, str) and any(a <= stamp and (b is None or stamp < b) for a, b in periods)


def _results(entry):
    return [b for b in _blocks(entry) if b.get("type") == TOOL_RESULT]


def _unsent(entries, open_group, uses, done):
    """The earliest start among the records these lines will still give: calls without a result, the open
    message, and the answer to a user line nothing has answered."""
    stamps = [u["time"] for k, u in uses.items() if k not in done]
    first = open_group["first"] if open_group else len(entries)
    if open_group:
        stamps.append(entries[first]["ts"])
    if first and entries[first - 1]["type"] == "user":
        stamps.append(entries[first - 1]["ts"])
    return min([s for s in stamps if isinstance(s, str)], default=None)


def _process(trace, parent, st, path, closing, own=None, main=False, off_periods=()):
    """Events for one transcript; updates `st` in place."""
    size = path.stat().st_size
    if size < st.get("offset", 0):
        # A mark already sent can still be lifted: the span is sent again, not as if for the first time.
        kept = {k: st[k] for k in MARK_KEYS if k in st} if st.get("flips") else {}
        st.clear()
        st.update(kept)
    if st.get("size") == size and not (closing and st.get("open")) and (main or "whole" in st):
        return []
    everything, cut = _read(path, st.get("offset", 0), own)
    entries = [e for e in everything[cut:] if not _in_periods(e["ts"], off_periods)]
    hidden = [e for e in everything[cut:] if _in_periods(e["ts"], off_periods)] if off_periods else []
    st["size"] = size
    _notice(st, everything, entries, main)
    stamps = [e["ts"] for e in entries if isinstance(e["ts"], str)]
    st["newest"] = max([st.get("newest", "")] + stamps)
    if "started" not in st and entries:
        st["started"] = entries[0]["ts"]
    st["all_hidden"] = bool(hidden) and "started" not in st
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
    # A call with either end hidden gives no record: its result is as good as seen.
    done.update((b.get("tool_use_id"), e["pos"]) for e in hidden for b in _results(e))
    for i, e in enumerate(entries):
        results = _results(e)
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
    if not main and entries:
        if hidden:
            shown = everything[cut:]
            calls = {b.get("id"): {"name": b.get("name")} for e in shown for b in _blocks(e) if b.get("type") == "tool_use"}
            answered = {**done, **{b.get("tool_use_id"): e["pos"] for e in shown for b in _results(e)}}
            st["whole"] = _ends_whole(shown[-1], _groups(shown), {**uses, **calls}, answered)
        else:
            st["whole"] = _ends_whole(entries[-1], groups, uses, done)
    ended = st.get("whole") and not open_group and not main  # a subagent can end with a user line
    st["unsent"] = None if ended else _unsent(entries, open_group, uses, done)
    offset = st.get("offset", 0)
    st["tools_done"] = {k: v for k, v in done.items() if v >= offset}
    st["pending"] = {k: {f: u[f] for f in ("name", "input", "time")} for k, u in uses.items()
                     if k not in done and u.get("pos", -1) < offset}
    return events


def _ends_whole(last, groups, uses, done):
    """Whether this line can be a subagent's last: an assistant message whose tool calls all have results,
    or the result of a SubagentHandback call."""
    if last["type"] == "assistant":
        group = next(g for g in groups if g["lines"][-1] is last)
        return all(b.get("id") in done for e in group["lines"] for b in _blocks(e) if b.get("type") == "tool_use")
    return any(uses.get(b.get("tool_use_id"), {}).get("name") == "SubagentHandback"
               for b in _blocks(last) if b.get("type") == TOOL_RESULT)


def _set_cut(st, reason):
    """Set or lift (None) a subagent's mark; `flips` gives each change its own event id."""
    if st.get("cut") != reason:
        st["flips"] = st.get("flips", 0) + 1
        if reason:
            st["cut"] = reason
        else:
            del st["cut"]


def _judge(st, path, closing):
    """A transcript is judged only when closed; while open a mark can be lifted but never set."""
    if not (closing or st.get("cut")):
        return
    with open(path, "rb") as f:
        f.seek(max(0, f.seek(0, 2) - 1))
        whole = f.read() == b"\n" and st.get("whole")  # no partial line trails
    if whole:
        _set_cut(st, None)
    elif closing:
        _set_cut(st, CUT_SHORT)


def _later(stamp, flips):
    """`stamp` plus a millisecond per flip. Langfuse merges by event time, and a mark can be lifted when no
    line was added, so without this the two events could be merged in either order."""
    try:
        moved = datetime.fromisoformat(stamp.replace("Z", "+00:00")) + timedelta(milliseconds=flips)
    except (ValueError, AttributeError):
        return stamp
    return moved.isoformat(timespec="milliseconds").replace("+00:00", "Z") if flips else stamp


def _mark(reason, flips):
    if reason:
        return {"incomplete": True, "incomplete_reason": reason}
    return {"incomplete": False} if flips else {}


PHASES = {"implement": "implementation", "plan": "planning", "roast-requirements": "roasting",
          "design": "design", "combine-features": "combine", "full-suite": "full suite", "tidy": "tidy"}
TIERS = (("haiku", "Cheap"), ("sonnet", "Mid"), ("opus", "Top"))
SESSION_KEYS = ("project", "checkout_kind", "checkout_name", "git_branch", "harness_version")
MILESTONE = r"\bM\d+[a-z]*\b"
TASK = r"[TC]\d+[a-z]?\b"  # C: a correction task of a fix cycle
PACKET = re.compile(r"tasks/(M\d+[a-z]*)-(%s)" % TASK)
STAGES = {"implementation": "build", "fix cycle": "fix", "review": "review"}  # phase -> folder
STAGE_ROLES = ("orchestrator", "reviewer", "as-built")
COMMAND = re.compile(r"<command-(?:message|name)>\s*/?harness:([\w-]+)\s*</command-")


def _first_text(entry):
    content = entry["message"].get("content")
    if isinstance(content, list):
        content = next((b.get("text") for b in content if isinstance(b, dict) and b.get("type") == "text"), None)
    return content if isinstance(content, str) else ""


def _skill_of(entry):
    """The harness skill this line starts, without "harness:", else None. Only a user line that begins with
    a command tag counts, so text that merely mentions one does not."""
    if entry["type"] == "user":
        text = _first_text(entry)
        found = COMMAND.search(text) if text.startswith(("<command-message>", "<command-name>")) else None
        return found.group(1) if found else None
    for b in _blocks(entry):
        if b.get("type") == "tool_use" and b.get("name") == "Skill" and isinstance(b.get("input"), dict):
            skill = b["input"].get("skill")
            if isinstance(skill, str) and skill.startswith("harness:") and len(skill) > 8:
                return skill[8:]
    return None


def _prompt_facts(text):
    """What a subagent's first line says about its work, without keeping the prompt."""
    facts = {}
    packet = PACKET.search(text)
    if packet:
        facts["packet_milestone"], facts["packet_task"] = packet.groups()
    named = re.search(r"(?i:milestone) (M\d+[a-z]*)\b", text)
    if named:
        facts["named_milestone"] = named.group(1)
    facts["fix_cycle"] = bool(re.search(r"reviews/M\d+[a-z]*-cycle|(?i:one fix cycle)", text))
    return facts


def _notice(st, everything, entries, main):
    """Remember in `st["seen"]` what labels need: the first real model call's model; for the main session
    the first harness skill; for a subagent the facts of its first line."""
    seen = st.setdefault("seen", {})
    if "model" not in seen:
        seen_model = next((e["message"]["model"] for e in entries if e["type"] == "assistant"
                           and isinstance(e["message"].get("model"), str) and e["message"]["model"]), None)
        if seen_model:
            seen["model"] = seen_model
    for e in everything:
        if main and "skill" not in seen:
            skill = _skill_of(e)
            if skill:
                seen["skill"] = skill
        elif not main and "prompt" not in seen and e["type"] == "user":
            seen["prompt"] = _prompt_facts(_first_text(e))


def _tier(name):
    name = name.lower() if isinstance(name, str) else ""
    return next((tier for key, tier in TIERS if key in name), None)


def _session_labels(seen, outside):
    labels = {k: outside[k] for k in SESSION_KEYS if outside.get(k)}
    skill = seen.get("skill")
    labels.update(agent_role="main", phase=PHASES.get(skill, "other"))
    for key, value in (("skill", skill), ("milestone", seen.get("milestone")), ("model", seen.get("model"))):
        if value:
            labels[key] = value
    return labels


def _agent_labels(agent, infos, session, chain=()):
    """Labels of one subagent; the dispatching agent's are read first (it may sort after this one)."""
    meta, st = infos[agent]
    seen, prompt = st.get("seen", {}), st.get("seen", {}).get("prompt", {})
    parent_id = meta.get("parentAgentId") if meta else None
    parent = session
    if parent_id in infos and parent_id not in chain + (agent,):
        parent = _agent_labels(parent_id, infos, session, chain + (agent,))
    meta = meta or {}
    kind, described = meta.get("agentType"), meta.get("description")
    role = kind[8:] if isinstance(kind, str) and kind.startswith("harness:") else kind
    described = described if isinstance(described, str) else ""
    labels = {k: session[k] for k in SESSION_KEYS if k in session}
    found = re.search(MILESTONE, described)
    labels["milestone"] = (found.group(0) if found else prompt.get("packet_milestone")
                           or prompt.get("named_milestone") or parent.get("milestone"))
    if role:
        labels["agent_role"] = role
    model = seen.get("model") or (meta.get("model") if str(meta.get("model")).startswith("claude-") else None)
    labels["model"] = model
    if role in ("worker", "verifier"):
        task = re.search(r"\b" + TASK, described)
        labels["task_id"] = prompt.get("packet_task") or (task.group(0) if task else None)
    if role == "worker":
        labels["worker_tier"] = _tier(meta.get("model")) or _tier(seen.get("model"))
    if role in ("reviewer", "as-built"):
        labels["phase"] = "review"
    elif role == "orchestrator":
        says = re.search(r"(?i)fix cycle", described) or (
            not re.search(r"(?i)cycle", described) and prompt.get("fix_cycle"))
        labels["phase"] = "fix cycle" if says else (
            "planning" if session.get("phase") == "planning" else "implementation")
    else:
        labels["phase"] = parent.get("phase")
    return {k: v for k, v in labels.items() if v}


def _meta(path):
    try:
        meta = json.loads(path.with_suffix(".meta.json").read_text())
        return meta if isinstance(meta, dict) else None
    except (OSError, ValueError):
        return None


def _joined(*parts):
    return " · ".join(p for p in parts if p)


def _is_harness(meta):
    return str((meta or {}).get("agentType")).startswith("harness:")


def _folder_path(meta, labels):
    """The folders a subagent belongs in, outermost first, each a tuple (milestone, stage[, task]); none
    when it stays under the tool call that dispatched it."""
    stage, milestone, task = STAGES.get(labels.get("phase")), labels.get("milestone"), labels.get("task_id")
    if not (_is_harness(meta) and stage and milestone):
        return []
    if task:
        return [(milestone, stage), (milestone, stage, task)]
    return [(milestone, stage)] if labels.get("agent_role") in STAGE_ROLES else []


def _folder_id(trace, folder):
    return observation_id(trace, "\0".join(("folder",) + folder))


def _folder_span(trace, folder, started):
    obs = _folder_id(trace, folder)
    metadata = dict(zip(("milestone", "stage", "task_id"), folder), kind="folder")
    body = {"id": obs, "traceId": trace, "name": _joined(folder[0], folder[-1]), "startTime": started,
            "metadata": metadata}
    if len(folder) > 2:
        body["parentObservationId"] = _folder_id(trace, folder[:2])
    return _event("span-create", obs, "folder", started, body)


def _tags(all_labels):
    """The trace's tags, from its subagents' labels and its own: what the trace list can be filtered by."""
    tags = set()
    for labels in all_labels:
        stage = STAGES.get(labels.get("phase")) if labels.get("agent_role") != "main" else None
        for key, value in (("milestone", labels.get("milestone")), ("stage", stage), ("task", labels.get("task_id"))):
            if value:
                tags.add("%s:%s" % (key, value))
    return tags


def _agent_span(trace, agent, meta, st, started, labels, newest=None):
    """The subagent's span; with `newest` (the newest line time read), the same span again with new labels
    or a changed mark."""
    obs = observation_id(trace, agent)
    meta = meta or {}
    metadata = {"agent_id": agent, "agent_type": meta.get("agentType"), "description": meta.get("description"),
                **labels, **_mark(st.get("cut"), st.get("flips"))}
    name = meta.get("agentType") or "subagent"
    if _is_harness(meta):
        name = _joined(labels.get("task_id") or labels.get("milestone"), name[8:])
    body = {"id": obs, "traceId": trace, "name": name, "startTime": started, "metadata": metadata}
    folders = _folder_path(meta, labels)
    dispatcher = observation_id(trace, meta["toolUseId"]) if meta.get("toolUseId") else None
    if folders:
        body["parentObservationId"] = _folder_id(trace, folders[-1])
        if dispatcher:
            metadata["dispatched_by"] = dispatcher
    elif dispatcher:
        body["parentObservationId"] = dispatcher
    if not dispatcher:
        metadata["dispatch"] = "unknown"
    if newest:
        flips = st.get("flips", 0)
        flip = " flip %d" % flips if flips else ""
        return _event("span-create", obs, _labels_key(labels, newest) + flip, _later(newest, flips), body)
    return _event("span-create", obs, "agent", started, body)


def _labels_key(labels, newest):
    return "labels " + newest + json.dumps(labels, sort_keys=True)


def _trace_body(trace, started, labels, tags):
    group = telemetry_labels.session_group(labels) if "project" in labels else trace
    if labels.get("milestone"):
        name = _joined(labels["milestone"], labels.get("phase"))
    else:
        name = labels.get("skill") or "session " + trace[:8]
    return {"id": trace, "name": name, "sessionId": group, "timestamp": started, "tags": tags,
            "metadata": labels}


def collect(transcript_path, state, close, outside=None, off_periods=()):
    """(events, new_state) for what is new since `state` ({} the first time). `close` is a set of agent
    keys ("" is the main session) whose last message counts as finished, or "all". `state` is not changed.
    `outside` is what the labels need from git and the project, found by the caller (collect reads neither):
    project, checkout_kind, checkout_name, git_branch, harness_version, milestone, each only when known.
    Traces and subagent spans carry the labels, and are sent again, with the same ids, when they change.
    `off_periods` is [[start, end]] as telemetry_outbox.off_periods gives it: no line from them is recorded."""
    path = Path(transcript_path)
    trace = path.stem
    state = json.loads(json.dumps(state or {}))
    files = state.setdefault("files", {})
    closing = lambda key: close == "all" or key in close  # noqa: E731

    def run(key, source, parent):
        old = json.loads(json.dumps(files.get(key, {})))
        files[key] = st = files.get(key, {})
        try:
            return st, _process(trace, parent, st, source, closing(key), trace if key == "" else None, key == "",
                                off_periods)
        except Exception:  # one bad transcript must not stop the others
            files[key] = old
            return old, []

    st, main_events = run("", path, None)
    if not st.get("started"):
        return [], state
    agents = []  # (agent id, sidecar, state, events of its transcript), files sorted by id
    unrecorded = set()  # subagents that so far only ran while sending was off
    for source in sorted((path.with_suffix("") / "subagents").rglob("agent-*.jsonl")):
        agent = source.stem[len("agent-"):]
        meta = _meta(source)
        if meta is None and not closing(agent):
            continue  # hold back until the sidecar appears
        ast, found = run(agent, source, observation_id(trace, agent))
        if ast.get("all_hidden"):
            unrecorded.add(agent)
            continue
        try:
            _judge(ast, source, closing(agent))
        except OSError:
            pass
        agents.append((agent, meta, ast, found))

    newest = max([f.get("newest", "") for f in files.values()] + [st["started"]])
    present = {a for a, _, _, _ in agents} | unrecorded
    if close == "all":  # gone before it was ever seen to end well
        missing = [a for a, ast in files.items() if a and not (ast.get("whole") or ast.get("all_hidden"))]
    else:
        missing = [a for a in close if AGENT_ID.match(a)]
    for agent in sorted(set(missing) - present):
        sidecars = sorted((path.with_suffix("") / "subagents").rglob("agent-%s.meta.json" % agent))
        meta = _meta(sidecars[0].with_name("agent-%s.jsonl" % agent)) if sidecars else None
        ast = files.setdefault(agent, {})
        _set_cut(ast, MISSING)
        agents.append((agent, meta or ast.get("sidecar"), ast, []))
    for _, _, ast, _ in agents:
        if ast.get("cut") and not ast.get("started"):
            ast.setdefault("at", newest)  # the start of a span with no line to take it from
    try:
        seen = st.setdefault("seen", {})
        if outside is not None and seen.get("skill") == "implement" and "milestone" not in seen:
            seen["milestone"] = outside.get("milestone") or ""  # the milestone it started on, kept
        session = _session_labels(seen, outside or {})
        infos = {a: (m, s) for a, m, s, _ in agents}
        labels = {a: _agent_labels(a, infos, session) for a in infos}
    except Exception:  # a label failure must not lose records
        session, labels = {}, {a: {} for a, _, _, _ in agents}

    events = []
    cuts = sorted(f["cut"] for key, f in files.items() if key and f.get("cut"))
    reason = state.get("killed") or (cuts[0] if cuts else None)
    changed = reason != state.get("mark")
    if changed:
        state["mark"] = reason
        state["mark_flips"] = state.get("mark_flips", 0) + 1
    flips = state.get("mark_flips", 0)
    tags = sorted(_tags([session, *labels.values()]).union(state.get("tags", [])))
    retagged, state["tags"] = tags != state.get("tags", []), tags
    body = _trace_body(trace, st["started"], session, tags)
    body["metadata"] = {**session, **_mark(reason, flips)}  # not in `session`: subagents inherit that
    if not state.get("trace"):
        state["trace"] = True
        state["trace_sent"] = session
        events.append(_event("trace-create", trace, "trace", st["started"], body))
    elif state.get("trace_sent") != session or changed or retagged:
        state["trace_sent"] = session
        flip = " mark %d" % flips if flips else ""
        events.append(_event("trace-create", trace, _labels_key(session, newest) + json.dumps(tags) + flip,
                             _later(newest, flips), body))
    events += main_events
    folder_starts = {}  # those not sent yet; each starts with its first subagent
    for agent, meta, ast, _ in agents:
        started = ast.get("started") or ast.get("at")
        for folder in _folder_path(meta, labels[agent]) if started else []:
            if _folder_id(trace, folder) not in state.get("folders", []):
                folder_starts[folder] = min(started, folder_starts.get(folder, started))
    for folder in sorted(folder_starts):
        state.setdefault("folders", []).append(_folder_id(trace, folder))
        events.append(_folder_span(trace, folder, folder_starts[folder]))
    for agent, meta, ast, found in agents:
        started = ast.get("started") or ast.get("at")
        sent = (labels[agent], ast.get("cut"))
        if meta:  # kept for when the sidecar is deleted along with the transcript
            ast["sidecar"] = {k: meta[k] for k in SIDECAR_KEYS if k in meta}
        if started and not ast.get("span"):
            ast["span"] = True
            ast["sent"], ast["sent_cut"] = sent
            events.append(_agent_span(trace, agent, meta, ast, started, labels[agent]))
        elif ast.get("span") and (ast.get("sent"), ast.get("sent_cut")) != sent:
            ast["sent"], ast["sent_cut"] = sent
            events.append(_agent_span(trace, agent, meta, ast, started, labels[agent], newest))
        events += found
    return events, state
