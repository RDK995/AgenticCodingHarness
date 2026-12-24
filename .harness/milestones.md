# Milestones

## M1 — Planning is run by the owner through /harness:plan, and implement and the loop point to it

Status: DONE

Detail: `.harness/archive/M1.md`

## M2 — An approved feature split creates each feature's branch, worktree, requirements and plan, or refuses the whole split

Status: DONE

Detail: `.harness/archive/M2.md`

## M3 — /harness:plan suggests a feature split, acts only on the owner's yes, no or adjust, and files the main requirements

Status: DONE

Detail: `.harness/archive/M3.md`

## M4 — Two features combine onto a new combined branch with their harness state filed per feature

Status: DONE

Detail: `.harness/archive/M4.md`

## M5 — /harness:combine-features lists features and refuses unsafe combines, and only the owner runs it

Status: DONE

Detail: `.harness/archive/M5.md`

## M6 — Combining settles mechanical conflicts itself and stops on real ones with plain options, recording each

Status: DONE

Detail: `.harness/archive/M6.md`

## M7 — A combined branch is tested and either reported ready or given one fix milestone

Status: DONE

Detail: `.harness/archive/M7.md`

## M8 — Re-running a combine updates or starts fresh, and never touches main, remotes or existing branches

Status: DONE

Detail: `.harness/archive/M8.md`

## M9 — Loops in two feature worktrees run at once and each notification names its feature

Status: DONE

Detail: `.harness/archive/M9.md`

## M10 — The README documents planning, features and combining, and projects without features work as before

Status: DONE

Detail: `.harness/archive/M10.md`

## M11 — Older settled milestones shrink to one-line stubs with nothing lost, starting with this repository's own plan

Status: DONE

Detail: `.harness/archive/M11.md`

## M12 — Settling a milestone archives the one settled before it, and the harness's own instructions state the new rule

Status: DONE

Detail: `.harness/archive/M12.md`

## M13 — `/harness:tidy` lists every spare copy and removes only the clean, already-merged ones the owner says yes to

Status: DONE

Detail: `.harness/archive/M13.md`

## M14 — The README documents `/harness:tidy` as owner-only, and the loop and orchestrator say they never run it

Status: DONE

Detail: `.harness/archive/M14.md`

## M15 — A milestone run inside a feature worktree or on a combined branch commits to that branch, and one opened in a feature worktree on the wrong branch stops and says so

Status: DONE

Detail: `.harness/archive/M15.md`

## M16 — /harness:combine-features lists a feature left behind on another branch and, on the owner's yes, fast-forwards it and carries on

Status: DONE

Detail: `.harness/archive/M16.md`

## M17 — On a phone, a /harness:design options page has a pinned jump bar and option boxes shorter than the screen, and the skill checks the page at phone size before handing it over

Status: DONE

Detail: `.harness/archive/M17.md`

## M18 — The orchestrator takes a dispatched agent's report as the `Agent` call's result, ends its turn only for a backgrounded dispatch, and no longer mentions `TaskOutput`

Status: DONE

Detail: `.harness/archive/M18.md`

## M19 — When a loop step stops on a usage limit that resets within 12 hours, the loop waits, says so once, and starts the next step by itself

Status: DONE

Detail: `.harness/archive/M19.md`

## M20 — The closing messages of five owner-run skills tell the owner to `/clear` before the next step

Status: DONE

Detail: `.harness/archive/M20.md`

## M21 — `scripts/phase-brief.py <milestone>` prints everything a phase needs to start in one read-only call, and refuses inconsistent state with a plain message

Status: DONE

Detail: `.harness/archive/M21.md`

## M22 — `scripts/state.py` records a milestone's status, accepted tasks, evidence, baseline and handoff in both state files at once, or changes neither

Status: DONE

Detail: `.harness/archive/M22.md`

## M23 — The orchestrator's reference files live outside `agents/`, and the implementation phase reads a planning reference with no milestone-generation material

Status: DONE

Detail: `.harness/archive/M23.md`

## M24 — An orchestrator phase starts from one `phase-brief.py` call, records state only through `state.py`, and a continuation resumes from its handoff alone

Status: DONE

Detail: `.harness/archive/M24.md`

## M25 — A dev-only `measure-spend.py` reports token spend by role, model and milestone for given projects and dates, pricing each record by its own model

Status: DONE

Detail: `.harness/archive/M25.md`

## M26 — While earlier work is unfinished, newly agreed requirements go to a holding file that the loop ignores and never commits

Status: DONE

Detail: `.harness/archive/M26.md`

## M27 — With earlier work unfinished, an agreed holding file becomes its own feature worktree branched from main, and the current checkout is left exactly as it was

Status: DONE

Detail: `.harness/archive/M27.md`

## M28 — Once earlier work has finished, /harness:plan folds the holding file into the requirements and plans as before, flags new work that needs an unfinished milestone first, and the README explains both

Status: DONE

### Outcome
`held-requirements.py fold` moves a holding file's requirements into `.harness/requirements.md` (additions only) and removes the file, refusing when work is still unfinished or the holding file has open questions. `/harness:plan` runs it when a holding file exists and nothing is unfinished, then plans as before this batch; before showing held features it checks whether any new requirement depends on an unfinished milestone and offers own copy anyway or wait. The README describes the holding file and when new work gets its own copy. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M28-AC1: Fold-in: in a git fixture with every milestone `DONE` and a holding file, `python3 scripts/held-requirements.py fold` leaves every FR and AC id of the holding file once in the matching section of `.harness/requirements.md`, every line already there unchanged and in order, `Open Questions` still `None`, and no holding file; `check-state.py` then reports exactly those FR ids under `requirements missing milestone ownership`. A `.harness-dev/` test checks it (FR70, AC29).
- [x] M28-AC2: Fold refuses: with a milestone not `DONE`, or with the holding file's `Open Questions` not `None`, `fold` prints one line saying why, exits non-zero and changes no file. Same test (FR70, FR66).
- [x] M28-AC3: Plan skill: text assertions on `skills/plan/SKILL.md` show that before showing held features the skill decides whether any new requirement depends on work only an unfinished milestone delivers, names the requirement and the milestone, and offers **own copy anyway** (continue to the features) or **wait** (create nothing and keep the holding file); and that when a holding file exists and nothing is unfinished it runs `fold` first and then plans as before this batch, one-feature "no split" rule included (FR68, FR70, AC29).
- [x] M28-AC4: Nothing unfinished, nothing held: text assertions show the held paths in the roast and plan skills apply only when a holding file exists or work is unfinished, and the one-feature "no split" rule still governs ordinary planning; `.harness-dev/test-plan-skill.py` and `.harness-dev/test-start-features.py` pass with their pre-batch assertions unchanged (FR65, FR66, FR67, FR68, FR69, FR70, AC30).
- [x] M28-AC5: README: text assertions show `README.md` describes `.harness/next-requirements.md`, that roasting writes it when earlier work is unfinished, that the loop ignores it, and that planning then gives the new work its own copy from main, or folds it in once nothing is unfinished; every `.harness-dev/test-*.py` passes (FR70, AC30).

### Baseline
6192e99e36659bb256bc61f9d49fd3c6c18dc221 on m28-fold-held-requirements

### Evidence
- T1 held-requirements.py fold + fixtures: Mid (sonnet), passed first time; PASS: fold-held 18 OK, held-requirements 17 OK, plan-held 14 OK, roast-held 6 OK, start-held-features 12 OK, exit 0; files within allowed; tests weakened NO — .harness/evidence/M28-T1-verifier.log
- T2 plan skill: fold-in path and dependency check + text assertions: Cheap (haiku), passed first time; PASS: plan-fold 20 OK, plan-held 14 OK, plan-skill 35 OK, start-features 21 OK, roast-held 6 OK, clear-line 5 OK, full-suite-question 9 OK, reference-layout 7 OK, combine-features 135 OK, exit 0; files within allowed; tests weakened NO — .harness/evidence/M28-T2-verifier.log
- T3 README section on the holding file + text assertions: Cheap (haiku), passed first time; PASS: readme-held 10 OK, reference-layout 7 OK, combine-features 135 OK, other README-reading tests OK, exit 0; files within allowed; tests weakened NO — .harness/evidence/M28-T3-verifier.log

### Validation
- `python3 .harness-dev/test-fold-held.py && python3 .harness-dev/test-held-requirements.py` — task T1: PASS (verifier: 18/17 OK, exit 0; .harness/evidence/M28-T1-verifier.log)
- `python3 .harness-dev/test-plan-fold.py && python3 .harness-dev/test-plan-held.py && python3 .harness-dev/test-plan-skill.py && python3 .harness-dev/test-start-features.py && python3 .harness-dev/test-roast-held-requirements.py && python3 .harness-dev/test-clear-line.py && python3 .harness-dev/test-full-suite-question.py && python3 .harness-dev/test-reference-layout.py` — task T2: PASS (verifier: 20/14/35/21/6/5/9/7 OK, exit 0; .harness/evidence/M28-T2-verifier.log)
- `python3 .harness-dev/test-readme-held.py && python3 .harness-dev/test-reference-layout.py && python3 .harness-dev/test-combine-features.py` — task T3: PASS (verifier: 10/7/135 OK, exit 0; .harness/evidence/M28-T3-verifier.log)
- `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — milestone (reviewer runs once): PASS (reviewer, once, at 01ace2f: 47 files OK, 1 test skipped in test-state-cli.py, exit 0; .harness/evidence/M28-review.log)

### Review
- Cycle 1 — Mid (sonnet), reason ORDINARY_IMPLEMENTATION (highest task T1 Mid/sonnet); diff 6192e99..01ace2f, whole milestone. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 2 OPTIONAL. No report file (PASS). Full suite: .harness/evidence/M28-review.log.

### Review Cycles
0

### Decisions
- Planning: `fold` appends each holding-file section's items to the same section of `.harness/requirements.md` (Goal, Functional Requirements, Acceptance Criteria, Constraints, Non-Goals, Edge Cases, Decisions) and never rewrites an existing line; refusing on open questions applies the requirements gate (FR66 "same template and requirements gate"). Owner may revert.
- Planned task outline: T1 (Mid): `held-requirements.py fold` with fixtures for M28-AC1 and AC2. T2 (Mid): plan SKILL.md dependency warning and fold-in path, with text assertions for M28-AC3 and AC4. T3 (Cheap): README section on the holding file, with text assertions for M28-AC5.

- T1 also fixes `held-requirements.py status` to count split milestones such as `M6a`: it skipped them, so `fold` could have run with one unfinished (FR65, M28-AC2).
- T2 was routed Cheap, not Mid as outlined: the packet states the wording.

### Follow-ups
- fold: no test makes the final merge check in check_merge fire on changed existing lines; it is a safety net behind the tested refusals.
- fold: indented sub-bullets under a requirement in the holding file may be refused, because the shared id helper (requirements_ids.py) counts them as extra unlabelled requirements; check-state.py reads them the same way.
- The dependency check looks at milestones that are not DONE. Work that is DONE but not yet merged into main is also missing from a new copy, and FR68 does not cover it.
- Review OPTIONAL: `held-requirements.py fold` refuses holding files with indented sub-bullets with a misleading reason ('label every requirement', or 'ids already in requirements.md'); reproduced in both files' cases. Safe, nothing changes. Fix: count only column-0 bullets in requirements_ids.py, or name sub-bullets in the refusal.
- Review OPTIONAL: if earlier work finishes and the owner roasts again before `/harness:plan`, step 6 of skills/roast-requirements/SKILL.md does not number from `next-ids`, so new ids can repeat the holding file's and `fold` refuses. Fix: use `next-ids` whenever a holding file exists.

## M29 — With a telemetry config present, a session in a harness project is sent live through the plugin's hooks to a fake local Langfuse as one trace of its model calls and tool calls, subagents nested under their parent; without the config or `.harness/` nothing is sent

Status: REVIEW

### Outcome
The walking skeleton of the telemetry batch (FR71-FR90). Claude Code hooks registered by the plugin read the session transcript and append a record for each model call and tool call new since the last hook to a per-user outbox under `~/.config/harness/telemetry/`, then, when no sender holds the lock file, start one short-lived detached sender that delivers the outbox in order to the Langfuse ingestion API at the configured local address and exits when the outbox is empty or Langfuse cannot be reached. Each session is one trace and a subagent's trace nests under the session that dispatched it. Telemetry is on only when the per-user config exists and the directory has `.harness/`. Labels and cost (M30), the `/harness:telemetry` command (M31), the real Langfuse check (M32), harness events (M33, M34), outbox resilience (M35) and the review (M36-M38) come later. Depends on: nothing in this batch. Operational-complexity signals: CONCURRENCY_LIFECYCLE (the detached sender and its lock file); seam checked: labels, cost, events, resilience, the command and the live check are already their own milestones, leaving the narrowest end-to-end path.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M29-AC1: Replaying a fixture set of transcripts (a main session that dispatches subagents, one of which dispatches another) through the hook commands the plugin registers (hook-input JSON on stdin, `HOME` pointed at a temporary directory holding a per-user config that names a fake local Langfuse started by the test) produces exactly one trace per session in the fake Langfuse, each subagent's trace nested under the session that dispatched it — `.harness-dev/test-telemetry-send.py` (FR72, AC31).
- [ ] M29-AC2: In that replay each model-call record carries the model id, input, output, cache-read and cache-write tokens, its times as far as the transcript shows them, and only the messages new since the previous call (prompt, tool results, answer): no message text from one call is repeated in a later call's record; each tool-call record carries the tool name, full input, full output, duration and error (the fixture includes a failing tool call) — same test (FR72, AC31).
- [ ] M29-AC3: A hook only appends to the outbox and, when no sender holds the lock file, starts one detached sender; after the replay the outbox is empty, the fake Langfuse received the records in outbox order, and no telemetry process is left running — same test (FR72).
- [ ] M29-AC4: Nothing is sent and no outbox is written for a fixture directory without `.harness/`, or when no per-user telemetry config exists; the existing guard entries in `hooks/hooks.json` are unchanged, and `.harness-dev/test-guard-bash.py` and `.harness-dev/test-guard-after-handback.py` pass without edits — same test (FR71, FR77, AC31).

### Baseline
a95746a507ede7f708c740f7d9aeddd5b5a06d56 on m29-telemetry-live-send

### Evidence
- T1 — transcripts to Langfuse records: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS: 18 OK, exit 0; on a real 12-subagent transcript 196 generations = 196 message ids, 0 unresolved parents, 50-step replay identical to one pass; files within allowed; tests weakened NO. Logs: `.harness/evidence/M29-T1-verifier.log`.
- T2 — per-user outbox and detached sender: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS: 27 OK, exit 0 on three runs; every packet case covered; no sender left running; real ~/.config/harness absent before and after; files within allowed; tests weakened NO. Logs: `.harness/evidence/M29-T2-verifier.log`.
- T3 — hook command, plugin registration and end-to-end test: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS: send 16 OK (three runs), records 18 OK, outbox-send 27 OK, guard-bash 10 OK, guard-after-handback 7 OK, exit 0; claude plugin validate passes and lists the seven new hooks; guard files unchanged since the baseline; files within allowed; tests weakened NO. Logs: `.harness/evidence/M29-T3-verifier.log`.
- M29-AC1: test-telemetry-send.py ReplayTests.test_one_trace_per_session_with_nested_subagents (two sessions, two traces; parent chain walked to the third-level subagent) — .harness/evidence/M29-T3-verifier.log
- M29-AC2: test-telemetry-send.py ReplayTests.test_model_and_tool_records (exact model, tokens, times, failing tool, no marker in two calls, long input and output whole) — .harness/evidence/M29-T3-verifier.log; real 12-subagent transcript check — .harness/evidence/M29-T1-verifier.log
- M29-AC3: test-telemetry-send.py test_lock_held_then_released_sends_in_outbox_order, test_live_replay_leaves_nothing_behind_and_no_repeats and the parallel-hooks and delayed-reply tests — .harness/evidence/M29-T3-verifier.log
- M29-AC4: test-telemetry-send.py test_no_harness_folder_sends_and_writes_nothing, test_no_config_writes_nothing, test_telemetry_never_set_up_creates_no_folder, test_guard_entries_are_unchanged; guard tests pass and are unedited since a95746a — .harness/evidence/M29-T3-verifier.log

### Validation
Milestone validation, for the reviewer to run once: `for t in .harness-dev/test-*.py; do python3 "$t" || echo "FAIL $t"; done` (every dev test, including `.harness-dev/test-telemetry-send.py` and the two guard tests). Targeted tests passed per task; the whole suite has not been run in this phase.

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: `.harness-dev/test-guard-after-handback.py::test_hooks_json_registers_both_hand_back_signals` pins `hooks/hooks.json` (exactly one `SubagentStop` entry, the guard's matcher). AC33 requires the guard-hook tests to pass unchanged, so the telemetry hooks must be registered without adding a second `SubagentStop` entry to that list (for example a separate hooks file named in `.claude-plugin/plugin.json`, or picking subagent transcripts up from the parent session's events). Every task touching hook registration lists that test in its packet.
- Planning: every telemetry hook entry point is wrapped from this first slice so that an internal error exits 0 without output that alters the tool call; M35 proves it (FR77).
- Planning: the per-user config written here by tests is a stand-in for the one `/harness:telemetry start` writes in M31; its file name and fields are fixed in this milestone and M31 writes the same shape.
- Trace shape: Langfuse cannot nest one trace inside another, so each top-level Claude Code session is one Langfuse trace, and each subagent's run is an observation subtree in it, under the tool call that dispatched it. FR73 labels for a subagent run (M30) therefore go on that subagent's own observation; the trace carries the main session's.
- Telemetry hooks are registered in `hooks/telemetry.json`, named by the `hooks` field of `.claude-plugin/plugin.json`; Claude Code merges it with `hooks/hooks.json`, which is unchanged.
- Per-user config shape, which M31 must write: `~/.config/harness/telemetry/config.json` = `{"enabled": true, "host": "http://127.0.0.1:<port>", "public_key": "...", "secret_key": "..."}`. This slice already stays off, silently, when `enabled` is not true or the address is not loopback, so full text can never leave the computer; the plain message for that (FR81) is M31's.
- Events Langfuse refuses for good go to `rejected.jsonl` beside the outbox, so one bad record cannot block the rest.

### Follow-ups
- For M35: the sender rewrites `sending.jsonl` after every batch, which is quadratic on a very large backlog; delivery is at-least-once, relying on stable event ids; records appended while a sender is giving up on an unreachable Langfuse wait for the next hook.
- A forked or resumed-as-new session copies earlier transcript lines into a new file, so those calls would be sent again under the new trace and counted twice in spend (not seen here; check when costs arrive in M30).
- For M35: a `Stop` or `SubagentStop` hook may wait 0.4 s for a lagging transcript and then 0.8 s for a busy session lock, so its worst case is over FR77's 1 second; and a closing hook that finds the lock busy for longer than 0.8 s loses that close, which only the next closing hook repairs.


## M30 — Every trace carries the FR73 labels and the harness version that produced it, and every model call a list-price cost from the harness's dated price table, with an unknown model sent unpriced and flagged

Status: TODO

### Outcome
Traces become usable for grouping and review: each is labelled with project, checkout kind and name, git branch, milestone id, phase, agent role, model, worker tier and task id when known, and with the harness version (commit, `<commit>-dirty`, or the plugin version string). The Langfuse session id groups all runs of one milestone by project + checkout name + milestone id, and runs with no milestone by project, checkout and skill. Each model call gets a cost from one dated price table shipped in `scripts/`, labelled as a list-price estimate. Depends on: M29. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M30-AC1: Replaying fixture sessions from a main checkout, a feature worktree on `feature/<name>`, a combined branch, a loop step, and a worker subagent dispatched with a tier and task id gives each trace the FR73 labels: project name, checkout kind and name, git branch, milestone id, phase, agent role, model, worker tier and task id when known — `.harness-dev/test-telemetry-labels.py` (FR73, AC31).
- [ ] M30-AC2: Sessions of one milestone share one Langfuse session id built from project, checkout name and milestone id; two feature checkouts with the same milestone id get different session ids; a run with no milestone is grouped by project, checkout and skill — same test (FR73, AC31).
- [ ] M30-AC3: Each model call's cost equals the hand-computed value from one dated price table in `scripts/`, keyed by model id, with 5-minute and 1-hour cache writes priced differently, and is labelled a list-price estimate; a call from a model missing from the table is sent with no cost and flagged unpriced — `.harness-dev/test-telemetry-cost.py` (FR75, AC31).
- [ ] M30-AC4: Every trace is labelled with the harness version: the plugin directory's git commit when it is a git repository, `<commit>-dirty` when the plugin has uncommitted changes on top, and the `.claude-plugin/plugin.json` version string when it is not a git repository — `.harness-dev/test-telemetry-labels.py` with git fixtures (FR87, AC38).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: `.harness-dev/measure-spend.py` (dev-only, FR64) already holds a dated `PRICES` table with separate 5-minute and 1-hour cache-write prices; the shipped table in `scripts/` may start from it, but `measure-spend.py` is not changed by this milestone.
- Planning: if phase or role labels need the loop to pass something to step sessions, the step-session environment is pinned by the guard test `.harness-dev/test-implement-loop.py::test_builder_returns_locked_down_command`; a packet that changes it lists that test and says why. The deny-list is not changed.

### Follow-ups


## M31 — `/harness:telemetry` starts, stops, reports on and switches sending off and on, and refuses plainly when Docker is missing, the port is taken or the configured address is not on this computer (fake Docker, fake Langfuse)

Status: TODO

### Outcome
The owner-run `/harness:telemetry` skill, backed by `scripts/telemetry.py`, takes `start`, `stop`, `status`, `off` and `on`. `start` checks Docker, brings up a pinned Langfuse with Docker Compose bound to loopback with data kept in volumes, creates the account, project and API keys without manual steps, and writes the address and keys to the per-user config (owner-only). Sending is gated on that config being on and naming a loopback address. All of it is proved here against a fake `docker` on `PATH` and the fake Langfuse; the real run is M32. Depends on: M29. Operational-complexity signals: none (the live-environment proof is split out into M32).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M31-AC1: `python3 scripts/telemetry.py start` with no `docker` on `PATH`, and with a fake `docker` reporting the daemon not running, prints one plain message and changes nothing (no config, no compose file, no outbox written); with the chosen port already taken it says so plainly and starts nothing — `.harness-dev/test-telemetry-command.py` (FR78, AC34).
- [ ] M31-AC2: The first `start` with a fake `docker` runs Docker Compose for a pinned Langfuse version bound only to 127.0.0.1 with data in named volumes, creates the account, project and API keys with no manual step, writes the address and keys to the per-user config under `~/.config/harness/telemetry/` (file readable only by the owner) and prints the web address and login; a second `start` keeps the same keys; text assertions show `skills/telemetry/SKILL.md` is an owner-run skill that runs `scripts/telemetry.py` with `start`, `stop`, `status`, `off` and `on` — same test (FR78).
- [ ] M31-AC3: `stop` stops Langfuse without removing its volumes; `status` reports whether Langfuse is running and reachable, its address, the number of records waiting in the outbox, when records were last sent and the date of the last review — same test, against the fake Langfuse (FR79, AC34).
- [ ] M31-AC4: After `off`, replayed hooks record and queue nothing new while records already in the outbox stay; after `on` those records are sent and later activity is recorded, with nothing from while it was off backfilled; config, Langfuse and its data are untouched by either — same test (FR80, AC34).
- [ ] M31-AC5: With the config naming a non-loopback address, sending stays off, nothing is delivered to that address, and the session shows one plain message saying so, once — same test (FR81, AC34).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: Langfuse's documented headless initialisation (organisation, project and API keys supplied as environment variables to the container on first start) is the expected route to "without manual steps"; the pinned version is chosen in this milestone and recorded in `scripts/telemetry.py`.

### Follow-ups


## M32 — A real run on this computer: `/harness:telemetry start` brings up a real local Langfuse, a real harness session appears in its web UI with its labels and nested subagents, and its data survives stop and start

Status: TODO

### Outcome
The one recorded real check the owner agreed (AC34): run on this computer against the real Docker and a real Langfuse, never in an automated test. Whatever the real Langfuse exposes that the fake did not is fixed here, with a fake-Langfuse test reproducing it. Depends on: M30, M31. This milestone owns the AC34 live run. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF; seam checked: the command's implementation is M31, so only fixes found by the live run land here.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M32-AC1: `python3 scripts/telemetry.py start` on this computer brings up the pinned Langfuse under Docker reachable only on loopback, and writes the address and keys to the per-user config with owner-only permissions; the command output, `docker compose ps` and `ls -l` of the config are recorded in `.harness/evidence/M32-live.md` (FR78, AC34).
- [ ] M32-AC2: A real harness session that dispatches at least one subagent, run with this checkout's plugin (`claude --plugin-dir /Users/ryankenny/Tools/harness-in-dev`) in a scratch harness project outside `~/Projects`, appears in the real Langfuse web UI with its FR73 labels and its subagent nested under it; the trace's web address and the Langfuse API's view of that trace are recorded in the same evidence file (FR72, FR73, AC34).
- [ ] M32-AC3: After `python3 scripts/telemetry.py stop` then `start`, that same trace is still present; the API's view after restart is recorded in the same evidence file (FR79, AC34).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: this is the only milestone that touches the owner's real Docker and real `~/.config/harness/telemetry/`. Docker 29.8.2 was installed and running at planning time. It needs several GB of memory while Langfuse runs and spends a few real model calls on the scratch session. If Docker or sign-in needs the owner, the milestone stops for the owner rather than faking the evidence.
- Planning: the per-user config written by the live run turns telemetry on for every harness project on this computer, but only copies of the harness that include telemetry send anything; the `AgenticCodingHarness` copy used by FootballGame does not until the owner updates it.

### Follow-ups


## M33 — Milestone status changes, verifier results, review verdicts, worker retries and tier escalations arrive as events on the trace of the run they happened in, derived only from what the harness already writes

Status: TODO

### Outcome
FR74's harness events, first half: the telemetry hooks derive status changes from writes to `.harness/state.json` / `.harness/milestones.md`, verifier results and review verdicts from those subagents' return contracts when they stop, and retries and tier escalations from the orchestrator re-dispatching the same task id (same tier = retry, higher tier = escalation). No agent or skill is asked to report telemetry. FR74's seven event kinds were planned as two milestones (this one and M34, which owns FR74) because one would have carried seven criteria. Depends on: M29. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M33-AC1: A fixture session whose write changes a milestone's status in `.harness/state.json` and `.harness/milestones.md` produces one status-change event (milestone, old and new status) on that session's trace — `.harness-dev/test-telemetry-events.py` (FR74, AC32).
- [ ] M33-AC2: Fixture verifier returns of PASS and FAIL each produce one verifier-result event (task, command, exit status, pass or fail) and a fixture reviewer return produces one review-verdict event (verdict, finding count, review-cycle number), read from the return contracts when those subagents stop, on the trace of the run they happened in — same test (FR74, AC32).
- [ ] M33-AC3: A fixture orchestrator that dispatches the same task id again at the same tier produces one retry event, and again at a higher tier one escalation event; a first dispatch produces neither — same test (FR74, AC32).
- [ ] M33-AC4: Text assertions show no file under `agents/` or `skills/` other than the telemetry and review-runs skills mentions telemetry or Langfuse, so no agent instruction asks for telemetry — same test (FR74, AC32).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: `agents/orchestrator.md` is capped at 720 lines by `.harness-dev/test-orchestrator-inventory.py` and must not change in this milestone; events come from hooks reading existing output.

### Follow-ups


## M34 — Each loop step's result, each usage-limit wait and each action a guard hook blocks arrive as events on the right trace, and the guard hooks and the loop decide exactly as before

Status: TODO

### Outcome
FR74's harness events, second half: `scripts/implement-loop.py` emits each step's result (`BOUNDARY` or `HUMAN` and its sentence) and each usage-limit wait (FR51) with its reset time, and the guard hooks record each block with the guard and reason, all through the outbox and without changing any decision. Owns FR74, whose first half is M33. Depends on: M33. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M34-AC1: A fixture loop run (a fake `claude` CLI as in `.harness-dev/test-implement-loop.py`) with a `BOUNDARY` step, a `HUMAN` step and a usage-limit step produces one loop-step event with its result and sentence for each step, and one usage-limit-wait event with the reset time, on the right trace — `.harness-dev/test-telemetry-loop-events.py` (FR74, AC32).
- [ ] M34-AC2: When `scripts/guard-bash.py` and `scripts/guard-after-handback.py` block a fixture action, one guard-block event with the guard and its reason is recorded on that session's trace, and each guard's output and exit status are byte-identical with telemetry on, with it off, and with the fake Langfuse down — same test (FR74, FR77, AC32).
- [ ] M34-AC3: With no telemetry config the loop and the guards write nothing under the per-user telemetry folder; `.harness-dev/test-implement-loop.py` passes, `.harness-dev/test-guard-bash.py` and `.harness-dev/test-guard-after-handback.py` pass without edits, and the loop's deny rules are unchanged — same test (FR71, FR77, AC33).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: guard tests in `.harness/guard-tests.md` pin `scripts/implement-loop.py` (deny rules, step-session environment, notification texts); packets that touch the loop list them. The guard scripts' decision paths are not edited beyond recording a block after it is decided.

### Follow-ups


## M35 — With Langfuse down, every telemetry hook still returns within a second and records wait in an owner-only outbox capped at 1 GB, then arrive once each and in order when it comes back, even from two sessions writing at once

Status: TODO

### Outcome
Telemetry never slows, blocks or fails harness work (FR77), and records survive Langfuse being unreachable (FR76): the outbox is safe under concurrent writers, owner-only, capped with oldest-first dropping that `status` reports, delivered with stable ids so nothing appears twice, and a killed session or cut-short subagent transcript leaves a trace marked incomplete, never failed. Depends on: M29, M31. Operational-complexity signals: CONCURRENCY_LIFECYCLE (concurrent outbox writers, one sender at a time); seam checked: the sending path itself is M29, so this milestone is only the failure behaviour.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M35-AC1: With the fake Langfuse down, every telemetry hook returns in under 1 second (measured by the test), the records land in the outbox with owner-only permissions on the file and folder, the session shows exactly one short warning that telemetry is waiting, and at most one sender runs at a time — `.harness-dev/test-telemetry-outbox.py` (FR76, FR77, AC33).
- [ ] M35-AC2: The default outbox cap is 1 GB (asserted); with the cap lowered through a test-only override, filling the outbox past it drops the oldest records first and `python3 scripts/telemetry.py status` shows the number dropped — same test (FR76, AC33).
- [ ] M35-AC3: When the fake Langfuse comes back, every queued record arrives in order with none duplicated, including records from two sessions replayed at the same time — same test (FR76, AC33).
- [ ] M35-AC4: Each telemetry hook entry point forced to raise internally exits 0, writes nothing that alters the tool call, and the tool call proceeds; `.harness-dev/test-guard-bash.py` and `.harness-dev/test-guard-after-handback.py` pass without edits — same test (FR77, AC33).
- [ ] M35-AC5: A session whose last hook never fired is marked incomplete (never failed) by the next hook or by `status`, with its records already in the outbox sent; a missing or cut-short subagent transcript sends what exists and marks that trace incomplete — same test (FR72, FR76).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: the test-only cap override exists so the cap can be tested without writing 1 GB; it does not change the default (FR76).

### Follow-ups


## M36 — `/harness:review-runs` reads the local Langfuse and writes a dated report in the per-user run-reviews folder with coverage, spend, recurring problems, the costliest runs and evidenced suggestions, and changes nothing else

Status: TODO

### Outcome
The owner-run review, backed by `scripts/review-runs.py`: it reads telemetry for all projects since the last review (or one project, or a date range), writes `~/.config/harness/telemetry/run-reviews/<YYYY-MM-DD>.md` (`-2`, `-3` for a later same-day review) whichever checkout it runs from, and records the review date. The script computes the figures; the skill reads the full text of the traces it cites and writes the causes and suggestions. Comparison with the previous report is M37 and verdicts M38. Depends on: M30, M33, M34, M35. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M36-AC1: `python3 scripts/review-runs.py` against fixture data in the fake Langfuse writes `~/.config/harness/telemetry/run-reviews/<today>.md` (under the test's `HOME`), a second run the same day writes `<today>-2.md`, both from a main-checkout and a feature-worktree fixture into the same folder, and records the review date in the per-user telemetry state — `.harness-dev/test-review-runs.py` (FR82, AC35).
- [ ] M36-AC2: The report has every FR83 section with figures equal to hand-computed fixture values: period and coverage (gaps, unpriced records, outbox backlog, records dropped), spend by project, role and model and cost per milestone labelled a list-price estimate, recurring problems (verifier failures, review cycles beyond the first, `BLOCKED` milestones, worker retries and escalations, tool errors, guard blocks, usage-limit stops, continuations), and the most expensive milestones and sessions with links to their Langfuse traces; `--project` and a date range narrow it; with no data since the last review it says so and suggests nothing — same test (FR82, FR83, AC35).
- [ ] M36-AC3: Text assertions show `skills/review-runs/SKILL.md` is owner-run, reads the full text of each trace it cites to explain causes, makes every suggestion state its evidence (numbers and trace links), expected benefit and risk, and closes by naming the report, suggesting `/harness:roast-requirements` for chosen suggestions, and telling the owner to `/clear` — same test (FR83, FR84, AC35).
- [ ] M36-AC4: Comparing snapshots of the checkout it runs from and of the per-user folder before and after the review shows only the new report and the review date changed — same test (FR84, AC35).
- [ ] M36-AC5: Text assertions show nothing in `agents/`, `skills/implement/`, `skills/implement-loop/` or the system prompt `scripts/implement-loop.py` appends runs the review — same test (FR84, AC35).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: FR82 and the later owner decision put reports in the one per-user folder; the earlier "report under `.harness/run-reviews/`" line in the first 24 Dec decision block is superseded by it.

### Follow-ups


## M37 — The review compares its headline figures per milestone with the newest earlier report, from whichever project it was written, and lists the harness changes between the two reports' versions

Status: TODO

### Outcome
The report finds the newest earlier report in the per-user `run-reviews/` folder and shows spend, cost per milestone and the per-milestone rate of each FR83 problem side by side; it states the harness version(s) it covers and lists the plugin's commits between the previous report's version and the current one, grouped by requirements batch, or names both versions when there is no git history. Depends on: M36. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M37-AC1: With a previous report in the per-user folder written from a different project fixture, the new report shows spend, cost per milestone and the per-milestone rate of each FR83 problem side by side, previous and current — `.harness-dev/test-review-compare.py` (FR88, AC38).
- [ ] M37-AC2: With no earlier report, the report says it is the first review and has no comparison section — same test (FR88, AC38).
- [ ] M37-AC3: The report states the harness version(s) it covers, with a `<commit>-dirty` version shown as a separate version, and with a fixture git history of the plugin lists the commits between the previous report's version and the current one grouped by requirements batch — same test (FR87, FR89, AC38).
- [ ] M37-AC4: With a plugin directory that is not a git repository, the report names both versions and says plainly that no change history is available — same test (FR89, AC38).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.

### Follow-ups


## M38 — The review gives each listed harness change and each earlier suggestion one verdict with before and after figures and trace links, splitting runs by harness version

Status: TODO

### Outcome
For each change M37 lists and each suggestion in the previous report, the review states the intended effect taken from what is already written and gives one verdict (worked, partly worked, no effect seen, made things worse, too little data, intent unclear) with before/after per-milestone figures and example trace links. Runs are split by their FR87 version label, not by date; batches arriving in one update share one joint verdict. The script computes the split, the figures, too little data, intent unclear and the joint grouping; the skill judges among the other verdicts from those figures. Depends on: M37. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M38-AC1: With fixture traces from two harness versions, a previous report with suggestions and a fixture plugin git history, each listed change and each earlier suggestion gets its intended effect quoted from the batch goal, requirements, commit messages or earlier suggestion, exactly one of the six verdicts, before and after per-milestone figures and example trace links; text assertions show `skills/review-runs/SKILL.md` never guesses an intent — `.harness-dev/test-review-verdicts.py` (FR90, AC38).
- [ ] M38-AC2: Runs whose dates overlap across the two versions are split into before and after by their version labels, not by date — same test (FR90, AC38).
- [ ] M38-AC3: A change with fewer than 5 milestones on either side gets **too little data**, and one with no written intent gets **intent unclear** — same test (FR90, AC38).
- [ ] M38-AC4: Two batches arriving in one harness update get one joint verdict that says plainly their effects cannot be told apart — same test (FR90, AC38).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.

### Follow-ups


## M39 — Closing a milestone suggests `/harness:review-runs` once a review is due, and the README explains telemetry, its controls and the review

Status: TODO

### Outcome
When a milestone becomes `DONE` with telemetry on and, since the last review, at least 10 milestones have become `DONE` across all projects or at least 7 days have passed, the closing message carries one line suggesting `/harness:review-runs`, at most once a day. The README documents the whole batch, so it is written last. Depends on: M33 (status-change events counted as DONE), M36 (review date), M38. Operational-complexity signals: MULTIPLE_OUTCOMES (the nudge and the README); seam checked: the README describes every milestone of the batch, so it belongs at its end, and the nudge alone is too small for its own milestone.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M39-AC1: The nudge entry point used by the implement skill's DONE step prints the one suggestion line when, since the last review, 10 milestones have become `DONE` across fixture projects, or 7 days have passed; it prints nothing at 9 milestones and 6 days, and nothing when telemetry is off or there is no config — `.harness-dev/test-telemetry-nudge.py` (FR85, AC36).
- [ ] M39-AC2: A second milestone becoming `DONE` on the same day as a nudge prints no line; the next day it does again — same test (FR85, AC36).
- [ ] M39-AC3: Text assertions show the closing message of the DONE step in `skills/implement/SKILL.md` includes that line when the nudge prints one — same test (FR85, AC36).
- [ ] M39-AC4: Text assertions show `README.md` documents setup (`/harness:telemetry start`, Docker needed, memory use), what is sent (full text, kept on this computer), cost as a list-price estimate, `stop`, `status`, `off` and `on`, the outbox and its cap, where reports are kept, the review skill with its comparison with the previous report and its verdicts on harness changes, and the nudge — `.harness-dev/test-readme-telemetry.py` (FR86, AC37).
- [ ] M39-AC5: With no telemetry config, every `.harness-dev/test-*.py` passes, with the tests that existed before this batch unchanged — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR71, AC37).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.

### Follow-ups

