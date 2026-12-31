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

### Outcome
The walking skeleton of the slow-test batch (FR91-FR99). A new `scripts/slow-tests.py` has three commands: `run` runs one test file's command, times it and, for a verifier's or reviewer's slow pass, saves the FR92 record and full log; `check` answers `reuse` or `run` with a one-line reason; `list` prints the measured test files with their times and commands. Nothing calls it yet: M42 and M43 put it into the agents' instructions. Until M41, a test that may use `.harness/` files is always answered `run`. Depends on: nothing. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M40-AC1: Save and reuse: in a temporary git fixture, `python3 scripts/slow-tests.py run` as the verifier runs a passing slow test file's command, passes on its exit status, and saves a record holding test file, command, exit status, full log, time finished, who ran it, milestone, checkout and code fingerprint; `check` for the same file, command and milestone then prints `reuse` with a one-line reason, and still does after the unchanged code is committed (including a file that was untracked when the test ran) and after a change only to a `.harness/` file the test does not use — `.harness-dev/test-slow-tests.py` (FR92, FR93, FR95, AC39).
- [x] M40-AC2: Code changes: after that save, `check` prints `run` with its reason when a tracked file is edited (staged or not), when a non-ignored file is added, and when a tracked file is deleted; putting the original contents back makes it print `reuse` again — same test (FR93, FR95, AC40).
- [x] M40-AC3: Pass not usable: `check` prints `run` with its reason when the pass is exactly 24 hours old or older, is from another milestone, checkout or command, was made by a worker, or its record or log is missing, cut short or altered, and when an error is forced inside the script — same test (FR95, FR96, AC41).
- [x] M40-AC4: Never saved: a run that fails, is stopped by a signal or times out, a run during which a code file changes, and a worker's passing slow run each leave no reusable pass — same test (FR92, FR96, AC42).
- [x] M40-AC5: Slow list: a passing run by any role records the test file's time and command in the project, and `list` prints it, marking it slow at 60 seconds or more and not slow at 59.9; the last measured time decides when a test crosses the line; `check` prints `run` for a test file under 1 minute and for one with no recorded time — same test (FR91, AC42).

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
- `for f in .harness-dev/test-*.py; do python3 "$f" || echo "FAIL $f"; done` (milestone (reviewer runs once)): PASS (cycle-1 review at 06a5138, 64 files, no failures; `.harness/evidence/M40-review.log`)

### Review
Cycle 1 — Mid (sonnet), highest task Mid; whole milestone, 5230da4..06a5138. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 2 OPTIONAL (recorded under Follow-ups). No report file (PASS). Log `.harness/evidence/M40-review.log`.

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
- For M42 (cycle-1 review, OPTIONAL): a partial run of a test file through `run` (for example a worker running one case with an extra argument) replaces that file's listed command and time and deletes the earlier verifier pass (`save` and `run` in `scripts/slow-tests.py`). The verifier and reviewer would then take the partial command from `list` as if it were the whole file. Either tell workers not to send partial runs through `run`, or stop a different command from replacing a saved slow command and time.
- Cycle-1 review (OPTIONAL): T1 is recorded as passing on its first attempt and as attempt 3. Both are right: a task routed to Mid starts at rung 3 of the attempt ladder. No change needed.

## M41 — A slow test that uses `.harness/` files is reused only while those files are unchanged, and runs when the script cannot tell which ones it uses

Status: REVIEW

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
d023c89589f5f1cae4520b89a26cb09d438b725d on m41-harness-files-in-fingerprint

### Evidence
- T1 — fingerprint the .harness/ files a slow test uses: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M41-T1-verifier.log`.
- T2 — close remaining wrong-reuse gaps and speed up the test: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M41-T2-verifier.log`.
- M41-AC1: .harness-dev/test-slow-tests.py NamedFiles (named file edited, deleted, absent then created, git-ignored; other file gives reuse; folder add, edit, delete, nested; real command line); 64 tests OK, exit 0; .harness/evidence/M41-T2-verifier.log
- M41-AC2: .harness-dev/test-slow-tests.py IndirectUse (command only; Python and JS/TS imports, direct and through another file; scripts started by name; real command line); 64 tests OK, exit 0; .harness/evidence/M41-T2-verifier.log
- M41-AC3: .harness-dev/test-slow-tests.py CannotTell (built paths, wildcards, variables, .go and .sh tests, code that cannot be followed, each with its reason; complete names give reuse; real command line); 64 tests OK, exit 0; .harness/evidence/M41-T2-verifier.log
- C1 — F1: a .harness/ path counts as understood only when every use of it is recognised: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M41-C1-verifier.log`.
- C2 — F1: close four more ways round the recognised uses: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M41-C2-verifier.log`.
- M41-AC3: After fix cycle 1: CannotTell also covers the seven F1 cases, the other unrecognised uses in Python and JS/TS, and the ways round them (test_ways_round_the_recognised_uses); 71 tests OK, exit 0; .harness/evidence/M41-C2-verifier.log
- C3 — cycle 2 F1: fingerprint time grows with script size, not its square: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M41-C3-verifier.log`.
- M41-AC3: After fix cycle 2: large scripts are fingerprinted in under 5 s (LargeScripts) with the same names found; 72 tests OK, exit 0; .harness/evidence/M41-C3-verifier.log

### Validation
- `python3 .harness-dev/test-slow-tests.py` (task T1): PASS (verifier: 58 OK, exit 0; `.harness/evidence/M41-T1-verifier.log`)
- `python3 .harness-dev/test-slow-tests.py` (task T2): PASS (verifier: 64 OK, exit 0; `.harness/evidence/M41-T2-verifier.log`)
- `for f in .harness-dev/test-*.py; do python3 "$f" || echo "FAIL $f"; done` (milestone (reviewer runs once)): PASS in review cycle 1 at 202379c (64 files OK; `.harness/evidence/M41-review.log`); the corrections await cycle 2
- `python3 .harness-dev/test-slow-tests.py` (correction C1): PASS (verifier: 70 OK, exit 0; `.harness/evidence/M41-C1-verifier.log`)
- `python3 .harness-dev/test-slow-tests.py` (correction C2): PASS (verifier: 71 OK, exit 0; `.harness/evidence/M41-C2-verifier.log`)
- `python3 .harness-dev/test-slow-tests.py` (correction C3): PASS (verifier: 72 OK, exit 0; `.harness/evidence/M41-C3-verifier.log`)

### Review
- Cycle 1 — whole milestone d023c89..202379c. Verdict CHANGES REQUIRED: AC1, AC2 PASS, AC3 FAIL; 1 IMPORTANT (F1). Report `.harness/reviews/M41-cycle1.md`, log `.harness/evidence/M41-review.log`.
Pre-correction: 202379c3ed245a54556e4e2b46cf66e8a8307d87
Corrections: F1 → C1 (dc9ad1a), Mid (sonnet) attempt 3 PASS: a `.harness/` path counts as understood only when every use of it is a recognised safe one, otherwise `run`; all seven F1 cases are tests. F1 → C2 (f1e1512), Mid (sonnet) attempt 3 PASS: four more ways round that rule, found by C1's own probes.
Files changed by corrections (`git diff --name-only 202379c HEAD`, excluding `.harness/`): `scripts/slow-tests.py`, `.harness-dev/test-slow-tests.py` (both F1). No correction changed a file that no finding named.
Failed last cycle: none
- Cycle 2 — scoped re-review 202379c..e855400. Verdict CHANGES REQUIRED: AC1, AC2, AC3 PASS; 1 IMPORTANT (F1, recorded as C2-F1), 1 OPTIONAL (F2, recorded as C2-F2). Report `.harness/reviews/M41-cycle2.md`, log `.harness/evidence/M41-review.log`.
Pre-correction: e855400d780e65034f459aab4bff42ec235c41f5
Corrections: C2-F1 → C3 (6101e2b), Cheap (haiku) attempt 1 PASS: names in `JS_REBINDS` and `JS_DEFINES[2]` start only at a name boundary, as the review suggested. C3 also fixes the same slowdown in `JS_DEFINES[1]`, which the review did not name: 20,000 blank lines took 7 s, against 0.08 s at 202379c. With the fix a 100,000-character string takes 0.11 s and 30,000 blank lines 0.08 s; 800 random scripts gave the same names before and after. C2-F2 (OPTIONAL) → follow-up line only, as the review suggested.
Files changed by corrections (`git diff --name-only e855400 HEAD`, excluding `.harness/`): `scripts/slow-tests.py`, `.harness-dev/test-slow-tests.py` (both C2-F1). No correction changed a file that no finding named.
Failed last cycle: none

### Review Cycles
2

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: imports are followed for Python and for JavaScript/TypeScript (relative and project-local ones). For any other language the test file alone is not enough evidence for `reuse`, hence the third criterion.
- Planning: a used `.harness/` file counts even when git ignores it (FR94 includes the files the test uses without that exception).
- T1's design: a project file that a string or the command names (a script the test starts, for example) is followed like an import, because AC40 is about the files a test uses, however it reaches them. A mention in a project file the test does not reach no longer matters when all its files can be followed.
- T1's design: a named path covers every `.harness/` entry whose path starts with that text, so a file, an absent file, a folder and a partly built name are all safe under one rule.
- T1's design: a test that drives a browser cannot be followed into the app it opens, so it gives `run` if any project file (Markdown and `.gitignore` aside) mentions `.harness`.
- Two M40 tests (`test_harness_mentions`, `test_harness_mention_in_command_or_test_file`) pinned the blanket rule this milestone replaces and were changed only for that.
- T2 was added after judging T1: it fixed a wrong `reuse` for a script under `.harness/` named only in the command, plus four smaller gaps.
- Fix cycle 1: the rule is now the other way round (F1's first suggestion): an unrecognised use of a `.harness/` path answers `run`. A needless run is accepted; a wrong reuse is not. A path named in the test's own command is still tracked and reused, because AC2 requires it.

### Follow-ups
- Still answers `reuse` when a test reads another `.harness/` path out of a named file's contents and opens it. No reading of the source can tell this from ordinary data.
- An opened file that is renamed or passed on before its path is read back (`climb(open(D))`, `g = f; g.name`, JS `const {path} = createReadStream(D)`) is not noticed. Recorded from reading the code, not probed.
- Also still `reuse` after the file reached has changed (review cycle 2, F2): a path taken from a command's output (`ls .harness/tasks/a.md`), and `parentPath` from `fs.readdirSync(..., {withFileTypes: true})`.
- `from helpers import *` from a module outside the project that supplies its own `open` is not noticed.
- Needless runs (safe, only slower): JS `root + "/.harness/x.json"`, JS code with a `new Promise((resolve) => ...)` beside `path.resolve`, a shell string with `2>&1`, lists or dicts of paths, paths passed to a project helper.
- `.harness-dev/test-slow-tests.py` takes about 57 s, close to the 1-minute slow line.
- A browser library imported only inside code held in a string (`python -c "import playwright"`) is not noticed.
- Two unusual shapes still seem to take time that grows with the square of their size: 20,000 `{` in a row when a `.harness/` path is named (3.7 s, already so before the corrections), and thousands of `import` words with no semicolon or quote between them (2,200 take 0.4 s, against 0.08 s before the corrections). Neither is ordinary code, so neither was changed.
- For M42/M43: this project's own tests build `.harness/` paths, so T1's worker found the four it tried all answer `run`. The saving here is small; it is for projects whose tests do not touch `.harness/`.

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
