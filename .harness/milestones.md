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

### Outcome
`agents/orchestrator.md` and `skills/implement/references/fix-cycle.md` start every phase with one `scripts/phase-brief.py <milestone>` call in place of hand-written state probes (the navigator's opening state brief is no longer asked for), and record status, accepted tasks, evidence, baseline and handoff only through `scripts/state.py`; hand edits are allowed only for free-text notes (decisions, follow-ups). On `CONTINUE` the orchestrator writes a structured `### Handoff` block through `state.py` (accepted tasks, remaining tasks, next action, baseline), and a continuation starts from `phase-brief.py` alone and reads no reference file. The 20-turn hand-off rule and `maxTurns: 30` are unchanged, and the file stays within its 720-line cap. Builds on M21, M22 and M23. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M24-AC1: Phase-brief opening: `agents/orchestrator.md` and `skills/implement/references/fix-cycle.md` each say a phase starts with one `phase-brief.py <milestone>` call, in place of hand-written state probes, and the orchestrator no longer asks the navigator for the opening state brief. Text assertions in a `.harness-dev/` test (FR59, AC24).
- [x] M24-AC2: `state.py` only: both files say that status, accepted tasks, evidence, baseline and handoff are recorded only through `state.py`, and that hand edits are allowed only for free-text notes (decisions, follow-ups). Text assertions in the same test (FR59, AC24).
- [x] M24-AC3: Handoff and continuation: `agents/orchestrator.md` says that on `CONTINUE` it writes a `### Handoff` block through `state.py` with accepted tasks, remaining tasks, the next action and the baseline, and that a continuation starts from `phase-brief.py` alone and reads no reference file. Text assertions; and on a fixture project, a handoff written by `scripts/state.py` appears verbatim in the next `scripts/phase-brief.py` output. Same test (FR60, AC24).
- [x] M24-AC4: Unchanged turn rule: `agents/orchestrator.md` keeps the "At 20" hand-off rule and `maxTurns: 30`, and stays at or under 720 lines; the existing checks in `.harness-dev/test-agent-guards.py`, `test-orchestrator-inventory.py` and the 720-line cap tests pass (FR61, AC24).
- [x] M24-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC24).

### Baseline
3e51c1f8761e8d684dd8eb8e28d5621c2627d9d0 on m24-phase-brief-opening

### Evidence
- T1 — phase-brief opening, state.py recording, handoff continuation + test: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS, exit 0, 6 test files OK; commit 80f9b51. Logs: `.harness/evidence/M24-T1-verifier.log`.
- M24-AC1: test-phase-brief-opening.py Text.test_ac1_opening_call OK (verifier, exit 0) — .harness/evidence/M24-T1-verifier.log
- M24-AC2: test-phase-brief-opening.py Text.test_ac2_recording_through_state_py OK (verifier, exit 0) — .harness/evidence/M24-T1-verifier.log
- M24-AC3: test-phase-brief-opening.py Text.test_ac3_continue_handoff_text + Handoff.test_handoff_appears_in_next_brief (fixture: state.py handoff appears verbatim under == Handoff == in phase-brief.py output) OK — .harness/evidence/M24-T1-verifier.log
- M24-AC4: Text.test_ac4_guards_kept OK; test-orchestrator-inventory.py (3 OK), test-agent-guards.py (3 OK), test-combine-features.py incl. 720 cap (135 OK); orchestrator.md 715 lines — .harness/evidence/M24-T1-verifier.log
- M24-AC5: reviewer cycle 1 ran the full `.harness-dev/test-*.py` loop: exit 0, 39 files — .harness/evidence/M24-review.log

### Validation
- Milestone command (reviewer runs once): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M24-AC5). Result: PASS (reviewer: all 39 test files exit 0; `.harness/evidence/M24-review.log`).

### Review
- Cycle 1 — Mid (sonnet), reason ORDINARY_IMPLEMENTATION (highest task T1 Mid/sonnet); diff 3e51c1f..da68939, whole milestone. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. No report file (PASS).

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

Status: REVIEW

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
7fa341e26fdfefa395e6e1bf8227101519dab793 on m25-measure-spend

### Evidence
- T1 — measure-spend.py, fixtures and test: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: .harness/evidence/M25-T1-verifier.log. Logs: `.harness/evidence/M25-T1-worker.log`.
- M25-AC1: test-measure-spend.py::test_hand_computed_report asserts total_usd 16.992, by_role, by_model, calls 13; repeated message id A priced once (6.00); verifier recomputed 16.992 from fixture tokens x PRICES (.harness/evidence/M25-T1-verifier.log)
- M25-AC2: test_cache_write_prices_differ: sonnet 5m write 1M = 2.50, 1h write 1M = 4.00, worker role 8.0 (would be 6.50 if both 5m); test_price_table_is_one_dated_dict checks PRICES['date']
- M25-AC3: test_unknown_model_named_and_not_priced: unknown_models == {claude-mystery-1: 1}, absent from by_model, total unchanged 16.992; test_text_report_names_unknown_model
- M25-AC4: test_hand_computed_report: milestones [M25, M26a], by_milestone M25 7.492 / M26a 1.5, cache rebuilds 1, calls before first worker runs [2] median 2, continuation_share 0.2/0.992; worktree -tmp-demo-features-x haiku 1.50 included; 2026-12-12 call and -tmp-demo2/-tmp-other excluded
- M25-AC5: verifier ran every .harness-dev/test-*.py exit 0; test_no_skill_or_agent_names_the_script passes (.harness/evidence/M25-T1-verifier.log)

### Validation
- Task T1: `python3 .harness-dev/test-measure-spend.py` — PASS (worker and verifier: 6 tests OK, exit 0; `.harness/evidence/M25-T1-verifier.log`)
- Milestone (reviewer runs once): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review

### Review Cycles
0

### Decisions
- T1: `calls` in the report counts every in-range call, unknown-model ones included; dollar figures exclude unknown models. Prices seeded from the 2026-12-11 review notes (`platform_levers.md` price table), since `agg.py` holds only ratios. Owner may revert.
- Planning: the script reads transcripts from a root it is given (defaulting to `~/.claude/projects/`) so the test never reads the owner's real transcripts; a project's feature worktrees are found by the transcript folder names Claude Code derives from the worktree paths. Owner may revert.
- Planning: each derived figure (milestone touched, cache rebuild, call before the first worker, continuation) is defined in the script's docstring and the fixture is built so each value can be counted by hand; the price table may be seeded from `.harness-dev/notes/2026-12-11-token-spend-review/scripts/agg.py` (an uncommitted note) and is dated where it is defined.

### Follow-ups
- test-measure-spend.py has a tautological assertNotEqual(2.5 * 2, 2.5 + 4.0) under the AC2 test; the real check is the worker-role 8.0 sum. Remove or replace in a later tidy.
- Haiku 5.5's >100k-prompt price tier is not modelled in PRICES (documented in a comment).
