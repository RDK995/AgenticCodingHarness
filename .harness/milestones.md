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

Detail: `.harness/archive/M3.md`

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

Status: DONE

### Outcome
When a merge conflicts, `/harness:combine-features` resolves mechanical conflicts (both sides can be kept with neither feature's behaviour changed) without asking, and for real conflicts stops, explains in plain words what each feature wanted and what each choice would mean, gives options with a recommendation and applies the owner's choice. It never deletes or weakens a test or assertion without the owner's explicit approval, records every conflict in `.harness/combine.md`, and leaves nothing half-merged when the owner leaves mid-combine. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF (seam check: the proof is a recorded fixture run of the skill on a local fixture repository, not a remote or production environment, and the conflict judgement cannot be shown any other way; no concurrency or lifecycle change, so the single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M6-AC1: `skills/combine-features/SKILL.md` defines mechanical conflicts (FR10a: resolved without asking, with the list and import examples) and real conflicts (FR10b: stop, explain in plain words what each feature wanted and what each choice would mean, give options with a recommendation, apply the owner's choice), and forbids resolving any conflict, including one inside a test file, by deleting or weakening a test or assertion without the owner's explicit approval — text assertions in `.harness-dev/test-combine-features.py` (FR10, edge case "real conflict inside a test file").
- [x] M6-AC2: Every conflict is appended to `.harness/combine.md` with the file, what each side did, how it was resolved and who decided (`skill` or `owner`), through a recording step of `scripts/combine-features.py` that the skill text requires for every conflict — test of the recording step plus text assertion in `.harness-dev/test-combine-features.py` (FR11).
- [x] M6-AC3: An abort step leaves nothing half-merged: run during a conflicted merge, it aborts the merge so `git status` reports no merge in progress, and the combined branch keeps only what was already committed — `.harness-dev/test-combine-features.py` (edge case "owner leaves mid-combine").
- [x] M6-AC4: Fixture run: a fixture builder committed with the tests makes a repository whose two features add different entries to the same list (mechanical) and change the same function's return value differently (real); following `skills/combine-features/SKILL.md` on it resolves the list without asking, stops on the function with a plain explanation and options with a recommendation, and records both conflicts in `.harness/combine.md`; the commands run, the stop message and the resulting `combine.md` are saved under `.harness/evidence/M6-fixture-run/` (AC4).

### Baseline
67d12b2d7ea09d6dfeb70fd037eba242d1e827ff on m6-combine-conflicts (tree clean at branch time; nothing committed as baseline)

### Evidence
Tasks (each verified by a fresh harness:verifier; logs under `.harness/evidence/`):
- T1 — `scripts/combine-features.py` stops on conflicts (exit 4, merge in progress); `--record-conflict`, `--continue`, `--abort` + tests — Mid attempt 3 PASS (routed Mid: ORDINARY_IMPLEMENTATION) — d32734a — test-combine-features.py 37 OK exit 0 (M6-T1-verifier.log)
- T2 — skill step 5 (Exit 4): mechanical/real definitions, test rule, record every conflict, continue, abort + `TestConflictText` — Cheap attempt 1 PASS — fdaf1c7 — 8 OK, whole file 41 OK (M6-T2-verifier.log)
- T3 — fixture builder `.harness-dev/fixtures/combine-conflicts/build.py` + `TestConflictFixture` — Cheap attempt 1 PASS — b1d2bbe — 2 OK, whole file 43 OK (M6-T3-verifier.log)
- T4 — recorded fixture run under `.harness/evidence/M6-fixture-run/` — Mid attempt 3 PASS (routed Mid: ORDINARY_IMPLEMENTATION) — 423f411 — verifier reproduced the script outcome; combine.md matched (M6-T4-verifier.log)

Per criterion:
- M6-AC1: skills/combine-features/SKILL.md step 5 (Exit 4): mechanical (FR10a definition, same list / imports to the same file / untouched examples, resolved without asking, --decided-by skill), real (FR10b: stop, in plain words what each feature wanted / what each choice would mean, options with a recommendation, apply the owner's choice, --decided-by owner; unsure -> real), never settle a conflict 'including one inside a test file' by deleting or weakening a test or an assertion without explicit approval (fdaf1c7); TestConflictText.test_skill_defines_mechanical_and_real_conflicts, test_skill_forbids_deleting_tests_in_conflicts; verifier 8 OK exit 0, whole file 41 OK (.harness/evidence/M6-T2-verifier.log)
- M6-AC2: scripts/combine-features.py --record-conflict --file --ours --theirs --resolution --decided-by skill|owner appends one entry under ## Conflicts in .harness/combine.md and stages it; record() keeps entries (d32734a); TestCodeConflict.test_record_conflict_appends_entries, test_record_conflict_refusals, test_continue_finishes_the_combine (entry kept on the branch), test_continue_refuses_while_unresolved_or_unrecorded; skill text 'Record every conflict' with --record-conflict: TestConflictText.test_skill_requires_recording_every_conflict (fdaf1c7); .harness/evidence/M6-T1-verifier.log (37 OK), M6-T2-verifier.log
- M6-AC3: scripts/combine-features.py --abort: git merge --abort on the combine/ branch, HEAD unchanged, branch kept (d32734a); TestCodeConflict.test_abort_leaves_nothing_half_merged (no MERGE_HEAD, empty status, HEAD unchanged, feature/a kept, feature/b not, main unchanged, second abort exit 0); skill text: TestConflictText.test_skill_explains_abort_leaves_nothing_half_merged; .harness/evidence/M6-T1-verifier.log, M6-T2-verifier.log
- M6-AC4: Builder .harness-dev/fixtures/combine-conflicts/build.py + TestConflictFixture (exit 4 on exactly shop/methods.py and shop/fees.py) (b1d2bbe, M6-T3-verifier.log); fixture run .harness/evidence/M6-fixture-run/ (README.md, commands.log, stop-message.md, combine.md) (423f411): methods.py resolved without asking (--decided-by skill), stop on fees.py with plain explanation, three options and recommendation before any fees.py edit, stand-in owner reply applied (--decided-by owner), --continue exit 0, both conflicts in combine.md; verifier reproduced the script outcome and its combine.md matched after SHA/date normalisation (.harness/evidence/M6-T4-verifier.log)

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, the recorded fixture run under `.harness/evidence/M6-fixture-run/`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.
Run at T3 by harness:verifier: test-combine-features.py 43 OK, exit 0 — `.harness/evidence/M6-T3-verifier.log`. Fixture run recorded at T4 and reproduced by harness:verifier — `.harness/evidence/M6-T4-verifier.log`.
Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review
- Cycle 1 (2026-12-07): PASS — tier sonnet (model sonnet, reason_code ORDINARY_IMPLEMENTATION), diff 67d12b2d7ea09d6dfeb70fd037eba242d1e827ff..0f32116, whole milestone; per-criterion M6-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; reviewer ran `python3 .harness-dev/test-combine-features.py` → 43 OK and `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` → exit 0 (`.harness/evidence/M6-review.log`, partial output). No report file (PASS). Reviewer noted it relied on the passing tests rather than reading the TestCodeConflict/TestConflictText/TestConflictFixture assertions, commands.log or build.py.

### Review Cycles
0

### Decisions
- On a code conflict `combine-features.py` no longer aborts: it leaves the merge in progress and exits 4 (new code, distinct from refusal 1 and needs-yes 3); `TestCodeConflict.test_code_conflict_is_refused` was replaced by `test_stops_on_conflict_with_merge_in_progress` as a specified behaviour change, not a weakening (orchestrator, 2026-12-07).
- The skill treats a conflict it is unsure about as real (asks the owner) (orchestrator, 2026-12-07).

### Follow-ups
- `--continue` on a combine/ branch with no merge in progress and nothing left to merge (e.g. run twice after completion) reaches `git commit` with nothing to commit and raises an uncaught CalledProcessError (traceback) — verifier T1, read from code; not specified by M6.
- Not covered by tests: a second conflict stop during `--continue`, a combine of three or more features, the mutual-exclusion errors of --record-conflict/--continue/--abort.
- `--continue` remembers conflicted paths in `.git/COMBINE_CONFLICTS` (deleted on commit and abort); a worker design choice not in the packet.
- Fixture run evidence: the first build.py call and the file edits that resolved shop/methods.py and shop/fees.py are not logged as commands (their results are shown by cat); disclosed in README.
- The M6 fixture's guard/page lists are placeholders, so the run does not show the union clause of requirements AC4 (that clause is M4's, shown in M4's evidence).
- Red-first runs for T1-T3 are reported by the workers only (each task landed as one commit).
- A T3 worker sample build was left in the system temp folder (/var/folders/.../T/tmp.AU8l53Wz2c/fx); outside the repository.

## M7 — A combined branch is tested and either reported ready or given one fix milestone

Status: DONE

### Outcome
After all merges, `/harness:combine-features` runs on the combined branch every test file each feature added or changed, the combined guard tests, and the project's build and type checks where it has them, recording each command, exit status and output pointer under `.harness/evidence/`; it runs the whole browser suite through `scripts/full-suite.py` only on the owner's yes. On a failure it adds exactly one fix milestone, the way `/harness:full-suite` does, naming each failing test and its feature (or main), and stops; when everything passes it reports the branch ready and commits the record and evidence. Operational-complexity signals: none (script and skill extended, tests, one fixture run).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M7-AC1: After all merges the test step runs, on the combined branch, every test file each feature added or changed (found from `git diff` between the feature's starting commit and `feature/<name>`), every guard test in the combined `.harness/guard-tests.md`, and the project's build and type-check commands where it has them, and records each command, its exit status and a pointer to its output file under `.harness/evidence/` — `.harness-dev/test-combine-features.py` (FR13a-c).
- [x] M7-AC2: The whole browser suite runs through `scripts/full-suite.py` only after the owner's explicit yes: the skill text asks the question, and the script's test step never invokes `scripts/full-suite.py` unless told the owner said yes — text assertion plus test in `.harness-dev/test-combine-features.py` (FR13d, AC5).
- [x] M7-AC3: In a fixture whose combined result breaks one feature's test, exactly one fix milestone is added to the combined branch's `.harness/milestones.md` and `.harness/state.json`, built as `skills/full-suite/SKILL.md` builds its fix milestone and listing each failing test with the feature (or main) it came from; `scripts/check-state.py` passes on the result; and the skill stops telling the owner that `/harness:implement` or the loop can be run on the combined branch — test in `.harness-dev/test-combine-features.py` plus fixture-run evidence under `.harness/evidence/M7-fixture-run/` (FR14, AC5).
- [x] M7-AC4: In a fixture where every check passes, the branch is reported ready for the owner's testing and `.harness/combine.md` and the evidence are committed on the combined branch, leaving `git status --porcelain` empty — test in `.harness-dev/test-combine-features.py` plus fixture-run evidence (FR15, AC5).

### Baseline
5121834a1e05388bd24fc84606378d2e7c944117 on m7-combine-tests

### Evidence
- Tasks (packets `.harness/tasks/M7-T<n>.md`):
  - T1 fixture builder `.harness-dev/fixtures/combine-tests/build.py` + test — Cheap, attempt 1, PASS (6034c00; M7-T1-verifier.log, 3 OK)
  - T2 `scripts/combine-features.py --test [--full-suite]` + tests — Mid (ORDINARY_IMPLEMENTATION), attempt 3, PASS (c208dd6; M7-T2-verifier.log, 60 OK, red 15 failures reproduced)
  - T3 skill step 8 + TestCombineTestText — Cheap, attempt 1, PASS (6699339; M7-T3-verifier.log, 11 OK; whole file 63 OK)
  - T4 recorded fixture runs — Mid, attempt 3 not accepted: porcelain non-empty from fixture build output (`?? shop/__pycache__/`), output kept at `.harness/evidence/M7-T4-attempt1/`; fixed by T5 → Mid attempt 3 rerun (fresh worker, same packet; precondition defect, not capability) PASS (308590c; `.harness/evidence/M7-fixture-run/`; M7-T4-verifier.log reproduced both runs)
  - T5 fixture `.gitignore` `__pycache__/` + clean-porcelain assertions — Cheap, attempt 1, PASS (87f2299; M7-T5-verifier.log, 3 OK)
- Criteria:
  - M7-AC1: T2 tests in `.harness-dev/test-combine-features.py` (M7-T2-verifier.log 60 OK; whole file 63 OK in M7-T3-verifier.log).
  - M7-AC2: T2 test (no `scripts/full-suite.py` without `--full-suite`) + T3 skill text assertions (M7-T3-verifier.log); fixture runs' `full-suite-question.md` (stand-in "no", no `--full-suite` run).
  - M7-AC3: T2 failing-fixture test; `.harness/evidence/M7-fixture-run/fail/` — combine exit 0, `--test` exit 5, one fix milestone M1 naming `tests/test_discount.py` (feature `a`), check-state exit 0, porcelain empty, `stop-message.md`.
  - M7-AC4: T2 passing-fixture test, T5 porcelain assertions; `.harness/evidence/M7-fixture-run/pass/` — `--test` exit 0, `ready: combine/a+b`, `git show --stat HEAD` lists `.harness/combine.md` and `.harness/evidence/combine-tests/`, porcelain empty, `ready-message.md`.

### Validation
- `python3 .harness-dev/test-combine-features.py` — PASS, 63 OK (M7-T3-verifier.log)
- `python3 .harness-dev/test-combine-tests-fixture.py` — PASS, 3 OK (M7-T5-verifier.log, M7-T4-verifier.log)
- Recorded fixture runs `.harness/evidence/M7-fixture-run/` — PASS, reproduced by verifier (M7-T4-verifier.log)
- Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
- Cycle 1 (2026-12-07): PASS — tier sonnet (model sonnet, reason_code ORDINARY_IMPLEMENTATION), diff 5121834..63a3300, whole milestone; per-criterion M7-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; reviewer ran `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` → exit 0 (`.harness/evidence/M7-review.log`). No report file (PASS). Reviewer did not re-run the recorded fixture runs, relying on the suite's fixture tests for the same pass/fail paths. Reviewer note (not a finding): M7-AC3's wording "the skill stops telling the owner" reads as a typo for "stops, telling"; the implementation follows FR14.

### Review Cycles
0

### Decisions
- Size/shape check at pick-up: 4 criteria; real entry points (script CLI `--test`, skill run on fixtures); one operational signal IMPLEMENTATION_PLUS_LIVE_PROOF (implementation + recorded fixture runs) — seam check: one outcome (test step with pass/fail ends), not split.

### Follow-ups
- `--full-suite` without `full_suite_command` set is a refusal (exit 1); its test asserts only a nonzero exit (verifier T2).
- No test covers a failing full browser suite (the `(full browser suite, from main)` criterion path) (verifier T2).
- On a failing --test, state.json `requirements` is set to map every FR id in the combined requirements.md (FR1) to the fix milestone, overriding any earlier mapping (per packet; worker T2).
- Step 3 sentence "merging the combined branch is the owner's decision" reworded into step 8 as "merging is the owner's decision" (verifier T3).
- `pass/` fixture run has no `milestones.md`/`state.json` copies (the passing fixture has no `state.json`; check-state exits 1 there) — the packet's "same as fail/" list is not literally met; accepted (verifier T4).
- Stop message names `/harness:implement-loop` as "the loop", per SKILL.md (worker T4).

## M8 — Re-running a combine updates or starts fresh, and never touches main, remotes or existing branches

Status: DONE

### Outcome
When the combined branch for the same features already exists, `/harness:combine-features` asks whether to update it (merging each feature's newer commits under the same conflict, record and test rules) or start fresh on `combine/<...>-<n>`, the next free number, renaming and deleting nothing. No step of the skill or its script merges into main, pushes, opens a pull request, or deletes or moves a feature branch, feature worktree or combined branch. Operational-complexity signals: none (script and skill extended, tests).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M8-AC1: When `combine/a+b` already exists, the skill text asks whether to update it or start fresh, and *start fresh* creates `combine/a+b-2` (the next free number: `-3` when `-2` exists) from current main, renaming and deleting nothing — test plus text assertion in `.harness-dev/test-combine-features.py` (FR17, AC6).
- [x] M8-AC2: *Update* merges each feature's commits newer than the existing combined branch into it under the same conflict, record and test steps: a feature's new commit arrives on the existing branch and `.harness/combine.md` records the update — `.harness-dev/test-combine-features.py` (FR17).
- [x] M8-AC3: Neither `skills/combine-features/SKILL.md` nor `scripts/combine-features.py` runs `git merge` with main checked out, `git push`, `gh pr`, `git branch -d`/`-D`/`-m`, or `git worktree remove`/`move` — text and source assertions — and in a fixture main's ref and every feature branch, feature worktree and earlier combined branch are unchanged after a combine and a start fresh — `.harness-dev/test-combine-features.py` (FR16, AC6).

### Baseline
5757b857ddb95621515f23fa88c817cb27d90460 on m8-combine-rerun

### Evidence
- Tasks (packets `.harness/tasks/M8-T<n>.md`):
  - T1 script: exit 6 on an existing combined branch, `--fresh` next free `-<n>` from current main, merge only on a `combine/` branch, suffixed-branch names + tests — Mid (ORDINARY_IMPLEMENTATION), attempt 3, PASS (adfaab7; M8-T1-verifier.log, 77 OK)
  - T2 script `--update` + `## Updates` record + tests — Mid (ORDINARY_IMPLEMENTATION), attempt 3, PASS (1e6d507; M8-T2-verifier.log, 89 OK)
  - T3 skill step 9 (update or start fresh on exit 6) + FR16 never-list + TestRerunText — Cheap, attempt 1, PASS (8a74663; M8-T3-verifier.log, 17 OK focused, 95 OK whole file)
- Criteria:
  - M8-AC1: TestRefusals exit-6 tests, TestFresh (`combine/a+b-2` then `-3` from main's HEAD; refusals) (M8-T1-verifier.log); TestRerunText skill-text assertions (M8-T3-verifier.log).
  - M8-AC2: TestUpdate — new commit arrives on existing `combine/a+b`, `## Updates` entry, `Base:` unchanged, refs unchanged; conflict/continue/abort paths; `--test` after update (M8-T2-verifier.log).
  - M8-AC3: TestNoForbiddenCommands (source assertions; `merge_feature` refuses with main checked out), TestFresh.test_nothing_existing_moves (main, `feature/*`, feature worktrees, earlier `combine/*` unchanged after a combine and a start fresh) (M8-T1-verifier.log); TestRerunText.test_forbidden_commands_absent_from_body (M8-T3-verifier.log).

### Validation
- `python3 .harness-dev/test-combine-features.py` — PASS, 95 OK (M8-T3-verifier.log)
- `python3 .harness-dev/test-combine-tests-fixture.py` — PASS, 3 OK (M8-T2-verifier.log)
- Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
- Cycle 1 (2026-12-07): PASS — tier sonnet (model sonnet, reason_code ORDINARY_IMPLEMENTATION), diff 5757b85..d7e1229, whole milestone; per-criterion M8-AC1..AC3 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; reviewer ran `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` → exit 0, 30 files OK (`.harness/evidence/M8-review.log`). No report file (PASS). Reviewer read the script and skill diff, not the test-file diff; test evidence from the run and recorded test names.

### Review Cycles
0

### Decisions
- Size/shape check at pick-up: 3 criteria; real entry points (script CLI rerun, `--fresh`, `--update`; skill text); operational signals: none (2 production files, 3 worker tasks) — run as one milestone.
- Script contract chosen for FR17: an existing `combine/<names>` makes the script exit 6 (needs the owner's choice) with nothing changed; `--fresh` / `--update` carry the owner's answer. `--update` targets the highest-numbered existing branch for those names (the latest start). `--fresh` starts from the main checkout's HEAD and refuses while that HEAD is on a `combine/` branch (it would not be "current main").

### Follow-ups
- AC3 fixture compares only feature entries of `git worktree list --porcelain`; the main checkout entry changes with `git checkout main` (main ref checked directly) (verifier T1).
- Update drops the old `## Tests` section of combine.md so the next `--test` writes a fresh one (worker T2).
- `## Updates` entries carry no date (packet gave no format) (worker T2).
- Skill step 9 says "a new branch with the next number" without naming `-2` or "from current main"; that behaviour is pinned by script tests (TestFresh), not text (verifier T3).
- TestRerunText check for the `--fresh` refusal wording is weak (words "main branch", "yourself") (verifier T3).

## M9 — Loops in two feature worktrees run at once and each notification names its feature

Status: DONE

### Outcome
`scripts/implement-loop.py` runs one loop per feature worktree at the same time, keeps refusing a second loop in the same worktree, and labels every notification from a feature worktree `[<project> / <feature>]` while a project without features keeps `[<project>]`. The deny-list is unchanged. Operational-complexity signals: CONCURRENCY_LIFECYCLE (seam check: the start lock is already an flock on each worktree's own `.harness/` and the driver state lives in that worktree's `.harness/loop/`, so no lock or lifecycle ownership is expected to change; the milestone proves concurrency with tests and changes only the label; a single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M9-AC1: Two loops started with `python3 scripts/implement-loop.py start` (fake claude, as the existing tests use) in two planned feature worktrees of one fixture repository run at once: `status` in each worktree reports a running driver and neither start is refused — test in `.harness-dev/test-implement-loop.py` (FR4, AC2).
- [x] M9-AC2: Every notification sent from a feature worktree is labelled `[<project> / <feature>]`, `<project>` being the main checkout's directory name and `<feature>` the feature's name (for example `[FootballGame / auction-v2]`) — test in `.harness-dev/test-implement-loop.py` (FR5, AC2).
- [x] M9-AC3: A second `start` in a feature worktree whose loop is running is still refused with the existing reason — test in `.harness-dev/test-implement-loop.py` (FR4, AC2).
- [x] M9-AC4: In a project with no feature worktrees the label stays `[<project>]`: the existing label tests in `.harness-dev/test-implement-loop.py` pass unedited, and `test_builder_returns_locked_down_command` passes unedited, so `DENY_RULES` is unchanged — `python3 .harness-dev/test-implement-loop.py` (Constraints: deny-list unchanged).

### Baseline
11da6ecc9cc545044bc7a21ea2bf5a20c0268fc2 on m9-feature-loops-concurrent

### Evidence
- Tasks (packets `.harness/tasks/M9-T<n>.md`):
  - T1 `project_label` in `scripts/implement-loop.py` + FeatureWorktreeLabelTests — Mid (ORDINARY_IMPLEMENTATION), attempt 3, PASS (be82c3f; M9-T1-verifier.log, 110 OK)
  - T2 ParallelFeatureLoopTests (tests only) — Cheap, attempt 1, PASS (df2c1f8; M9-T2-verifier.log, 111 OK)
- Criteria:
  - M9-AC1: ParallelFeatureLoopTests — both starts exit 0 in `FootballGame.features/auction-v2` and `/trade-rules`, distinct live drivers, `status` in each reports running with its own pid (M9-T2-verifier.log). No production change was needed.
  - M9-AC2: FeatureWorktreeLabelTests — `[FootballGame / auction-v2] hi`, holds with milestone branch `m1-x` checked out, end-to-end refused `start --notify-file` names `[FootballGame / auction-v2]` (M9-T1-verifier.log).
  - M9-AC3: same test — second `start` in auction-v2 refused with `a driver is already running (pid <pid_a>)`; both drivers still alive (M9-T2-verifier.log).
  - M9-AC4: test file diff adds lines only; existing label tests and `test_builder_returns_locked_down_command` pass unedited; `DENY_RULES` not in the diff; main checkout keeps `[FootballGame]`, worktree outside `.features` keeps `[scratch]` (M9-T1/T2-verifier.log).

### Validation
- `python3 .harness-dev/test-implement-loop.py` — PASS, 111 OK (M9-T2-verifier.log)
- Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
- Cycle 1 (2026-12-07): PASS — tier sonnet (model sonnet, reason_code ORDINARY_IMPLEMENTATION), diff 11da6ec..133a9a5, whole milestone; per-criterion M9-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; reviewer ran `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` → exit 0 (`.harness/evidence/M9-review.log`). No report file (PASS).

### Review Cycles
0

### Decisions

### Follow-ups
- No end-to-end test drives `notify()` (as opposed to the refusal notification) from a feature worktree; both share `prepare_message`, which is covered in-process.

## M10 — The README documents planning, features and combining, and projects without features work as before

Status: DONE

### Outcome
`README.md` documents `/harness:plan` and its split suggestion, features, running loops in parallel and `/harness:combine-features`, and its workflow skill list names `/harness:combine-features` as owner-only. A project with no feature worktrees behaves as today apart from planning moving to `/harness:plan`: the combine listing reports no features and changes nothing, a plan answered *no* or with no independent groups creates no branch or worktree, and the existing `.harness-dev` suite passes unchanged in meaning. Operational-complexity signals: none (README and tests).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M10-AC1: `README.md` has sections documenting `/harness:plan` and its split suggestion, features, running loops in parallel, and `/harness:combine-features`, and its workflow skill list names `/harness:plan` as the planning step and `/harness:combine-features` as owner-only — text assertions in `.harness-dev/test-plan-skill.py` (FR19, AC7).
- [x] M10-AC2: In a repository with no feature worktrees, `python3 scripts/combine-features.py` with no names says there are no features and changes no branch or file, and no skill, agent or script requires a feature to exist (`skills/plan/SKILL.md` plans in the current checkout without creating any branch or worktree on *no* or when there is no split) — test plus text assertion in `.harness-dev/test-combine-features.py` (FR18).
- [x] M10-AC3: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), and `git diff` from this plan's planning commit over the existing `.harness-dev/test-*.py` files only adds tests or edits an assertion whose change is listed with its reason under the Evidence of the milestone that made it (FR18, AC7).

### Baseline
b435eab642e5e8d01cf7318d23ce24566cee1be4 on m10-readme-and-no-feature-behaviour

### Evidence
- Tasks (packets `.harness/tasks/M10-T<n>.md`):
  - T1 README sections + Workflow list + ReadmeDocumentsFeatures — Cheap, attempt 1, PASS (8d83512; M10-T1-verifier.log, test-plan-skill.py 35 OK)
  - T2 TestNoFeatureProject + plan SKILL no-split sentence — Cheap, attempt 1, PASS (ac4aa8f; M10-T2-verifier.log, test-combine-features.py 98 OK, test-plan-skill.py 35 OK)
- Criteria:
  - M10-AC1: ReadmeDocumentsFeatures (10 tests) — the four headings sit between `## Workflow` and `## What it does to your repository`; `/harness:plan` (step 5) before `/harness:implement` (step 6); `/harness:combine-features` step 9 marked owner-only; stale "planning them if" removed. Fails (11) against the pre-edit README. Existing README tests pass unedited.
  - M10-AC2: TestNoFeatureProject — `combine-features.py --root <repo>` with no names: exit 0, one "no feature" line, branches, HEAD, status, worktree list, every file and the parent directory unchanged; plan SKILL sentence "On **no**, or when there is no split, planning happens in the current checkout and creates no branch or worktree."; everyday skills and agents contain no `feature/` or `.features/`. Scripts used in every project are exercised in no-feature fixtures by the existing suite.
  - M10-AC3: reviewer runs the whole dev suite. `git diff 13b02f2 HEAD -- .harness-dev/test-*.py` (13b02f2 = this plan's planning commit): only test-full-suite-question.py and test-implement-loop.py existing files lose lines, all from M1 (3f39eca, dca9d9a) and M3 (29255cb), each listed with its reason in `.harness/archive/M1.md` Evidence and `.harness/archive/M3.md` Review. M9 and M10 only add.

### Validation
Planned: `python3 .harness-dev/test-plan-skill.py`, `python3 .harness-dev/test-combine-features.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.
- `python3 .harness-dev/test-plan-skill.py` — PASS, 35 OK (M10-T2-verifier.log)
- `python3 .harness-dev/test-combine-features.py` — PASS, 98 OK (M10-T2-verifier.log)
- Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
- Cycle 1 (2026-12-07): PASS — tier sonnet (review floor; all tasks Cheap; model sonnet, reason_code ORDINARY_IMPLEMENTATION), diff b435eab..9e2f602, whole milestone; per-criterion M10-AC1..AC3 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; reviewer ran `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` → exit 0 (`.harness/evidence/M10-review.log`). No report file (PASS).

### Review Cycles
0

### Decisions

### Follow-ups

## M11 — Older settled milestones shrink to one-line stubs with nothing lost, starting with this repository's own plan

Status: IN_PROGRESS

### Outcome
A new script `scripts/archive-milestones.py` (a script so the move is testable at script level, as AC9 and AC10 ask) reads the milestone statuses in `.harness/milestones.md`, treats `DONE` and `DEFERRED` (closed short of `DONE`; the settled statuses of `scripts/implement-loop.py`) as settled, keeps exactly one settled milestone in full (the most recently settled, by position in the file) never touches the active milestone or any `BLOCKED` one, and moves every other settled milestone's whole section into `.harness/archive/M<n>.md` unchanged, leaving only its `## M<n> — <title>` heading, `Status:` line and `Detail:` pointer. Older stubs that still carry an Outcome paragraph shrink to that form, the Outcome copied into the archive file first if it is not already there; the script reconciles `wc -l` and refuses rather than lose a line. It does not change `.harness/state.json`, the archive file format, or feature and requirements archiving (Non-Goals). It is then run on this repository: M1-M9 become stubs and M10 stays in full. Walking skeleton of the batch: the byte-exact move is the part most likely to be wrong, so it is proved first, on real data. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF (seam check: the live proof is one run on this repository's own local plan file, not a remote or production environment, with no concurrency or lifecycle change; one new production file; the single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M11-AC1: `python3 scripts/archive-milestones.py --root <fixture>` on a fixture whose `.harness/milestones.md` holds four settled milestones in full followed by an active one moves the first three settled milestones' whole sections into `.harness/archive/M<n>.md`, each byte-identical to its original section, leaves for each only its `## M<n> — <title>` heading, its `Status: <status>` line and a `Detail:` line pointing to `.harness/archive/M<n>.md`, keeps the fourth (most recently settled) in full, and `scripts/check-state.py` passes on the result — tests in `.harness-dev/test-archive-milestones.py` (FR25, FR26).
- [ ] M11-AC2: In the same tests: the active milestone and every `BLOCKED` milestone are byte-unchanged and never archived; a milestone closed short of `DONE` (status `DEFERRED`) counts as settled, stays in full when it is the most recently settled and is archived otherwise; split parts (`M6a`, `M6b`) and a combined-branch `Built on feature/<name>` milestone are archived like any other; and `.harness/state.json` is byte-unchanged — tests in `.harness-dev/test-archive-milestones.py` (FR26).
- [ ] M11-AC3: An existing longer stub (heading, `Status:`, `### Outcome` paragraph, `Detail:`) is shrunk to the FR25 form; when its Outcome text is missing from its archive file it is copied there before the stub is shrunk, and when it is present the archive file is byte-unchanged; the script prints `wc -l` of `.harness/milestones.md` before and after and of each archive file it wrote, and exits non-zero, changing no file, if any line it would remove from `.harness/milestones.md` would be absent from the archive files — tests in `.harness-dev/test-archive-milestones.py` (FR27).
- [ ] M11-AC4: This repository's own `.harness/milestones.md` is migrated by running `python3 scripts/archive-milestones.py` at the project root while M11 is the active milestone: M1-M9 are left as FR25 stubs, M10 stays in full, the M11 and M12 sections are neither archived nor shrunk, `python3 scripts/check-state.py .harness/state.json --milestones .harness/milestones.md --requirements .harness/requirements.md` passes, and a recorded check saved under `.harness/evidence/` shows every line removed from `.harness/milestones.md` is present in `.harness/archive/M1.md`-`M9.md` (FR27, AC10).

### Baseline
d4e9954f1a1ed67d50c3b82da2966998a77d5c01 on m11-archive-stubs (plan commit d4e9954 = owner's /harness:plan output for M11-M12; tree clean after it)

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: archiving is a script (`scripts/archive-milestones.py`) rather than prose in the implement skill, so AC9's byte-identical move and AC10's every-line-kept check can be tested at script level; M12 makes the settle step call it.
- Planning: the migration (AC10) is in this batch's first milestone because AC10 keeps M10 in full, which matches the archiving rule only while M10 is the most recently settled milestone, that is, while M11 is active.
- Planning: if the harness running this batch (still on the ~400-line rule) archives M4-M9 in the old Outcome-stub form before M11's tasks run, the M11 script shrinks those stubs under FR27 and AC10 is unaffected.

- Pick-up: milestones.md is 470 lines (past ~400), but no pre-planning archive pass was run: M11-AC4 is itself the migration of this file with the new script, and an old-form pass now would only be undone by it.

### Follow-ups

## M12 — Settling a milestone archives the one settled before it, and the harness's own instructions state the new rule

Status: TODO

### Outcome
`/harness:implement`'s DONE step in `skills/implement/SKILL.md` runs `scripts/archive-milestones.py` (built in M11) after setting the milestone `DONE` and before `check-state.py` and the `M<n> DONE` closing commit, so the previously settled milestone's move lands in that commit; the first milestone to settle archives nothing. The milestones template's "Archiving settled milestones" section and `agents/orchestrator.md` ("Before you plan" and the check before returning) drop the ~400-line threshold and state the settle-time rule, the one-line stub, the one most recently settled milestone kept in full, and active and `BLOCKED` milestones never archived; the template says an owner closing a milestone short of `DONE` runs the same command. `agents/navigator.md`'s opening brief stops reporting an archiving threshold. README text describing milestone archiving, if any (none found at planning), states the same rule. `agents/orchestrator.md` is at its 720-line cap, so its change replaces lines rather than adding them. Operational-complexity signals: SUBSYSTEMS_GT_3 (seam check: the implement skill, milestones template, orchestrator and navigator each get one restatement of the same rule, and the only behaviour is one command already built and tested in M11; splitting the text from the trigger would leave instructions describing a step that does not happen, so the single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M12-AC1: `skills/implement/SKILL.md`'s DONE step runs `scripts/archive-milestones.py` after setting the milestone `DONE` and before `check-state.py` and the `M<n> DONE` commit; a test takes the command from that step and runs it in a fixture where M2 has just been set `DONE`, with M1 settled earlier, M3 `TODO` and M4 `BLOCKED`: M1's archive file is byte-identical to its original section, only M1's FR25 stub is left in `.harness/milestones.md`, M2 stays in full, and M3 and M4 are byte-unchanged; the same holds when M2 was closed short of `DONE` (`DEFERRED`) — tests in `.harness-dev/test-archive-milestones.py` (FR24, FR26, AC9).
- [ ] M12-AC2: When the first milestone of a fixture project settles, the same command archives nothing: `.harness/milestones.md` is byte-identical and no archive file is created — test in `.harness-dev/test-archive-milestones.py` (FR24).
- [ ] M12-AC3: The milestones template's "Archiving settled milestones" section and `agents/orchestrator.md` state that a milestone's settling archives the previously settled one, the FR25 stub form, that exactly the most recently settled milestone stays in full, and that the active and `BLOCKED` milestones are never archived; neither file nor `agents/navigator.md` contains a ~400-line archiving threshold; any README text describing milestone archiving states the same rule; and `agents/orchestrator.md` stays within 720 lines (`.harness-dev/test-orchestrator-inventory.py` passes) — text assertions in `.harness-dev/test-archive-milestones.py` (FR28, FR24, AC11).
- [ ] M12-AC4: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), and any existing assertion edited because the ~400-line threshold went is listed with its reason under this milestone's Evidence (FR28, AC11).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions

### Follow-ups
