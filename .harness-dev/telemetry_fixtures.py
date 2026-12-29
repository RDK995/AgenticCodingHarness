"""Invented Claude Code session transcripts for the telemetry tests (M29). Every message carries
a unique MARK-... text so a test can see whether one appears in two records.

`session(root)` returns (main_path, steps, metas):
  steps  [(path, line_text)] in the order they would be written while the session runs;
  metas  {meta_path: dict} the sidecar files that sit beside the subagent transcripts.
`write_metas`, `append` and `replay` write them out. T3 replays a session one step at a time.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

SESSION = "11111111-aaaa-4bbb-8ccc-000000000001"
AGENT_A, AGENT_B, AGENT_C = "a0000000000000a", "b0000000000000b", "c0000000000000c"
USAGE = {  # name -> (input, output, cache read, cache write, 5 minute write, 1 hour write)
    "m1": (10, 20, 100, 30, 10, 20), "m2": (11, 21, 110, 31, 0, 31), "m3": (12, 22, 120, 32, 32, 0),
    "a1": (13, 23, 130, 33, 3, 30), "a2": (14, 24, 140, 34, 4, 30),
    "c1": (15, 25, 150, 35, 5, 30), "b1": (16, 26, 160, 36, 6, 30),
}


def ts(sec):
    return "2026-12-23T07:%02d:%06.3fZ" % (int(sec // 60), sec % 60)


def line(kind, sec, **fields):
    return json.dumps({"type": kind, "timestamp": ts(sec), **fields}) + "\n"


def user(sec, content):
    return line("user", sec, message={"role": "user", "content": content})


def result(sec, tool_id, text, error=None, top=None):
    block = {"type": "tool_result", "tool_use_id": tool_id, "content": text}
    if error is not None:
        block["is_error"] = error
    extra = {"toolUseResult": top} if top is not None else {}
    return line("user", sec, message={"role": "user", "content": [block]}, **extra)


def assistant(sec, msg_id, block, usage_key, model="claude-test-1"):
    i, o, cr, cw, c5, c1 = USAGE[usage_key]
    usage = {"input_tokens": i, "output_tokens": o, "cache_read_input_tokens": cr,
             "cache_creation_input_tokens": cw,
             "cache_creation": {"ephemeral_5m_input_tokens": c5, "ephemeral_1h_input_tokens": c1}}
    message = {"id": msg_id, "role": "assistant", "model": model, "content": [block], "usage": usage}
    return line("assistant", sec, message=message)


def text(t):
    return {"type": "text", "text": t}


def tool(tool_id, name, **inp):
    return {"type": "tool_use", "id": tool_id, "name": name, "input": inp}


def session(root, session_id=SESSION):
    root = Path(root)
    main = root / (session_id + ".jsonl")
    sub = root / session_id / "subagents"
    pa, pb, pc = (sub / ("agent-%s.jsonl" % a) for a in (AGENT_A, AGENT_B, AGENT_C))
    persisted = root / "persisted-1.txt"
    root.mkdir(parents=True, exist_ok=True)
    persisted.write_text("MARK-FULL-OUTPUT-1 " + "x" * 50)
    think = {"type": "thinking", "thinking": "MARK-THINK-1", "signature": "SIG"}
    steps = [
        (main, line("system", 0.5, content="MARK-SYSTEM-IGNORED")),
        (main, user(1.0, "MARK-PROMPT-1")),
        (main, assistant(2.0, "msg_1", think, "m1")),
        (main, assistant(2.5, "msg_1", tool("toolu_1", "Read", path="/f"), "m1")),
        (main, result(3.0, "toolu_1", "MARK-PREVIEW-1", False, {"persistedOutputPath": str(persisted)})),
        (main, assistant(4.0, "msg_synth", text("MARK-SYNTH-IGNORED"), "m1", model="<synthetic>")),
        (main, assistant(5.0, "msg_2", tool("toolu_2", "Bash", command="false"), "m2")),
        (main, result(5.4, "toolu_2", "MARK-ERR-2", True)),
        (main, assistant(6.0, "msg_2", tool("toolu_3", "Agent", prompt="MARK-DISPATCH-A"), "m2")),
        (main, assistant(6.1, "msg_2", tool("toolu_5", "Agent", prompt="MARK-DISPATCH-B"), "m2")),
        (pa, user(6.5, "MARK-SA-PROMPT")),
        (pb, user(6.6, "MARK-SB-PROMPT")),
        (pa, assistant(7.0, "msg_a1", tool("toolu_a1", "Agent", prompt="MARK-DISPATCH-C"), "a1")),
        (pc, user(7.2, "MARK-SC-PROMPT")),
        (pc, assistant(7.5, "msg_c1", text("MARK-SC-ANSWER"), "c1")),
        (pb, assistant(7.6, "msg_b1", text("MARK-SB-ANSWER"), "b1")),
        (pa, result(8.0, "toolu_a1", "MARK-SC-RESULT")),
        (pa, assistant(8.5, "msg_a2", text("MARK-SA-ANSWER"), "a2")),
        (main, result(9.0, "toolu_3", "MARK-RES-3")),
        (main, result(9.5, "toolu_5", "MARK-RES-5")),
        (main, assistant(10.0, "msg_3", text("MARK-FINAL"), "m3")),
    ]
    metas = {
        pa.with_suffix(".meta.json"): {"agentType": "worker", "description": "MARK-DESC-A", "toolUseId": "toolu_3"},
        pb.with_suffix(".meta.json"): {"agentType": "reviewer", "description": "MARK-DESC-B", "toolUseId": "toolu_5"},
        pc.with_suffix(".meta.json"): {"agentType": "helper", "description": "MARK-DESC-C", "toolUseId": "toolu_a1"},
    }
    return main, steps, metas


def write_metas(metas):
    for path, meta in metas.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(meta))


def append(path, text_):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(text_)


def now_line(text_):
    """The line as written at this moment: whether sending was on then decides whether it is recorded."""
    stamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    return json.dumps(dict(json.loads(text_), timestamp=stamp)) + "\n"


def replay_now(steps):
    """replay, with each line stamped as it is written."""
    for n, (path, text_) in enumerate(steps, 1):
        append(path, now_line(text_))
        yield n


def replay(steps):
    """Write the steps one at a time; yields the step number after each write."""
    for n, (path, text_) in enumerate(steps, 1):
        append(path, text_)
        yield n


def raw_assistant(sec, msg_id, block, usage, model="claude-test-1", **top):
    """An assistant line with the given usage dict as it is (M30); `top` are extra top-level fields."""
    message = {"id": msg_id, "role": "assistant", "model": model, "content": [block], "usage": usage}
    return line("assistant", sec, message=message, **top)
