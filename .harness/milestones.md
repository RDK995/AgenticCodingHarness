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

Detail: `.harness/archive/M28.md`

## M29 — With a telemetry config present, a session in a harness project is sent live through the plugin's hooks to a fake local Langfuse as one trace of its model calls and tool calls, subagents nested under their parent; without the config or `.harness/` nothing is sent

Status: DONE

Detail: `.harness/archive/M29.md`

## M30 — Every trace carries the FR73 labels and the harness version that produced it, and every model call a list-price cost from the harness's dated price table, with an unknown model sent unpriced and flagged

Status: DONE

Detail: `.harness/archive/M30.md`

## M31 — `/harness:telemetry` starts, stops, reports on and switches sending off and on, and refuses plainly when Docker is missing, the port is taken or the configured address is not on this computer (fake Docker, fake Langfuse)

Status: DONE

Detail: `.harness/archive/M31.md`

## M32 — A real run on this computer: `/harness:telemetry start` brings up a real local Langfuse, a real harness session appears in its web UI with its labels and nested subagents, and its data survives stop and start

Status: DONE

Detail: `.harness/archive/M32.md`

## M33 — Milestone status changes, verifier results, review verdicts, worker retries and tier escalations arrive as events on the trace of the run they happened in, derived only from what the harness already writes

Status: DONE

### Outcome
FR74's harness events, first half: the telemetry hooks derive status changes from writes to `.harness/state.json` / `.harness/milestones.md`, verifier results and review verdicts from those subagents' return contracts when they stop, and retries and tier escalations from the orchestrator re-dispatching the same task id (same tier = retry, higher tier = escalation). No agent or skill is asked to report telemetry. FR74's seven event kinds were planned as two milestones (this one and M34, which owns FR74) because one would have carried seven criteria. Depends on: M29. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M33-AC1: A fixture session whose write changes a milestone's status in `.harness/state.json` and `.harness/milestones.md` produces one status-change event (milestone, old and new status) on that session's trace — `.harness-dev/test-telemetry-events.py` (FR74, AC32).
- [x] M33-AC2: Fixture verifier returns of PASS and FAIL each produce one verifier-result event (task, command, exit status, pass or fail) and a fixture reviewer return produces one review-verdict event (verdict, finding count, review-cycle number), read from the return contracts when those subagents stop, on the trace of the run they happened in — same test (FR74, AC32).
- [x] M33-AC3: A fixture orchestrator that dispatches the same task id again at the same tier produces one retry event, and again at a higher tier one escalation event; a first dispatch produces neither — same test (FR74, AC32).
- [x] M33-AC4: Text assertions show no file under `agents/` or `skills/` other than the telemetry and review-runs skills mentions telemetry or Langfuse, so no agent instruction asks for telemetry — same test (FR74, AC32).

### Baseline
89af3c33acbc67c8ce348e3c76e40575e5192db1 on m33-harness-events

### Evidence
- T1 — status-change events: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M33-T1-verifier.log. Logs: `.harness/evidence/M33-T1-worker.log`.
- T2 — verifier-result and review-verdict events: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M33-T2-verifier.log.
- T3 — retry and escalation events: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M33-T3-verifier.log.
- M33-AC1: T1 (159c0ab): .harness-dev/test-telemetry-events.py test_one_status_change_event_on_the_session_trace drives the registered hook commands against FakeLangfuse; exactly one status-change event, traceId = session, metadata M1 IN_PROGRESS -> REVIEW; subagent write parented to its span. Verifier: 4 OK, exit 0 (.harness/evidence/M33-T1-verifier.log)
- M33-AC2: T2 (a07f40b), tightened T3 (6e86701): SubagentReturnTests — PASS and FAIL verifier stops each give one verifier-result (task, command, exit_status, result, passed) under their own span; reviewer stop gives one review-verdict (verdict, findings 6, review_cycle 2); traceId = session on every event; navigator and unparsable returns give none. Verifier: 6 OK then 8 OK, exit 0; mutation disabling derivation fails the tests (.harness/evidence/M33-T2-verifier.log, M33-T3-verifier.log)
- M33-AC3: T3 (6e86701): DispatchTests.test_retry_and_escalation_from_redispatch — first worker dispatch of M9-T2 nothing, same tier one retry, sonnet one escalation (Cheap -> Mid); repeated tool_use_id adds nothing; other task / verifier dispatch nothing. Verifier: 8 OK, exit 0; five mutations each fail (.harness/evidence/M33-T3-verifier.log)
- M33-AC4: T1 (159c0ab): NoAgentAsksForTelemetryTests.test_only_telemetry_and_review_runs_skills_mention_it walks agents/ and skills/; only skills/telemetry/SKILL.md matches telemetry|langfuse. Verifier ran the scan independently with the same result (.harness/evidence/M33-T1-verifier.log)

### Validation
Milestone validation, for the reviewer to run once: `for t in .harness-dev/test-*.py; do python3 "$t" || echo "FAIL $t"; done`. Not run in this phase. Targeted per task (verifier): `python3 .harness-dev/test-telemetry-events.py && python3 .harness-dev/test-telemetry-send.py` — events 4 OK (T1), 6 OK (T2), 8 OK (T3), send 16 OK each time, exit 0; mutations disabling each derivation fail the new tests (T2, T3). Evidence: `.harness/evidence/M33-T1-verifier.log`, `M33-T2-verifier.log`, `M33-T3-verifier.log`.

### Review
- Cycle 1 — Mid (sonnet), reason ORDINARY_IMPLEMENTATION (highest task Mid/sonnet); diff 89af3c3..5fa1f62, whole milestone. Verdict PASS: AC1-AC4 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. No report file (PASS). Reviewer ran every .harness-dev/test-*.py once; test-design-options-page.py timed out (headless Chrome, 60s) and passed on rerun (7 OK), judged an unrelated flake — .harness/evidence/M33-review.log.

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: `agents/orchestrator.md` is capped at 720 lines by `.harness-dev/test-orchestrator-inventory.py` and must not change in this milestone; events come from hooks reading existing output.

### Follow-ups
- A continuation (a fresh worker at the same tier after `CONTINUE`, which spends no ladder rung) is counted as a `retry`, because FR74 defines retry as any same-tier re-dispatch of a task id. If the owner wants continuations told apart, that is a requirements change.
- Retry/escalation and status-change derivation is per Claude Code session: a task re-dispatched in a later loop step (a new session) starts its count afresh.

## M34 — Each loop step's result, each usage-limit wait and each action a guard hook blocks arrive as events on the right trace, and the guard hooks and the loop decide exactly as before

Status: REVIEW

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
31853cc679e3fe76a57d0332b1b719f5095644a2 on m34-loop-and-guard-events

### Evidence
- T1 — guard-block events: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M34-T1-verifier.log. Logs: `.harness/evidence/M34-T1-worker.log`.
- T2 — loop-step and usage-limit-wait events: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M34-T2-verifier.log. Logs: `.harness/evidence/M34-T2-worker.log`.
- M34-AC1: T2 (dfce366): LoopEventTests.test_each_step_and_wait_is_one_event_on_that_steps_session_trace runs BOUNDARY, usage-limit and HUMAN steps with a fake claude: three loop-step events with result and sentence, one usage-limit-wait with the reset time, each on the trace equal to that step's --session-id (.harness/evidence/M34-T2-verifier.log, 13 OK)
- M34-AC2: T1 (f01aae2): GuardBlockTests: one guard-block event per block with guard and reason on the session trace; stdout, stderr and exit status byte-identical with no config, off, on and Langfuse down (.harness/evidence/M34-T1-verifier.log, 10 OK)
- M34-AC3: T1 (f01aae2), T2 (dfce366): no-config runs of guards and loop create no telemetry folder; test-implement-loop.py 115 OK, test-guard-bash.py 10 OK and test-guard-after-handback.py 7 OK unedited; deny rules equal the written-out baseline list (.harness/evidence/M34-T2-verifier.log)

### Validation
Milestone validation, for the reviewer to run once: `for t in .harness-dev/test-*.py; do python3 "$t" || echo "FAIL $t"; done`. Not run in this phase. Targeted per task (verifier): `python3 .harness-dev/test-telemetry-loop-events.py && python3 .harness-dev/test-implement-loop.py && python3 .harness-dev/test-guard-bash.py && python3 .harness-dev/test-guard-after-handback.py` — 13, 115, 10 and 7 OK, exit 0; at T1 also test-telemetry-send.py 16 OK and test-telemetry-events.py 8 OK. Evidence: `.harness/evidence/M34-T1-verifier.log`, `M34-T2-verifier.log`.

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: guard tests in `.harness/guard-tests.md` pin `scripts/implement-loop.py` (deny rules, step-session environment, notification texts); packets that touch the loop list them. The guard scripts' decision paths are not edited beyond recording a block after it is decided.
- Implementation: with telemetry on, the loop starts each step with its own `--session-id <uuid>` so its events land on that session's trace; with telemetry off the command line is as before. `result` is `NONE` when a session printed no result line (such as a usage-limit stop); `sentence` is then the driver's outcome.
- Implementation: `.harness-dev/test-implement-loop.py` now runs with a temporary `HOME`, so its drivers cannot write to the owner's real telemetry folder. No assertion changed.

### Follow-ups
- `settle()`/`pending()` in `.harness-dev/test-telemetry-send.py` checks that a file exists and then reads its size; the sender can delete it in between (T2 worker saw one FileNotFoundError before its change, not since). Possible rare flake.
- `scripts/guard-bash.py` reads a heredoc line starting with `while` (e.g. Python source) as a shell poll loop and denies it. Existing rule, not changed here.
- The `--session-id` flag is confirmed from `claude --help` and by fake-CLI tests only; no real `claude` step has been run with it.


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

