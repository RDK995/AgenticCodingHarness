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

Detail: `.harness/archive/M35.md`

## M36 — `/harness:review-runs` reads the local Langfuse and writes a dated report in the per-user run-reviews folder with coverage, spend, recurring problems, the costliest runs and evidenced suggestions, and changes nothing else

Status: DONE

Detail: `.harness/archive/M36.md`

## M37 — The review compares its headline figures per milestone with the newest earlier report, from whichever project it was written, and lists the harness changes between the two reports' versions

Status: DONE

Detail: `.harness/archive/M37.md`

## M38 — The review gives each listed harness change and each earlier suggestion one verdict with before and after figures and trace links, splitting runs by harness version

Status: DONE

Detail: `.harness/archive/M38.md`

## M39 — Closing a milestone suggests `/harness:review-runs` once a review is due, and the README explains telemetry, its controls and the review

Status: DONE

### Outcome
When a milestone becomes `DONE` with telemetry on and, since the last review, at least 10 milestones have become `DONE` across all projects or at least 7 days have passed, the closing message carries one line suggesting `/harness:review-runs`, at most once a day. The README documents the whole batch, so it is written last. Depends on: M33 (status-change events counted as DONE), M36 (review date), M38. Operational-complexity signals: MULTIPLE_OUTCOMES (the nudge and the README); seam checked: the README describes every milestone of the batch, so it belongs at its end, and the nudge alone is too small for its own milestone.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M39-AC1: The nudge entry point used by the implement skill's DONE step prints the one suggestion line when, since the last review, 10 milestones have become `DONE` across fixture projects, or 7 days have passed; it prints nothing at 9 milestones and 6 days, and nothing when telemetry is off or there is no config — `.harness-dev/test-telemetry-nudge.py` (FR85, AC36).
- [x] M39-AC2: A second milestone becoming `DONE` on the same day as a nudge prints no line; the next day it does again — same test (FR85, AC36).
- [x] M39-AC3: Text assertions show the closing message of the DONE step in `skills/implement/SKILL.md` includes that line when the nudge prints one — same test (FR85, AC36).
- [x] M39-AC4: Text assertions show `README.md` documents setup (`/harness:telemetry start`, Docker needed, memory use), what is sent (full text, kept on this computer), cost as a list-price estimate, `stop`, `status`, `off` and `on`, the outbox and its cap, where reports are kept, the review skill with its comparison with the previous report and its verdicts on harness changes, and the nudge — `.harness-dev/test-readme-telemetry.py` (FR86, AC37).
- [x] M39-AC5: With no telemetry config, every `.harness-dev/test-*.py` passes, with the tests that existed before this batch unchanged — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR71, AC37).

### Baseline
e1bacde8bed3a2ceb51ed633af9455ce5e11c810 on m39-review-nudge

### Evidence
- T1 — The nudge script and the DONE step that relays its line: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M39-T1-verifier.log`.
- T2 — README section on telemetry, its controls, the review and the nudge: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M39-T2-verifier.log`.
- T3 — Proof that the tests from before the batch pass unedited; stricter README assertion for on: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M39-T3-verifier.log`.
- M39-AC1: T1 (8ac368c): test-telemetry-nudge.py 18 OK, classes Due and Silent (.harness/evidence/M39-T1-verifier.log)
- M39-AC2: T1 (8ac368c): test_once_a_day and test_two_processes_at_once_print_one_line (.harness/evidence/M39-T1-verifier.log)
- M39-AC3: T1 (8ac368c): class DoneStep over skills/implement/SKILL.md; the guard ReviewRunsStaysOutOfTheLoop still passes (.harness/evidence/M39-T1-verifier.log)
- M39-AC4: T2 (a588277) and T3: test-readme-telemetry.py 18 OK (.harness/evidence/M39-T2-verifier.log, .harness/evidence/M39-T3-verifier.log)
- M39-AC5: T3, partial: since f7f49f4 only test-implement-loop.py is modified among the earlier tests, and its original version passes unedited against this code with an empty HOME, 115 OK (.harness/evidence/M39-T3-verifier.log). The full loop over every test is left for the reviewer to run once
- M39-AC5: C1 (b6de513), after cycle-1 F1: test-telemetry-events.py 8 OK unedited, test-telemetry-nudge.py 18 OK, test-review-runs.py 49 OK (.harness/evidence/M39-C1-verifier.log). The cycle-1 review ran all 61 files and only test-telemetry-events.py failed (.harness/evidence/M39-review.log). The full loop has not been re-run since the correction
- M39-AC5: cycle-2 review at 48e4b07: all 61 files exit 0 with the normal HOME (which has a telemetry config). With an empty HOME the loop stopped once at test-implement-loop.py on a temporary-directory cleanup error (OSError: Directory not empty); that file then passed 115 of 115 and every file after it passed. The pre-batch test-implement-loop.py (f7f49f4) passes unedited with an empty HOME, 115 of 115 (.harness/evidence/M39-review-cycle2.log)
- C1 — F1: the nudge script renamed to scripts/review-nudge.py: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M39-C1-verifier.log`.

### Validation
- `python3 .harness-dev/test-telemetry-nudge.py && python3 .harness-dev/test-readme-telemetry.py` (tasks T1-T3): PASS (verifiers: 18 and 18 OK, exit 0)
- `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (milestone (reviewer runs once)): FAIL in review cycle 1 (60 of 61 files pass; test-telemetry-events.py fails, F1). Cycle 2 at 48e4b07: PASS, 61 files exit 0 with the normal HOME; with an empty HOME one cleanup error in test-implement-loop.py stopped the loop, and that file and all after it passed when rerun; `.harness/evidence/M39-review-cycle2.log`
- `python3 .harness-dev/test-telemetry-events.py && python3 .harness-dev/test-telemetry-nudge.py && python3 .harness-dev/test-review-runs.py` (correction C1): PASS (verifier: 8, 18 and 49 OK, exit 0)

### Review
- Cycle 1 — Mid (sonnet), whole milestone e1bacde..54af714. Verdict CHANGES REQUIRED: AC1-AC4 PASS, AC5 FAIL; 1 BLOCKER (F1). Report `.harness/reviews/M39-cycle1.md`, log `.harness/evidence/M39-review.log`.
Pre-correction: 54af714013046942c364470a46747579031c9ce0
Corrections: F1 → C1 (b6de513), Cheap (haiku) attempt 1 PASS: `scripts/telemetry-nudge.py` renamed to `scripts/review-nudge.py`; the guard test was not edited. Added it to `.harness/guard-tests.md`.
Files changed by corrections (`git diff --name-only 54af714 HEAD`, excluding `.harness/`): `scripts/telemetry-nudge.py` → `scripts/review-nudge.py`, `skills/implement/SKILL.md`, `.harness-dev/test-telemetry-nudge.py` (all F1). No correction changed a file that no finding named.
Failed last cycle: `.harness-dev/test-telemetry-events.py::NoAgentAsksForTelemetryTests.test_only_telemetry_and_review_runs_skills_mention_it`
- Cycle 2 — Mid (sonnet), the review floor (correction task Cheap); correction diff 54af714..48e4b07. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 1 OPTIONAL (recorded under Follow-ups). No report file (PASS). Log `.harness/evidence/M39-review-cycle2.log`.

### Review Cycles
1

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Implementation: the milestones since the last review are counted by the nudge script itself, in the per-user `state.json` (`nudge_done`, `nudge_day`), not by reading status-change events back from Langfuse as the outcome's dependency note suggests. Langfuse may be stopped when a milestone closes, and events may still be waiting in the outbox. While telemetry is off nothing is counted (FR80).
- Implementation: "last review" is `last_review`, which every review sets, including one narrowed to a project or dates. With no review yet, the 7 days run from the first recorded milestone.
- Implementation: `skills/implement/SKILL.md` does not name the review command; the script's line does. The guard `ReviewRunsStaysOutOfTheLoop` (M36-AC5) forbids the name there.
- Implementation: AC5 "unchanged": M34 edited one earlier test, `test-implement-loop.py`, to give it a temporary HOME. So its original version was also run, unedited, against this code; it passes.

### Follow-ups
- The unattended loop: a step's closing message goes to the loop's log, not to the phone notification, so a line printed there can go unseen and still uses up that day's nudge. FR85 asks only for the closing message.
- The count starts with the first milestone closed by this version with telemetry on. Milestones that became DONE earlier are only in Langfuse and are not counted.
- If the DONE step is repeated for an old milestone after a review, that milestone counts once more.
- Cycle-2 review (OPTIONAL): `test_fully_planned_requirements_start` (`.harness-dev/test-implement-loop.py:1283`) failed once during cleanup with `OSError: Directory not empty` on `project/.harness/loop` and did not recur. The likely cause, not confirmed, is the detached loop still writing. Have the test wait for that loop to exit before the directory is removed.
- After M39 (PR #39 review, P2): a full review no longer moves `reviewed_to` while records are waiting in the outbox, so the next full review covers that period again; its report may overlap the one before. This closes M36's follow-up on waiting records. A call in progress during a review, M36's other follow-up, is covered too (PR #42 review): `reviewed_to` moves only to the earliest work an open session has not sent yet.

## M40 — A slow test's pass by the verifier is saved with a fingerprint of the code, and one command answers "reuse" on unchanged code and "run" in every other case

Status: IN_PROGRESS

### Outcome
The walking skeleton of the slow-test batch (FR91-FR99). A new `scripts/slow-tests.py` has three commands: `run` runs one test file's command, times it and, for a verifier's or reviewer's slow pass, saves the FR92 record and full log; `check` answers `reuse` or `run` with a one-line reason; `list` prints the measured test files with their times and commands. Nothing calls it yet: M42 and M43 put it into the agents' instructions. Until M41, a test that may use `.harness/` files is always answered `run`. Depends on: nothing. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M40-AC1: Save and reuse: in a temporary git fixture, `python3 scripts/slow-tests.py run` as the verifier runs a passing slow test file's command, passes on its exit status, and saves a record holding test file, command, exit status, full log, time finished, who ran it, milestone, checkout and code fingerprint; `check` for the same file, command and milestone then prints `reuse` with a one-line reason, and still does after the unchanged code is committed (including a file that was untracked when the test ran) and after a change only to a `.harness/` file the test does not use — `.harness-dev/test-slow-tests.py` (FR92, FR93, FR95, AC39).
- [ ] M40-AC2: Code changes: after that save, `check` prints `run` with its reason when a tracked file is edited (staged or not), when a non-ignored file is added, and when a tracked file is deleted; putting the original contents back makes it print `reuse` again — same test (FR93, FR95, AC40).
- [ ] M40-AC3: Pass not usable: `check` prints `run` with its reason when the pass is exactly 24 hours old or older, is from another milestone, checkout or command, was made by a worker, or its record or log is missing, cut short or altered, and when an error is forced inside the script — same test (FR95, FR96, AC41).
- [ ] M40-AC4: Never saved: a run that fails, is stopped by a signal or times out, a run during which a code file changes, and a worker's passing slow run each leave no reusable pass — same test (FR92, FR96, AC42).
- [ ] M40-AC5: Slow list: a passing run by any role records the test file's time and command in the project, and `list` prints it, marking it slow at 60 seconds or more and not slow at 59.9; the last measured time decides when a test crosses the line; `check` prints `run` for a test file under 1 minute and for one with no recorded time — same test (FR91, AC42).

### Baseline
5230da42942b39c3507352a7b6b1e8f0d348361e on m40-save-slow-test-pass

### Evidence
- M40-AC1: .harness-dev/test-slow-tests.py SaveAndReuse (5 tests: record fields, reuse line, commit, untracked file, .harness-only change); 38 tests OK, exit 0; .harness/evidence/M40-T1-verifier.log
- M40-AC2: .harness-dev/test-slow-tests.py CodeChanges (tracked edit staged and unstaged, added file, deleted file, each restored to reuse); .harness/evidence/M40-T1-verifier.log
- M40-AC3: .harness-dev/test-slow-tests.py PassNotUsable (24 h boundary, milestone, command, checkout, worker, record and log missing/cut/altered, forced error); .harness/evidence/M40-T1-verifier.log
- M40-AC4: .harness-dev/test-slow-tests.py NeverSaved (failed, SIGTERM/SIGINT/SIGHUP, timeout, code changed during run, worker's slow pass); .harness/evidence/M40-T1-verifier.log
- M40-AC5: .harness-dev/test-slow-tests.py SlowList (every role timed, 60 slow and 59.9 quick, last time decides both ways, no time gives run); .harness/evidence/M40-T1-verifier.log
- T1 — slow-tests.py run, check and list with tests: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M40-T1-verifier.log`.

### Validation
- `python3 .harness-dev/test-slow-tests.py` (task T1): PASS (verifier: 38 OK, exit 0; `.harness/evidence/M40-T1-verifier.log`)
- `for f in .harness-dev/test-*.py; do python3 "$f" || echo "FAIL $f"; done` (milestone (reviewer runs once)): PENDING

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: the list, records and logs live under `.harness/evidence/slow-tests/`, not as a new top-level `.harness/` file: `scripts/combine-features.py` files each feature's `evidence/` away, while any other `.harness/` file two features both change would conflict. A combined branch therefore starts with no times, which only means tests run and are timed again.
- Planning: one slow test file is always run by its own command through `run`; the list keeps that command, so verifier and reviewer use the same one and FR95's "same command" can match.
- Planning: a time is taken only from a run that passed, so a slow test that fails in 2 seconds is not relabelled quick.
- Planning: the fingerprint hashes path and contents from the working tree and ignores whether a file is tracked, staged or untracked; otherwise committing a new file would change it (FR93).
- Planning: until M41, a mention of `.harness/` in the test file, its command or any non-Markdown project file outside `.harness/` answers `run`. Match the folder name exactly: `.harness-dev/` is not `.harness/`.
- Planning: tests change the clock and the 1-minute line inside the test process, not through an option or environment variable an agent could use.

### Follow-ups
- For M42/M43: a slow test that writes non-ignored output files into the project (screenshots, reports) changes the fingerprint, so its pass is not saved; `run` prints that reason.
- For M41: the fingerprint does not see git-ignored files (`node_modules`, `.env`), files outside the project, an edit made and undone during a run, or the contents of a symlinked folder pointing at an ignored folder inside the project. FR93 leaves out ignored files on purpose.
- The log is saved only with a pass; output of any other run is printed, not kept.

## M41 — A slow test that uses `.harness/` files is reused only while those files are unchanged, and runs when the script cannot tell which ones it uses

Status: TODO

### Outcome
`scripts/slow-tests.py` works out which `.harness/` files a test uses and adds just those to its fingerprint, replacing M40's blanket `run` for such tests. It answers `run` whenever it cannot tell. Depends on: M40. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M41-AC1: Files the test uses: in a temporary git fixture, after a saved verifier pass of a slow test that names a `.harness/` file, `python3 scripts/slow-tests.py check` prints `reuse` when nothing changed and when another `.harness/` file changes, and `run` when the named file is edited, deleted or, if it was absent, created; for a test that names a `.harness/` folder, any file added, edited or deleted in it gives `run` — `.harness-dev/test-slow-tests.py` (FR94, FR95, AC39, AC40).
- [ ] M41-AC2: Indirect use: the same holds when the `.harness/` file is named only in the test's command, or only in a project file the test imports, directly or through another project file — same test (FR94, AC40).
- [ ] M41-AC3: Cannot tell: `check` prints `run`, with a reason saying so, when the test or a project file it imports builds a `.harness/` path while running or uses a wildcard, and when the test is in a language whose imports the script does not follow and any project source file mentions `.harness/` — same test (FR94, FR95, AC40).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: imports are followed for Python and for JavaScript/TypeScript (relative and project-local ones). For any other language the test file alone is not enough evidence for `reuse`, hence the third criterion.
- Planning: a used `.harness/` file counts even when git ignores it (FR94 includes the files the test uses without that exception).

### Follow-ups

## M42 — The worker leaves slow tests to the verifier and names them, and the verifier runs each once through the script or reuses an earlier matching pass, which the orchestrator accepts as evidence

Status: TODO

### Outcome
`agents/worker.md`, `agents/verifier.md` and `agents/orchestrator.md` use `scripts/slow-tests.py` for slow test files, browser test files included. Quick tests, builds and type checks run as today. The reviewer changes in M43 and the README in M44. Depends on: M40, M41. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M42-AC1: Worker: text assertions show `agents/worker.md` says to look up slow test files with `slow-tests.py list`, run the quick tests, run a slow one only when needed to prove the fix, run a file with no recorded time as normal through `slow-tests.py run` as the worker, and name every slow test it left in a `Slow Tests Left For The Verifier:` field of its return — `.harness-dev/test-slow-test-agents.py` (FR91, FR96).
- [ ] M42-AC2: Verifier: text assertions show `agents/verifier.md` says to ask `slow-tests.py check` before each slow test, treat anything but `reuse` (an error included) as `run`, run it through `slow-tests.py run` as the verifier, and list each reused pass in a `Reused Passes:` field with test file, command, exit status, log, time finished and who ran it, never as a test it ran; its rule on reporting only commands it ran allows exactly that field — same test (FR95, FR97, FR99).
- [ ] M42-AC3: Orchestrator: text assertions show `agents/orchestrator.md` accepts a pass listed under `Reused Passes:` with those details as evidence for the packet's `Tests`, and does not count a slow test the worker left and named as a failed attempt; the file stays at or under 720 lines — same test and `.harness-dev/test-orchestrator-inventory.py` (FR96, FR99).
- [ ] M42-AC4: Commands work as written: the test takes the `slow-tests.py` commands from the worker's and verifier's text, fills in their placeholders, and runs them in a temporary git fixture with one slow test: the worker's slow pass is answered `run`, the verifier's run is saved, a second verifier's check is answered `reuse` with every detail `Reused Passes:` needs, and after a code change the answer is `run` — same test (FR95, FR96, FR97).
- [ ] M42-AC5: Telemetry still reads the return: a verifier return with a `Reused Passes:` field gives one `verifier-result` event with the same result, exit status and task as the same return without it — `.harness-dev/test-telemetry-events.py` (FR99).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: `agents/orchestrator.md` is at 715 of its 720 lines, so its new rule needs text trimmed elsewhere without losing a rule.
- Planning: no file under `agents/` or `skills/implement/` may contain `telemetry` or `langfuse` (`.harness/guard-tests.md`).

### Follow-ups

## M43 — The reviewer leaves slow tests with a matching saved pass out of its runs, runs everything else, and lists each reused pass separately

Status: TODO

### Outcome
`agents/reviewer.md` reuses matching passes in the first review's whole non-browser run, in later cycles and for page-rule browser tests; the owner-approved full browser suite is never shortened. The whole-suite run also times each test file, so slow files that were never run on their own are found (FR91). Depends on: M40, M41, M42. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M43-AC1: First review: text assertions show `agents/reviewer.md` says to ask `slow-tests.py check` for each slow test file, leave out of the whole non-browser run only those answered `reuse`, run each other slow file through `slow-tests.py run` as the reviewer, and run every other test file, quick or with no recorded time — `.harness-dev/test-slow-test-reviewer.py` (FR95, FR98).
- [ ] M43-AC2: Other runs: text assertions show the same reuse applies to slow tests in a second or later cycle and to browser tests chosen by the page rule, and that the full browser suite run on the owner's `Full suite:` line always runs in full, whatever passes are saved — same test (FR98).
- [ ] M43-AC3: Report: text assertions show the reviewer lists each reused pass under `Reused Passes:`, apart from the tests it ran and never as a fresh run, with test file, command, exit status, log, time finished and who ran it, both in the `CHANGES REQUIRED` report and in the compact envelope, so a `PASS` with no report still carries it — same test, with `.harness-dev/test-compact-returns.py` and `.harness-dev/test-telemetry-events.py` passing (FR99).
- [ ] M43-AC4: Commands work as written: the test takes the `slow-tests.py` commands from the reviewer's text and runs them in a temporary git fixture with one slow and two quick test files: after a verifier's pass the slow file is answered `reuse` and both quick files run; after a code change the slow file is answered `run`, and the reviewer's own pass is then reusable — same test (FR95, FR98).
- [ ] M43-AC5: Times from a run of many files: given a JUnit XML report from a passing run, `python3 scripts/slow-tests.py` records each project test file's time, so a file at 60 seconds or more is then listed as slow; it saves no reusable pass from such a run, and a missing or unreadable report changes no time; `agents/reviewer.md` says to use it when the test runner can write one — `.harness-dev/test-slow-tests.py` and the text test (FR91, AC42).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: FR91 (owned by M40) says a test file with no time runs as normal and is timed; a normal run often covers many files in one command, so its last part lands here. JUnit XML is used because common runners write it and the standard library reads it; a runner that cannot leaves such files untimed, and untimed files always run.
- Planning: the compact envelope is the only place a `PASS` review can list reused passes, because a `PASS` writes no report. `skills/implement/SKILL.md` must keep reading the envelope as today.

### Follow-ups

## M44 — A real run on a small fixture project shows a slow test run once by the verifier and reused by the first review, then run again after a code change, and the README explains it

Status: TODO

### Outcome
The end-to-end proof of the batch with real worker, verifier and reviewer agents, and the README section, which describes the whole batch and so is written last. Whatever the real run exposes is fixed here, with an automated test reproducing it. Depends on: M40, M41, M42, M43. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF; seam checked: the script and agent rules are built in M40-M43, so only the README and fixes found by the run land here.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M44-AC1: First pass of the code: in a scratch git project outside `~/Projects`, with one test file already measured at over 1 minute and at least two quick ones, real agents from this checkout's plugin (`claude --plugin-dir /Users/ryankenny/Tools/harness-in-dev`) do one small task: the worker's return names the slow test as left for the verifier, and the verifier runs it exactly once and passes it; the returns, the commands run and the saved record are kept in `.harness/evidence/M44-live.md` (FR91, FR92, FR96, FR97, AC43).
- [ ] M44-AC2: First review: a real reviewer on that same code, after it is committed, does not run the slow test, runs every other non-browser test file, and lists the reused pass apart from the tests it ran with test file, command, exit status, log, time finished and who ran it — same evidence file (FR93, FR95, FR98, FR99, AC43).
- [ ] M44-AC3: After a code change: once a tracked file outside `.harness/` changes in that project, the next real verifier or reviewer check runs the slow test again and reports it as run, not reused — same evidence file (FR93, FR95, AC43).
- [ ] M44-AC4: README: text assertions show `README.md` says what counts as slow and that it is measured, who runs, saves and reuses a slow test, every FR95 condition, that failures, quick tests, builds, type checks and the full browser suite are never skipped, how reused passes are reported, and that changes to git-ignored files and installed software are not detected; and that it and the four agent files use the same limits (1 minute, 24 hours, same milestone and checkout) and never call a reused pass a fresh run — `.harness-dev/test-readme-slow-tests.py` (FR99).
- [ ] M44-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR91-FR99).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: the live run makes real model calls and is never part of an automated test. The slow test in the scratch project can simply wait a little over a minute.
- Planning: FR99 is owned here because the README is its last part; its agent-file parts are proven in M42 and M43.

### Follow-ups
