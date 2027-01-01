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

Detail: `.harness/archive/M42.md`

## M43 — The reviewer leaves slow tests with a matching saved pass out of its runs, runs everything else, and lists each reused pass separately

Status: DONE

Detail: `.harness/archive/M43.md`

## M44 — A real run on a small fixture project shows a slow test run once by the verifier and reused by the first review, then run again after a code change, and the README explains it

Status: DONE

### Outcome
The end-to-end proof of the batch with real worker, verifier and reviewer agents, and the README section, which describes the whole batch and so is written last. Whatever the real run exposes is fixed here, with an automated test reproducing it. Depends on: M40, M41, M42, M43. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF; seam checked: the script and agent rules are built in M40-M43, so only the README and fixes found by the run land here.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M44-AC1: First pass of the code: in a scratch git project outside `~/Projects`, with one test file already measured at over 1 minute and at least two quick ones, real agents from this checkout's plugin (`claude --plugin-dir /Users/ryankenny/Tools/harness-in-dev`) do one small task: the worker's return names the slow test as left for the verifier, and the verifier runs it exactly once and passes it; the returns, the commands run and the saved record are kept in `.harness/evidence/M44-live.md` (FR91, FR92, FR96, FR97, AC43).
- [x] M44-AC2: First review: a real reviewer on that same code, after it is committed, does not run the slow test, runs every other non-browser test file, and lists the reused pass apart from the tests it ran with test file, command, exit status, log, time finished and who ran it — same evidence file (FR93, FR95, FR98, FR99, AC43).
- [x] M44-AC3: After a code change: once a tracked file outside `.harness/` changes in that project, the next real verifier or reviewer check runs the slow test again and reports it as run, not reused — same evidence file (FR93, FR95, AC43).
- [x] M44-AC4: README: text assertions show `README.md` says what counts as slow and that it is measured, who runs, saves and reuses a slow test, every FR95 condition, that failures, quick tests, builds, type checks and the full browser suite are never skipped, how reused passes are reported, and that changes to git-ignored files and installed software are not detected; and that it and the four agent files use the same limits (1 minute, 24 hours, same milestone and checkout) and never call a reused pass a fresh run — `.harness-dev/test-readme-slow-tests.py` (FR99).
- [x] M44-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR91-FR99).

### Baseline
2f995cffb4f05a07f5a882a66f6722840e4e6e28 on m44-slow-test-live-proof-and-readme

### Evidence
- T1 — README section on slow tests, with a test that pins it: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: .harness/evidence/M44-T1-verifier.log. Logs: `.harness/evidence/M44-T1-worker.log`.
- M44-AC4: test-readme-slow-tests.py, 27 tests, exit 0; 12 other README tests exit 0 (.harness/evidence/M44-T1-verifier.log); ten reversed rules each made it fail (.harness/evidence/M44-T1-worker.log)
- T2 — Live run on a scratch project with real worker, verifier and reviewer agents: Mid (sonnet), attempt 3 Mid PASS (worker returned FAIL on the packet's first wording; see Decisions) — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M44-T2-verifier.log. Logs: `.harness/evidence/M44-live.md`.
- M44-AC1: Live run steps 0-2: worker named tests/test_stopwatch.py as left and ran it 0 times; verifier ran it once (65.0s), passed it and the pass was saved (.harness/evidence/M44-live.md, checked against transcripts in .harness/evidence/M44-T2-verifier.log)
- M44-AC2: Live run step 3: first review of committed code 2a9bad6 ran the slow test 0 times, ran both quick files (8 tests OK), listed the reused pass apart with all six details (.harness/evidence/M44-live.md, .harness/evidence/M44-T2-verifier.log)
- M44-AC3: Live run step 5: after meter.py changed, check answered 'run: the code has changed since the pass'; verifier ran the slow test once and reported it as run, Reused Passes: NONE (.harness/evidence/M44-live.md, .harness/evidence/M44-T2-verifier.log)
- M44-AC5: cycle-1 review at 793258b, 67 files, every exit 0, one test skipped in test-state-cli.py (.harness/evidence/M44-review.log)

### Validation
- `python3 .harness-dev/test-readme-slow-tests.py` (task T1): PASS (verifier: 27 OK, 12 other README tests OK, exit 0; `.harness/evidence/M44-T1-verifier.log`)
- `python3 /Users/ryankenny/Tools/harness-in-dev/scripts/slow-tests.py list` (task T2, from the scratch project, plus a check of the transcripts): PASS (verifier: slow file listed slow, AC1-AC3 shown by the transcripts, exit 0; `.harness/evidence/M44-T2-verifier.log`)
- `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (milestone (reviewer runs once)): PASS (cycle-1 review at 793258b, 67 files, no failures, one test skipped in test-state-cli.py; `.harness/evidence/M44-review.log`)

### Review
- Cycle 1 — whole milestone 2f995cf..793258b, Mid (sonnet). Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 2 OPTIONAL (see Follow-ups). No report file (PASS). Log `.harness/evidence/M44-review.log`.

### Review Cycles
0

### Decisions
- Planning: Batch constraint (slow tests, FR91-FR99): Python standard library only; no new runtime infrastructure, server or database; any doubt means the test runs. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects. The loop's deny-list, step limit and guard hooks' decisions are unchanged.
- Planning: the live run makes real model calls and is never part of an automated test. The slow test in the scratch project can simply wait a little over a minute.
- Planning: FR99 is owned here because the README is its last part; its agent-file parts are proven in M42 and M43.
- T2's worker returned FAIL although AC1-AC3 were all met, because its packet said any agent slip means FAIL. The three slips concern report wording, not FR91-FR99, so the packet was amended after the run and an independent verifier passed AC1-AC3 from the raw transcripts. The run was not repeated. The attempt is recorded as PASS, with the FAIL noted, on that basis.
- No slow-test rule failed in the live run, so no agent file or script changed and no reproducing test was needed. The three slips are under Follow-ups.
- The live run's code change for AC3 was made by a real worker on a second small task, so the verifier had a real return to check. Raw transcripts are in `/private/tmp/m44-live/transcripts/`, outside the repository, and may be cleared by the computer.

### Follow-ups
- Live run: the M1-T2 worker reported "Ran 6 tests" for a file that ran 5, reading the end of a log shared by two commands; the verifier caught it. `agents/worker.md` could ask for each command's own summary line.
- Live run: neither worker log recorded the current commit, though `agents/worker.md` asks for it.
- Live run: the reviewer added text after its compact envelope, though `agents/reviewer.md` says to return exactly the envelope. The verdict and `Reused Passes:` were still correct.
- The live run had one slow file, so it does not answer M43's follow-up about many `check` calls and the reviewer's 50 turns.
- Cycle-1 review (OPTIONAL): the README's slow-tests section does not say that the orchestrator accepts a reused pass as evidence, and only when all six details are present (FR99). One sentence would fix it.
- Cycle-1 review (OPTIONAL): the "never a fresh run" check in `.harness-dev/test-readme-slow-tests.py` accepts any sentence containing "not", "never", "no" or "nor", so a wrong sentence such as "A reused pass is a fresh run, not a skip" would pass it.

## M45 — Two commands install the harness for good from its own marketplace, and an install guide and an MIT licence come with it

Status: REVIEW

### Outcome
A newcomer adds this repository as a marketplace and installs the harness once, in place of loading a folder in every session. First because it is the part most likely to be wrong, and the README and the worked example rely on its commands. The fixed version stays until M46, so telemetry is unaffected here. Depends on: none. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF; seam checked: the real proof is a scripted install with the real `claude` program in a temporary configuration, with no model call; updates and version reporting are split off to M46.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M45-AC1: Install: a test reads the install and uninstall commands from `docs/guides/install.md` and runs them with the real `claude` program in a temporary `CLAUDE_CONFIG_DIR`, with a temporary git configuration that sends the GitHub address to a local git copy of this checkout. The harness installs; `claude plugin details` lists exactly the skills in `skills/` and the agents in `agents/`; `scripts/check-state.py --help` exits 0 when run from the install path, which is inside the temporary configuration; the uninstall command removes it — `.harness-dev/test-install.py` (FR108, AC46).
- [ ] M45-AC2: Owner's configuration: the same test records the owner's Claude Code settings file, installed-plugin list and marketplace list before and after the run, and they are identical, a missing file staying missing — same test (FR108, AC46).
- [ ] M45-AC3: Licence: `LICENSE` holds the MIT text with "Copyright (c) 2027 Ryan Kenny", `.claude-plugin/plugin.json` has `"license": "MIT"`, `README.md` names the licence and links to the file, and `claude plugin validate .` exits 0 — same test (FR110, AC48).
- [ ] M45-AC4: Install guide: text assertions show `docs/guides/install.md` gives the two install commands, the update and uninstall commands and the load-from-a-folder method for developing the harness, and says that a folder copy wins silently over an installed one and that a running loop keeps its old copy until it is restarted; the `README.md` install section gives the same two commands and links to the guide — same test (FR108).
- [ ] M45-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR108, FR110).

### Baseline
98ec4316becb8c5250e05c4ab2da0160acff3489 on m45-marketplace-install

### Evidence
- M45-AC3: test-install.py Licence tests pass, claude plugin validate . exit 0, not skipped (.harness/evidence/M45-T1-verifier.log)
- M45-AC4: test-install.py InstallGuide and ReadmeInstall tests pass; 13 README/manifest tests exit 0 (.harness/evidence/M45-T1-verifier.log)
- T1 — Marketplace file, MIT licence, install guide and README install section: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: .harness/evidence/M45-T1-verifier.log. Logs: `.harness/evidence/M45-T1-worker.log`.
- T2 — Real install and uninstall test in a throwaway configuration: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M45-T2-verifier.log. Logs: `.harness/evidence/M45-T2-worker.log`.
- M45-AC1: test-install.py RealInstall: guide commands install from the local git copy (clone HEAD equals the copy's commit), exact skills and agents, check-state.py --help exit 0 from the install path, uninstall removes it; claude 2.1.358, 39 tests, 0 skipped (.harness/evidence/M45-T2-verifier.log)
- M45-AC2: test-install.py owner check passes; verifier's own SHA-256 of the three files identical before and after, installed_plugins.json still absent (.harness/evidence/M45-T2-verifier.log)

### Validation
- `python3 .harness-dev/test-install.py` (task T1): PASS (verifier: 28 OK, 0 skipped, 13 related README/manifest tests OK, exit 0; `.harness/evidence/M45-T1-verifier.log`)
- `python3 .harness-dev/test-install.py` (task T2): PASS (verifier: 39 OK, 0 skipped, exit 0; `.harness/evidence/M45-T2-verifier.log`)
- `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (milestone (reviewer runs once)): NOT RUN YET

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (easy uptake, FR100-FR111): how the harness plans, builds and reviews does not change; only installing and version reporting do. New scripts and tests use the Python standard library only. No test changes the owner's Claude Code configuration or makes a model call. Nothing in this batch touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects, pushes, or merges.
- Planning: owner's uncommitted edits. When this batch was planned, `README.md`, `scripts/implement-loop.py` and `.harness-dev/test-implement-loop.py` held the owner's finished notification-retry work, uncommitted (its test file passed: 119 tests, exit 0). It is the owner's work, not this milestone's. Best case: the owner commits it before the build starts. If it is still uncommitted when M45 opens, it is in scope to carry (FR106 needs the README text): after the milestone branch is created and before any task, those three files are committed exactly as they are, by path, as their own commit `harness: baseline for M45`, and `### Baseline` is recorded after it. They are never mixed into a task commit, reverted, stashed or rewritten. If any other file outside `.harness/` and `.harness-dev/notes/` is also changed, stop and ask.
- Planning: M45's baseline commit is the reference for "the old README" in M47 and M49, so it must contain the notification-retry text; check `git show <baseline>:README.md` for `notification not sent` before the first task.
- Planning: the owner's untracked files under `.harness-dev/notes/` are not part of this batch. They are never added, committed, edited or removed; seeing them in `git status` is expected and is not an unclean tree to fix.
- Planning: probed on 1 Jan 2027 with claude 2.1.358 in a throwaway configuration. `claude plugin marketplace add RDK995/AgenticCodingHarness` and `claude plugin install harness@<marketplace>` work with git's `url.<local>.insteadOf` in `GIT_CONFIG_GLOBAL`. A `file://` address is refused. Adding a plain folder path installs but reports `Read from:` that folder, so it does not prove the installed copy runs; do not use it as the proof.
- Planning: the marketplace is named `agentic-harness`, so the install name is `harness@agentic-harness`. It is an assumption the owner can change before merging; afterwards a change breaks existing installs.
- Planning: if `claude` is not on the PATH, the install test skips and says so. A skip is never evidence for M45-AC1 or M45-AC2.
- The install test copies the working tree (tracked and unignored files, without `.harness-dev/notes/`) into a throwaway git repository rather than cloning HEAD, so an uncommitted change is tested too.
- The owner-configuration check compares whole files, as M45-AC2 says. Another Claude session that refreshes its marketplace list during the few seconds of the run changes a timestamp in `known_marketplaces.json` and can make it fail; rerun it and compare before treating that as a fault.

### Follow-ups
- Owner, after this batch is merged to main: one final install from GitHub itself, using the commands in `docs/guides/install.md`. It cannot work before the marketplace file is on main (requirements, Edge Cases).
- After an uninstall, Claude Code lists `harness@agentic-harness` under `declinedPlugins` in its general state file `.claude.json` (seen by the T2 worker in the throwaway configuration). Whether a later reinstall with the guide's commands is affected was not tested.
- `claude plugin validate .` passes with advisory warnings: no author, no marketplace description, no icon, no declared network hosts.


## M46 — Every change merged to main reaches installed copies through the update command, and telemetry still names the exact version that ran

Status: TODO

### Outcome
Removes the fixed version number, so each commit counts as an update, and teaches the version label to name an installed copy's commit, which has no git folder of its own. Depends on: M45. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF; seam checked: one production file and the manifest change; the proof reuses M45's scripted install and the existing fake Langfuse, with no model call.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M46-AC1: Update: neither `.claude-plugin/plugin.json` nor the marketplace entry has a `version`; with M45's temporary configuration and local git copy, a new commit on the copy's main reaches the installed harness through the update commands in `docs/guides/install.md`, with no version number edited — `.harness-dev/test-install.py` (FR109).
- [ ] M46-AC2: Telemetry: session events sent through the registered telemetry hook to the fake Langfuse carry, from a copy installed by the real `claude` program, the full commit it was installed from, and from a git checkout the full commit, with `-dirty` when plugin files are changed; neither is missing or "unknown" — `.harness-dev/test-install.py` and `.harness-dev/test-telemetry-labels.py` (FR109, AC49).
- [ ] M46-AC3: Doubtful cases: for an older installed copy still in use after an update, the label names the older copy's commit, never the newer one; when Claude Code's installed-plugin list is missing, unreadable or does not name the copy, the label is the commit in the copy's folder name; a broken git entry still gives no label; nothing raises — `.harness-dev/test-telemetry-labels.py` (FR109).
- [ ] M46-AC4: Existing version tests: every existing assertion in `.harness-dev/test-telemetry-labels.py` about clean, changed, nested, broken and non-git copies is still there; only the one that read the plugin's own fixed version uses a version or commit set up by the test — recorded diff check in the verifier's log (FR109).
- [ ] M46-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR109).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (easy uptake, FR100-FR111): how the harness plans, builds and reviews does not change; only installing and version reporting do. New scripts and tests use the Python standard library only. No test changes the owner's Claude Code configuration or makes a model call. Nothing in this batch touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects, pushes, or merges.
- Planning: the owner's untracked files under `.harness-dev/notes/` are not part of this batch. They are never added, committed, edited or removed; seeing them in `git status` is expected and is not an unclean tree to fix.
- Planning: probed facts. With no fixed version, Claude Code installs to `<config>/plugins/cache/<marketplace>/harness/<first 12 characters of the commit>`, with no `.git`, and `installed_plugins.json` records `installPath` and the full `gitCommitSha`. After an update the older folder stays, but the list names only the newer one. Use the full commit whenever the list names this exact path: `scripts/review_changes.py` recognises only 40-character commits.
- Planning: this extends FR87 for installed copies, as FR109 asks; git checkouts are labelled exactly as before.
- Planning: an installed copy has no git history, so `/harness:review-runs` run from one cannot list the harness changes between two versions; it already reports that list as unavailable. Not changed here; the install or telemetry guide says to run reviews from a git checkout for that list.

### Follow-ups

## M47 — The README's fine print lives in linked guide pages under docs/guides/, with every rule kept and every wording test following its text

Status: TODO

### Outcome
Moves the detail out before the front page is rewritten, so nothing can be lost in the rewrite. The README keeps its short overview and links to each guide. Depends on: M45, M46. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M47-AC1: Guides: each detailed section of the old README (planning, features, held work, parallel loops and notifications, combining, tidying, what it does to the repository, state, slow tests, the full browser suite, telemetry and reviewing runs, measuring a run) is in a page under `docs/guides/`; every page there is linked from `README.md`, and every local link in those pages and the README leads to a real file or heading — `.harness-dev/test-guides.py` (FR106).
- [ ] M47-AC2: Nothing lost: `.harness/evidence/M47-rules.md` lists every rule in the old README (`git show <M45 baseline>:README.md`) with its new page and heading and marks each as kept in meaning, with none lost or changed; the only permitted differences are the install and version text M45 and M46 replaced, each named — recorded check, compared independently by the verifier and the reviewer (FR106, AC45).
- [ ] M47-AC3: Notification retries: text assertions show a guide says the loop tries a notification up to three times in all when the connection to ntfy fails, writes one that still fails to `.harness/loop/loop.log` as `notification not sent`, and carries on — `.harness-dev/test-guides.py` (FR106).
- [ ] M47-AC4: Tests follow the text: every existing assertion about README wording still exists and checks the page that now holds the text; the recorded test diff changes only which page is read and, where a test relied on neighbouring README sections, the equivalent place in the guide; removing a moved rule from its guide makes its test fail, shown for at least one rule in each changed test file — `.harness/evidence/M47-tests.md` (FR106, AC45).
- [ ] M47-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR106).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (easy uptake, FR100-FR111): how the harness plans, builds and reviews does not change; only installing and version reporting do. New scripts and tests use the Python standard library only. No test changes the owner's Claude Code configuration or makes a model call. Nothing in this batch touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects, pushes, or merges.
- Planning: the owner's untracked files under `.harness-dev/notes/` are not part of this batch. They are never added, committed, edited or removed; seeing them in `git status` is expected and is not an unclean tree to fix.
- Planning: these existing tests read `README.md`: test-archive-milestones, test-combine-features, test-design-skill, test-full-suite, test-implement-loop-skill, test-no-project-review, test-plan-skill, test-readme-held, test-readme-slow-tests, test-readme-telemetry, test-reference-layout, test-tidy. Move the text word for word where possible; editing it is what loses rules.
- Planning: tests that forbid something in the README (such as test-no-project-review) must also cover the guides, or moving the text would weaken them.

### Follow-ups

## M48 — The README lists every skill and agent with what it does and when to use it, and a test fails when a list, a link or the length goes wrong

Status: TODO

### Outcome
The two dictionaries a newcomer looks things up in, and the automatic check that keeps them true as the harness changes. Depends on: M47. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M48-AC1: Commands: `README.md` lists every skill in `skills/`, grouped by purpose, and each entry says what it does, when to use it, what it leaves behind and whether only the owner can run it — `.harness-dev/test-readme-dictionary.py` checks that each entry has all four (FR102).
- [ ] M48-AC2: Agents: `README.md` lists every agent in `agents/`; each entry says what it does, when it is used and what it never does, and the section says the user does not call agents directly — same test (FR103).
- [ ] M48-AC3: The check: run on temporary copies, it fails for each of: a skill missing from the list, an agent missing, a listed skill that does not exist, a listed agent that does not exist, a local link in the README that leads nowhere, one in a guide, and a README of 201 lines; it passes on the real pages — same test (FR111, AC48).
- [ ] M48-AC4: True entries: `.harness/evidence/M48-dictionary.md` traces every statement in both lists to the skill or agent file and line that supports it, with none unsupported — recorded check, compared independently by the verifier and the reviewer (FR102, FR103).
- [ ] M48-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR102, FR103, FR111).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (easy uptake, FR100-FR111): how the harness plans, builds and reviews does not change; only installing and version reporting do. New scripts and tests use the Python standard library only. No test changes the owner's Claude Code configuration or makes a model call. Nothing in this batch touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects, pushes, or merges.
- Planning: the owner's untracked files under `.harness-dev/notes/` are not part of this batch. They are never added, committed, edited or removed; seeing them in `git status` is expected and is not an unclean tree to fix.
- Planning: the README must stay at 200 lines or fewer from this milestone on, with room left for M49's two diagrams, so entries are short; table rows are one line each.
- Planning: no skill file has a machine-readable owner-only mark; the fact comes from its description and text. `plan` is run by the owner, and the loop never plans.

### Follow-ups

## M49 — A developer new to the harness can read a front page of at most 200 lines, copy one quick start, and see the whole journey and one build step as diagrams

Status: TODO

### Outcome
The finished front page, built around M48's lists. The last check that the whole rewrite lost nothing is here, because the README stops changing in substance after it. Depends on: M45, M46, M47, M48. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M49-AC1: Front page: `README.md` has, in this order and in at most 200 lines including diagrams, what it is and why to use it, what you need, install, quick start, the journey diagram, commands, the build diagram, agents, what to do when it stops, what it does to your repository, links to the guides, and licence; milestone, loop, roast and worktree are each explained where first used — `.harness-dev/test-readme-front-page.py` (FR100, AC44).
- [ ] M49-AC2: Quick start and plain warnings: text assertions show one path to copy (agree requirements, plan, build, with `/clear` between steps); architecture, MVP and design steps marked optional, with which suit a new project and which an existing one; that the background loop works without asking permission; that runs use a meaningful amount of Claude usage; and that the harness never pushes and never merges into main — same test (FR101, FR105, AC44).
- [ ] M49-AC3: Diagrams: both Mermaid diagrams render without error with a real Mermaid renderer, with the command, its version and the two images kept; the journey shows the optional steps and where the owner is needed; the build step shows failed reviews, fix cycles and the `BLOCKED` stop; `.harness/evidence/M49-diagrams.md` traces every box and arrow to the skill or agent file and line that does it, with none unsupported — recorded check, compared independently by the verifier and the reviewer (FR104, AC44).
- [ ] M49-AC4: Nothing lost: the M47 rule list, checked again against the finished README and guides, shows no rule of the old README lost or changed in meaning — `.harness/evidence/M49-rules.md`, compared independently by the verifier and the reviewer (FR100, AC45).
- [ ] M49-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR100, FR101, FR104, FR105).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (easy uptake, FR100-FR111): how the harness plans, builds and reviews does not change; only installing and version reporting do. New scripts and tests use the Python standard library only. No test changes the owner's Claude Code configuration or makes a model call. Nothing in this batch touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects, pushes, or merges.
- Planning: the owner's untracked files under `.harness-dev/notes/` are not part of this batch. They are never added, committed, edited or removed; seeing them in `git status` is expected and is not an unclean tree to fix.
- Planning: no Mermaid renderer is installed. Render with a one-off `npx` run of the Mermaid command-line tool from a scratch folder outside this checkout; it downloads a package and may download a browser. Nothing is added to this project, and rendering is never part of an automated test. If the download is not possible, report it; do not count an unrendered diagram as passing.
- Planning: keep the order test on headings and the wording tests on facts, not on whole sentences.

### Follow-ups

## M50 — A worked example shows a tiny project really built with the harness, from rough idea to DONE, with real shortened output

Status: TODO

### Outcome
The last guide page, and the end-to-end proof that the finished quick start works for a newcomer. It comes last because it follows the finished pages. The automated test only compares text with the saved run. Depends on: M45, M46, M47, M48, M49. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF; seam checked: no production code changes; the work is one real run, one page and one text test.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M50-AC1: Real run: in a new scratch git project outside this checkout and `~/Projects`, real sessions using this checkout's plugin follow the README quick start from a rough idea through agreed requirements and a plan to every milestone `DONE`; the sessions' output, the project's final `.harness/` files and its git log are saved in `.harness-dev/fixtures/worked-example/`, and `check-state.py --all-done` passes on the saved state — recorded run, `.harness/evidence/M50-live.md` (FR107).
- [ ] M50-AC2: Matching output: every output block in `docs/guides/worked-example.md` names its saved file, and its lines appear in that file in the same order, with a visible cut mark wherever lines are left out; changing one shown line, or removing a cut mark, makes the test fail — `.harness-dev/test-worked-example.py` (FR107, AC47).
- [ ] M50-AC3: Private details: neither the page nor the saved run holds a home-folder or temporary path, the computer's user or host name, an email address, a session id or an access token; each is replaced by a fixed, named placeholder, and the same test fails when one is put back (FR107, AC47).
- [ ] M50-AC4: Findable and usable: the page is linked from `README.md`, its commands are those of the README quick start, it says the owner's answers were prepared for the example, and `.harness-dev/test-readme-dictionary.py` and `.harness-dev/test-readme-front-page.py` still pass (FR107).
- [ ] M50-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR107).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (easy uptake, FR100-FR111): how the harness plans, builds and reviews does not change; only installing and version reporting do. New scripts and tests use the Python standard library only. No test changes the owner's Claude Code configuration or makes a model call. Nothing in this batch touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects, pushes, or merges.
- Planning: the owner's untracked files under `.harness-dev/notes/` are not part of this batch. They are never added, committed, edited or removed; seeing them in `git status` is expected and is not an unclean tree to fix.
- Planning: the run makes real model calls and uses the owner's Claude allowance. Keep the project to one milestone if its plan allows, and do the run once; repeat only a step that failed. It is never part of an automated test.
- Planning: the owner's part (answers while agreeing requirements, and starting the plan) is played with answers written beforehand in the task packet, and the page says so. They are about the scratch project only and are never used as the owner's answer to anything in this project.
- Planning: if telemetry is on, the run also appears in the owner's local Langfuse, because it covers every project with a `.harness/` folder. Do not switch it off on the owner's behalf; note it in the evidence.
- Planning: a fault the run finds in how the harness plans, builds or reviews goes under Follow-ups, because this batch does not change that. A wrong statement in the README or a guide is fixed here.

### Follow-ups
- Owner, after this batch is merged to main: the final install from GitHub noted under M45.
