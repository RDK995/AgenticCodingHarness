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

Detail: `.harness/archive/M33.md`

## M34 — Each loop step's result, each usage-limit wait and each action a guard hook blocks arrive as events on the right trace, and the guard hooks and the loop decide exactly as before

Status: DONE

Detail: `.harness/archive/M34.md`

## M35 — With Langfuse down, every telemetry hook still returns within a second and records wait in an owner-only outbox capped at 1 GB, then arrive once each and in order when it comes back, even from two sessions writing at once

Status: DONE

### Outcome
Telemetry never slows, blocks or fails harness work (FR77), and records survive Langfuse being unreachable (FR76): the outbox is safe under concurrent writers, owner-only, capped with oldest-first dropping that `status` reports, delivered with stable ids so nothing appears twice, and a killed session or cut-short subagent transcript leaves a trace marked incomplete, never failed. Depends on: M29, M31. Operational-complexity signals: CONCURRENCY_LIFECYCLE (concurrent outbox writers, one sender at a time); seam checked: the sending path itself is M29, so this milestone is only the failure behaviour.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M35-AC1: With the fake Langfuse down, every telemetry hook returns in under 1 second (measured by the test), the records land in the outbox with owner-only permissions on the file and folder, the session shows exactly one short warning that telemetry is waiting, and at most one sender runs at a time — `.harness-dev/test-telemetry-outbox.py` (FR76, FR77, AC33).
- [x] M35-AC2: The default outbox cap is 1 GB (asserted); with the cap lowered through a test-only override, filling the outbox past it drops the oldest records first and `python3 scripts/telemetry.py status` shows the number dropped — same test (FR76, AC33).
- [x] M35-AC3: When the fake Langfuse comes back, every queued record arrives in order with none duplicated, including records from two sessions replayed at the same time — same test (FR76, AC33).
- [x] M35-AC4: Each telemetry hook entry point forced to raise internally exits 0, writes nothing that alters the tool call, and the tool call proceeds; `.harness-dev/test-guard-bash.py` and `.harness-dev/test-guard-after-handback.py` pass without edits — same test (FR77, AC33).
- [x] M35-AC5: A session whose last hook never fired is marked incomplete (never failed) by the next hook or by `status`, with its records already in the outbox sent; a missing or cut-short subagent transcript sends what exists and marks that trace incomplete — same test (FR72, FR76).

### Baseline
bac1c7da20a81ffead4772130523928f7f908584 on m35-telemetry-outbox

### Evidence
- T1 — segmented outbox with a 1 GB cap and a dropped count: Top (opus), attempt 4 Top PASS — routed Top: DIFFICULT_CONCURRENCY. Verifier: .harness/evidence/M35-T1-verifier.log. Logs: `.harness/evidence/M35-T1-worker.log`.
- T2 — hooks bounded under 1 second, one waiting warning, broken telemetry harmless: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M35-T2-verifier.log. Logs: `.harness/evidence/M35-T2-worker.log`.
- T3 — killed sessions and cut-short subagents marked incomplete: Mid (sonnet), attempt 4 Top PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M35-T3-verifier.log. Logs: `.harness/evidence/M35-T3-worker-a4.log`.
- M35-AC1: LangfuseDown tests (each of the seven events under 1 s, 0600/0700 modes, one warning, max 1 sender sampled; also a server that never answers and a held lock): .harness/evidence/M35-T2-verifier.log, rerun in M35-T3-verifier.log
- M35-AC2: Cap tests (default 1_000_000_000 asserted; lowered cap keeps the newest contiguous records; status prints the dropped number): .harness/evidence/M35-T1-verifier.log
- M35-AC3: ComesBack.test_every_queued_record_arrives_once_and_in_order (two sessions at once, queued order kept, no id twice, same result as with Langfuse up): .harness/evidence/M35-T2-verifier.log
- M35-AC4: Broken tests (seven events x four breakages, failing fork and pipe; guards' output unchanged); test-guard-bash.py 10 OK and test-guard-after-handback.py 7 OK, both unedited: .harness/evidence/M35-T2-verifier.log, M35-T3-verifier.log
- M35-AC5: Incomplete-mark tests (marked by another session's hook and by status with queued records and unread tail sent; missing and cut-short subagent transcripts; healed; never an error level): .harness/evidence/M35-T3-verifier.log

### Validation
- `python3 .harness-dev/test-telemetry-outbox.py && python3 .harness-dev/test-telemetry-records.py && python3 .harness-dev/test-telemetry-labels.py && python3 .harness-dev/test-telemetry-cost.py && python3 .harness-dev/test-telemetry-send.py && python3 .harness-dev/test-telemetry-command.py && python3 .harness-dev/test-telemetry-events.py && python3 .harness-dev/test-telemetry-outbox-send.py && python3 .harness-dev/test-telemetry-loop-events.py && python3 .harness-dev/test-guard-bash.py && python3 .harness-dev/test-guard-after-handback.py` (tasks T1-T3): PASS (verifier at T3: 58, 18, 53, 13, 16, 20, 8, 27, 13, 10 and 7 OK, exit 0)
- `for t in .harness-dev/test-*.py; do python3 "$t" || echo "FAIL $t"; done` (milestone (reviewer runs once)): not run in this phase

### Review
- Cycle 1 — Top (opus), reason DIFFICULT_CONCURRENCY (highest task Top/opus); diff bac1c7d..41613c5, whole milestone. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 2 OPTIONAL (recorded under Follow-ups). No report file (PASS). Reviewer ran every .harness-dev/test-*.py once, all passed — .harness/evidence/M35-review.log.

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: the test-only cap override exists so the cap can be tested without writing 1 GB; it does not change the default (FR76).
- Outbox split into segment files (4 MB): the cap is enforced by deleting whole files, oldest first, so a hook never rewrites a large file and the sender no longer rereads the whole backlog. 1 GB is 1,000,000,000 bytes. Test-only override: `HARNESS_TELEMETRY_TEST_OUTBOX_CAP`.
- The hook forks: a detached child (60 s at most) does the work and the parent waits at most 0.6 s for it. This keeps the hook under 1 second with a large transcript or a busy lock. The child is short-lived, so FR72's "no long-running telemetry process" still holds.
- `ensure_sender` hands its held lock to the new sender, so two can never start at once.
- "Last hook never fired" is judged as: no `SessionEnd` and nothing written for 1 hour. A wrong guess heals at that session's next hook (`incomplete: false`). Sessions last seen while sending was off are not tracked.
- A subagent is a span inside its session's trace (M29), so an incomplete one marks both its span and the session's trace. Complete means its last line is a finished assistant message or a `SubagentHandback` result; 295 of 300 real transcripts on this computer end that way. A `SubagentStop` with an empty `agent_type` and no files is taken as a Claude Code helper and ignored.
- One existing assertion was extended: `.harness-dev/test-telemetry-labels.py` `test_nested_worker_verifier_and_session_fallback` closes a subagent that never replied, so its span now carries the mark. The exact comparison stays.
- T3: attempt 3 (Mid) BLOCKED on that test, attempt 4 (Top) PASS.

### Follow-ups
- Cap overshoot: while one slow delivery is in progress the outbox can pass the cap until the sender finishes that file, because only the holder of sender.lock may delete the oldest file.
- A real Langfuse was not used: that it merges a lifted incomplete mark by event time is assumed (the harness moves the event 1 ms later per flip). Check once against the live one.
- The telemetry skill text and README do not yet mention `Records dropped` or the incomplete marks (README points belong to the README milestone, FR86).
- Review cycle 1, OPTIONAL: the broken-telemetry tests never break the new `telemetry_sessions` module; the catch-all in `main()` of `scripts/telemetry-hook.py` covers it today, but no test would catch a regression. Suggested: add `"telemetry_sessions"` to `MODULES` in `.harness-dev/test-telemetry-outbox.py`.
- Review cycle 1, OPTIONAL: `say_waiting` in `scripts/telemetry-hook.py` reads the `waiting` flag the last sender left, so a new session's first hook can warn that Langfuse is not taking records after it has come back (found by reading, not reproduced; no records affected). Suggested: reword to "at the last try", or ignore a flag older than the latest attempt.

## M36 — `/harness:review-runs` reads the local Langfuse and writes a dated report in the per-user run-reviews folder with coverage, spend, recurring problems, the costliest runs and evidenced suggestions, and changes nothing else

Status: REVIEW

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
b126d510bf8d09e12fe61a38e4d1e19ddd892bb1 on m36-review-runs-report

### Evidence
- T1 — The review reads the period, writes a dated report with coverage and records the date: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M36-T1-verifier.log`.
- T2 — The report shows spend, recurring problems and the most expensive milestones and sessions: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M36-T2-verifier.log`.
- T3 — /harness:review-runs is an owner-run skill that explains causes from full traces and writes evidenced suggestions: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M36-T3-verifier.log`.
- M36-AC1: test_first_report and test_reports_review_date_and_nothing_else_changes (main checkout and linked feature worktree, <today>.md, -2, -3 in one folder, last_review and reviewed_to recorded): .harness/evidence/M36-T1-verifier.log, rerun in M36-T3-verifier.log
- M36-AC2: Figures, Narrowing, Coverage and NoData tests (hand-computed literals for every spend table and all nine problem kinds; narrowing by project and dates; no data): .harness/evidence/M36-T2-verifier.log, M36-T3-verifier.log; coverage first run in M36-T1-verifier.log
- M36-AC3: ReviewSkillText tests on skills/review-runs/SKILL.md: .harness/evidence/M36-T3-verifier.log
- M36-AC4: test_reports_review_date_and_nothing_else_changes (path, content and mode snapshots of both checkouts, the plugin's scripts and the per-user folder): .harness/evidence/M36-T1-verifier.log, rerun in M36-T3-verifier.log
- M36-AC5: ReviewRunsStaysOutOfTheLoop tests: .harness/evidence/M36-T3-verifier.log
- C1 — F1: a later review cycle that passes counts as a cycle beyond the first: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M36-C1-verifier.log`.
- C2 — F2, F4, F5: real orchestrator hand-offs count as continuations; unpriced milestones left out of the average; refused count says its span: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M36-C2-verifier.log`.
- M36-AC2: Cycle-1 corrections: review verdicts built by the real producer (test_later_cycle_that_passes, test_two_failed_cycles_then_a_pass, test_failed_cycle_before_the_period) and real orchestrator hand-offs counted (test_orchestrator_hand_back_that_starts_with_continue_is_a_continuation): .harness/evidence/M36-C1-verifier.log, M36-C2-verifier.log

### Validation
- `python3 .harness-dev/test-review-runs.py` (tasks T1-T3, corrections C1, C2): PASS (verifier at C2: 49 OK, exit 0)
- `python3 .harness-dev/test-telemetry-outbox-send.py && python3 .harness-dev/test-telemetry-send.py && python3 .harness-dev/test-telemetry-command.py` (shared fake Langfuse): PASS (verifier at T1: 27, 16 and 20 OK, exit 0)
- `for t in .harness-dev/test-*.py; do python3 "$t" || echo "FAIL $t"; done` (milestone (reviewer runs once)): PASS (cycle-1 review at 4ff00d1, no FAIL lines, `.harness/evidence/M36-review.log`); not rerun after the corrections

### Review
Cycle 1 — Mid (sonnet), report `.harness/reviews/M36-cycle1.md`, log `.harness/evidence/M36-review.log` — CHANGES REQUIRED: AC1, AC3-AC5 PASS, AC2 FAIL; F1, F2 IMPORTANT, F3-F5 OPTIONAL.
Pre-correction: 4ff00d10fea3f85c7cf0e79c6d584f45722cd24c
Corrections: F1 → C1 (1f5152e); F2, F4, F5 → C2 (33762d0); F3 (OPTIONAL) not changed, recorded as a known limit under Follow-ups. Tiers, attempts and logs are under Evidence.
Files changed by corrections (`git diff --name-only 4ff00d1 HEAD`, excluding `.harness/`): `scripts/review_report.py` (F1, F4, F5), `scripts/telemetry_read.py` (F1, F2), `.harness-dev/test-review-runs.py` (F1; tests for F2, F4, F5). No correction changed a file that no finding named. `scripts/telemetry_read.py` is named by F2 only; F1's correction also changed it, to read verdicts from before the period. The shared fake Langfuse is unchanged.
Failed last cycle: none

### Review Cycles
1

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Planning: FR82 and the later owner decision put reports in the one per-user folder; the earlier "report under `.harness/run-reviews/`" line in the first 24 Dec decision block is superseded by it.
- Planning (M36): `last_review` records every review; only a full review (no `--project`, `--from`, `--to`) moves `reviewed_to`, the next default start, so a one-project review never makes the next full review skip other projects. Records still waiting in the outbox are reported as not in the figures.
- T1 and T2 share one commit: T1 was verified on its own, but its commit failed on a mistyped record command (orchestrator error) and T2 was built on the uncommitted tree.
- A continuation is read from a subagent's `SubagentHandback` message when it made one, else from its last model call's text; many real subagents answer only through the hand-back. This extends T2's packet and is accepted.

### Follow-ups
- Not run against a real Langfuse: the read endpoints follow the 3.29.0 API spec and source, but metadata parsing, `htmlPath` and paging are only proven on the fake. Run one real review and check it.
- Records still in the outbox at a full review, dated before it, are in no later default review; the report counts them as waiting and `--from` brings them back.
- M39: `ReviewRunsStaysOutOfTheLoop` forbids the word `review-runs` anywhere in `agents/`, `skills/implement/` and `skills/implement-loop/`. If the due reminder's text goes there, narrow the test to instructions that run the review.
- `test-combine-features.py` had one temporary-folder cleanup error (`Directory not empty`) in a full run at T3; the class passed on its own. Suspected flaky, not confirmed on the unmodified tree.
- A full review sets the next default start to now, so a record that began earlier but was not yet sent (a call still in progress in a live session) is in no later default review (cycle-1 F3, OPTIONAL). Run the review with no loop working, or use `--from` to read that time again.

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

