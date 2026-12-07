# Milestones

## M1 — Planning is run by the owner through /harness:plan, and implement and the loop point to it

Status: DONE

### Outcome
A new owner-run skill `skills/plan/SKILL.md` (`/harness:plan`) does the planning `/harness:implement`'s first run does today: it refuses unless `## Open Questions` is `None`, has the orchestrator generate milestones or add a batch, asks the per-batch full-suite question, and stops. `/harness:implement` and `/harness:implement-loop` no longer plan: with agreed requirements unplanned (or `.harness/milestones.md` missing) they stop with a plain message to run `/harness:plan` first, and `scripts/implement-loop.py start` refuses before starting a step session. Roasting offers no feature choice and its closing message points to `/harness:plan`. This slice plans everything as one piece; the feature split comes in M2-M3. Walking skeleton of the batch: every later fixture is planned through this entry point. Operational-complexity signals: SUBSYSTEMS_GT_3 (seam check: the implement skill, loop script and skill, orchestrator and roast skill each get one redirect of the same rule, and the only code change is the loop's start-time check; splitting it would leave a half where implement no longer plans and nothing does, so the single signal does not require a split). `agents/orchestrator.md` is at its 720-line cap (`.harness-dev/test-orchestrator-inventory.py`), so its owner-run rule must replace or extend existing lines, not add lines.

Detail: `.harness/archive/M1.md`

## M2 — An approved feature split creates each feature's branch, worktree, requirements and plan, or refuses the whole split

Status: DONE

### Outcome
Given a split the owner has approved, a new script `scripts/start-features.py` (a script so the git and file steps are testable at script level, as AC1 asks) checks every feature's name, branch and worktree path first and refuses the whole split with one plain line if any clashes or a parent is not writable. Otherwise, for each feature, it creates `feature/<name>` at the main branch's commit and a worktree at `<project parent>/<project dir name>.features/<name>`, archives any earlier batch state the worktree inherited, writes that feature's share of the requirements (original ids kept; Goal, Constraints, Non-Goals and Decisions copied) and commits it. `/harness:plan` then plans each feature's milestones inside its worktree and commits them there. Operational-complexity signals: none (one new script, one skill extended, one new test file).

Detail: `.harness/archive/M2.md`

## M3 — /harness:plan suggests a feature split, acts only on the owner's yes, no or adjust, and files the main requirements

Status: DONE

### Outcome
`/harness:plan` decides whether the agreed requirements fall into two or more groups that can each be built and tested without another's unmerged work. If not (including a one-feature split, or a criterion spanning two groups that keeps them together) it plans as one piece without asking. If so it shows each suggested feature's name, ids and one-line reason and creates nothing until the owner answers: yes makes the features (M2), no plans everything in place as today, adjust shows the new split again, no answer creates nothing. After a yes the main checkout's full requirements are moved to `.harness/archive/` with an id-to-feature note, and only that move is committed there. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF (seam check: the proof is a recorded fixture run of the skill on a local fixture repository, not a remote or production environment, and the split judgement cannot be shown any other way; no concurrency or lifecycle change, so the single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M3-AC1: `skills/plan/SKILL.md` tells the planner to decide whether the requirements form two or more independently buildable and testable groups; to plan as one piece without asking when they do not, when the split has only one feature, or by keeping together groups an acceptance criterion spans; and otherwise to show, before anything is created, each feature's name (lowercase letters, digits and hyphens), its requirement and criterion ids (each id in exactly one feature) and one line on why it stands alone, with Goal, Constraints, Non-Goals and Decisions copied to every feature; for a new batch it splits only that batch's requirements — text assertions in `.harness-dev/test-plan-skill.py` (FR20, edge cases).
- [x] M3-AC2: `skills/plan/SKILL.md` accepts **yes**, **no** or **adjust**: *adjust* (move ids, rename, merge two) shows the new split again for another answer; *no* plans everything as one piece in the current checkout exactly as M1; no answer creates nothing — text assertions in `.harness-dev/test-plan-skill.py` (FR21).
- [x] M3-AC3: After the feature copies are made, `python3 scripts/start-features.py` (its archive step) moves the main checkout's `.harness/requirements.md` to `.harness/archive/` with a note mapping each requirement and criterion id to the feature that took it, and commits only that move: the commit's `git show --name-status` lists only those paths and `git status --porcelain` is empty afterwards — `.harness-dev/test-start-features.py` (FR22, AC1).
- [x] M3-AC4: Fixture run: a fixture builder committed with the tests makes a repository whose agreed requirements form two independent groups, and one whose requirements depend on each other. Following `skills/plan/SKILL.md` on the first shows the split and creates no branch or worktree before the answer; after yes both `feature/<name>` branches start at main's commit, both worktrees exist at the FR2 paths, each holds only its own ids and a plan that passes `scripts/check-state.py`, all committed, and the main checkout's requirements are archived with the id note and nothing else there changes; answering no instead produces a single plan in place; the dependent fixture produces no split suggestion. The commands run, the split shown and the resulting `git log`/`git worktree list` are saved under `.harness/evidence/M3-fixture-run/` (AC1).

### Baseline
aa17e3fb79cae670c5a5e57cf3f24f818fc3b358 on m3-plan-feature-split

### Evidence
Tasks (each re-verified by a fresh harness:verifier; logs under `.harness/evidence/`):
- T1 — `scripts/start-features.py` archive step + `TestM3AC3` — Mid attempt 3 FAIL (untracked `requirements.md` pathspec crash; packet defect, corrected) → Top attempt 4 PASS — 3fcaa74 — test-start-features.py 12 OK exit 0 (M3-T1-verifier.log)
- T2 — `/harness:plan` "Deciding on a feature split" + `FeatureSplitDecision` — Mid attempt 3 PASS — 1f64720 — test-plan-skill.py 25 OK exit 0 (M3-T2-verifier.log)
- T3 — `.harness-dev/fixtures/plan-split/build.py` + recorded run — Top attempt 4 PASS, routed Top: NO_TEST_ORACLE — d42d5bb — verifier re-ran builder, start-features and check-state on a fresh build (M3-T3-verifier.log)

Per criterion:
- M3-AC1: test-plan-skill.py FeatureSplitDecision (test_rules_present_in_order, test_creates_nothing_before_the_answer, test_new_batch_splits_only_its_own_requirements, test_algorithm_decides_before_each_orchestrator_invocation, test_section_sits_between_algorithm_and_yes_section); verifier: 25 tests OK exit 0 — M3-T2-verifier.log (1f64720)
- M3-AC2: test-plan-skill.py FeatureSplitDecision.test_answers_yes_no_adjust; verifier: 25 tests OK exit 0 — M3-T2-verifier.log (1f64720)
- M3-AC3: test-start-features.py TestM3AC3 (test_requirements_archived_with_note, test_existing_archive_directory_not_overwritten, test_untracked_requirements_archived); verifier: 12 tests OK exit 0, ad hoc staged-file check shows only the archive move committed — M3-T1-verifier.log (3fcaa74)
- M3-AC4: .harness-dev/fixtures/plan-split/build.py + recorded run in .harness/evidence/M3-fixture-run/ (README.md maps each clause); verifier re-ran builder, start-features and check-state on a fresh build: merge-bases == pre-split commit, worktrees at <parent>/independent.features/<name>, own ids only, check-state exit 0, main HEAD = R100 requirements.md + A feature-split.md, status empty — M3-T3-verifier.log (d42d5bb). Plan files written by the task worker in place of a harness:orchestrator invocation (stated in README).

### Validation
Planned: `python3 .harness-dev/test-plan-skill.py`, `python3 .harness-dev/test-start-features.py`, the recorded fixture run under `.harness/evidence/M3-fixture-run/`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.
Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — not run in this phase (task-level runs only).

### Review
Cycle 1 — Top (opus), report `.harness/reviews/M3-cycle1.md`, log `.harness/evidence/M3-review.log` — CHANGES REQUIRED: AC1-AC4 PASS; F1 BLOCKER (dev suite fails: `test-full-suite-question.py` anchor), F2 IMPORTANT (new-batch split cannot succeed; owner decision).
Pre-correction: f717fc931544f7d77a633dcf7a952d124ace69bc
Corrections: F1 → M3-C1, Cheap (haiku) attempt 1 PASS, verifier `.harness/evidence/M3-C1-verifier.log` (packet test exit 0; whole dev suite 28 files OK, loop exit 0). Edited assertion: `PlanStopsAtPlanningBoundary.test_stops_before_implementing_after_planning` anchor `"IF missing: invoke"` → `"invoke harness:orchestrator to do reconnaissance"` — reason: M3-T2 put the feature-split step at the head of the IF-missing branch; the three phrase assertions are unchanged. F2 → escalated to the owner (below), resolved 7 Dec 2026 with option (b) (see Decisions), then routed: M3-C2 `scripts/start-features.py` new-batch split + `TestNewBatchSplit` (5 tests) — Mid (sonnet) attempt 3 PASS, verifier `.harness/evidence/M3-C2-verifier.log` (17 tests OK exit 0; scratch subset run: main's rewritten requirements parse to FR1, FR2 with no errors; empty/missing/no-key state.json output identical to before) — c2b16af; M3-C3 `skills/plan/SKILL.md` new-batch wording + 2 assertions in `test_yes_section_files_requirements_archive` — Cheap (haiku) attempt 1 PASS, verifier `.harness/evidence/M3-C3-verifier.log` (test-plan-skill.py 25 OK, test-full-suite-question.py 9 OK) — fd84bcf. Verifier FAIL notes judged: C2 criterion 4 (docstring) and C3 criterion 1 (step-3 prose) have no test; both checked against the diff by the orchestrator and accepted as prose-only criteria the packets did not ask to test.
Whole dev suite after corrections: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — 28 files, loop exit 0 (`.harness/evidence/M3-C3-dev-suite.log`).
Files changed by corrections (`git diff --name-only f717fc9 HEAD`, excluding `.harness/`): `.harness-dev/test-full-suite-question.py` — F1; `scripts/start-features.py`, `.harness-dev/test-start-features.py`, `skills/plan/SKILL.md`, `.harness-dev/test-plan-skill.py` — F2 (each named by the owner's option-(b) decision). No changed file outside the findings.
Failed last cycle: `.harness-dev/test-full-suite-question.py` (PlanStopsAtPlanningBoundary.test_stops_before_implementing_after_planning)

Escalation (F2):

Problem:
`/harness:plan` offers the owner a feature split when a new batch is added to a project that already has a plan, but that split can never be carried out. `scripts/start-features.py` `check()` refuses a split that does not give every id in `.harness/requirements.md` to a feature (reviewer reproduced: `refused: requirement FR2 is given to no feature`, exit 1), and `archive_requirements()` (FR22) moves main's whole `requirements.md` away, which would leave the existing plan's milestones with no requirements.

Requirement/milestone affected:
M3-AC1 ("for a new batch it splits only that batch's requirements"); requirements Edge Case "A new batch is added to an existing plan" vs FR22 ("the main checkout's full `.harness/requirements.md` is moved"). The requirements pull in opposite directions for this case and no recorded decision settles it.

Attempts made:
1. Reviewer (cycle 1, opus) reproduced the refusal on the plan-split fixture with a subset split; fails safe (nothing created).
2. Checked whether a rewording within the orchestrator's limits could settle it: no — option (a) drops a behaviour the requirements name (intent changes), option (b) changes FR22's archive scope. Both are product decisions.
3. F1 corrected and verified in this cycle so only F2 remains.

Remaining issue:
F2 (IMPORTANT) open. All other criteria PASS per the cycle-1 review.

Recommended decision:
(a) For now, when a batch is added to a project that already has a plan, `/harness:plan` plans it as one piece without suggesting a split; reword M3-AC1's new-batch clause and the requirements edge case to say so; record the full new-batch split as a later requirement. Smaller, keeps FR22 as written. Alternative (b): `start-features.py` accepts a split covering only the unplanned ids and main archives only that batch's share — more work, needs FR22 reworded and a script-level test.

Cycle 2 — Mid (sonnet; corrections C1 haiku, C2 sonnet, C3 haiku), scope `git diff f717fc9 794f872`, log `.harness/evidence/M3-review.log` — PASS: M3-AC1..AC4 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL; F1 and F2 confirmed resolved; dev suite re-run exit 0.

### Review Cycles
2

### Decisions
- Owner decision, 7 Dec 2026, resolving escalation F2: option (b). Done in M3-C2/M3-C3; M3 back at REVIEW. `scripts/start-features.py` must accept a split covering only the ids no existing milestone owns (owned ids are neither required nor allowed), and its archive step must move only that batch's requirements out of main's `.harness/requirements.md` (with the id-to-feature note), leaving the existing plan's requirements in place and committing only that change. FR22 and the new-batch edge case in `.harness/requirements.md` were reworded to match. Remaining work: implement this in the script, add script-level tests for a subset split in `.harness-dev/test-start-features.py`, align `skills/plan/SKILL.md`'s new-batch wording, then return M3 to REVIEW. Status reset BLOCKED → IN_PROGRESS by the owner's decision.
- New-batch ownership (M3-C2 implementation decision): an existing plan is `.harness/state.json` with a non-empty `requirements` map (missing file, missing key or empty map = full split as before; unreadable JSON or a non-object map is refused). Owned requirement ids are that map's keys; a criterion is owned when it cites any owned FR id (single `FRn` or a range `FRa-FRb` / `FRa–FRb`), or cites no FR id at all (kept in main, the non-destructive choice). Main's requirements are rewritten to the owned ids; the archive holds the batch's share.
- Main checkout's requirements are filed at `.harness/archive/feature-split/` (`-2`, `-3` if taken) as `requirements.md` plus `feature-split.md` (`- FR1 → <name>` per id); the commit pathspec names `.harness/requirements.md` only when it was tracked (M3 implementation decision).
- The fixture run's per-feature and in-place plans were written by the T3 worker in place of a `harness:orchestrator` invocation (a worker cannot spawn agents); the run proves the skill's steps and scripts, not the orchestrator's milestone judgement.

### Follow-ups
- Settled (owner decision 7 Dec 2026, option b; M3-C2/C3): the new-batch split is accepted by start-features.py and only that batch's requirements leave main. Remaining nit: a criterion that cites no FR id is always kept in main on an existing plan, so a new batch whose criteria cite no FR id cannot give them to a feature (the split is refused naming the id, failing safe); the owned-id refusal tests do not assert the milestone name in the message.
- skills/plan/SKILL.md 'After the owner's yes' step 2 says 'exactly as FR1 planning above' (a requirement id, not a section) and does not say whether the split decision re-runs inside a feature worktree.
- On the no/no-split path the Algorithm writes milestones.md/state.json in the main checkout without a commit step (unchanged M1 behaviour), while the yes path commits each feature's plan.

## M4 — Two features combine onto a new combined branch with their harness state filed per feature

Status: DONE

### Outcome
`/harness:combine-features <a> <b>` creates `combine/a+b` from current main in the main checkout and merges the features in the order given, filing each feature's harness state under `.harness/archive/features/<name>/` instead of merging it line by line, unioning the guard-test list and page-to-test map, and writing the combined branch's requirements. The mechanical steps live in a new `scripts/combine-features.py` that a first `skills/combine-features/SKILL.md` drives; this slice covers features whose code does not conflict, started through `scripts/start-features.py`. This is the combine half's largest integration risk: every two features both change `.harness/` state, so their merge conflicts there unless the state is filed. Operational-complexity signals: none (one new script, one new skill, one new test file).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M4-AC1: In a fixture with two feature worktrees whose code changes touch different files, and one commit added to main after they started, `python3 scripts/combine-features.py` (the combine step, features `a b`) creates `combine/a+b` from current main's commit in the main checkout and merges `feature/a` then `feature/b` in that order (first-parent history: main's commit, then a's merge, then b's), so main's new commit is on the combined branch — `.harness-dev/test-combine-features.py` (FR9, edge case "main has moved on").
- [x] M4-AC2: On `combine/a+b`, each feature's `.harness/requirements.md`, `milestones.md`, `state.json`, `evidence/`, `tasks/` and `reviews/` sit under `.harness/archive/features/<name>/` with their feature-branch contents, no file under `.harness/` contains a conflict marker, and no merge stopped on a `.harness/` state file — `.harness-dev/test-combine-features.py` (FR12a).
- [x] M4-AC3: `.harness/guard-tests.md` and `.harness/page-tests.md` on the combined branch hold the union of main's and every feature's entries with no duplicate entry, and when both features add an entry for the same file both entries are kept — `.harness-dev/test-combine-features.py` (FR12b, edge case "same guard test or page mapping").
- [x] M4-AC4: The combined branch's active `.harness/requirements.md` names the combined features and their merge order and has one functional requirement that every feature's acceptance-criteria tests pass together, and `scripts/requirements_ids.py` parses it without errors — `.harness-dev/test-combine-features.py` (FR12c).
- [x] M4-AC5: A feature with no commits beyond its starting point combines as a no-op merge, and that is recorded in the combined branch's `.harness/combine.md` — `.harness-dev/test-combine-features.py` (edge case "a feature has no commits").

### Baseline
4583088bee666b465be87bd1872f3b7e513ffd38 on m4-combine-features

### Evidence
Tasks (each verified by a fresh harness:verifier; T1-T3 re-verified at 6bb15aa by this continuation; logs under `.harness/evidence/`):
- T1 — `scripts/combine-features.py` merge-in-order + state filing + tests — Mid attempt 3 PASS — f86d9f5 — test-combine-features.py 14 OK exit 0 at HEAD; 8 OK exit 0 at f86d9f5 (M4-T1-verifier.log)
- T2 — guard/page list union + combined requirements — Cheap attempt 1 PASS — 680a3a5 — 14 OK exit 0; T1 assertions unchanged (M4-T2-verifier.log)
- T3 — first `skills/combine-features/SKILL.md` — Cheap attempt 1 PASS — 6bb15aa — test-full-suite-question.py 9 OK + frontmatter check exit 0; packet constraint checklist all pass (verifier report; M4-T3-verifier.log from first run)
- T4 — AC4 test checks merge order and exact FR1 "pass together" line; Goal path in backticks per M4-T2 packet shape — Cheap attempt 1 PASS — 2776fd4 — 14 OK exit 0 (M4-T4-verifier.log)

Per criterion:
- M4-AC1: test-combine-features.py TestAC1.test_creates_branch_and_merges_in_order (first-parent main_new → merge a → merge b → record; each merge's parents checked; main_new.py on branch) — M4-T1-verifier.log
- M4-AC2: TestAC2.test_state_filed_and_clean (filed files byte-equal to `feature/<name>` copies; no conflict marker under `.harness/`; no MERGE_HEAD; clean status) — M4-T1-verifier.log
- M4-AC3: TestAC3.test_lists_hold_union_without_duplicates (each entry count 1; same-file different-text entries both kept; no placeholder) + TestMergeList (4) — M4-T2-verifier.log
- M4-AC4: TestAC4.test_combined_requirements_name_features_and_order (`merged in this order: a, b.`; exact FR1 line; `functional_requirement_ids` → {FR1}, no errors) — M4-T4-verifier.log
- M4-AC5: TestAC5.test_feature_without_commits_is_a_recorded_no_op (2 first-parent commits; combine.md `feature/c` line says no-op; no archive for c) — M4-T1-verifier.log

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.
Run at 2776fd4 by harness:navigator: test-combine-features.py 14 OK exit 0; dev suite 29 files all OK, no FAILED — `.harness/evidence/M4-validation.log`.
Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review
Cycle 1 — Mid (sonnet; highest routed task T1 sonnet), scope `git diff 4583088 db75dac` (whole milestone), log `.harness/evidence/M4-review.log` — PASS: M4-AC1..AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL; dev suite re-run exit 0.

### Review Cycles
0

### Decisions
- The mechanical steps of `/harness:combine-features` (listing, pre-checks, branch creation, merges, state filing, list union, test runs, fix milestone, records) go in `scripts/combine-features.py` so they are testable; judgement (classifying conflicts, asking the owner) stays in the skill (planning decision, 2026-12-07).

### Follow-ups
- Red-first runs for T1/T2 are not reproducible from history (each landed as one commit); T4's Red run is reported by its worker only.
- No `.harness/guard-tests.md` entry covers the combine-features area.

## M5 — /harness:combine-features lists features and refuses unsafe combines, and only the owner runs it

Status: DONE

### Outcome
With no feature names the skill lists every feature worktree with its name, path, branch, milestones DONE out of total and whether a loop runs there, changing nothing. Before creating anything it refuses unsafe combines (too few names, missing feature, running loop, dirty feature worktree, dirty main checkout) in one plain sentence each, and asks before combining a feature with unfinished milestones. The skill says it is owner-only, and the loop's instructions and the orchestrator say they never run it. `agents/orchestrator.md` is at its 720-line cap (`.harness-dev/test-orchestrator-inventory.py`), so its rule must extend an existing line (the `/harness:design` rule) rather than add lines. Operational-complexity signals: none (script and skill extended, two instruction files get one rule each, tests).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M5-AC1: `python3 scripts/combine-features.py` with no feature names (what the skill runs for `/harness:combine-features` with no arguments) prints, for every feature worktree of a fixture repository, its name, worktree path, branch, milestones DONE out of total (from its `.harness/state.json`) and whether a loop is running there (using `scripts/implement-loop.py`'s running-driver check), and leaves every branch, worktree and file unchanged — `.harness-dev/test-combine-features.py` (FR7, AC3).
- [x] M5-AC2: Each FR8 refusal fires in a fixture with a non-zero exit and one plain sentence naming the feature and the reason, and creates no `combine/` branch: fewer than two names; a named feature with no worktree or branch; a named feature's loop running; a named feature's worktree with uncommitted changes outside `.harness/loop/`; uncommitted changes in the main checkout — one test per case in `.harness-dev/test-combine-features.py` (FR8a-d, AC3).
- [x] M5-AC3: When a named feature has milestones not DONE, the pre-check lists them and creates nothing unless the owner's explicit yes is passed to the script; the skill text asks the owner and continues only on an explicit yes — test plus text assertion in `.harness-dev/test-combine-features.py` (FR8e, AC3).
- [x] M5-AC4: `skills/combine-features/SKILL.md` has valid frontmatter that makes it `/harness:combine-features` and states it runs only when the owner invokes it; the loop's instructions (`skills/implement-loop/SKILL.md` and the system prompt `scripts/implement-loop.py` appends to each step session) and `agents/orchestrator.md` each state the skill is never run by them; `.harness-dev/test-orchestrator-inventory.py` still passes — text assertions in `.harness-dev/test-combine-features.py` (FR6, AC3).

### Baseline
a89051716dc8fb9e57ed8e417e56b87cc4204c19 on m5-combine-prechecks

### Evidence
Tasks (each verified by a fresh harness:verifier; logs under `.harness/evidence/`):
- T1 — `scripts/combine-features.py` listing, FR8 pre-checks, `--yes` / exit 3 for unfinished milestones + tests — Mid attempt 3 PASS (routed Mid: ORDINARY_IMPLEMENTATION) — a2f1932 — test-combine-features.py 28 OK exit 0 (M5-T1-verifier.log)
- T2 — owner-only text: combine-features skill (no-names listing, exit-3 ask, owner-run sentence), implement-loop SKILL.md, `RESULT_INSTRUCTION`, orchestrator line 86 + `TestOwnerOnlyText` — Cheap attempt 1 FAIL (packet's orchestrator wording broke `test-design-skill.py::test_orchestrator_never_runs_design`) → Cheap attempt 2 PASS — c91bf72 — 32/3/105/15 OK exit 0, 16 related dev test files OK (M5-T2-verifier.log)

Per criterion:
- M5-AC1: TestListing.test_lists_every_feature_and_changes_nothing (name, path, feature/<name>, 1/2 and 0/0, loop running / no loop, full snapshot unchanged, pid file kept), test_stale_pid_file_is_left_alone, test_no_features in .harness-dev/test-combine-features.py; loop check via implement-loop.py read_pid/is_driver (a2f1932); verifier 28 OK exit 0 (.harness/evidence/M5-T1-verifier.log)
- M5-AC2: TestRefusals: test_fewer_than_two_names(+_says_so), test_unknown_feature_names_it, test_branch_without_worktree, test_loop_running, test_dirty_feature_worktree, test_modified_tracked_file_in_feature_worktree, test_dirty_main_checkout; test_loop_state_only_does_not_refuse — each: exit 1, one stderr line, no combine/ branch, snapshot unchanged (a2f1932); .harness/evidence/M5-T1-verifier.log
- M5-AC3: TestUnfinished.test_not_done_milestones_need_the_owner_yes (exit 3, lists M2 (IN_PROGRESS), M3 (TODO), nothing created), test_yes_continues, test_all_done_needs_no_yes (a2f1932); TestOwnerOnlyText.test_skill_is_owner_run_and_asks_before_unfinished (Exit 3 step, --yes, explicit yes) (c91bf72); .harness/evidence/M5-T1-verifier.log, M5-T2-verifier.log
- M5-AC4: TestOwnerOnlyText: skill frontmatter + owner-run sentence, implement-loop SKILL.md, RESULT_INSTRUCTION, orchestrator line 86 'Never invoke `/harness:combine-features` either.' with <=720 lines (c91bf72); test-orchestrator-inventory.py 3 OK, test-design-skill.py 15 OK, test-implement-loop.py 105 OK; .harness/evidence/M5-T2-verifier.log

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, `python3 .harness-dev/test-orchestrator-inventory.py`, `python3 .harness-dev/test-implement-loop.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.
Run at T2 by harness:verifier: test-combine-features.py 32 OK, test-orchestrator-inventory.py 3 OK, test-implement-loop.py 105 OK, test-design-skill.py 15 OK, exit 0 — `.harness/evidence/M5-T2-verifier.log`.
Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review
- Cycle 1 (2026-12-07): PASS — tier sonnet (model sonnet, reason_code ORDINARY_IMPLEMENTATION), diff a89051716dc8fb9e57ed8e417e56b87cc4204c19..c0ba37b, whole milestone; per-criterion M5-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; reviewer ran `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` → 29 files OK, exit 0 (`.harness/evidence/M5-review.log`). No report file (PASS).

### Review Cycles
0

### Decisions
- `combine-features.py` exits 3 (distinct from refusal exit 1) when a named feature has milestones not DONE, and continues only with `--yes`, which the skill passes only on the owner's explicit yes; with exactly one name it now refuses with exit 1 (was 2), per M5-AC2's single refusal shape (orchestrator, 2026-12-07).

### Follow-ups
- The loop's deny-list blocks `git merge` in step sessions, but not `python3 scripts/combine-features.py`, which merges; FR6 is enforced by instruction only. A script-side refusal inside a loop session would be a further guard. Outside this batch's requirements.
- Dirty-worktree pre-check parses `git status --porcelain` without unquoting quoted paths; a quoted path under `.harness/loop/` (spaces/special chars) would refuse conservatively. No test covers it.
- T2 removed the 'Use when the user asks to combine features' trigger phrase from the combine-features skill description so it reads as owner-invoked only; revert if natural-language invocation by the owner should match.
- Red-first run for T1/T2 is reported by the workers only (each task landed as one commit).

## M6 — Combining settles mechanical conflicts itself and stops on real ones with plain options, recording each

Status: IN_PROGRESS

### Outcome
When a merge conflicts, `/harness:combine-features` resolves mechanical conflicts (both sides can be kept with neither feature's behaviour changed) without asking, and for real conflicts stops, explains in plain words what each feature wanted and what each choice would mean, gives options with a recommendation and applies the owner's choice. It never deletes or weakens a test or assertion without the owner's explicit approval, records every conflict in `.harness/combine.md`, and leaves nothing half-merged when the owner leaves mid-combine. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF (seam check: the proof is a recorded fixture run of the skill on a local fixture repository, not a remote or production environment, and the conflict judgement cannot be shown any other way; no concurrency or lifecycle change, so the single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M6-AC1: `skills/combine-features/SKILL.md` defines mechanical conflicts (FR10a: resolved without asking, with the list and import examples) and real conflicts (FR10b: stop, explain in plain words what each feature wanted and what each choice would mean, give options with a recommendation, apply the owner's choice), and forbids resolving any conflict, including one inside a test file, by deleting or weakening a test or assertion without the owner's explicit approval — text assertions in `.harness-dev/test-combine-features.py` (FR10, edge case "real conflict inside a test file").
- [ ] M6-AC2: Every conflict is appended to `.harness/combine.md` with the file, what each side did, how it was resolved and who decided (`skill` or `owner`), through a recording step of `scripts/combine-features.py` that the skill text requires for every conflict — test of the recording step plus text assertion in `.harness-dev/test-combine-features.py` (FR11).
- [ ] M6-AC3: An abort step leaves nothing half-merged: run during a conflicted merge, it aborts the merge so `git status` reports no merge in progress, and the combined branch keeps only what was already committed — `.harness-dev/test-combine-features.py` (edge case "owner leaves mid-combine").
- [ ] M6-AC4: Fixture run: a fixture builder committed with the tests makes a repository whose two features add different entries to the same list (mechanical) and change the same function's return value differently (real); following `skills/combine-features/SKILL.md` on it resolves the list without asking, stops on the function with a plain explanation and options with a recommendation, and records both conflicts in `.harness/combine.md`; the commands run, the stop message and the resulting `combine.md` are saved under `.harness/evidence/M6-fixture-run/` (AC4).

### Baseline
67d12b2d7ea09d6dfeb70fd037eba242d1e827ff on m6-combine-conflicts (tree clean at branch time; nothing committed as baseline)

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, the recorded fixture run under `.harness/evidence/M6-fixture-run/`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups

## M7 — A combined branch is tested and either reported ready or given one fix milestone

Status: TODO

### Outcome
After all merges, `/harness:combine-features` runs on the combined branch every test file each feature added or changed, the combined guard tests, and the project's build and type checks where it has them, recording each command, exit status and output pointer under `.harness/evidence/`; it runs the whole browser suite through `scripts/full-suite.py` only on the owner's yes. On a failure it adds exactly one fix milestone, the way `/harness:full-suite` does, naming each failing test and its feature (or main), and stops; when everything passes it reports the branch ready and commits the record and evidence. Operational-complexity signals: none (script and skill extended, tests, one fixture run).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M7-AC1: After all merges the test step runs, on the combined branch, every test file each feature added or changed (found from `git diff` between the feature's starting commit and `feature/<name>`), every guard test in the combined `.harness/guard-tests.md`, and the project's build and type-check commands where it has them, and records each command, its exit status and a pointer to its output file under `.harness/evidence/` — `.harness-dev/test-combine-features.py` (FR13a-c).
- [ ] M7-AC2: The whole browser suite runs through `scripts/full-suite.py` only after the owner's explicit yes: the skill text asks the question, and the script's test step never invokes `scripts/full-suite.py` unless told the owner said yes — text assertion plus test in `.harness-dev/test-combine-features.py` (FR13d, AC5).
- [ ] M7-AC3: In a fixture whose combined result breaks one feature's test, exactly one fix milestone is added to the combined branch's `.harness/milestones.md` and `.harness/state.json`, built as `skills/full-suite/SKILL.md` builds its fix milestone and listing each failing test with the feature (or main) it came from; `scripts/check-state.py` passes on the result; and the skill stops telling the owner that `/harness:implement` or the loop can be run on the combined branch — test in `.harness-dev/test-combine-features.py` plus fixture-run evidence under `.harness/evidence/M7-fixture-run/` (FR14, AC5).
- [ ] M7-AC4: In a fixture where every check passes, the branch is reported ready for the owner's testing and `.harness/combine.md` and the evidence are committed on the combined branch, leaving `git status --porcelain` empty — test in `.harness-dev/test-combine-features.py` plus fixture-run evidence (FR15, AC5).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, the recorded fixture runs under `.harness/evidence/M7-fixture-run/`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups

## M8 — Re-running a combine updates or starts fresh, and never touches main, remotes or existing branches

Status: TODO

### Outcome
When the combined branch for the same features already exists, `/harness:combine-features` asks whether to update it (merging each feature's newer commits under the same conflict, record and test rules) or start fresh on `combine/<...>-<n>`, the next free number, renaming and deleting nothing. No step of the skill or its script merges into main, pushes, opens a pull request, or deletes or moves a feature branch, feature worktree or combined branch. Operational-complexity signals: none (script and skill extended, tests).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M8-AC1: When `combine/a+b` already exists, the skill text asks whether to update it or start fresh, and *start fresh* creates `combine/a+b-2` (the next free number: `-3` when `-2` exists) from current main, renaming and deleting nothing — test plus text assertion in `.harness-dev/test-combine-features.py` (FR17, AC6).
- [ ] M8-AC2: *Update* merges each feature's commits newer than the existing combined branch into it under the same conflict, record and test steps: a feature's new commit arrives on the existing branch and `.harness/combine.md` records the update — `.harness-dev/test-combine-features.py` (FR17).
- [ ] M8-AC3: Neither `skills/combine-features/SKILL.md` nor `scripts/combine-features.py` runs `git merge` with main checked out, `git push`, `gh pr`, `git branch -d`/`-D`/`-m`, or `git worktree remove`/`move` — text and source assertions — and in a fixture main's ref and every feature branch, feature worktree and earlier combined branch are unchanged after a combine and a start fresh — `.harness-dev/test-combine-features.py` (FR16, AC6).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups

## M9 — Loops in two feature worktrees run at once and each notification names its feature

Status: TODO

### Outcome
`scripts/implement-loop.py` runs one loop per feature worktree at the same time, keeps refusing a second loop in the same worktree, and labels every notification from a feature worktree `[<project> / <feature>]` while a project without features keeps `[<project>]`. The deny-list is unchanged. Operational-complexity signals: CONCURRENCY_LIFECYCLE (seam check: the start lock is already an flock on each worktree's own `.harness/` and the driver state lives in that worktree's `.harness/loop/`, so no lock or lifecycle ownership is expected to change; the milestone proves concurrency with tests and changes only the label; a single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M9-AC1: Two loops started with `python3 scripts/implement-loop.py start` (fake claude, as the existing tests use) in two planned feature worktrees of one fixture repository run at once: `status` in each worktree reports a running driver and neither start is refused — test in `.harness-dev/test-implement-loop.py` (FR4, AC2).
- [ ] M9-AC2: Every notification sent from a feature worktree is labelled `[<project> / <feature>]`, `<project>` being the main checkout's directory name and `<feature>` the feature's name (for example `[FootballGame / auction-v2]`) — test in `.harness-dev/test-implement-loop.py` (FR5, AC2).
- [ ] M9-AC3: A second `start` in a feature worktree whose loop is running is still refused with the existing reason — test in `.harness-dev/test-implement-loop.py` (FR4, AC2).
- [ ] M9-AC4: In a project with no feature worktrees the label stays `[<project>]`: the existing label tests in `.harness-dev/test-implement-loop.py` pass unedited, and `test_builder_returns_locked_down_command` passes unedited, so `DENY_RULES` is unchanged — `python3 .harness-dev/test-implement-loop.py` (Constraints: deny-list unchanged).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-implement-loop.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups

## M10 — The README documents planning, features and combining, and projects without features work as before

Status: TODO

### Outcome
`README.md` documents `/harness:plan` and its split suggestion, features, running loops in parallel and `/harness:combine-features`, and its workflow skill list names `/harness:combine-features` as owner-only. A project with no feature worktrees behaves as today apart from planning moving to `/harness:plan`: the combine listing reports no features and changes nothing, a plan answered *no* or with no independent groups creates no branch or worktree, and the existing `.harness-dev` suite passes unchanged in meaning. Operational-complexity signals: none (README and tests).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M10-AC1: `README.md` has sections documenting `/harness:plan` and its split suggestion, features, running loops in parallel, and `/harness:combine-features`, and its workflow skill list names `/harness:plan` as the planning step and `/harness:combine-features` as owner-only — text assertions in `.harness-dev/test-plan-skill.py` (FR19, AC7).
- [ ] M10-AC2: In a repository with no feature worktrees, `python3 scripts/combine-features.py` with no names says there are no features and changes no branch or file, and no skill, agent or script requires a feature to exist (`skills/plan/SKILL.md` plans in the current checkout without creating any branch or worktree on *no* or when there is no split) — test plus text assertion in `.harness-dev/test-combine-features.py` (FR18).
- [ ] M10-AC3: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), and `git diff` from this plan's planning commit over the existing `.harness-dev/test-*.py` files only adds tests or edits an assertion whose change is listed with its reason under the Evidence of the milestone that made it (FR18, AC7).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-plan-skill.py`, `python3 .harness-dev/test-combine-features.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups
