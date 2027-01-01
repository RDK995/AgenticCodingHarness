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

Detail: `.harness/archive/M44.md`

## M45 — Two commands install the harness for good from its own marketplace, and an install guide and an MIT licence come with it

Status: DONE

Detail: `.harness/archive/M45.md`

## M46 — Every change merged to main reaches installed copies through the update command, and telemetry still names the exact version that ran

Status: DONE

Detail: `.harness/archive/M46.md`

## M47 — The README's fine print lives in linked guide pages under docs/guides/, with every rule kept and every wording test following its text

Status: DONE

Detail: `.harness/archive/M47.md`

## M48 — The README lists every skill and agent with what it does and when to use it, and a test fails when a list, a link or the length goes wrong

Status: DONE

### Outcome
The two dictionaries a newcomer looks things up in, and the automatic check that keeps them true as the harness changes. Depends on: M47. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M48-AC1: Commands: `README.md` lists every skill in `skills/`, grouped by purpose, and each entry says what it does, when to use it, what it leaves behind and whether only the owner can run it — `.harness-dev/test-readme-dictionary.py` checks that each entry has all four (FR102).
- [x] M48-AC2: Agents: `README.md` lists every agent in `agents/`; each entry says what it does, when it is used and what it never does, and the section says the user does not call agents directly — same test (FR103).
- [x] M48-AC3: The check: run on temporary copies, it fails for each of: a skill missing from the list, an agent missing, a listed skill that does not exist, a listed agent that does not exist, a local link in the README that leads nowhere, one in a guide, and a README of 201 lines; it passes on the real pages — same test (FR111, AC48).
- [x] M48-AC4: True entries: `.harness/evidence/M48-dictionary.md` traces every statement in both lists to the skill or agent file and line that supports it, with none unsupported — recorded check, compared independently by the verifier and the reviewer (FR102, FR103).
- [x] M48-AC5: Every `.harness-dev/test-*.py` passes — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR102, FR103, FR111).

### Baseline
ea2d67a65577e1f23f3584c6d637e6b5180704fc on m48-readme-dictionary

### Evidence
- T1 — README command and agent dictionaries, and the test that checks them: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M48-T1-verifier.log`.
- T2 — Trace every dictionary statement to its source, correcting the README where unsupported: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M48-T2-verifier.log`.
- T3 — Exact wording for what No means: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M48-T3-verifier.log`.
- T4 — Fix the trace's weak citations and the implement-loop entry: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M48-T4-verifier.log`.
- M48-AC1: README.md ## Commands: 12 skills in 4 groups, 4 facts each; test-readme-dictionary.py 18 tests exit 0 (.harness/evidence/M48-T4-verifier.log)
- M48-AC2: README.md ## Agents: 6 agents, 3 facts each, and 'You do not call agents directly'; same test exit 0 (.harness/evidence/M48-T4-verifier.log)
- M48-AC3: test-readme-dictionary.py class Mistakes: one temporary-copy test per listed mistake, 201 lines fails, 200 passes; RealProject passes (.harness/evidence/M48-T1-verifier.log)
- M48-AC4: .harness/evidence/M48-dictionary.md: 152 claims, 0 unsupported, 206 quotes matched by script; verifier compared all rows (a few from the quoted text, not by opening the file), then the corrected ones (M48-T2-verifier.log, M48-T4-verifier.log).
- M48-AC4: cycle-1 review: own comparison of both lists with the skill and agent files at fc51dca, no unsupported statement
- M48-AC5: cycle-1 review at fc51dca, 70 files, no failures, none skipped (.harness/evidence/M48-review.log)

### Validation
- `for t in readme-dictionary guides; do python3 .harness-dev/test-$t.py || exit 1; done` (tasks T2-T4): PASS (verifier: 18 OK and 11 OK, exit 0; `.harness/evidence/M48-T4-verifier.log`)
- the 10 README and guide test files named in the packet (task T1): PASS (verifier: every file exit 0; `.harness/evidence/M48-T1-verifier.log`)
- `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (milestone (reviewer runs once)): PASS (cycle-1 review at fc51dca, 70 files, no failures, none skipped; `.harness/evidence/M48-review.log`)

### Review
- Cycle 1 — whole milestone ea2d67a..fc51dca, Mid (sonnet). Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 1 OPTIONAL (see Follow-ups). No report file (PASS). Log `.harness/evidence/M48-review.log`.

### Review Cycles
0

### Decisions
- Planning: Batch constraint (easy uptake, FR100-FR111): how the harness plans, builds and reviews does not change; only installing and version reporting do. New scripts and tests use the Python standard library only. No test changes the owner's Claude Code configuration or makes a model call. Nothing in this batch touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects, pushes, or merges.
- Planning: the owner's untracked files under `.harness-dev/notes/` are not part of this batch. They are never added, committed, edited or removed; seeing them in `git status` is expected and is not an unclean tree to fix.
- Planning: the README must stay at 200 lines or fewer from this milestone on, with room left for M49's two diagrams, so entries are short; table rows are one line each.
- Planning: no skill file has a machine-readable owner-only mark; the fact comes from its description and text. `plan` is run by the owner, and the loop never plans.
- Implementation: the last column's `Yes` means the command's own file reserves it for the owner (plan, design, combine-features, tidy, telemetry, review-runs); `No` means its own file sets no such limit, which the README says in those words.

### Follow-ups
- Cycle-1 review (OPTIONAL): `.harness-dev/test-readme-dictionary.py` checks each table's column count and filled cells but not its headings, so a renamed or swapped heading would still pass. Assert the expected header rows.

## M49 — A developer new to the harness can read a front page of at most 200 lines, copy one quick start, and see the whole journey and one build step as diagrams

Status: REVIEW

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
71b2a78236b47540d5cfc14f546752ec6394d933 on m49-readme-front-page

### Evidence
- T1 — The finished front page with two diagrams, and the test that checks it: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M49-T1-verifier.log`.
- T2 — Render both diagrams and trace every box and arrow to its source: Mid (sonnet), attempt 3 Mid PASS — routed Mid: NO_TEST_ORACLE. Verifier: PASS. Logs: `.harness/evidence/M49-T2-verifier.log`.
- T3 — Check the M47 rule list against the finished pages: Mid (sonnet), attempt 3 Mid PASS — routed Mid: NO_TEST_ORACLE. Verifier: PASS. Logs: `.harness/evidence/M49-T4-verifier.log`.
- T4 — Remove the three contradictions the rule check found: Mid (sonnet), attempt 3 Mid PASS — routed Mid: NO_TEST_ORACLE. Verifier: PASS. Logs: `.harness/evidence/M49-T4-verifier.log`.
- M49-AC1: README.md: 184 lines, 12 headings in the required order, four harness words explained at first use; test-readme-front-page.py 11 tests exit 0 (.harness/evidence/M49-T4-verifier.log)
- M49-AC2: README.md ## Quick start and ## What it does to your repository; same test, with an altered copy failing for each missing or reversed fact (.harness/evidence/M49-T1-verifier.log)
- M49-AC3: .harness/evidence/M49-diagrams.md: 19 boxes, 28 arrows, 70 rows, 0 unsupported; mermaid-cli 12.2.0 exit 0 for both, exit 1 for a broken one; images M49-journey.png and M49-build-step.png. Verifier opened every cited source and re-rendered byte-identical images (.harness/evidence/M49-T2-verifier.log)
- M49-AC4: .harness/evidence/M49-rules.md: 172 rules, 169 kept, 3 permitted differences, 0 lost, 0 changed after T4 corrected three contradictions; verifier read the old README and all finished pages and agreed (.harness/evidence/M49-T4-verifier.log)

### Validation
- `for t in readme-front-page readme-dictionary guides design-skill plan-skill readme-telemetry; do python3 .harness-dev/test-$t.py || exit 1; done` (tasks T1-T4, final pages): PASS (verifier: every file exit 0, plus 11 related files; `.harness/evidence/M49-T4-verifier.log`)
- `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (milestone (reviewer runs once)): not run yet

### Review

### Review Cycles
0

### Decisions
- Planning: Batch constraint (easy uptake, FR100-FR111): how the harness plans, builds and reviews does not change; only installing and version reporting do. New scripts and tests use the Python standard library only. No test changes the owner's Claude Code configuration or makes a model call. Nothing in this batch touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects, pushes, or merges.
- Planning: the owner's untracked files under `.harness-dev/notes/` are not part of this batch. They are never added, committed, edited or removed; seeing them in `git status` is expected and is not an unclean tree to fix.
- Planning: no Mermaid renderer is installed. Render with a one-off `npx` run of the Mermaid command-line tool from a scratch folder outside this checkout; it downloads a package and may download a browser. Nothing is added to this project, and rendering is never part of an automated test. If the download is not possible, report it; do not count an unrendered diagram as passing.
- Planning: keep the order test on headings and the wording tests on facts, not on whole sentences.
- Implementation: the rule check found three places where the README and a guide disagreed. Two old guide statements were too wide for what the harness does (rule 18, one milestone per run; rule 102, unclear uncommitted work), so `docs/guides/workflow.md` keeps every old sentence word for word and gains one clarifying sentence for each, taken from `skills/implement/SKILL.md` and `agents/orchestrator.md`. They are additions, not permitted differences P1-P3, and are for the reviewer to judge. The third (rule 164) was the README row, now corrected.
- Implementation: T3 and T4 were verified together, because T4 finishes the record T3 started.

### Follow-ups
- No skill or agent file says how a `BLOCKED` milestone is reopened once the owner has decided. The README tells the reader to ask Claude Code to record the decision and reopen it, and says no command does this. A defined step would be better.
- `skills/scope-mvp/SKILL.md` (about line 284) still says `/harness:implement` will plan milestones; planning is `/harness:plan`. Skill text is outside this batch.
- `skills/review-runs/SKILL.md` says its script writes the report and changes nothing else, but the script also records the review date and the end of the reviewed period.
- `.harness/evidence/M48-dictionary.md` quotes the README as it was at M48; line numbers and the review-runs row have since moved on.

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
