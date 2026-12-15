#!/usr/bin/env python3
"""Report token spend for project directories (and their feature worktrees).

Usage: measure-spend.py --project PATH [--project PATH ...] --since YYYY-MM-DD
       --until YYYY-MM-DD [--root DIR] [--json]

Definitions:
- Folders read: for each --project, the folder named by its encoded path (every
  character that is not a letter or digit becomes "-") and every folder starting
  with "<encoded>-features-" under --root (default ~/.claude/projects). Nothing else.
- Files: main sessions are <folder>/<session>.jsonl (role "main"); subagents are
  <folder>/<session>/subagents/agent-<id>.jsonl with a sibling agent-<id>.meta.json
  whose "agentType" is the role ("unknown" if the meta is missing or unreadable).
- Call: one API response. Lines of type "assistant" sharing a message id are one
  call: the last usage seen is kept, its position is its first appearance, and
  tool_use blocks from all its lines count. Other lines and invalid JSON are ignored.
- Date range: a call is in range when the UTC date of its timestamp (first line of
  the call) is between --since and --until inclusive; others count for nothing.
- Model: the call's own message.model, priced from PRICES (dollars per million
  tokens, one dict carrying the date the prices were taken).
- Cost = (input*input + w5*cache_write_5m + w1*cache_write_1h + cache_read*cache_read
  + output*output) / 1e6; w5/w1 come from usage.cache_creation.ephemeral_5m/1h_input_tokens,
  and without that breakdown all of cache_creation_input_tokens is a 5m write.
- Unknown model: a call whose model is not in PRICES is counted in "unknown_models"
  and adds $0 to every dollar figure. "calls" counts every in-range call, unknown included.
- Milestone: first match of \\bM\\d+[a-z]?\\b in the subagent meta description;
  main-session calls have none.
- Orchestrator run: a subagent file whose role ends with "orchestrator".
  - Cache rebuild: a call other than the run's first whose cache-write tokens
    (w5+w1) are > 30000 and > its cache-read tokens.
  - Calls before first worker: in a run that dispatches a worker, the number of calls
    strictly before the first call with a tool_use named Agent or Task whose
    input.subagent_type ends with "worker". Runs with no dispatch are left out.
  - Continuation run: an orchestrator run whose meta description contains "continu"
    (case-insensitive). Continuation share = priced cost of continuation runs /
    priced cost of all orchestrator runs (null if that is 0).
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import statistics

# Dollars per million tokens. Source: the owner's 2026-12-11 token-spend review notes.
# Haiku's >100k-prompt price tier is not modelled.
PRICES = {
    "date": "2026-12-11",
    "models": {
        "claude-opus-5-5": {"input": 4.00, "cache_write_5m": 5.00, "cache_write_1h": 8.00,
                            "cache_read": 0.20, "output": 20.00},
        "claude-opus-5": {"input": 5.00, "cache_write_5m": 6.25, "cache_write_1h": 10.00,
                          "cache_read": 0.50, "output": 25.00},
        "claude-sonnet-5-5": {"input": 2.00, "cache_write_5m": 2.50, "cache_write_1h": 4.00,
                              "cache_read": 0.10, "output": 10.00},
        "claude-haiku-5-5": {"input": 0.10, "cache_write_5m": 0.125, "cache_write_1h": 0.20,
                             "cache_read": 0.01, "output": 0.50},
    },
}
MILESTONE_RE = re.compile(r"\bM\d+[a-z]?\b")
REBUILD_MIN = 30000


def encode(path):
    return re.sub(r"[^A-Za-z0-9]", "-", str(path))


def read_calls(path):
    """Return calls of one transcript in order of first appearance."""
    calls = {}
    with path.open(errors="replace") as transcript:
        for line in transcript:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict) or event.get("type") != "assistant":
                continue
            message = event.get("message")
            if not isinstance(message, dict):
                continue
            key = message.get("id")
            call = calls.setdefault(key, {"ts": event.get("timestamp"), "tools": []})
            call["model"] = message.get("model")
            call["usage"] = message.get("usage") or {}
            for block in message.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    call["tools"].append(block)
    return list(calls.values())


def in_range(ts, since, until):
    try:
        day = datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc).date()
    except (AttributeError, ValueError):
        return False
    return since <= day <= until


def split_write(usage):
    breakdown = usage.get("cache_creation")
    if isinstance(breakdown, dict):
        return (breakdown.get("ephemeral_5m_input_tokens") or 0,
                breakdown.get("ephemeral_1h_input_tokens") or 0)
    return usage.get("cache_creation_input_tokens") or 0, 0


def cost(call):
    price = PRICES["models"].get(call.get("model"))
    if price is None:
        return None
    usage = call["usage"]
    w5, w1 = split_write(usage)
    return ((usage.get("input_tokens") or 0) * price["input"]
            + w5 * price["cache_write_5m"] + w1 * price["cache_write_1h"]
            + (usage.get("cache_read_input_tokens") or 0) * price["cache_read"]
            + (usage.get("output_tokens") or 0) * price["output"]) / 1e6


def read_meta(path):
    try:
        meta = json.loads(path.read_text())
        return meta if isinstance(meta, dict) else {}
    except (OSError, ValueError):
        return {}


def transcripts(root, project):
    encoded = encode(Path(project))
    folders = [p for p in sorted(root.iterdir())
               if p.is_dir() and (p.name == encoded or p.name.startswith(encoded + "-features-"))]
    for folder in folders:
        for main in sorted(folder.glob("*.jsonl")):
            yield main, "main", {}
        for sub in sorted(folder.glob("*/subagents/agent-*.jsonl")):
            meta = read_meta(sub.with_suffix(".meta.json"))
            yield sub, meta.get("agentType") or "unknown", meta


def worker_dispatch(call):
    return any(t.get("name") in ("Agent", "Task")
               and str((t.get("input") or {}).get("subagent_type", "")).endswith("worker")
               for t in call["tools"])


def build_report(root, projects, since, until):
    total, calls_n = 0.0, 0
    by_role, by_model, by_milestone = defaultdict(float), defaultdict(float), defaultdict(float)
    unknown, milestones = defaultdict(int), set()
    rebuilds, before_worker = 0, []
    orch_cost = cont_cost = 0.0
    seen_files = set()
    for project in projects:
        for path, role, meta in transcripts(root, project):
            if path in seen_files:
                continue
            seen_files.add(path)
            description = str(meta.get("description") or "")
            found = MILESTONE_RE.search(description)
            milestone = found.group(0) if found else None
            calls = [c for c in read_calls(path) if in_range(c["ts"], since, until)]
            run_cost = 0.0
            for call in calls:
                calls_n += 1
                if milestone:
                    milestones.add(milestone)
                price = cost(call)
                if price is None:
                    unknown[call.get("model")] += 1
                    continue
                total += price
                run_cost += price
                by_role[role] += price
                by_model[call["model"]] += price
                if milestone:
                    by_milestone[milestone] += price
            if role.endswith("orchestrator"):
                orch_cost += run_cost
                if "continu" in description.lower():
                    cont_cost += run_cost
                for index, call in enumerate(calls):
                    w5, w1 = split_write(call["usage"])
                    if index and w5 + w1 > REBUILD_MIN and w5 + w1 > (
                            call["usage"].get("cache_read_input_tokens") or 0):
                        rebuilds += 1
                for index, call in enumerate(calls):
                    if worker_dispatch(call):
                        before_worker.append(index)
                        break
    rnd = lambda d: {k: round(v, 6) for k, v in sorted(d.items())}
    return {
        "price_date": PRICES["date"],
        "total_usd": round(total, 6),
        "calls": calls_n,
        "by_role": rnd(by_role),
        "by_model": rnd(by_model),
        "unknown_models": dict(sorted(unknown.items())),
        "milestones": sorted(milestones),
        "by_milestone": rnd(by_milestone),
        "orchestrator_cache_rebuilds": rebuilds,
        "orchestrator_calls_before_first_worker": {
            "runs": before_worker,
            "median": statistics.median(before_worker) if before_worker else None},
        "continuation_share": round(cont_cost / orch_cost, 6) if orch_cost else None,
    }


def render(report):
    lines = [f"Prices dated {report['price_date']}",
             f"Total: ${report['total_usd']:.6f} over {report['calls']} calls"]
    for title, key in (("By role", "by_role"), ("By model", "by_model"),
                       ("By milestone", "by_milestone")):
        lines.append(f"{title}:")
        lines += [f"  {name}: ${value:.6f}" for name, value in report[key].items()]
    lines.append("Milestones touched: " + (", ".join(report["milestones"]) or "none"))
    if report["unknown_models"]:
        lines.append("Unknown models (calls counted, not priced):")
        lines += [f"  {name}: {n} calls" for name, n in report["unknown_models"].items()]
    lines.append(f"Orchestrator cache rebuilds: {report['orchestrator_cache_rebuilds']}")
    before = report["orchestrator_calls_before_first_worker"]
    lines.append(f"Orchestrator calls before first worker: {before['runs']} (median {before['median']})")
    lines.append(f"Continuation share: {report['continuation_share']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", action="append", required=True)
    parser.add_argument("--since", required=True, type=date.fromisoformat)
    parser.add_argument("--until", required=True, type=date.fromisoformat)
    parser.add_argument("--root", default=str(Path.home() / ".claude/projects"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = build_report(Path(args.root), args.project, args.since, args.until)
    print(json.dumps(report, indent=2) if args.json else render(report))


if __name__ == "__main__":
    main()
