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

### Outcome
`agents/references/planning.md` and `agents/references/fix-cycle.md` move to `skills/implement/references/`, and `agents/references/` is removed, so Claude Code no longer loads them as `harness:references:*` agent types. `planning.md` is split: the implementation-phase file keeps reconnaissance, the guard-test and page-test seeding and the slicing and sizing rules used at pick-up; a new `skills/implement/references/milestone-generation.md` holds "Generating milestones", "Adding a batch", "Every criterion checked before the plan is written" and "Full browser suite: ask once per batch", read only for those jobs. Every path to them in `agents/`, `skills/`, `scripts/`, `.harness-dev/test-*.py`, `docs/`, `fixtures/` and `README.md` is updated. Operational-complexity signals: none (about seven production files, most of them a path change).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M23-AC1: Nothing under `agents/` but agents: `agents/references/` no longer exists, and every file under `agents/` begins with agent frontmatter naming `name` and `description`. Assertion in a `.harness-dev/` test (FR63, AC25).
- [x] M23-AC2: No stale path: no file under `agents/`, `skills/`, `scripts/`, `docs/` or `fixtures/`, no `.harness-dev/test-*.py`, and not `README.md` contains `agents/references/`; and every reference-file path named in `agents/orchestrator.md` and `skills/plan/SKILL.md` resolves to an existing file. Assertions in the same test (FR63, AC25).
- [x] M23-AC3: Implementation phase reads only its own material: the implementation-phase planning reference contains no "Generating milestones", "Adding a batch", "Every criterion checked before the plan is written" or "Full browser suite: ask once per batch" section, and `skills/implement/references/milestone-generation.md` contains each of them; `agents/orchestrator.md`'s dispatch table sends milestone generation and adding a batch to the generation file and the implementation phase to the implementation-phase file only; `skills/plan/SKILL.md`'s "Adding a batch" pointer names the generation file. Assertions in the same test (FR62, AC25).
- [x] M23-AC4: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`); existing tests that read `agents/references/*.md` now read the moved files, and none of their assertions is removed (AC25).

### Baseline
a9e1092d0a7f0337870a37ada9db29d821dcb002 on m23-references-out-of-agents

### Evidence
- T1 — move references to skills/implement/references, split planning.md, update paths, add layout test: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS: 12 targeted test files exit 0 (test-reference-layout 7 OK; test-combine-features 135 OK); orchestrator.md 714 lines; no agents/references/ match; Tests Weakened NO. Logs: `.harness/evidence/M23-T1-verifier.log`.
- M23-AC1: test-reference-layout.py::AgentsDirHoldsOnlyAgents passes (verifier, .harness/evidence/M23-T1-verifier.log); ls agents/ shows no references/
- M23-AC2: test-reference-layout.py::NoStalePaths passes; grep -rn agents/references/ over agents skills scripts docs fixtures README.md .harness-dev/test-*.py returns no match (verifier log)
- M23-AC3: test-reference-layout.py::SplitPlanning (headings moved, dispatch-table rows, plan-skill pointer) passes (verifier log)
- M23-AC4: nine moved-path tests pass with only path/read-helper changes plus the plan-skill phrase the packet names, verifier diff review: Tests Weakened NO (verifier log); full suite loop left to the reviewer

### Validation
- Milestone command (reviewer runs once): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M23-AC4).

### Review
- Cycle 1 — Mid (sonnet), reason ORDINARY_IMPLEMENTATION (highest task T1 Mid/sonnet); diff a9e1092..c16ebcb, whole milestone. Verdict PASS: AC1-AC4 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. No report file (PASS). Full `.harness-dev/test-*.py` loop exit 0, 38 files (run by reviewer; `.harness/evidence/M23-review.log`).

### Review Cycles
0

### Decisions
- Planning: destination `skills/implement/references/`, beside `milestones-template.md` and `engineering-practices.md` that the orchestrator already reads; skill `references/` folders are not loaded as agents or skills. Owner may revert.
- Reworded AC25: "no file in the repository refers to `agents/references/`" → "no file under `agents/`, `skills/`, `scripts/`, `docs/` or `fixtures/`, no `.harness-dev/test-*.py`, and not `README.md` refers to `agents/references/`" — reason: as written it cannot hold, because `.harness/requirements.md` itself (AC25's own text) and historical records (`.harness/evidence/*.log`, `.harness/tasks/M1-T*.md`, `.harness-dev/progress.md`, `.harness-dev/token-efficiency-plan.md`, archives and notes) quote the path, and rewriting evidence is not allowed; the reworded check covers every live file FR63 names (agents, skills, scripts, tests, README) plus docs and fixtures; owner may revert.
- Planning: the orchestrator's 720-line cap guard tests go under each task packet's Files Allowed To Change; path changes must not grow `agents/orchestrator.md`.
- T1: "Screens with an agreed design" moved to `milestone-generation.md` with the four named sections, since it is a criterion-writing rule used only at generation; `milestone-generation.md` tells generation to also apply the reconnaissance, slicing and sizing rules in `planning.md`. Owner may revert.

### Follow-ups
- The installed plugin copy at /Users/ryankenny/Tools/AgenticCodingHarness still carries agents/references/ (and so still loads harness:references:* agent types) until it is re-synced from this repository; outside M23's diff.

## M24 — An orchestrator phase starts from one `phase-brief.py` call, records state only through `state.py`, and a continuation resumes from its handoff alone

Status: REVIEW

### Outcome
`agents/orchestrator.md` and `skills/implement/references/fix-cycle.md` start every phase with one `scripts/phase-brief.py <milestone>` call in place of hand-written state probes (the navigator's opening state brief is no longer asked for), and record status, accepted tasks, evidence, baseline and handoff only through `scripts/state.py`; hand edits are allowed only for free-text notes (decisions, follow-ups). On `CONTINUE` the orchestrator writes a structured `### Handoff` block through `state.py` (accepted tasks, remaining tasks, next action, baseline), and a continuation starts from `phase-brief.py` alone and reads no reference file. The 20-turn hand-off rule and `maxTurns: 30` are unchanged, and the file stays within its 720-line cap. Builds on M21, M22 and M23. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M24-AC1: Phase-brief opening: `agents/orchestrator.md` and `skills/implement/references/fix-cycle.md` each say a phase starts with one `phase-brief.py <milestone>` call, in place of hand-written state probes, and the orchestrator no longer asks the navigator for the opening state brief. Text assertions in a `.harness-dev/` test (FR59, AC24).
- [ ] M24-AC2: `state.py` only: both files say that status, accepted tasks, evidence, baseline and handoff are recorded only through `state.py`, and that hand edits are allowed only for free-text notes (decisions, follow-ups). Text assertions in the same test (FR59, AC24).
- [ ] M24-AC3: Handoff and continuation: `agents/orchestrator.md` says that on `CONTINUE` it writes a `### Handoff` block through `state.py` with accepted tasks, remaining tasks, the next action and the baseline, and that a continuation starts from `phase-brief.py` alone and reads no reference file. Text assertions; and on a fixture project, a handoff written by `scripts/state.py` appears verbatim in the next `scripts/phase-brief.py` output. Same test (FR60, AC24).
- [ ] M24-AC4: Unchanged turn rule: `agents/orchestrator.md` keeps the "At 20" hand-off rule and `maxTurns: 30`, and stays at or under 720 lines; the existing checks in `.harness-dev/test-agent-guards.py`, `test-orchestrator-inventory.py` and the 720-line cap tests pass (FR61, AC24).
- [ ] M24-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC24).

### Baseline
3e51c1f8761e8d684dd8eb8e28d5621c2627d9d0 on m24-phase-brief-opening

### Evidence
- T1 — phase-brief opening, state.py recording, handoff continuation + test: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS, exit 0, 6 test files OK; commit 80f9b51. Logs: `.harness/evidence/M24-T1-verifier.log`.
- M24-AC1: test-phase-brief-opening.py Text.test_ac1_opening_call OK (verifier, exit 0) — .harness/evidence/M24-T1-verifier.log
- M24-AC2: test-phase-brief-opening.py Text.test_ac2_recording_through_state_py OK (verifier, exit 0) — .harness/evidence/M24-T1-verifier.log
- M24-AC3: test-phase-brief-opening.py Text.test_ac3_continue_handoff_text + Handoff.test_handoff_appears_in_next_brief (fixture: state.py handoff appears verbatim under == Handoff == in phase-brief.py output) OK — .harness/evidence/M24-T1-verifier.log
- M24-AC4: Text.test_ac4_guards_kept OK; test-orchestrator-inventory.py (3 OK), test-agent-guards.py (3 OK), test-combine-features.py incl. 720 cap (135 OK); orchestrator.md 715 lines — .harness/evidence/M24-T1-verifier.log
- M24-AC5: Not run at task level; reviewer runs the milestone validation command (all .harness-dev/test-*.py)

### Validation
- Milestone command (reviewer runs once): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M24-AC5).

### Review

### Review Cycles
0

### Handoff
Accepted: T1 (Mid/sonnet attempt 3 PASS, verifier PASS exit 0, commit 80f9b51)
Remaining: none — implementation complete
Next: Status REVIEW: the skill invokes the reviewer; reviewer runs the milestone validation command (M24-AC5)
Baseline: 3e51c1f8761e8d684dd8eb8e28d5621c2627d9d0 on m24-phase-brief-opening

### Decisions
- Planning: the orchestrator is at its 720-line cap; the text that the phase brief and `state.py` replace (the navigator opening-brief list, hand-recording instructions) is removed in the same edit, so the file does not grow. The cap guard tests go under each packet's Files Allowed To Change.
- T1: `state.py` has no command for `### Validation` or `### Review Cycles`, so both files say those two are still written to both state files and checked with `check-state.py`, beside the rule that hand edits are only for free-text notes. Owner may revert.

### Follow-ups
- `scripts/state.py` has no `validation` or `review-cycles` command; adding them would let FR59's "hand edits only for free-text notes" hold without the exception recorded under Decisions.

## M25 — A dev-only `measure-spend.py` reports token spend by role, model and milestone for given projects and dates, pricing each record by its own model

Status: TODO

### Outcome
A new dev-only `.harness-dev/measure-spend.py`, referenced by no skill or agent, reports token spend for given project directories (including their feature worktrees) and a date range. It prices each record by the model id the record names, with separate 5-minute and 1-hour cache-write prices, from one dated price table, and deduplicates by message id. It reports the total, the split by role and model, milestones touched, cost per milestone, orchestrator cache rebuilds, orchestrator calls before the first worker, and the continuation share. Records from a model missing from the table are counted and named, not priced silently. Python standard library only. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M25-AC1: Hand-computed totals: on a small fixture set of transcripts under `.harness-dev/fixtures/`, a `.harness-dev/` test runs `measure-spend.py` and gets the dollar totals written by hand in the test (overall, and by role and by model), with a message id repeated across records counted once (FR64, AC26).
- [ ] M25-AC2: Two cache-write prices: in the same fixtures, a 1-hour cache write and a 5-minute cache write of the same size for the same model are priced at the table's two different prices; the table is one dict carrying the date its prices were taken. Same test (FR64, AC26).
- [ ] M25-AC3: Unknown model named: records from a model id absent from the table are counted and the model id is named in the report, and they are not added to any dollar total. Same test (FR64, AC26).
- [ ] M25-AC4: The rest of the report: on the fixtures the report gives the milestones touched, cost per milestone, orchestrator cache rebuilds, orchestrator calls before the first worker and the continuation share, each equal to the value the test states; records from a feature worktree of a given project are included; records outside the date range are excluded. Same test (FR64).
- [ ] M25-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`); no file under `agents/` or `skills/` names `measure-spend.py` (FR64, AC26).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: the script reads transcripts from a root it is given (defaulting to `~/.claude/projects/`) so the test never reads the owner's real transcripts; a project's feature worktrees are found by the transcript folder names Claude Code derives from the worktree paths. Owner may revert.
- Planning: each derived figure (milestone touched, cache rebuild, call before the first worker, continuation) is defined in the script's docstring and the fixture is built so each value can be counted by hand; the price table may be seeded from `.harness-dev/notes/2026-12-11-token-spend-review/scripts/agg.py` (an uncommitted note) and is dated where it is defined.

### Follow-ups
