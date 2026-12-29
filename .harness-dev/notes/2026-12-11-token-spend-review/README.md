# Token spend review: where harness runs spend tokens (11 Dec 2026)

Owner request, 11 Dec 2026, after hitting the 4-hourly usage limit: "review runs of
this harness to see where in the harness the token spend is happening; produce a
review with recommendations to improve and potential risks of these changes."
Analysis only. No harness changes were made.

## Method

- Source: every Claude Code transcript (main sessions and `*/subagents/agent-*.jsonl`)
  modified in the 14 days to 11 Dec 2026, under `~/.claude/projects/`.
  3,566 FootballGame contexts, 2.75B raw tokens.
- Role comes from `agent-*.meta.json` `agentType`. Usage is deduplicated by
  assistant `message.id`.
- Cost proxy: API-equivalent USD at **assumed** prices of Opus 5/25, Sonnet 3/15,
  Haiku 1/5 USD per M tokens (input/output). Cache write is 1.25× input and cache
  read is 0.1× input. The subscription limit's exact weighting is unknown. With the
  older ratio (Opus 15/75, in `../../measure-context.py`), Opus's share is even larger.
- Re-run: `python3 scripts/scan.py 14` (writes `rows.json` next to the scripts),
  then the other scripts in `scripts/` (`agg.py`, `agg2.py`, `turns.py`, `tools.py`,
  `reads.py`, `main.py`, `clear.py`, `ms.py`, `retry.py`, `obash.py`). Run them from
  inside `scripts/`. Paths are hard-coded to FootballGame projects.

## Account-wide split (14 days)

| Project | Share |
|---|---|
| FootballGame (all worktrees) | 90.2% |
| harness-in-dev | 6.4% |
| CodingHarnessv2 | 2.5% |
| AgenticCodingHarness | 0.9% |

## FootballGame spend by role (≈ $2.6k API-equivalent)

| Role | Model | Share | Notes |
|---|---|---|---|
| orchestrator | opus | 37.5% | 509 runs. Median 21 turns (p90 30). Start context 33k, median peak 91k. |
| main: interactive (`/clear` then owner chat) | opus | ~21% | 127 sessions. Median peak 108k. The top 12 reach 210k–540k and together cost ≈ $230. |
| main: `/harness:implement` (loop-driven) | opus | ~7% | 303 sessions. Median 14 turns, peak 54k. Healthy. |
| worker | sonnet | 10.2% | 531 runs, median 13 turns |
| worker | opus | 9.4% | 175 runs, median 23 turns. Includes "attempt 4 (Top)" retries and some first-time Top routing. |
| reviewer | opus | 5.9% | 100 runs (the agent default is sonnet) |
| reviewer | sonnet | 1.5% | 176 runs |
| verifier | haiku | 3.6% | 893 runs, median 7 turns |
| worker | haiku | 1.2% | 324 runs |
| navigator / as-built | haiku | 0.9% / 0.8% | |

- Opus accounts for about 75% of spend.
- By token kind: cache read 42%, cache write 33%, output 25%, uncached input about 0%.
- Throughput: 195 milestones in 14 days. Median ≈ $7 of subagent spend per milestone.
- Daily spend rose from about $125/day (late Nov) to about $300/day (Dec), mainly
  because of throughput.

## Detailed findings

### Orchestrator (≈ $975)
- Cost split: cache write ≈ 38%, cache read ≈ 37%, output ≈ 25% (9.5M output
  tokens, ≈ 19k per run).
- 163 of 509 runs had a mid-run cache rebuild (a write of more than 30k tokens after
  turn 1 that was larger than the cache read). That is 19.7M of its 60M cache-write
  tokens. The runs had 262 gaps of more than 5 minutes between turns, which is
  consistent with the cache TTL expiring while waiting on background subagents.
  The cause is unconfirmed.
- 147 "implementation continuation" runs cost $228 (23% of orchestrator spend).
  Each restart re-pays setup and state reads.
- Median per run: 15 Bash calls, 4 Agent calls, 1 Read.
- Bash use is dominated by state reads: `sed` 1,215 calls (9.7M chars), `grep` 1,182,
  `python3` 1,194, harness scripts 1,187, `cat` 661.
- `agents/references/planning.md` was read 477 times (5.1M chars),
  `.harness/milestones.md` 105 times, and `fix-cycle.md` 142 times.
- Phase split: implementation $737, fix cycles $179, planning $48.

### Interactive main sessions
- First skill invoked, as a share of interactive spend: roast-requirements 36%,
  implement-loop 25%, implement 24%, combine-features 6%, design 3%.
- The expensive sessions chain several jobs in one context (roast, then implement,
  then loop, then design, then combine) and often resume after "Loop stopped".
- There were 316 image Reads (screenshots) in these sessions. Each one stays in
  context for the rest of the session.
- Artifact publishing in roast-requirements sessions adds heavy tool output.

### Workers / reviewer
- 105 retry-labelled worker runs cost $85 (3.3% of all spend). Fix-cycle workers
  (157 runs) cost $77.
- 85 reviewer runs were cycle 2 or later, costing $46.

### Prompt size (for scale)
- `agents/orchestrator.md` is 37.9k chars (about 9.5k tokens) and
  `skills/implement/SKILL.md` is 27.7k chars.
- Cutting 1k tokens from the orchestrator's start context saves only about
  1k × 21 turns × 509 runs ≈ 10.7M Opus cache-read tokens per 14 days, about $5.
  Prompt trimming is therefore a minor lever.

## Recommendations (largest saving first) and risks

1. **Pace the loop.** Add a pause between milestones or a cap per window in
   `implement-loop`.
   - Saving: as chosen, and certain.
   - Risk: none to quality. Delivery is slower.
2. **Context hygiene for interactive sessions.** Use `/clear` after each job and
   always before resuming after "Loop stopped". `.harness/` state is sufficient to
   resume. Consider a statusline or hook warning at about 150k.
   - Saving: about 10% of total.
   - Risk: occasionally re-explaining context.
3. **Orchestrator on Sonnet** (`agents/orchestrator.md` `model: opus`).
   - Saving: about 15–30% of total, depending on the true price ratio.
   - Risk: this is the highest-risk change. The orchestrator is the gate against
     trusting worker claims. Weaker routing or verification would cause more fix
     cycles and retries, which would offset the saving. Trial it on about 10
     milestones and compare the reviewer cycle ≥ 2 rate, the retry rate, and
     $/milestone.
4. **Avoid cache expiry while waiting on subagents.** Check whether a longer cache
   TTL applies to subagent contexts. Otherwise, batch waits so the orchestrator
   collects several workers per wake-up.
   - Saving: up to about 5% (≈ $120/14 days).
   - Risk: low. The cause is not yet confirmed.
5. **Fewer orchestrator turns and less output.** Merge the state checks into one
   script call per step, keep task packets and progress records terse, and size
   milestones to finish without a continuation.
   - Saving: about 5–10%.
   - Risk: packets that are too terse lead to worker misunderstanding and more
     retries.
6. **Review worker routing to Top/Opus.** Look at first-time Top routing and the
   escalate-on-attempt-4 ladder.
   - Saving: about 3–5%.
   - Risk: more first-pass failures.

Not recommended:
- Prompt trimming (see above).
- Downgrading the reviewer (7%, and it is the independent safety net).
- Changing the Haiku helpers (about 5% combined).

Estimate: items 2–5 together could plausibly reduce spend by 30–45% without
reducing throughput.

## Follow-ups (not started)
- Confirm the cache-rebuild cause (TTL versus context change) on a few orchestrator
  transcripts.
- After any change, re-run `scripts/` over the same window length and compare
  shares and $/milestone.

## Follow-up research (11 Dec 2026)

A deeper look at solutions is in
[`reports/Harness token spend solutions.md`](reports/Harness%20token%20spend%20solutions.md),
built from the four notes in `research_notes/Harness token spend solutions/`
(platform settings, transcript evidence, harness design audit, external practice).
Scripts behind the transcript evidence and the design audit are in
`scripts/transcript-evidence/`. Headline corrections to this README: the cache
rebuilds are confirmed as 5-minute subagent cache expiry while the orchestrator
blocks on foreground workers/verifiers, and the assumed prices above predate the
5.5 models.
