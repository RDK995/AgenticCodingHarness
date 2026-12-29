# Transcript evidence: cache rebuilds, idle gaps, continuations and output mix (FootballGame, 14 days to 11 Dec 2026)

Method, which applies to every section below. All Claude Code transcripts under `~/.claude/projects/-Users-ryankenny-Projects-FootballGame*` were read. That means main sessions (`*.jsonl`) and orchestrator subagents (`*/subagents/agent-*.jsonl` whose `agent-*.meta.json` has `agentType` = `harness:orchestrator`), limited to files modified in the 14 days before 11 Dec 2026 15:17.

- This gave 525 orchestrator runs (11,289 API calls) and 451 main sessions (9,808 API calls). The README counts 509 runs because its scan ran about 8 hours earlier, so its window is slightly different.
- Usage was deduplicated by `message.id`.
- The "gap" before a call is the time between the end of the previous response and the next `api-request` timestamp.
- Prices follow the README's assumptions: Opus input $5/M, a 5-minute cache write at 1.25× input, a 1-hour write at 2×, and a read at 0.1×.
- Scripts (run from inside that folder; the large `calls.json` data file is not committed — `extract.py` regenerates it), all under `../../scripts/transcript-evidence/`:
  - `extract.py` writes one record per API call to `calls.json`.
  - `rebuild.py` covers question 1. Run it as `python3 rebuild.py` for the orchestrator and `python3 rebuild.py main` for main sessions.
  - `gaps2.py` covers question 2.
  - `main_cost.py` covers questions 3 and 4.
  - `ends.py` covers question 5.
  - `outp.py` covers question 6.

The transcripts carry more detail than the README used:

- each `assistant` entry has `promptCacheRequested` and `usage.cache_creation.ephemeral_5m_input_tokens / ephemeral_1h_input_tokens`;
- `usage.output_tokens_details.thinking_tokens` gives the thinking tokens;
- main sessions have `message.diagnostics.cache_miss_reason`;
- each `api-request` entry has a `shapeHash` (the system prompt and tool shape), the model, and `cacheControl` with its TTL.

## 1. Why does the orchestrator rebuild its cache mid-run? (TTL expiry vs. context change; 5m vs. 1h writes)

### Takeaway
Every mid-run rebuild in the orchestrator came right after a pause of 5 to 60 minutes. Nothing about the context changed, so the cause is the cache expiring.

- All 254 rebuilds (19.9M of the orchestrator's 61.6M cache-write tokens, in 164 runs) followed such a pause.
- In none of them did the system prompt or tool shape change, the model change, or the context get compacted.
- Every orchestrator (subagent) cache write was a **5-minute** write. Every main-session cache write was a **1-hour** write.

### Cited Findings
- 254 rebuild events in 164 of 525 orchestrator runs (a write of more than 30k tokens after call 1 that was larger than the cache read), totalling 19.9M of 61.6M cache-write tokens — [rebuild.py output](../../scripts/transcript-evidence/rebuild.py)
- Gap before each rebuild:
  - 0 were under 1 minute.
  - 1 was 1–5 minutes, at 295 s. The gap is measured from the end of the previous response, so this one is effectively at the TTL.
  - 253 were 5–60 minutes, accounting for 19.8M tokens.
  - 0 were over 60 minutes.
  - Quantiles: min 295 s, p10 332 s, p25 381 s, median 551 s, p75 874 s, p90 1,465 s, max 3,037 s.

  — [rebuild.py](../../scripts/transcript-evidence/rebuild.py)
- Across the 254 rebuilds there were 0 `shapeHash` changes (system and tool shape) between the previous request and the rebuild request, 0 model changes (all Opus→Opus), and 0 compaction records. — same script
- Of 258 orchestrator gaps of 5 minutes or more, 253 were followed by a rebuild. The 5 where the cache survived were all 300–307 s (for example 307 s: write 2,286, read 44,858). That fits a 5-minute TTL that is refreshed on each use. — same script
- Orchestrator TTL:
  - `promptCacheRequested` = `"5m"` on 11,287 of 11,289 calls.
  - `api-request.cacheControl` is `{"type":"ephemeral"}` with no `ttl`.
  - The split is `ephemeral_5m` = 61.6M and `ephemeral_1h` = 0.

  — [rebuild.py](../../scripts/transcript-evidence/rebuild.py); a sample raw record is in `~/.claude/projects/-Users-ryankenny-Projects-FootballGame-hotfix/474a4d60-ade2-4859-9854-86895097ac16/subagents/agent-ab0efeadcada398a1.jsonl`, line 17, `"promptCacheRequested": "5m"`.
- Main-session TTL:
  - `promptCacheRequested` = `"1h"` on 9,804 of 9,808 calls.
  - `cacheControl` ttl is `1h` on all three breakpoints.
  - The split is `ephemeral_1h` = 26.8M and `ephemeral_5m` = 0.

  — [rebuild.py main](../../scripts/transcript-evidence/rebuild.py)
- Main sessions had only 32 rebuilds. 31 followed gaps of more than 60 minutes (median 1.7 h), and their `diagnostics.cache_miss_reason` was `previous_message_not_found` in all 32 of the ≥60m cases. The few rebuilds with no gap were reported as `model_changed` (1), `messages_changed` (1) and `unavailable` (2). — [main_cost.py](../../scripts/transcript-evidence/main_cost.py)
- Worked example, `~/.claude/projects/-Users-ryankenny-Projects-FootballGame-features-lineup-show/6c8d85ad-71c8-4133-b3e5-e12ee095c20c/subagents/agent-a001d2be7b71786d2.jsonl` (M209c implementation phase):

  | Call | Time | What happened | Cache write | Cache read |
  |---|---|---|---|---|
  | 11 | 17:05:18 | Launches 2 parallel foreground `harness:worker` Agents; last hand-back arrives 17:12:33 (about 7.2 min) | | |
  | 12 | 17:12:42 | Cache rebuilt | 94,906 | 20,610 (the shared system prefix only) |
  | 12 | 17:13:00 | Launches 2 verifiers; the second hands back at 17:40:19 (about 27 min) | | |
  | 13 | 17:40:27 | Cache rebuilt | 125,409 | 0 |
  | 14 | 17:42:47 | After a 2-minute worker | 5,758 | 125,409 |

  All of these writes are `ephemeral_5m`. — raw transcript, verified by hand.
- Other large examples, from `gaps2.py`:

  | Transcript | Run | Call | Gap | Cache write | Previous tool |
  |---|---|---|---|---|---|
  | `~/.claude/projects/-Users-ryankenny-Projects-FootballGame/5e47fd63-76ae-4e7f-94e3-1fd63bec3a18/subagents/agent-ab80bf601f4e1b2f0.jsonl` | M172 fix cycle 1 | 16 of 23 | 503 s | 124,048 | Agent "Verify M172 F2b" |
  | `~/.claude/projects/-Users-ryankenny-Projects-FootballGame-features-shootout-closeup/d7e56acf-7850-409e-8ede-08abfeea61e4/subagents/agent-a9f6a949cc0ae1ebd.jsonl` | M234b | 19 of 29 | 301 s | 119,581 | worker Agent |
  | `~/.claude/projects/-Users-ryankenny-Projects-FootballGame/01977768-0b08-4df6-870b-7c914e304b0a/subagents/agent-a96cf13355e6247be.jsonl` | M208d | 26 of 34 | 539 s | 122,111 | end_turn while waiting on a background agent |

### Inferences
- The cause is now confirmed. Orchestrator subagents are cached with Claude Code's 5-minute TTL, while main sessions get the 1-hour TTL, and the orchestrator often blocks for more than 5 minutes. No context-change mechanism (system or tool change, model switch, compaction) played any part.
- The TTL is chosen by Claude Code per context type: `promptCacheRequested` is 1h for main and 5m for subagents. It is not chosen by the harness prompts.

### Gaps
- I found no local evidence of a setting that lets a plugin or subagent definition ask for a 1-hour TTL for subagents. The transcripts only show what was requested. Whether this can be configured needs checking against the Claude Code documentation or source.

## 2. What was the orchestrator doing during the gaps?

### Takeaway
It was almost always blocked on its own subagents:

- 216 of 254 rebuilds followed a foreground `Agent` call (160 worker, 54 verifier, 3 navigator).
- 32 followed an `end_turn` where the orchestrator said it was waiting for a background agent's completion notice.
- Only about 3 followed a long Bash command.

Workers go past 5 minutes 19% of the time, and verifiers 6%.

### Cited Findings
- What came just before each rebuild:

  | Preceding event | Rebuilds | Cache-write tokens |
  |---|---|---|
  | `harness:worker` Agent | 160 | 12.2M |
  | `harness:verifier` Agent | 54 | 4.5M |
  | No tool call (end_turn) | 32 | 2.5M |
  | navigator Agent | 3 | 0.2M |
  | Bash | 3 | 0.2M |
  | SubagentHandback | 1 | 0.1M |
  | Explore | 1 | 0.1M |

  — [gaps2.py](../../scripts/transcript-evidence/gaps2.py)
- Agent calls from the orchestrator: 1,901 were foreground and 29 background (`run_in_background: true`).

  | Wait on | Calls | Median | p75 | p90 | Waits of 5 min or more |
  |---|---|---|---|---|---|
  | Single worker | 746 | 88 s | 235 s | 544 s | 142 (19%) |
  | Single verifier | 721 | 50 s | 109 s | 220 s | 44 (6%) |
  | Navigator | 236 | 36 s | | | 1% |
  | 2 workers in parallel | 99 | | | | 17% |
  | 2 verifiers in parallel | 68 | | | | 10% |

  When workers run in parallel, the orchestrator waits for the slowest one. — same script
- The 32 "no tool" cases all ended with `stop_reason=end_turn` and wait text such as "The C1 correction worker (Mid tier) is running. I'll wait for its completion notice" or "The balance run is at squad 7 of 80 … I'll wait for the backg[round task]". Each was resumed by a `[SYSTEM NOTIFICATION …]` or an `<agent-message …>[Subagent hand-back]` user record 5–14 minutes later. Example: `…/01977768-…/subagents/agent-a96cf13355e6247be.jsonl`, call 26. — same script
- Bash waits: 7,974 Bash-bearing calls. Of these, 75 waited 2 minutes or more and 23 waited 5 minutes or more. The longest Bash-tagged waits (for example 2,532 s on `cat >> .harness/tasks/M168b-T3.md`) are calls where a Bash heredoc and an Agent launch were in the same message. Only about 3 rebuilds are attributable to Bash itself, including `caffeinate -w <pid>; tail …`, which waits on a background process. — same script
- Hook and attachment records seen before rebuilds (`hook_success` 23, `deferred_tools_record` 19, `skill_listing` 3) did not change `shapeHash`, so they are not the cause. — [rebuild.py](../../scripts/transcript-evidence/rebuild.py)

### Inferences
- The expensive pattern is "write a large context, then block on a worker that takes 5–30 minutes". Rebuilds cluster late in runs, when the context is large; the biggest are 100–125k.
- Turning parallel workers into one wake-up does not help with a 5-minute TTL. The wait is set by the slowest worker, and nearly every wait over 5 minutes already costs a full rebuild.

### Gaps
- Worker-side reasons for runs over 5 minutes (test-suite length, Playwright, retries) were not analysed here.

## 3. Main interactive sessions: how much cache-write spend follows gaps over 5 minutes and over 1 hour?

### Takeaway
Very little.

- Main sessions already use the 1-hour TTL, so of 645 gaps of 5–60 minutes, the cache survived in all but one. Only 4% of main cache-write spend ($11) follows those gaps, and that is new content rather than a rebuild.
- Gaps over 1 hour (the owner away) cause 8% ($21).
- 35% of main cache-write spend ($94) is the first call of each session.

### Cited Findings
- 451 main sessions: 26.8M cache-write tokens, $268 at the 1-hour price (2× input).

  | Calls after a gap of | Calls | Cache write | Cost | Share |
  |---|---|---|---|---|
  | First call of the session | 449 | 9.4M | $94 | 35% |
  | Under 5 min | 8,681 | 14.2M | $142 | 53% |
  | 5–60 min | 646 | 1.1M | $11 | 4% |
  | 60 min or more | 32 | 2.1M | $21 | 8% |

  — [main_cost.py](../../scripts/transcript-evidence/main_cost.py)
- By how the session started: /clear then interactive, $120 of cache writes, of which $17 came after gaps of 60 minutes or more. `/harness:implement`, $103, of which $3 came after such gaps. — same script
- The largest rebuilds after an idle period, each in `~/.claude/projects/-Users-ryankenny-Projects-FootballGame/`:

  | Session file | Call | Gap | Cache write | Cache read |
  |---|---|---|---|---|
  | `b1863f65-1631-496c-877a-2d57e82cf387.jsonl` | 89 | 1.2 h | 153k | 28k |
  | `01977768-0b08-4df6-870b-7c914e304b0a.jsonl` | 62 | 2.6 h | 133k | 20k |
  | `f4e12182-3757-4253-857d-4d3c68b93ec5.jsonl` | 76 | 2.0 h | 130k | 28k |
  | `8bfab662-1858-4dc5-9723-a52c5bde26c6.jsonl` | 86 | 2.8 h | 113k | 28k |

  — same script

### Inferences
- In main sessions, idle gaps are a small cost. The main-session lever is context size (the README's /clear recommendation), not the TTL.
- The README's cost proxy prices all cache writes at 1.25×. Main-session writes are actually 1-hour writes at 2×, so main-session cache-write cost is understated by about $100 over the 14 days (26.8M × 0.75 × $5).

### Gaps
- I did not cleanly separate sessions where the owner chatted from sessions driven by the loop. The split by how the session started is heuristic: it uses the first `<command-name>`.

## 4. How much would a 1-hour TTL have saved on the orchestrator's waits?

### Takeaway
Applied to every orchestrator write, a 1-hour TTL would have cost about $50 **more**, not less: $812 against $762 of cache spend in 14 days. Rebuilds cost $124, but the 2× premium on the other 41.7M write tokens is larger than that. Only a selective use pays: 1-hour caching only around calls that launch long workers or verifiers. Its best case is a saving of about $110, or roughly $60 net of a premium of about $50.

### Cited Findings
- Orchestrator cache spend now (writes at 1.25× and reads at 0.1×, Opus): $762.
- With every write at 1 hour (2×), and each rebuild's earlier context read instead of re-written: $812, which is +$50. — [main_cost.py](../../scripts/transcript-evidence/main_cost.py)
- Rebuild writes after 5–60 minute gaps cost $124. Of their 19.9M tokens, 19.1M re-wrote context that already existed and 0.8M was genuinely new. Upper bound if that 19.1M had been read instead of written: a saving of $110, which is about 4% of the README's $2.6k total. — same script
- Calls that launch a foreground worker or verifier: 1,684. The 1-hour premium on those calls' own writes would be about $50. — scratchpad inline calculation (see `main_cost.py` and the `gaps2.py` method)
- For comparison, main sessions pay about $101 of 1-hour premium and avoid re-writing 45.8M tokens across 645 survived gaps of 5–60 minutes. At a 5-minute TTL that would be +$286 of writes against $23 of reads, so the 1-hour TTL is clearly net-positive there. — same script

### Inferences
- A blanket 1-hour TTL for subagents is not worth it for this workload. Most orchestrator calls are seconds apart and reuse the cache anyway.
- Two things would work for the orchestrator:
  - 1-hour caching only on the call that starts a long wait, saving roughly $60 net in 14 days if prompt caching lets the rest of the context stay cached for 1 hour while only the newest part is charged at the premium;
  - not blocking a large orchestrator context on long workers at all (smaller orchestrator context at wait time, or moving the wait into the 1-hour-cached main session).
- Either way the ceiling is about $110 per 14 days, about 4% of spend, which matches the README's "up to ~5%".

### Gaps
- It is unverified whether a 1-hour cache mark on only the newest message keeps the earlier, 5-minute-cached part of the context alive for an hour (the prompt-caching rules on ordering and refresh between TTLs). If it does not, the selective option costs far more: re-writing the whole context at 2× on 1,684 calls, about 137.6M tokens.
- Whether Claude Code can be set to request a 1-hour TTL for subagents is unknown (see section 1).

## 5. Why did the first run end before an "implementation continuation" run?

### Takeaway
Of the 148 orchestrator runs that were followed by a continuation:

- 106 (72%) handed off on purpose with `CONTINUE`, at a median of 22 API calls. This is the rule "Count your turns. At 20, stop … and hand off" (`agents/orchestrator.md` §"Hand off before you fill your context").
- 32 (22%) were cut off by `maxTurns: 30` in the middle of a tool call.
- 7 (5%) ended with `end_turn` while saying they were "waiting" for a background agent, which ended the subagent early.
- 3 ended `BLOCKED` or `STOPPED`.

No run ended on an API error.

### Cited Findings
- How the 148 runs before a continuation ended:

  | Ending | Runs | Median API calls |
  |---|---|---|
  | `CONTINUE` | 106 | 22 |
  | Last message is a tool call (`stop_reason=tool_use`, maxTurns) | 32 | 30 |
  | `end_turn` without a status | 7 | 18 |
  | `BLOCKED` | 2 | |
  | `STOPPED` | 1 | |

  The call-count distribution peaks at exactly 30 calls (35 runs). — [ends.py](../../scripts/transcript-evidence/ends.py)
- Across all 525 runs:

  | Ending | Runs |
  |---|---|
  | REVIEW | 276 |
  | CONTINUE | 116 |
  | Cut off in the middle of a tool call | 56 |
  | BLOCKED | 23 |
  | SPLIT | 14 |
  | `end_turn`, `tool_use` or `stop_sequence` with no status keyword | 35 |
  | DONE | 3 |
  | STOPPED | 2 |

  The last tool of the cut-off runs was Bash in 37, Agent in 16, Read in 2 and Write in 1. — same script
- 163 orchestrator runs carry a continuation-style label (continuation, continue or resume). — same script
- The design is in `skills/implement/SKILL.md`, lines 117–129: "IF CONTINUE … handed off at its context ceiling … Invoke a FRESH harness:orchestrator … Cap this at 4 continuations per phase". The rule changed from "context feels full" (145k–210k) to "hands off at 20 turns". `agents/orchestrator.md` line 4 is `maxTurns: 30` and line 661 is "Count your turns. At 20, stop taking on new work and hand off." — [SKILL.md](file:///Users/ryankenny/Tools/harness-in-dev/skills/implement/SKILL.md), [orchestrator.md](file:///Users/ryankenny/Tools/harness-in-dev/agents/orchestrator.md)
- Examples:

  | Transcript | Calls | Ending | Peak context | Next run |
  |---|---|---|---|---|
  | `~/.claude/projects/-Users-ryankenny-Projects-FootballGame-hotfix/3e82d486-ce40-4a3c-a776-6e245ab4ca5a/subagents/agent-a5f1fe6e54e98d6e9.jsonl` | 30 | cut off mid-tool | 122k | "M203 implementation continuation 1" |
  | `~/.claude/projects/-Users-ryankenny-Projects-FootballGame-features-press-conferences/ae5dfa8e-76db-4df1-b8bf-7e3d89890b7c/subagents/agent-ac3f7d619682646e7.jsonl` | 20 | CONTINUE | 108k | |
  | `~/.claude/projects/-Users-ryankenny-Projects-FootballGame/c2c7174e-1543-46ee-86b7-16ec6aff5ba8/subagents/agent-ae203fb3f06d242f6.jsonl` | 22 | end_turn: "The verifier is still running. I'll wait for its report before committing anything." | | "M175 fix cycle 1 resume" |

  — [ends_ex.json](../../scripts/transcript-evidence/ends_ex.json)

### Inferences
- Continuations are mostly by design: the 20-turn self-handoff. The README's $228 "continuation" cost is the deliberate price of keeping each context small, not a failure.
- About 26% of the runs before a continuation ended badly:
  - 22% overran the soft 20-turn rule and hit the hard 30 limit while working;
  - 5% ended their own turn while waiting on a background agent. In a subagent that ends the run, as one orchestrator noted: "I have to end this turn to wait for it, because the tool that would let me block on it isn't available here".

  Both waste the context they had built and force the next run to rebuild state.

### Gaps
- "Turns" for `maxTurns` were approximated by API-call count. A few runs exceed 30 calls (up to 36), so the two counts are not identical.
- Whether a run cut off at maxTurns left `milestones.md` consistent was not checked.

## 6. What does the orchestrator's output consist of?

### Takeaway
Of 9.80M orchestrator output tokens, 23% (2.22M) is thinking and about 5% is visible prose. The rest is tool-call input:

- file writes (Bash heredocs 29%, Write 10%);
- other Bash (18%);
- Agent prompts / task packets (13%).

Task packets written to `.harness/tasks/` are the biggest single item: about 52% of the characters in file-write payloads.

### Cited Findings
- `output_tokens_details.thinking_tokens` is present on 11,285 of 11,289 calls. Thinking is 2.22M of 9.80M output tokens (23%). The median output per run is 18.4k tokens. — [outp.py](../../scripts/transcript-evidence/outp.py)
- Non-thinking output, split across content blocks in proportion to their characters:

  | Content | Tokens (approx.) | Share of output | Characters |
  |---|---|---|---|
  | Bash heredoc / file writes | 2.79M | 29% | 6.2M |
  | Other Bash | 1.73M | 18% | 2.9M |
  | Agent prompts | 1.26M | 13% | 2.6M, about 1.35k per call over 1,930 calls |
  | Write payloads | 0.96M | 10% | 2.3M |
  | Visible text | 0.51M | 5% | 1.3M |
  | SubagentHandback | 0.20M | 2% | |
  | Edit | 0.04M | <1% | |

  — same script
- Where the file-write payloads (Bash heredoc plus Write) went, by characters:

  | Target | Characters | Share | Calls |
  |---|---|---|---|
  | Bash heredoc to `.harness/tasks/` | 2.37M | 28% | 423 |
  | Write to `.harness/tasks/` | 2.09M | 24% | 360 |
  | Commands referencing `.harness/state.json` | 1.72M | 20% | 687 |
  | Heredocs to `.harness/milestones.md` | 1.27M | 15% | 478 |

  — scratchpad inline analysis (same method as `outp.py`)
- Largest single outputs:
  - 18.7k tokens: a 31k-char heredoc in `~/.claude/projects/-Users-ryankenny-Projects-FootballGame/8237179b-c325-4c2d-96c7-2c41ec32cc1c/subagents/agent-a76e3081d7934c86c.jsonl`, call 16.
  - 15.5k tokens: a 39k-char Write in `…/74a1fc28-7af1-4e16-9155-21d9e9ed9758/subagents/agent-ae6e0f053b54e3e1f.jsonl`, call 17.

  — same script
- For comparison, main sessions: 5.41M output tokens, of which 19% is thinking, 11% visible text and 11% Agent prompts. — same script

### Inferences
- Writing task packets (to `.harness/tasks/`, then a pointer or summary in the Agent prompt) and records to `milestones.md` / `state.json` makes up most of orchestrator output. Visible prose and thinking are minor levers.
- Packet length is where output can be cut, but terse packets risk worker misunderstanding (README item 5).
- The Agent prompt and the packet file may duplicate each other. That was not checked.

### Gaps
- The split is approximate. Non-thinking output averages only 2.1 characters per token, against the usual 3–4, so about 40% of non-thinking tokens are not explained by visible characters. Those tokens may be tool-call framing or under-reported thinking, and they have been spread across blocks in proportion to size.
- `thinking_tokens` is self-reported by the API and the thinking text is omitted (`display: omitted`), so it could not be checked independently.
