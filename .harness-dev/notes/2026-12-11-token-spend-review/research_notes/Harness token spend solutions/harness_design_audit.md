# Harness design audit: changes to the harness's own files that cut token spend

Scope: the harness's prompts, skills, scripts and hooks at
`/Users/ryankenny/Tools/harness-in-dev` (branch `m17-design-phone-jump-bar`, HEAD `cc737a5`),
checked against the FootballGame transcripts from the 14 days to 11 Dec 2026. Analysis
only. No harness files were changed.

**Method and source conventions.**
- File citations are `path:line` links into the harness repository.
- "Transcript scan" means a fresh read-only scan done for this audit. It covered
  **525 `harness:orchestrator` subagent transcripts**: every
  `~/.claude/projects/-Users-ryankenny-Projects-FootballGame*/*/subagents/agent-*.jsonl`
  whose `.meta.json` `agentType` is `harness:orchestrator`, modified in the 14 days to
  11 Dec 2026. Tool calls were deduplicated by `tool_use.id`, and usage by assistant
  `message.id`. The same filter in the README found 509 runs; the small difference
  comes from the scan date and the mtime cut.
- The scan scripts are `orch.py` (writes `orch.json`, not committed) and `a1.py`–`a9.py`
  in `../../scripts/transcript-evidence/`. Run them from inside that folder.
- Prices follow the README's assumption: Opus input $5/M, so cache read $0.50/M,
  cache write $6.25/M, output $25/M. Characters are turned into tokens at about 4
  chars per token.

---

## 1. Why are `planning.md` and `fix-cycle.md` read so often (477 / 142 times)?

### Takeaway
They are read **once per orchestrator run**, not re-read again and again within a run.
The count is high because there are many runs. Continuations make it worse: they re-read
`planning.md` even though nothing they do needs it. About three-quarters of
`planning.md` is milestone-generation material that an implementation phase never uses,
and the size/shape check in it is already repeated in `orchestrator.md`. Splitting it is
safe, but the saving is small (about $10–20 per 14 days). Its real value is one fewer
turn and less context in every run.

### Cited Findings
- The routing table tells **every** implementation phase (`TODO or IN_PROGRESS`) to read
  `references/planning.md`, and every fix cycle to read `references/fix-cycle.md`. It
  says "Read the one reference your phase names" — [orchestrator.md:28-45](agents/orchestrator.md).
  Continuation runs are `IN_PROGRESS`, so they also get sent to `planning.md`.
- `planning.md` is 238 lines / 11,714 chars (about 2.9k tokens). Lines 50-238
  (generation, "Adding a batch", criteria checks, full-suite question, slicing, design
  criterion, "How big is a milestone") cover milestone *generation*. Lines 1-48 are the
  only part written for every implementation phase: reconnaissance, plus seeding
  guard-tests and page-tests — [planning.md:1-48, 50-238](agents/references/planning.md).
- The size/shape/complexity check that implementation phases run is already in full in
  `orchestrator.md` ("When you pick up a milestone: check its size and shape", with the
  six named signals) — [orchestrator.md:119-164](agents/orchestrator.md). Its
  counterpart is [planning.md:206-234](agents/references/planning.md).
- The size check applies only to a milestone that has not started (`Status: TODO`, with
  no `Baseline`) — [orchestrator.md:125-130](agents/orchestrator.md). A continuation
  therefore never needs it.
- Transcript scan, reads by run kind, classified from the agent `description`:
  - Implementation runs (216): 203 read `planning.md`. 12 runs show it twice, and
    sampling shows most of those second "reads" are `wc`/`grep` commands that only
    name the path, not real re-reads.
  - Continuation runs (about 149–200, depending on classifier): 55 read `planning.md`
    and 32 read `fix-cycle.md`.
  - Fix runs (70): 68 read `fix-cycle.md`, none more than once.
  - Generation/planning runs: 34.
- Some of the README's 477 count comes from other checkouts. The scan saw reads of
  `/Users/ryankenny/Tools/AgenticCodingHarness/agents/references/planning.md`, a
  different plugin copy.
- `fix-cycle.md` is 137 lines / 7,520 chars. Lines 80-88 are history ("The harness used
  to snapshot the tree twice… That mechanism is gone") and are not needed to act —
  [fix-cycle.md:80-88](agents/references/fix-cycle.md).
- Side observation: the two reference files appear as registered agent types
  (`harness:references:planning`, `harness:references:fix-cycle`) in the session agent
  list. The plugin is loading `agents/references/*.md` as agents.

### Inferences
- **Option 1a: split `planning.md`.**
  - Mechanism: move lines 1-48 (recon, plus guard-test and page-test seeding) into a
    short `references/implementation.md`. Leave the rest as `references/generation.md`.
    Drop the copy of the size rules, because `orchestrator.md:119-164` already holds
    them. Change the table at `orchestrator.md:28-35` so that:
    - a first implementation phase reads `implementation.md`;
    - an `IN_PROGRESS` continuation with a `Baseline` reads nothing.
  - Saving: about 2.2–2.9k tokens are no longer written to cache, or carried for the
    remaining ~18 turns, in roughly 260 runs.
    - Cache reads: ≈ 260 × 2.5k × 18 ≈ 12M tokens ≈ $6.
    - Cache writes: ≈ 260 × 2.5k ≈ 0.65M tokens ≈ $4.
    - One Read turn saved per continuation (55 runs).
    - Total ≈ $10–15 per 14 days, under 1% of FootballGame spend. That agrees with the
      README's view that prompt trimming is a minor lever.
  - Quality risk: low. The one real risk is a first phase on a brand-new project
    missing the guard-test and page-test seeding, so keep those in the implementation
    file.
  - Measure: per-run reads of each reference file (target: continuation runs read 0)
    and orchestrator turn-1 to turn-3 context size.
- **Option 1b: stop `agents/references/` loading as agent types.** One way is to move
  the files out of `agents/`, for example to `references/` at the plugin root. This is
  a correctness fix more than a token fix, though it does remove two entries from
  every session's agent list.
- Inlining `planning.md` into `orchestrator.md` is not recommended. Fix cycles would
  then carry it too, about 70–100 runs.

### Gaps
- Exact per-checkout attribution of the README's 477 count was not reconciled.
- Whether the plugin loader really treats `agents/references/*.md` as agents was
  inferred from the agent-type list in this session. It was not traced in loader code.

---

## 2. Orchestrator state reads: could one script return a compact state summary?

### Takeaway
Yes. This is the biggest *structural* lever inside the orchestrator. An implementation
run spends a median of **15 tool calls before it dispatches its first worker**.
Continuations spend 5.5, and fix cycles 13. Most of those calls are hand-written
`sed`/`grep`/`python3` probes of `.harness/state.json` and `milestones.md`. In
FootballGame `state.json` is **4.3 MB** and never archived, and `requirements.md` is
561 KB, so each probe is guesswork.

A `scripts/phase-brief.py` (read) plus a `scripts/state.py` (write/record) would replace
that setup with one or two calls. That gives roughly 10 more of the 20-turn budget to
real work, which means fewer continuations (see Q3).

### Cited Findings
- Transcript scan, Bash calls in the 525 orchestrator runs, grouped by command text:

  | Group | Calls | Result chars |
  |---|---|---|
  | `sed`/`grep`/`cat`/`awk` on `.harness/state.json` or `milestones.md` | 1,962 | 9.62M |
  | Other `.harness/` reads (tasks, evidence logs, reviews) | 1,926 | 6.52M |
  | `python3` one-liners on state/milestones | 1,723 | 4.95M |
  | `check-state.py` | 907 | 0.86M |
  | `git` | 295 | 0.63M |
  | `ps` | 154 | 0.45M |

- Transcript scan, output side. The orchestrator wrote 14.76M chars of tool-call
  input, about 3.7M Opus output tokens:
  - Bash state reads: 3,642 calls, 5.07M chars, mean 1,391 chars per command.
  - `python3` state edits: 1,812 calls, 2.08M chars.
  - Task-packet `Write`s: 381 calls, 2.35M chars.
  - `git commit`s: 1,124 calls, 1.51M chars.
- Sampled `python3` commands show the orchestrator **rediscovering the schema in each
  run**. Examples:
  - `print(list(d.keys()))`
  - `ms=d['milestones'] if isinstance(d.get('milestones'),list) else None`
  - `print(json.dumps({k:m[k] for k in ('baseline','tasks','validation','status')},indent=1)[:3500])`
  - full read-modify-write of `state.json` through `python3 - <<'EOF' … m['status']='REVIEW' …`
- Setup before the first worker dispatch (transcript scan):

  | Run kind | Median calls | p90 | Runs |
  |---|---|---|---|
  | Implementation | 15 | 20 | 219 |
  | Fix | 13 | 18 | 86 |
  | Continuation | 5.5 | 12 | 124 |

  A typical implementation-run opening is `Read(planning.md)`, then
  `ToolSearch(select:TaskOutput)`, then about 9 `Bash` probes, then a `Read`.
- FootballGame `.harness/` sizes:
  - `state.json` 4,340,424 bytes. Its milestones are a **dict** of 385 records, each a
    median of 8.1k chars (max 31.6k), with keys `outcome, status, owns_requirements,
    architecture, complexity_signals, review_cycles, review_override, baseline,
    as_built, criteria, tasks, reviews, findings, validation, follow_ups`.
  - `milestones.md` 75,962 bytes.
  - `requirements.md` 561,510 bytes.
  - `tasks/` 1,660 files.
  - Source: `ls -la ~/Projects/FootballGame/.harness/` and a `python3` inspection.
- `archive-milestones.py` archives `milestones.md` sections only. It never touches
  `state.json` — [scripts/archive-milestones.py](scripts/archive-milestones.py) (grep:
  no `state.json` reference); see also [orchestrator.md:68-75](agents/orchestrator.md).
- The orchestrator is told to update `state.json` and `milestones.md` "together" and to
  run `check-state.py` before returning — [orchestrator.md:689-696](agents/orchestrator.md).
- It is also told to delegate "where is it" questions to the navigator, and to ask the
  navigator at phase open for: state line count, baseline git facts, the milestone's
  line range, and the requirement ranges — [orchestrator.md:229-263](agents/orchestrator.md).
  Transcript scan: only **246 navigator calls in 525 runs** (median 36 s). The
  orchestrator mostly does the lookups itself with Bash, against the instruction.
- Existing scripts that could be extended:
  - `check-state.py` (252 lines; `load`, `markdown_statuses`, `validate`) —
    [scripts/check-state.py:24-55,223-229](scripts/check-state.py).
  - `implement-loop.py` already parses milestone sections, criteria, tiers and
    rewordings (`milestone_section`, `subsection`, `milestone_record`,
    `state_criteria`, `markdown_criteria`) —
    [scripts/implement-loop.py:397-500](scripts/implement-loop.py).
  - `requirements_doc.py` / `requirements_ids.py` parse requirement ids.
  - `milestone-branch.py` opens the branch.

### Inferences
- **Option 2a: `scripts/phase-brief.py <milestone-id>`, read-only, deterministic.**
  - Mechanism: one call prints a compact brief, within a fixed size cap of a few k
    chars:
    1. phase, derived from status, review cycles and report path;
    2. the milestone's `milestones.md` section, verbatim;
    3. the state record without its bulky `findings` and `reviews` history (the last
       review entry only);
    4. the **text of each owned requirement**, cut from `requirements.md` by id;
    5. the baseline: branch, `HEAD`, `git status --porcelain`, last 5 commit subjects;
    6. accepted tasks and remaining tasks (for a continuation);
    7. existing `.harness/tasks/<M>-*.md` packet paths;
    8. matching `guard-tests.md` / `page-tests.md` entries;
    9. for a fix cycle: report path, `Pre-correction`, and `Failed last cycle`.
  - It replaces the navigator's opening brief
    ([orchestrator.md:239-248](agents/orchestrator.md)) and most of the setup probes.
    It reuses the parsers in `implement-loop.py` and `check-state.py`.
  - Saving:
    - Fewer turns: about 8–10 per implementation run and 3–4 per continuation. At
      ~40–60k average context, one Opus turn costs about $0.02–0.03 in cache reads,
      plus output.
    - Less output: most of the 5.07M + 2.08M chars of state-probe commands, about
      1.8M Opus output tokens ≈ $45, plus part of the 21M chars of results (≈ 5M
      tokens written to cache, then read back on later turns).
    - Fewer continuations (Q3).
    - Direct saving ≈ $60–100 per 14 days (2–4% of FootballGame spend), before the
      continuation effect.
  - Quality risk: low to medium.
    - It moves *finding* into a script, but the orchestrator still *reads and judges*
      the verbatim text, which keeps the "navigator finds, you read" boundary at
      [orchestrator.md:252-260](agents/orchestrator.md).
    - The risk is a script bug that silently leaves out a requirement. Print the
      requirement ids it found next to the ids the milestone owns, and fail loudly on
      a mismatch.
  - Measure: median tool calls before the first worker (now 15 / 13 / 5.5), Bash
    calls per run (median 15), the `state/milestones` Bash group's share, and
    orchestrator output tokens per run (median 18.4k).
- **Option 2b: `scripts/state.py` write verbs.**
  - Mechanism: verbs such as `set-status`, `record-task`, `record-evidence`,
    `record-review`, `add-follow-up` and `reword-criterion`. Each writes `state.json`
    **and** the matching `milestones.md` lines, runs the `check-state.py` validation,
    and can optionally `git add`/`commit` the named paths.
  - This turns "update both, then validate, then commit" (3–5 calls, much of it
    hand-written Python) into one short command.
  - Saving: most of the 2.08M chars of python3 state edits and 907 `check-state` calls
    ≈ $20–40 per 14 days, plus turns.
  - Quality risk: low. It also removes a class of drift between the two files, which
    `check-state.py` exists to catch.
  - Measure: python3-on-state calls per run (target near 0) and `check-state.py`
    failures per run.
- **Option 2c: archive `state.json` records.**
  - Mechanism: when `archive-milestones.py` archives a settled milestone, move its
    state record to `.harness/archive/M<n>.state.json`. Leave behind a stub with
    status and owned requirements, enough for `check-state.py --all-done` and
    ownership checks.
  - Saving: it does not change token counts directly. It does stop the 4.3 MB file
    from defeating `cat`/`sed`/`python3` probes and `check-state.py` runtime as the
    project grows. It matters more once 2a exists.
  - Risk: medium. `check-state.py`, `implement-loop.py` and `combine-features.py` read
    the full record and would need archive-aware loading.

### Gaps
- Exact turns (as opposed to tool calls) saved per run were not modelled. Parallel tool
  calls in one assistant message make calls and turns differ.
- No check was made on whether other harness projects have a different `state.json`
  shape (list or dict). The sampled Python suggests both shapes have existed.

---

## 3. What makes an orchestrator run end in a "continuation"? Could sizing or a handoff file reduce restarts?

### Takeaway
Continuations are **built in by an explicit rule**: "Count your turns. At 20, stop
taking on new work and hand off", under a hard `maxTurns: 30`. Implementation runs
spend about 15 tool calls on setup and roughly 4–6 turns per task, so the 20-turn budget
covers only about 1–3 tasks. A milestone of 4–6 tasks therefore needs 2–4 runs. The
handoff file already exists (`milestones.md`). What drives restarts is **setup turns,
plus per-task turn overhead, plus waits** — not missing handoff state.

### Cited Findings
- Frontmatter `maxTurns: 30` — [orchestrator.md:4](agents/orchestrator.md).
- "Count your turns. At 20, stop taking on new work and hand off… return `CONTINUE`."
  — [orchestrator.md:659-666](agents/orchestrator.md).
- The implement skill re-invokes a fresh orchestrator on `CONTINUE`, capped at 4
  continuations per phase. Its rationale: "The orchestrator now hands off at 20 turns…
  phases are shorter and continuations more frequent… 5 phases x 20 turns is a
  comparable total" — [skills/implement/SKILL.md:117-127](skills/implement/SKILL.md).
  The 20-turn rule replaced phases that ran to 145k–210k tokens (same lines).
- Transcript scan:
  - 325 of 525 runs reached 20 or more assistant turns.
  - The turn histogram peaks in the 20–24 bucket (166 runs).
  - 149 runs carry "continu…" in their description.
  - Orchestrator runs per milestone (milestone id taken from the description):

    | Runs | Milestones |
    |---|---|
    | 1 | 77 |
    | 2 | 47 |
    | 3 | 37 |
    | 4 | 24 |
    | 5 | 7 |
    | 6–10 | 12 |

- Per-task orchestrator overhead, from the contract:
  1. write the packet (`Write`);
  2. dispatch the worker (`Agent`, which blocks — Q4);
  3. dispatch the verifier (`Agent`, blocks);
  4. judge;
  5. `git add`/`commit`;
  6. update `state.json` and `milestones.md`.

  Sources: [orchestrator.md:204-227, 485-514, 552-563, 689-696](agents/orchestrator.md).
- In the scan, a continuation opening shows the pattern `ToolSearch, Bash×3,
  Agent:worker, Agent:verifier, Bash, Bash, Agent:worker, Agent:verifier, …`, about 4
  calls per task once set-up is done.
- README: 147 continuation runs cost $228 (23% of orchestrator spend), and "each
  restart re-pays setup and state reads".
- Milestone sizing allows 1-5 criteria as normal, 6-7 with a note, and 8+ split. A
  split is also forced by "more than six anticipated worker tasks", among other
  signals — [orchestrator.md:135-164](agents/orchestrator.md),
  [planning.md:206-224](agents/references/planning.md).

### Inferences
- **Option 3a: cut setup (Q2 options 2a/2b) and per-task overhead (Q4 option 4b, Q2
  option 2b), and keep the 20-turn rule.**
  - If setup falls from ~15 calls to ~3, and per-task bookkeeping from ~6 calls to ~3,
    one run covers roughly 4–5 tasks instead of 1–3.
  - Most 2-run and 3-run milestones (84 of 211 identified) would finish in one
    implementation run.
  - Saving: if half of continuation spend goes, ≈ $110 per 14 days (≈ 4% of
    FootballGame spend). This overlaps with the Q2 saving; do not add the two
    together.
  - Risk: low. The context ceiling that motivated the 20-turn rule is unchanged.
  - Measure:
    - continuation runs per milestone (now: 134 of 211 milestones needed more than
      one run);
    - the share of runs returning `CONTINUE`;
    - the README's "implementation continuation" $.
- **Option 3b: a turn budget aimed at bookkeeping, not tasks.** Count only turns since
  setup, or count tasks (for example, hand off after N accepted tasks) rather than
  turns.
  - Risk: medium. Waits and large reads still grow context, which is why the rule
    exists.
  - I would not loosen the 20 unless 3a lands first and peak context per run is
    re-measured (the README gives a median peak of 91k).
- **Option 3c: a smaller task target at planning time.** For example, prefer 3–4
  worker tasks per milestone, where the split signal is now ">6"
  ([planning.md:216](agents/references/planning.md)). This lines milestones up with
  what one run can do.
  - Risk: more milestones means more reviewer runs and more fixed per-milestone
    overhead: an implement session, a reviewer, as-built, and loop restarts. The
    README median is ≈ $7 of subagent spend per milestone. 3a is the better trade.
- **Option 3d: put the handoff in a script-readable form.** If `CONTINUE` writes a small
  `### Handoff` block (remaining tasks with their packet paths, the last accepted
  commit), `phase-brief.py` can print it. The continuation then needs about 1 call of
  setup instead of the current median of 5.5. The data already exists in
  `milestones.md`, so this is a format and parsing change only.

### Gaps
- Per-task turn counts were inferred from tool sequences, not measured per task.
- Whether `maxTurns: 30` or the self-counted 20 actually ends most runs was not split
  out. Runs at 30+ (68) suggest some hit the hard cap; these would show as
  `INTERRUPTED`.

---

## 4. How does the orchestrator wait for subagents? Could it wait less often or keep the cache warm?

### Takeaway
**The cache-rebuild cause is now confirmed.** The orchestrator waits on subagents by
calling `Agent` in the foreground, which blocks until the subagent returns. When a
worker or verifier runs longer than 5 minutes, the orchestrator's next turn finds its
prompt cache expired and rewrites the whole context:
- 232 of 253 mid-run rebuilds follow an `Agent` call;
- all 253 follow a gap of more than 300 s;
- together they are 19.8M cache-write tokens ≈ $124.

The prompt's waiting instructions are also **dead code**: they tell the orchestrator to
load `TaskOutput` with `ToolSearch`, and that tool does not exist in this runtime. The
search came back "No matching deferred tools found" in 838 of 839 attempts.

### Cited Findings
- The prompt says `Agent` "returns an `agentId` in about two seconds, not a result". It
  says to load `TaskOutput` once with `ToolSearch("select:TaskOutput")` and then call
  `TaskOutput(task_id, block: true, timeout: 600000)` for each dispatch —
  [orchestrator.md:384-409](agents/orchestrator.md).
- Transcript scan, waiting:
  - `ToolSearch` query `select:TaskOutput` was issued 839 times, and the result was
    `"No matching deferred tools found"` 838 times.
  - `TaskOutput` itself was called 2 times in total.
  - Deduplicated `ToolSearch` calls: 481, about one per run.
- Transcript scan, `Agent` calls: 2,245 timed calls, of which:
  - `run_in_background: false` — 1,809;
  - unset — 376;
  - `true` — 60.

  So waiting is synchronous, and the gap is the subagent's run time.
- Transcript scan, subagent durations (median / p90 / count over 300 s):

  | Subagent | Median | p90 | Over 300 s |
  |---|---|---|---|
  | worker (1,063 calls) | 74 s | 461 s | 174 |
  | verifier (934) | 51 s | 204 s | 53 |
  | navigator (246) | 36 s | 70 s | 2 |

- Transcript scan, cache rebuilds (cache write over 30k after turn 1 and larger than
  the cache read):
  - 253 events, 19.81M cache-write tokens;
  - the previous tool was `Agent` in 232, `Bash` in 14, `ToolSearch` in 4;
  - **all 253** had more than 300 s since the previous assistant message;
  - 261 gaps of more than 5 min in total, median 546 s.
- The loop runner sets `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` because print mode
  "stops background tasks 10 minutes after the session's last turn, which cut off
  subagents an orchestrator was waiting on" —
  [scripts/implement-loop.py:213-218](scripts/implement-loop.py).
- "Never let two attempts overlap… check no test or build command from it is still
  running (`ps -eo pid,ppid,lstart,command`…)" —
  [orchestrator.md:439-445](agents/orchestrator.md). The scan found 154 `ps` calls.
- Cold start across runs: at turn 1, 245 of 525 orchestrator runs had a cache read
  under 5k tokens (median read 20.0k, median write 15.1k). Turn-1 cache writes total
  12.6M tokens ≈ $79. The stable prefix (system, tools, agent prompt) is shared only
  when another orchestrator ran within the TTL.

### Inferences
- **Option 4a: rewrite the waiting section to match the runtime.**
  - Mechanism: delete the `TaskOutput`/`ToolSearch` procedure at
    [orchestrator.md:395-409](agents/orchestrator.md). Say plainly that a foreground
    `Agent` call returns the subagent's report, and that the orchestrator must not
    background subagents.
  - Saving: about 1 turn per run, ≈ 481 turns at ~$0.02 ≈ $10 per 14 days, plus one
    turn back in the 20-turn budget per run, plus about 1.6k chars of prompt.
  - Quality risk: none. Today's behaviour already works this way.
  - Measure: `ToolSearch` calls per orchestrator run → 0.
- **Option 4b: make long waits rarer and cheaper.**
  - Shorter verifier path: see 4c. That removes the 53 verifier waits over 300 s.
  - Keep workers fast: worker waits over 300 s (174) mostly follow long test or build
    commands. Packets that name a focused test command already exist
    ([orchestrator.md:373-376](agents/orchestrator.md)); no further prompt change is
    obviously available.
  - Saving: proportional to the waits removed. Each rebuild costs ≈ 78k tokens ×
    ($6.25 − $0.50)/M ≈ $0.45.
- **Option 4c: replace the Haiku verifier's mechanical part with a deterministic
  script.**
  - Mechanism: `scripts/verify-task.py <packet> <base> <head>` would:
    - run the packet's `Tests` command;
    - save the full log to `.harness/evidence/<task>-verifier.log`;
    - compare `git diff --name-only` with `Files Allowed To Change`;
    - flag likely test weakening (removed `expect`/`assert` lines, added
      `.skip`/`.only`, deleted test files);
    - print the verifier's return contract
      ([verifier.md:162-200](agents/verifier.md)).
  - A script cannot misreport an exit status, so it is at least as independent as a
    Haiku agent for those fields.
  - Keep the Haiku verifier only for the "Criteria Exercised" judgement, or move that
    judgement to the reviewer, who already re-runs validation before `DONE`
    ([orchestrator.md:512-514](agents/orchestrator.md)).
  - Saving:
    - up to the verifier's 3.6% (≈ $94 per 14 days) if it is fully replaced;
    - ≈ $24 of rebuilds (53 × $0.45);
    - fewer orchestrator turns per task.
  - Quality risk: medium. "Criteria Exercised" and test-weakening detection are partly
    semantic. A heuristic flag could miss a subtle weakening that Haiku would catch.
    Trial on about 10 milestones and compare reviewer cycle-2+ rates (README: 85
    cycle-2+ reviews, $46).
- **Option 4d: batch independent tasks.**
  - Mechanism: when two tasks have disjoint `Files Allowed To Change` and test sets,
    dispatch both workers in one assistant message. Both `Agent` calls run at once,
    and the orchestrator pays one wait, and at most one rebuild, instead of two.
  - Saving: up to half the worker-wait rebuilds on milestones with parallel tasks.
  - Risk: medium to high, for three reasons:
    - the work shares one tree, so concurrent test runs and builds can collide;
    - the commit-per-accepted-task rule assumes serial ordering;
    - "Never let two attempts overlap" ([orchestrator.md:439-445](agents/orchestrator.md))
      would need restating.

  I would rank this below 4a and 4c.
- **Option 4e: a longer cache TTL.** If Claude Code offers a 1-hour prompt-cache TTL
  for subagent requests, it would remove most of the 19.8M mid-run rebuilds and much
  of the 12.6M turn-1 cold writes. That is the README's item 4 (≈ $120 to $190 per
  14 days at most). The 1-hour TTL has its own write premium, so the net is smaller.
  - Risk: none to quality.
  - Measure: rebuild events per run (now 253 / 525) and turn-1 cache-read share.

### Gaps
- I did not establish whether Claude Code exposes a 1-hour cache TTL setting for
  subagents or print mode, or what it costs. This needs a check in Claude Code
  documentation; nothing was searched in this audit.
- Why `Agent` runs in the foreground even though the prompt says it returns in 2 s was
  not traced. The likely cause is a runtime change after the prompt was written.

---

## 5. Worker routing: how are tiers chosen, what is the ladder, when does first-time Top happen?

### Takeaway
The routing is principled — Cheap for bounded work, Mid for "ordinary implementation",
Top only with a named structural reason. In practice Mid (Sonnet) is the default
(about 545 first dispatches), and about 104 tasks go **straight to Top/Opus on their
first dispatch**.

Many "attempt 4 (Top)" labels are **not retries**. The ladder numbers a Top-routed task
as attempt 4, and fix-cycle correction tasks (`C1`, `C3`…) are often sent straight to
Top. First-time Top also **pulls the reviewer up to Opus**, so it costs twice.

### Cited Findings
- Tier table, with "ordinary implementation starts at Mid. Going to Top requires a
  structural reason you can name" — [orchestrator.md:265-295](agents/orchestrator.md).
  Cheap-by-default list: [orchestrator.md:297-313](agents/orchestrator.md).
- The ladder runs attempts 1-2 Cheap, 3 Mid, 4 Top, then blocked. "A task routed to
  Mid starts at attempt 3… a task routed to Top starts at attempt 4" —
  [orchestrator.md:411-426](agents/orchestrator.md).
- Stop climbing when two attempts fail for the same ambiguity reason —
  [orchestrator.md:458-461](agents/orchestrator.md).
- Reviewer tier follows the highest current substantive task tier: "Top (opus) →
  opus… Use Opus only when the current diff contains an Opus-routed task,
  architecture/security work, or difficult concurrency" —
  [skills/implement/SKILL.md:293-311](skills/implement/SKILL.md).
- Transcript scan, worker `Agent` `model` overrides: sonnet 549, none
  (pinned haiku) 315, opus 182, explicit haiku 25.
  - By the "attempt N" label in the description: opus with no label 118, opus
    "attempt 4" 61, opus "attempt 5" 3, sonnet "attempt 3" 4.
  - Grouped by task id within a run: **104 opus first dispatches** and 78 opus
    dispatches that followed an earlier attempt.
  - Sampled first-dispatch opus descriptions include `M148-C1 attempt 4 (Top)`,
    `C3 attempt 4 (Top)`, `M207-C2 attempt 4 (Top)`, `M127-T2 deploy-live.sh` and
    `M209b T1 lock at creation`.
- FootballGame `state.json` `reason_code` counts (tasks and reviews): see the table
  below — `grep -o` over `~/Projects/FootballGame/.harness/state.json`.

  | reason_code | Count |
  |---|---|
  | ORDINARY_IMPLEMENTATION | 984 |
  | BOUNDED_LOW_RISK | 543 |
  | SECURITY | 53 |
  | REVIEW_FLOOR | 45 |
  | AMBIGUOUS | 40 |
  | CROSS_CUTTING | 36 |
  | TOP_TASK_IN_DIFF | 35 |
  | HIGHEST_TASK_TIER_MID | 31 |
  | DIFFICULT_CONCURRENCY | 29 |
  | NOT_EASILY_VERIFIED | 28 |
  | TOP_ROUTED_TASKS | 19 |

- README per-run averages (share × ≈ $2.6k ÷ runs):

  | Role | Model | Average per run |
  |---|---|---|
  | worker | opus | ≈ $1.40 |
  | worker | sonnet | ≈ $0.50 |
  | worker | haiku | ≈ $0.10 |
  | reviewer | opus | ≈ $1.53 |
  | reviewer | sonnet | ≈ $0.22 |

### Inferences
- **Option 5a: send fix-cycle corrections in at Mid by default.**
  - Mechanism: in [fix-cycle.md:58-62](agents/references/fix-cycle.md), state that a
    correction task enters at Mid unless the *finding itself* names a structural risk.
    A finding was written by a reviewer with a concrete location, so it is usually
    better specified than the original task. Also stop labelling first-dispatch Top as
    "attempt 4", so retry metrics are honest.
  - Saving: each correction moved from Top to Mid saves ≈ $0.90 of worker spend.
    Where it was the only Top task in the correction diff, it also drops the cycle-2
    reviewer from Opus to Sonnet (≈ $1.30). If about half of the ~60 Top corrections
    move, that is ≈ $40–60 per 14 days (≈ 2%).
  - Risk: medium. A second failed correction spends a review cycle out of the cap of
    2. The ladder still climbs to Top on failure, but within the same cycle.
  - Measure: the cycle-2+ review rate (README: 85 runs, $46), `BLOCKED` milestones per
    14 days, and the opus first-dispatch count for `C*` tasks.
- **Option 5b: audit first-dispatch Top codes.** `SECURITY` (53) and `AMBIGUOUS` (40)
  are the largest Top codes.
  - Mechanism: require the routing `detail` to quote the file or criterion that makes
    the task security-sensitive or ambiguous. Add one line saying that an `AMBIGUOUS`
    task should usually be sent back to the owner, not sent to Opus. The prompt already
    says more capability does not resolve ambiguity
    ([orchestrator.md:458-461](agents/orchestrator.md)).
  - Saving: ≈ $20–50 per 14 days.
  - Risk: medium. Under-routing real security work is the costliest failure here.
- **Option 5c: keep the retry ladder.** README: 105 retry-labelled worker runs cost
  $85 (3.3%). Cheap retries cost about $0.10 each, so the ladder itself is not
  expensive. The expensive part is the Top rungs, and those are counted above.

### Gaps
- Task identity across continuation runs was not joined. The 78 "Opus after earlier
  attempt" may undercount escalations whose earlier attempt sat in a previous run.
- How the Top-routed tasks turned out (would Mid have passed?) cannot be known from
  transcripts.

---

## 6. `implement-loop`: is there pacing or a per-window cap? What could be added?

### Takeaway
The loop has **no pause and no time-window cap**. It runs `claude -p /harness:implement`
back to back. It stops only when:
- 10 milestones reach `DONE` in one `start`;
- two steps in a row fail;
- the owner stops it;
- the CLI reports "usage limit reached" (it detects the limit *after* hitting it).

Pacing is the README's top lever, and the place to add it is clear and small.

### Cited Findings
- `MILESTONE_CAP = 10` with `CAP_REACHED` —
  [scripts/implement-loop.py:593-594](scripts/implement-loop.py). It is checked after
  each `PROGRESS` step — [scripts/implement-loop.py:964-967](scripts/implement-loop.py).
  There are no CLI flags for it.
- The driver loop is `for number in itertools.count(1)`. It calls
  `run_step` → `judge_step` with no sleep between steps —
  [scripts/implement-loop.py:939-978](scripts/implement-loop.py).
- Usage-limit detection only matches the CLI's final error line
  (`usage limit reached`, `you've hit your limit`), and reports the reset time —
  [scripts/implement-loop.py:80-82, 626-659](scripts/implement-loop.py).
- Each step is a fresh `claude -p "/harness:implement"` session with a locked-down
  environment — [scripts/implement-loop.py:189-222](scripts/implement-loop.py). Context
  hygiene between milestones is therefore already good; the README calls loop-driven
  implement sessions "Healthy".
- The skill exposes only `start`, `status` and `stop` —
  [skills/implement-loop/SKILL.md:9-19](skills/implement-loop/SKILL.md).

### Inferences
- **Option 6a: `--pause-minutes N`.**
  - Mechanism: sleep between steps, cut short by `stop`. Each milestone is a fresh
    session, so a pause does not cause cache misses inside a session. It only spreads
    the spend.
  - Saving: none per milestone, but it lowers the rate of spend against the
    rolling-window limit, so the owner keeps headroom for interactive work.
  - Risk: none to quality; delivery is slower.
  - Measure: spend per 4-hour window (with the README scripts bucketed by timestamp),
    and the number of times the loop stops with "usage limit reached".
- **Option 6b: `--max-per-window N --window-hours H`.**
  - Mechanism: count `DONE` timestamps in `.harness/loop/` and sleep until the oldest
    falls outside the window. This generalises `MILESTONE_CAP`, which is a hard-coded
    cap per `start`.
  - Saving: as chosen, and certain. At ≈ $7 of subagent spend per milestone (README),
    each milestone not run in a window frees about that much budget.
  - Risk: none to quality.
- **Option 6c: stop when a usage threshold is near.** Stop before the limit, not at it.
  - Mechanism: if the CLI exposes current usage (for example to a statusline or
    through a command), check it between steps and stop or pause above a threshold.
  - Risk: none.

### Gaps
- I did not verify whether Claude Code exposes rolling-window usage to a script or a
  statusline. Without that, 6c is not buildable, and 6a/6b are the dependable options.

---

## 7. Interactive sessions: `/clear` nudges, and screenshots in the main context

### Takeaway
Only `/harness:implement` (and `scope-mvp`) tell the owner to `/clear`. The skills that
start the expensive interactive sessions — `roast-requirements` (36% of interactive
spend), `design`, `combine-features` and `plan` — never do, and `implement-loop`
doesn't either.

A plugin `UserPromptSubmit` hook, alongside the existing hooks, is the place for a
size-based warning.

Screenshots are a smaller lever than they look. Each image is at most about 1.6k tokens,
though it stays for the rest of the session. They come mostly from roast-requirements
sessions and post-`/clear` chat, not from the design skill.

### Cited Findings
- `/clear` instructions exist at:
  - [skills/implement/SKILL.md:21-27, 275, 424-450, 481](skills/implement/SKILL.md),
    which has a provenance check on entry: "IF this session has already driven a
    milestone to DONE… STOP — tell the human to /clear";
  - [skills/scope-mvp/SKILL.md:284](skills/scope-mvp/SKILL.md).

  `grep -n -i clear skills/*/SKILL.md` finds no `/clear` text in roast-requirements,
  design, combine-features, plan, full-suite or implement-loop.
- The implement skill records why the entry check matters. A phase dispatched from a
  276k-token session "cost 4.6 times what the identical work cost from a fresh session"
  — [skills/implement/SKILL.md:437-446](skills/implement/SKILL.md).
- The plugin hooks today are `PreToolUse` (Bash guard; after-handback guard),
  `PostToolUse` on `SubagentHandback`, and `SubagentStop` for worker/verifier —
  [hooks/hooks.json](hooks/hooks.json). There is no `UserPromptSubmit` or
  `SessionStart` hook.
- Transcript scan of main FootballGame sessions:
  - image tool-results by the most recent slash command: 123 after `/clear` with no
    skill, 120 under `roast-requirements`, 41 under `implement`, 20 under `design`, 17
    under `implement-loop`;
  - all 321 images came through `Read` of `.png` files;
  - the largest sessions peaked at 540k and 447k tokens (`clear` then
    `roast-requirements`), 332k (`clear` then `design`), and 279k (roast, implement,
    roast).
- The design skill captures `current.png` of the real screen. It also checks the
  options page at 390×844 "before every handover (including after each revision)" —
  [skills/design/SKILL.md:17, 51-56](skills/design/SKILL.md) (step 7; added by M17,
  commit `cc737a5`). A repository script, `.harness-dev/test-design-options-page.py`
  (commit `7502666`), does that check headlessly.
- Roast-requirements may run `/harness:design` and saves a reference image —
  [skills/roast-requirements/SKILL.md:66-85](skills/roast-requirements/SKILL.md).
- README: interactive main sessions are about 21% of FootballGame spend. The top 12
  reach 210k–540k tokens and cost ≈ $230. There were 316 image reads.

### Inferences
- **Option 7a: end-of-job `/clear` lines.**
  - Mechanism: add a one-line closing instruction to roast-requirements (after
    writing `requirements.md`), plan, design (after the pick is recorded),
    combine-features and full-suite: "Tell the owner the job is saved in `.harness/`
    and to `/clear` before the next one."
  - Optionally, copy implement's *entry* provenance check into roast-requirements and
    design: "if this session already finished a different harness job, ask the owner
    to `/clear` first".
  - Saving: the README estimates context hygiene at about 10% of total.
  - Risk: low. Sometimes the owner has to re-explain context (README).
  - Measure: the share of main sessions that run 2 or more harness skills (scan: 17 of
    451), the median and p90 interactive peak (README median 108k), and interactive $
    share.
- **Option 7b: a `UserPromptSubmit` hook that warns about context size.**
  - Mechanism: a small script reads the session transcript's latest assistant `usage`.
    Above about 150k tokens it adds a one-line reminder to `/clear`, because
    `.harness/` holds the state. This targets the 210k–540k sessions directly. A prompt
    instruction cannot do this, because a session cannot measure its own size (see
    [skills/implement/SKILL.md:447-450](skills/implement/SKILL.md)); a hook can.
  - Saving: part of the README's ≈ $230 from the 12 largest sessions.
  - Risk: low. It warns and does not block.
  - Measure: the count of main sessions above 200k peak.
- **Option 7c: move screenshot judgement into subagents.**
  - Mechanism: for browser and design checks in the main session, a Haiku or Sonnet
    subagent reads the PNGs and returns text such as "bar visible after scroll: yes;
    Top returns to top: yes". The design phone check already has a script
    (`test-design-options-page.py`), so that check could return pass/fail text without
    any image entering the main context.
  - Saving: modest. About 320 images × ~1.5k tokens, carried for an average of maybe
    30–50 later turns ≈ 15–25M Opus cache-read tokens ≈ $8–15 per 14 days, plus cache
    writes.
  - Risk: medium for design work. The owner-facing agent loses direct sight of the
    picture it is revising, and owner-pasted screenshots cannot be delegated.
  - Measure: `Read` calls on images in main sessions.

### Gaps
- Exact image token sizes were not measured; the result chars are base64 and do not
  convert to tokens. The estimate uses the documented upper bound of about 1.6k tokens
  per image, which was not checked against docs in this audit.
- That a `UserPromptSubmit` hook receives `transcript_path` and can add context is
  assumed from Claude Code hooks behaviour. It was not checked against current docs in
  this audit.
- Image reads labelled "clear" with no skill could not be attributed to a cause, such
  as owner-requested playtest review.

---

## 8. Output verbosity: packets, records and reports

### Takeaway
Task packets are about **5× the template's length** (median 5.5k chars). Orchestrator
hand-backs are about 3.8k chars. The orchestrator's tool-call inputs (≈ 3.7M output
tokens) are dominated by state-probe commands, not packets. Verbosity is a real but
secondary cost: about $15 per 14 days for packets as Opus output, more counting the
reads by downstream agents.

### Cited Findings
- The packet template is about 1k chars: Goal, Requirements, Criteria, Relevant Files,
  Files Allowed, 4 constraints, Tests, Return, and an optional Previous Attempt block —
  [worker.md:18-55](agents/worker.md).
- "Put what matters into the packet: the constraint that is not obvious from the code,
  the decision taken in an earlier task, the interface another task depends on" —
  [orchestrator.md:357-363](agents/orchestrator.md). That encourages fuller packets.
  No instruction caps their length.
- Transcript scan:
  - `Write` calls to `.harness/tasks/*.md`: 360, median 5,476 chars, p90 8,629;
  - total `Write` input 2.35M chars.
- Transcript scan: `SubagentHandback` messages: 126, median 3,810 chars, p90 5,289.
  Most runs end in final text instead.
- Transcript scan: the orchestrator's visible assistant text is 1.31M chars; thinking
  text is not stored in the transcripts. Its tool-call inputs are 14.76M chars. The
  README gives 9.5M output tokens and ≈ 19k per run; the scan median is 18.4k. So
  about 40% of output tokens are tool-call inputs, and the rest is mostly hidden
  reasoning.
- The verifier prompt is a mean of 1,739 chars per dispatch, against the rule to pass
  "the task packet's path, the worker's return and the diff range" —
  [orchestrator.md:626-628](agents/orchestrator.md). The worker's return is pasted in
  full.
- The worker returns "Summary / Files changed / Tests run / Test result / Unresolved
  issues" ([worker.md:46-51](agents/worker.md)). The verifier returns quoted "salient
  lines" of output ([verifier.md:170-171](agents/verifier.md)).

### Inferences
- **Option 8a: a packet length budget.**
  - Mechanism: add one line next to the packet contract, such as "about 1.5k chars;
    point to requirement ids and file:line ranges rather than quoting them; put shared
    milestone context in one `.harness/tasks/<M>-context.md` referenced by every
    packet". Repeated context across 3–6 packets is the likely padding.
  - Saving:
    - ≈ 60% of 2.35M chars ≈ 0.35M Opus output tokens ≈ $9;
    - less context in the orchestrator for later turns;
    - smaller worker and verifier reads.
    - Total ≈ $15–25 per 14 days.
  - Risk: medium. The README notes that packets that are too terse cause worker
    misunderstanding and retries. Measure the retry rate before and after.
- **Option 8b: a terse return format for the orchestrator.** Cap the final return at
  status + milestone + about 10 lines. `milestones.md` holds the detail; the implement
  skill reads only the status ([skills/implement/SKILL.md:105-127](skills/implement/SKILL.md)).
  - Saving: small, ≈ $5.
  - Risk: low.
- **Option 8c: pass the worker return by reference.** Have the worker write its return
  to `.harness/evidence/<task>-worker.log` (this file already exists in FootballGame
  `evidence/`). Give the verifier the path, not the text.
  - Saving: small.
  - Risk: low.

### Gaps
- Verbosity of progress records in `milestones.md` was not measured separately. The
  file is 76k chars in FootballGame, with older sections archived.

---

## 9. Is the orchestrator prompt cache-friendly? Is anything dynamic injected early?

### Takeaway
The agent prompt is static. It has no dates, state or per-run text; `${CLAUDE_PLUGIN_ROOT}`
is resolved to a fixed path. So within a run its prefix caches well. Across runs, the
prefix is reused only if another orchestrator ran within 5 minutes: 245 of 525 runs
started cold.

The bigger cache problem is not prompt ordering. It is the **mid-run TTL expiry while
blocked on long subagents** (Q4). Reordering the prompt would save almost nothing.

### Cited Findings
- `orchestrator.md` is 720 lines / 37,905 chars. The frontmatter holds only
  `name, model: opus, maxTurns: 30, background: false, description`. The body has no
  templated per-run values — [orchestrator.md:1-7](agents/orchestrator.md) and a full
  read.
- Phase references are loaded with a tool call after the prefix
  ([orchestrator.md:44-45](agents/orchestrator.md)). They are not injected into the
  system prompt, so they do not break the shared prefix. They do add an uncached block
  per run.
- Transcript scan, turn 1:
  - median cache read 20.0k tokens and median cache write 15.1k (p90 43.7k);
  - 245 of 525 runs read under 5k from cache;
  - turn-1 cache writes total 12.6M tokens ≈ $79.
- README: cutting 1k tokens from the start context saves about $5 per 14 days.

### Inferences
- No reordering is recommended. The useful cache options are 4a, 4c and 4e. Moving
  stable reference text into the agent prompt (so it caches with the prefix) would
  help only in warm runs, and would add the text to fix cycles.
- Prompt deletions worth making for clarity rather than tokens: `TaskOutput` (Q4) and
  the history paragraphs, such as [fix-cycle.md:80-88](agents/references/fix-cycle.md)
  and [skills/implement/SKILL.md:123-127](skills/implement/SKILL.md). These are B12-style
  simplifications.

### Gaps
- The full system prompt the runtime gives a subagent (tool list, environment block)
  cannot be seen in transcripts, so I could not check whether the runtime adds dynamic
  text, such as git status or date, before the agent body.

---

## 10. Ranked option list (for the report writer)

Savings are per 14 days of FootballGame (≈ $2.6k API-equivalent), at the README's
assumed prices. Overlapping options are marked.

| # | Option | Files | Est. saving | Quality risk | Measure |
|---|---|---|---|---|---|
| 6a/6b | Loop pause / max milestones per window | `scripts/implement-loop.py:593-594, 939-978`; `skills/implement-loop/SKILL.md` | As chosen (≈ $7/milestone deferred); certain | None (slower delivery) | Spend per window; "usage limit reached" stops |
| 7a/7b | `/clear` lines in roast/plan/design/combine; `UserPromptSubmit` size warning hook | those SKILL.md files; `hooks/hooks.json` + new script | Up to ≈ 10% (README) | Low | Sessions running 2+ skills (17/451); sessions above 200k |
| 2a+2b → 3a | `phase-brief.py` + `state.py`; fewer setup and bookkeeping turns, so fewer continuations | `orchestrator.md:229-263, 689-696`; `scripts/check-state.py`, `implement-loop.py` parsers | ≈ $60–100 direct + ≈ $110 from fewer continuations (overlapping; ≈ 5–8% combined) | Low–medium | Calls before first worker (15/13/5.5); runs per milestone; CONTINUE share |
| 4e | 1-hour cache TTL for subagents, if available | runtime/env in `implement-loop.py:session_command` | ≤ $120–190 gross, less the TTL premium | None | Rebuild events (253/525) |
| 4c | Script verifier for command, exit and files; Haiku only for criteria judgement | `agents/verifier.md`, `orchestrator.md:485-514` | ≈ $50–120 | Medium | Cycle-2+ review rate; weakened tests caught by reviewer |
| 5a/5b | Corrections enter at Mid; stricter first-time Top evidence | `references/fix-cycle.md:58-62`; `orchestrator.md:284-295` | ≈ $40–100 (worker plus coupled Opus reviewer) | Medium | Opus first dispatches (104); cycle-2+ reviews; BLOCKED count |
| 8a | Packet length budget + shared milestone context file | `orchestrator.md:204-227, 357-363` | ≈ $15–25 | Medium (terse packets mean retries) | Packet chars (median 5.5k); retry rate |
| 4a | Delete the dead `TaskOutput` procedure | `orchestrator.md:384-409` | ≈ $10 + 1 turn per run | None | ToolSearch per run → 0 |
| 1a | Split `planning.md`; continuations read nothing | `orchestrator.md:28-45`; `references/planning.md` | ≈ $10–15 + 1 turn per run | Low | Reference reads per run kind |
| 2c | Archive settled records out of the 4.3 MB `state.json` | `scripts/archive-milestones.py`, `check-state.py` | Indirect | Medium (readers need archive awareness) | `state.json` size; probe result chars |
| 4d | Parallel dispatch of independent tasks | `orchestrator.md:398-445` | Up to half of worker-wait rebuilds | Medium–high (shared tree) | Rebuilds per milestone |

### Takeaway
The cheapest certain wins are loop pacing and `/clear` hygiene. The best *design*
changes are:
- a deterministic phase brief and state-writer script, which cut the ~15 setup calls
  and so most continuations;
- removing the dead `TaskOutput` procedure;
- dealing with long foreground subagent waits, the confirmed cause of all 253 mid-run
  cache rebuilds (≈ $124).

### Cited Findings
- See the citations under questions 1–9 above.

### Inferences
- The orchestrator-to-Sonnet change (README item 3) is outside this audit's scope.
  Note that options 2a, 2b and 4c move mechanical work out of the orchestrator's
  judgement. That would also lower the risk of a later Sonnet trial, because less of
  the orchestrator's job is fiddly state handling.

### Gaps
- None of these savings were tested. Each estimate assumes the measured counts carry
  forward. Re-run the README's `scripts/` (and this audit's scan method) over the same
  window length after any change.
