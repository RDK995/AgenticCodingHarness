# M3 review — cycle 1 (whole milestone)

Diff: `git diff aa17e3fb79cae670c5a5e57cf3f24f818fc3b358 HEAD` (HEAD f717fc9, branch m3-plan-feature-split)
Tier: opus. No architecture.md (architectural drift N/A). No agreed design (design drift N/A).

Verdict: **CHANGES REQUIRED**

## Validation run by the reviewer (full log: `.harness/evidence/M3-review.log`)

- `python3 .harness-dev/test-plan-skill.py` — 25 tests OK, exit 0
- `python3 .harness-dev/test-start-features.py` — 12 tests OK, exit 0
- `python3 scripts/check-state.py .harness/state.json --milestones .harness/milestones.md --requirements .harness/requirements.md` — `OK: 10 milestone(s), state schema v1`, exit 0
- Full dev suite `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — **FAILS**: 28 of 29 files pass; `.harness-dev/test-full-suite-question.py` fails 1 test (see F1).
- No browser suite exists in this repository; no `.harness/settings.json` full-suite line, so no full browser run.
- Independent reproduction: rebuilt the fixture with `build.py` in a temp dir, ran `scripts/start-features.py` with the temperature/slugs split. Exit 0; main HEAD = `R100 .harness/requirements.md -> .harness/archive/feature-split/requirements.md` + `A .harness/archive/feature-split/feature-split.md`; `git status --porcelain` empty; both `merge-base feature/<name> main` = pre-split commit; worktrees at `<parent>/independent.features/{temperature,slugs}`; each holds only its own ids; note maps every id. A new-batch-style split covering a subset of ids was refused (`requirement FR2 is given to no feature`, exit 1). Temp dirs removed.

## Acceptance criteria

Acceptance Criterion:
M3-AC1: `skills/plan/SKILL.md` tells the planner to decide whether the requirements form two or more independently buildable and testable groups; plan as one piece without asking when not / one feature / criterion spans groups; otherwise show name, ids (each in exactly one feature), one-line reason, Goal/Constraints/Non-Goals/Decisions copied; for a new batch it splits only that batch's requirements.

Implementation Evidence:
`skills/plan/SKILL.md` "## Deciding on a feature split" (steps 1-3 and the new-batch paragraph); Algorithm invokes it before both orchestrator invocations.

Test Evidence:
`.harness-dev/test-plan-skill.py` FeatureSplitDecision (test_rules_present_in_order, test_creates_nothing_before_the_answer, test_new_batch_splits_only_its_own_requirements, test_algorithm_decides_before_each_orchestrator_invocation, test_section_sits_between_algorithm_and_yes_section) — re-run, OK.

Result:
PASS (the text the criterion requires is present and tested; the new-batch path it describes cannot complete — see F2)

---

Acceptance Criterion:
M3-AC2: accepts yes, no or adjust; adjust (move ids, rename, merge two) shows the new split again; no plans as one piece in place as M1; no answer creates nothing.

Implementation Evidence:
`skills/plan/SKILL.md` "Deciding on a feature split" step 4.

Test Evidence:
`.harness-dev/test-plan-skill.py` FeatureSplitDecision.test_answers_yes_no_adjust — re-run, OK.

Result:
PASS

---

Acceptance Criterion:
M3-AC3: after the feature copies, `scripts/start-features.py` moves main's `.harness/requirements.md` to `.harness/archive/` with an id-to-feature note and commits only that move; `git show --name-status` lists only those paths; `git status --porcelain` empty.

Implementation Evidence:
`scripts/start-features.py` `archive_requirements()` and `section_ids()`, called at the end of `main()`.

Test Evidence:
`.harness-dev/test-start-features.py` TestM3AC3 (test_requirements_archived_with_note, test_existing_archive_directory_not_overwritten, test_untracked_requirements_archived) — re-run, 12 OK; reproduced independently on the plan-split fixture.

Result:
PASS

---

Acceptance Criterion:
M3-AC4: fixture builder committed with the tests; independent fixture shows the split and creates nothing before the answer; after yes branches at main's commit, worktrees at FR2 paths, own ids only, plan passes check-state, committed, main requirements archived and nothing else changes; no gives a single plan in place; dependent fixture gives no suggestion; evidence saved under `.harness/evidence/M3-fixture-run/`.

Implementation Evidence:
`.harness-dev/fixtures/plan-split/build.py`; `.harness/evidence/M3-fixture-run/` (README.md, commands.log, split-shown.md, yes-path.txt, no-path.txt, dependent.txt). Recorded at 105f60f; `skills/` and `scripts/` are unchanged between 105f60f and HEAD. Plan files written by a disclosed stand-in for `harness:orchestrator`.

Test Evidence:
Recorded run (yes-path.txt: before-answer branch/worktree checks, merge-base SAME for both, `git worktree list`, check-state exit 0 per feature, main `show --name-status` and empty status; no-path.txt; dependent.txt). Reviewer rebuilt the fixture and re-ran the script steps with matching results.

Result:
PASS

## Findings

### F1

Severity:
BLOCKER

Problem:
The milestone's validation command fails. `.harness-dev/test-full-suite-question.py` `PlanStopsAtPlanningBoundary.test_stops_before_implementing_after_planning` raises `ValueError: substring not found` on `text.index("IF missing: invoke")`.

Evidence:
`skills/plan/SKILL.md` lines 56-59: M3-T2 (1f64720) inserted "first run "Deciding on a feature split" below; ..." between `IF missing:` and `invoke harness:orchestrator`, so the whitespace-collapsed anchor the test slices on no longer exists. Test at `.harness-dev/test-full-suite-question.py:126`. Output in `.harness/evidence/M3-review.log`.

Why it matters:
`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` exits 1, so the milestone cannot pass its gate, and the guard that `/harness:plan` stops at the planning boundary (and records the full-suite yes) no longer runs. Task-level verification ran only each task's own test file, so this regression went unseen.

Suggested correction:
Re-anchor the slice on text that still begins the missing-plan planning (for example `"invoke harness:orchestrator to do reconnaissance"`), keeping its three phrase assertions unchanged, and list the edited assertion with its reason under M3 Evidence. Then re-run the whole dev suite.

### F2

Severity:
IMPORTANT

Problem:
The new-batch split path cannot succeed. The skill tells the planner, for a new batch, to split only that batch's requirements and on yes to run `start-features.py`. But `check()` refuses any split that does not give every id in `.harness/requirements.md` to a feature (reproduced: `refused: requirement FR2 is given to no feature`, exit 1), and `archive_requirements()` would in any case move main's whole `requirements.md` away, leaving the already-planned batch's milestones with no requirements. The owner is offered a split whose yes always fails. No test covers the new-batch split with an existing plan.

Evidence:
`skills/plan/SKILL.md` Algorithm new-batch branch (lines ~46-49) and "Deciding on a feature split" opening paragraph; `scripts/start-features.py` `check()` lines 145-155 and `archive_requirements()`; already noted in `.harness/milestones.md` M3 Follow-ups item 1.

Why it matters:
Incorrect owner-facing behaviour shipped in this milestone. It fails safe (refused, nothing created), but the owner is asked to decide on a split that cannot be carried out, and the spec (FR22 "full requirements") and M3-AC1 ("only that batch's requirements") pull in opposite directions without a recorded decision.

Suggested correction:
This needs an owner decision; the fix cycle should put it to them rather than choose. Two options: (a) until decided, the skill plans a new batch on a project that already has a plan as one piece without suggesting a split, with M3-AC1's new-batch clause reworded to match; or (b) `start-features.py` accepts a split covering only the unplanned ids and the main checkout archives only that batch's share, with a script-level test. Option (a) is smaller and keeps FR22 as written.
