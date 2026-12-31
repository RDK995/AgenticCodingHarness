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

Detail: `.harness/archive/M39.md`

## M40 — A slow test's pass by the verifier is saved with a fingerprint of the code, and one command answers "reuse" on unchanged code and "run" in every other case

Status: DONE

Detail: `.harness/archive/M40.md`

## M41 — A slow test that uses `.harness/` files is reused only while those files are unchanged, and runs when the script cannot tell which ones it uses

Status: DONE

Detail: `.harness/archive/M41.md`

## M42 — The worker leaves slow tests to the verifier and names them, and the verifier runs each once through the script or reuses an earlier matching pass, which the orchestrator accepts as evidence

Status: DONE

### Outcome
`agents/worker.md`, `agents/verifier.md` and `agents/orchestrator.md` use `scripts/slow-tests.py` for slow test files, browser test files included. Quick tests, builds and type checks run as today. The reviewer changes in M43 and the README in M44. Depends on: M40, M41. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M42-AC1: Worker: text assertions show `agents/worker.md` says to look up slow test files with `slow-tests.py list`, run the quick tests, run a slow one only when needed to prove the fix, run a file with no recorded time as normal through `slow-tests.py run` as the worker, and name every slow test it left in a `Slow Tests Left For The Verifier:` field of its return — `.harness-dev/test-slow-test-agents.py` (FR91, FR96).
- [x] M42-AC2: Verifier: text assertions show `agents/verifier.md` says to ask `slow-tests.py check` before each slow test, treat anything but `reuse` (an error included) as `run`, run it through `slow-tests.py run` as the verifier, and list each reused pass in a `Reused Passes:` field with test file, command, exit status, log, time finished and who ran it, never as a test it ran; its rule on reporting only commands it ran allows exactly that field — same test (FR95, FR97, FR99).
- [x] M42-AC3: Orchestrator: text assertions show `agents/orchestrator.md` accepts a pass listed under `Reused Passes:` with those details as evidence for the packet's `Tests`, and does not count a slow test the worker left and named as a failed attempt; the file stays at or under 720 lines — same test and `.harness-dev/test-orchestrator-inventory.py` (FR96, FR99).
- [x] M42-AC4: Commands work as written: the test takes the `slow-tests.py` commands from the worker's and verifier's text, fills in their placeholders, and runs them in a temporary git fixture with one slow test: the worker's slow pass is answered `run`, the verifier's run is saved, a second verifier's check is answered `reuse` with every detail `Reused Passes:` needs, and after a code change the answer is `run` — same test (FR95, FR96, FR97).
- [x] M42-AC5: Telemetry still reads the return: a verifier return with a `Reused Passes:` field gives one `verifier-result` event with the same result, exit status and task as the same return without it — `.harness-dev/test-telemetry-events.py` (FR99).

### Baseline
1059046675028819b73bbb6c447372008855fd22 on m42-slow-tests-in-agent-text

### Evidence
- T1 — Slow-test rules in worker, verifier and orchestrator text, with tests: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M42-T1-verifier.log. Logs: `.harness/evidence/M42-T1-worker.log`.
- T2 — How to pass a command that needs a shell: Cheap (haiku), attempt 1 Cheap FAIL; attempt 2 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: .harness/evidence/M42-T2-verifier.log. Logs: `.harness/evidence/M42-T2-worker.log`.
- M42-AC1: test-slow-test-agents.py class Worker, exit 0 (.harness/evidence/M42-T1-verifier.log, .harness/evidence/M42-T2-verifier.log)
- M42-AC2: test-slow-test-agents.py class Verifier, exit 0 (.harness/evidence/M42-T1-verifier.log, .harness/evidence/M42-T2-verifier.log)
- M42-AC3: test-slow-test-agents.py class Orchestrator and test-orchestrator-inventory.py, exit 0; agents/orchestrator.md is 719 lines (.harness/evidence/M42-T1-verifier.log, .harness/evidence/M42-T2-verifier.log)
- M42-AC4: test-slow-test-agents.py class CommandsAsWritten, exit 0: commands taken from the agent text and run in a git fixture (.harness/evidence/M42-T1-verifier.log, .harness/evidence/M42-T2-verifier.log)
- M42-AC5: test-telemetry-events.py test_verifier_return_with_reused_passes, exit 0; scripts/telemetry_events.py unchanged (.harness/evidence/M42-T1-verifier.log)

### Validation
- `python3 .harness-dev/test-slow-test-agents.py && python3 .harness-dev/test-telemetry-events.py && python3 .harness-dev/test-orchestrator-inventory.py` (task T1): PASS (verifier: 14, 9 and 3 OK, 12 guard and related files OK, exit 0; `.harness/evidence/M42-T1-verifier.log`)
- `python3 .harness-dev/test-slow-test-agents.py` (task T2): PASS (verifier: 16 OK, 5 related files and guards OK, exit 0; `.harness/evidence/M42-T2-verifier.log`)
- `for f in .harness-dev/test-*.py; do python3 "$f" || echo "FAIL $f"; done` (milestone (reviewer runs once)): PASS (cycle-1 review at c671bd9, 65 files, no failures, 897 s; `.harness/evidence/M42-review.log`)

### Review
- Cycle 1 — whole milestone 1059046..c671bd9, Mid (sonnet). Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. No report file (PASS). Log `.harness/evidence/M42-review.log`.

### Review Cycles
0

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: `agents/orchestrator.md` is at 715 of its 720 lines, so its new rule needs text trimmed elsewhere without losing a rule.
- Planning: no file under `agents/` or `skills/implement/` may contain `telemetry` or `langfuse` (`.harness/guard-tests.md`).
- T2 attempt 1 failed on a wrong packet, not wrong work: the packet expected a `cd` command to be reused, but `slow-tests.py` deliberately answers `run` for one. The text now steers to the tool's folder option.
- A verifier whose required tests were all reused reports the `check` command(s) as its `Command`, so its return still names a command it ran.

### Follow-ups
- For M44's README: a test command containing `cd` is never reused (M41's deliberate doubt), so projects should use the tool's own folder option.
- A worker's `slow-tests.py run` deletes the file's earlier saved pass, so the next verifier runs it again. Safe, a small lost saving; script unchanged.

## M43 — The reviewer leaves slow tests with a matching saved pass out of its runs, runs everything else, and lists each reused pass separately

Status: REVIEW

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
55c6f787f669d7e70c9a72256fe5655a360cfee2 on m43-reviewer-reuses-slow-passes

### Evidence
- T1 — slow-tests.py times: record file times from a JUnit XML report: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M43-T1-verifier.log. Logs: `.harness/evidence/M43-T1-worker.log`.
- T2 — Slow-test reuse, reporting and timing in the reviewer text, with tests: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M43-T2-verifier.log. Logs: `.harness/evidence/M43-T2-worker.log`.
- M43-AC1: test-slow-test-reviewer.py class FirstReview, exit 0 (.harness/evidence/M43-T2-verifier.log)
- M43-AC2: test-slow-test-reviewer.py class OtherRuns, exit 0 (.harness/evidence/M43-T2-verifier.log)
- M43-AC3: test-slow-test-reviewer.py class Report, test-compact-returns.py and test-telemetry-events.py, exit 0; scripts/telemetry_events.py unchanged (.harness/evidence/M43-T2-verifier.log)
- M43-AC4: test-slow-test-reviewer.py class CommandsAsWritten, exit 0: commands taken from the reviewer's text and run in a git fixture (.harness/evidence/M43-T2-verifier.log)
- M43-AC5: test-slow-tests.py class Times, exit 0 (.harness/evidence/M43-T1-verifier.log); test-slow-test-reviewer.py class Timing and test_times_records_a_slow_file_and_no_pass, exit 0 (.harness/evidence/M43-T2-verifier.log)

### Validation
- `python3 .harness-dev/test-slow-tests.py && python3 .harness-dev/test-slow-test-agents.py` (task T1): PASS (verifier: 82 and 16 OK, exit 0; `.harness/evidence/M43-T1-verifier.log`)
- `python3 .harness-dev/test-slow-test-reviewer.py && python3 .harness-dev/test-compact-returns.py && python3 .harness-dev/test-telemetry-events.py && python3 .harness-dev/test-interrupted-review.py` (task T2): PASS (verifier: 14, 5, 10 and 22 OK, 12 guard and related files OK, exit 0; `.harness/evidence/M43-T2-verifier.log`)
- `for f in .harness-dev/test-*.py; do python3 "$f" || echo "FAIL $f"; done` (milestone (reviewer runs once)): PENDING (about 15 minutes at M42)

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: FR91 (owned by M40) says a test file with no time runs as normal and is timed; a normal run often covers many files in one command, so its last part lands here. JUnit XML is used because common runners write it and the standard library reads it; a runner that cannot leaves such files untimed, and untimed files always run.
- Planning: the compact envelope is the only place a `PASS` review can list reused passes, because a `PASS` writes no report. `skills/implement/SKILL.md` must keep reading the envelope as today.
- An interrupted review may now leave files under `.harness/evidence/slow-tests/`; `skills/implement/SKILL.md` accepts them, or it would have stopped the loop. How it reads the envelope is unchanged.
- A many-file report gives a file a time but no command, so `list` shows none and the reviewer writes one that runs the whole file.

### Follow-ups
- In a project with many slow files, one `check` call each could press on the reviewer's 50 turns; M44's live run can show whether the text should say to ask several in one Bash call.
- `whole_run()` in `.harness-dev/test-slow-test-reviewer.py` checks the one slow file whatever the loop variable; correct for the one-slow-file fixture, but it needs the file name if a second slow file is added.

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
