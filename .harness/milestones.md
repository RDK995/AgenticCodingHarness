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

### Outcome
`README.md` gets a `/harness:tidy` section — what it lists, when a copy can be removed (work already in main, no uncommitted or untracked changes, no loop running, not locked), that each removal needs the owner's yes, and that branches are kept — and its Workflow skill list names it as owner-only beside `/harness:combine-features`. The step session's appended prompt (`RESULT_INSTRUCTION` in `scripts/implement-loop.py`) and `skills/implement-loop/SKILL.md` say the loop never runs `/harness:tidy`; `agents/orchestrator.md` says never invoke it, by extending the existing "Never invoke `/harness:combine-features` either." sentence, since the file is at 719 of its 720-line cap. `skills/tidy/SKILL.md` (built in M13) says in its frontmatter description and body that it runs only when the owner invokes it. `/harness:combine-features` is unchanged across the batch. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M14-AC1: The step session the loop builds carries the never-run rule: the `--append-system-prompt` value of the session command built by `scripts/implement-loop.py` (as the `test_check_session_is_built_like_a_step_session` guard test reads it) and `skills/implement-loop/SKILL.md` both say `/harness:tidy` is never run by the loop; `agents/orchestrator.md` says never invoke `/harness:tidy` and stays within 720 lines (`.harness-dev/test-orchestrator-inventory.py` passes); and `skills/tidy/SKILL.md`'s frontmatter description and body say it runs only when the owner invokes it — assertions in `.harness-dev/test-tidy.py` (FR29, AC13).
- [x] M14-AC2: `README.md` has a `/harness:tidy` section stating what it lists, when a copy can be removed, that each removal needs a yes, and that branches are kept, and its Workflow list names `/harness:tidy` as owner-only — text assertions in `.harness-dev/test-tidy.py` (FR35, AC13).
- [x] M14-AC3: `/harness:combine-features` is unchanged by this batch: `git diff <M13 Baseline> HEAD -- skills/combine-features/ scripts/combine-features.py` prints nothing — recorded command and output under this milestone's Evidence (FR29, AC13).
- [x] M14-AC4: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the `.harness/guard-tests.md` entries covering `RESULT_INSTRUCTION` and `agents/orchestrator.md` (AC13).

### Baseline
be5df500054c51426630eaaf57658eafe85609da on m14-tidy-docs

### Evidence
- T1 — loop prompt, implement-loop skill, orchestrator never run /harness:tidy (AC1)   Cheap, attempt 1, PASS; commit 57b3c1f; `.harness/tasks/M14-T1.md`; verifier 17/111/3 OK, red 3/4 new tests on HEAD files (tidy SKILL.md owner-only text already present from M13), orchestrator.md 719 lines (`.harness/evidence/M14-T1-verifier.log`)
- T2 — README `/harness:tidy` section and owner-only Workflow item (AC2)   Cheap, attempt 1, PASS; commit b0e6be2; `.harness/tasks/M14-T2.md`; verifier 19 OK, red 2/2 on HEAD README, README-reading suites OK (`.harness/evidence/M14-T2-verifier.log`)
- M14-AC1: TestNeverRunByLoopOrOrchestrator (4 tests); after C1 orchestrator.md carries "Never invoke `/harness:combine-features` either." and "Never invoke `/harness:tidy` either." as separate sentences (M14-C1-verifier.log)
- C1 — F1 orchestrator sentence split + test-tidy assertion   Cheap, attempt 1, PASS; commit bf5e9e4
- C2 — F2 README paragraph rewrap   Cheap, attempt 1, PASS; commit c37af50
- M14-AC2: TestReadme (2 tests)
- M14-AC3: `git diff 0f6e2a7366561054a2d12551ce07c72326acb9b1 HEAD -- skills/combine-features/ scripts/combine-features.py` at b0e6be2 printed nothing (0 bytes)
- M14-AC4: whole suite left to the reviewer

### Validation
- PASS `python3 .harness-dev/test-tidy.py` (19 OK, M14-T2-verifier.log)
- PASS `python3 .harness-dev/test-tidy.py && python3 .harness-dev/test-combine-features.py TestOwnerOnlyText && python3 .harness-dev/test-orchestrator-inventory.py` (19/4/3 OK, M14-C1-verifier.log)
- PASS guard tests `python3 .harness-dev/test-implement-loop.py` (111 OK) and `python3 .harness-dev/test-orchestrator-inventory.py` (3 OK) (M14-T1-verifier.log)
- Milestone validation for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
Cycle 1 — Mid (sonnet), report `.harness/reviews/M14-cycle1.md` — CHANGES REQUIRED, Scope SUBSTANTIVE: AC1-AC3 PASS, AC4 FAIL; F1 BLOCKER (orchestrator.md rewrote the "Never invoke `/harness:combine-features` either." sentence, so `.harness-dev/test-combine-features.py` `TestOwnerOnlyText.test_orchestrator_never_invokes_combine` fails and the milestone command exits 1); F2 OPTIONAL (README tidy paragraph line past wrap width).
Pre-correction: 9386288d59b60aa94c7a2c94fb19739b97ee5283
Corrections: F1 → M14-C1 (packet `.harness/tasks/M14-C1.md`), Cheap (haiku, BOUNDED_LOW_RISK: exact text in packet) attempt 1 PASS, verifier `.harness/evidence/M14-C1-verifier.log` (`python3 .harness-dev/test-tidy.py` 19 OK, `python3 .harness-dev/test-combine-features.py TestOwnerOnlyText` 4 OK, `python3 .harness-dev/test-orchestrator-inventory.py` 3 OK; red reproduced against HEAD orchestrator.md; orchestrator.md now 720 lines; combine-features files 0-byte diff) — bf5e9e4. F2 → M14-C2 (packet `.harness/tasks/M14-C2.md`), Cheap (haiku, BOUNDED_LOW_RISK: line breaks only) attempt 1 PASS, verifier `.harness/evidence/M14-C2-verifier.log` (whitespace-collapsed README identical to HEAD; paragraph lines <= 80; test-tidy 19, archive-milestones 22, design-skill 18, full-suite 9, no-project-review 4, plan-skill 35, implement-loop 111 all OK) — c37af50. `.harness-dev/test-combine-features.py` not edited. Added `TestOwnerOnlyText.test_orchestrator_never_invokes_combine` to `.harness/guard-tests.md`.
Whole dev suite not re-run in this cycle; the reviewer's milestone command settles M14-AC4.
Files changed by corrections (`git diff --name-only 9386288 HEAD`, excluding `.harness/`): `.harness-dev/test-tidy.py` (F1), `agents/orchestrator.md` (F1), `README.md` (F2). No changed file outside the findings.
Failed last cycle: `.harness-dev/test-combine-features.py` (TestOwnerOnlyText.test_orchestrator_never_invokes_combine)
Cycle 2 — Mid (sonnet), correction diff `9386288..656ff1a`, all criteria graded — PASS: AC1-AC4 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. AC4: reviewer ran the whole-suite loop; first run hit a teardown flake in `test-implement-loop.py` (OSError, Directory not empty), that file reran 111 OK, and the full 32-file loop then passed.

### Review Cycles
1

### Decisions
- Cycle 1 F1: the tidy rule is a separate sentence after "Never invoke `/harness:combine-features` either." rather than an extension of it (the Outcome's "by extending" wording), because M12's test pins that sentence verbatim. `agents/orchestrator.md` is now at its 720-line cap.

### Follow-ups
- Other README lines outside the tidy paragraph exceed 80 columns (e.g. 24, 32, 48, 61; longest 92); cosmetic, pre-existing.
- `test-implement-loop.py` can fail once in tempdir rmtree teardown (OSError: Directory not empty) inside the full-suite loop; passes on rerun. Test-cleanup race, not caused by M14.

## M15 — A milestone run inside a feature worktree or on a combined branch commits to that branch, and one opened in a feature worktree on the wrong branch stops and says so

Status: DONE

### Outcome
A new script, `scripts/milestone-branch.py <milestone-id> <slug>`, decides the branch at the open of a milestone's first phase and is what `agents/orchestrator.md` step 1 of "Git discipline in the target repository" runs instead of an unconditional `git checkout -b m<n>-<slug>`. In a feature worktree (a linked worktree whose parent directory is the main checkout's `<main>.features`, the same test `project_label()` in `scripts/implement-loop.py` uses) on `feature/<name>`, or on a `combine/<...>` branch, it creates nothing and names the current branch, so the milestone's Baseline is `<sha> on feature/<name>` (or `combine/<...>`) and every task commit lands there. In a feature worktree not on `feature/<name>` (another branch or detached `HEAD`) it changes nothing and prints one plain sentence: the branch it is on, how many commits `feature/<name>` is behind (or that they have diverged), and that `/harness:combine-features` can catch it up; the orchestrator then writes no Baseline, creates no branch, makes no commit and hands that sentence back, and the implement skill passes it to the owner and stops. Everywhere else it creates and switches to `m<n>-<slug>` exactly as today. `agents/orchestrator.md` must stay within its 720-line cap (it is at 720), so the step is rewritten rather than extended. Continuations and fix cycles, and the never push, merge, rebase, delete or rewrite rules, are unchanged. Operational-complexity signals: none (one new script, two instruction files; no lifecycle or concurrency change).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M15-AC1: Branch kept: in a git fixture with a main checkout and a feature worktree at `<main>.features/<name>` on `feature/<name>`, `python3 scripts/milestone-branch.py M1 demo` run in the worktree exits 0, names `feature/<name>`, and creates no branch; after a commit there, `feature/<name>` points at that commit and no `m*` branch exists. Run in the main checkout on a `combine/a+b` branch, it likewise exits 0, names `combine/a+b`, and creates no branch. Run in the main checkout on `main`, and in a linked worktree outside `<main>.features`, it creates and switches to `m1-demo` as today. Tests in `.harness-dev/test-milestone-branch.py` (FR36, FR37, FR39, AC14).
- [x] M15-AC2: Wrong branch stops: in the same fixture, with the feature worktree on another branch that is 2 commits ahead of `feature/<name>`, then on a branch diverged from it, then in detached `HEAD`, `python3 scripts/milestone-branch.py M1 demo` exits non-zero and prints one sentence naming the branch it is on (or detached `HEAD`), `2 behind` or that they have diverged, and `/harness:combine-features`; `git for-each-ref refs/heads`, `git worktree list --porcelain`, the worktree's `HEAD` and its `git status --porcelain` are unchanged by the run. Tests in `.harness-dev/test-milestone-branch.py` (FR38, AC15).
- [x] M15-AC3: Orchestrator text: `agents/orchestrator.md` says a first phase runs `scripts/milestone-branch.py` before any task; that in a feature worktree on `feature/<name>` or on a `combine/<...>` branch no `m<n>-<slug>` branch is created and Baseline is recorded `<sha> on` that branch; that on the script's stop it writes no Baseline, creates no branch, makes no commit and hands back the script's sentence; and that elsewhere it creates `m<n>-<slug>`. It keeps "A milestone gets one branch" and the never push, merge, rebase, delete, rewrite-history rules, stays within 720 lines, and `.harness-dev/test-orchestrator-inventory.py`, `.harness-dev/test-commit-discipline.py` and `.harness-dev/test-combine-features.py TestOwnerOnlyText` pass. Text assertions in `.harness-dev/test-milestone-branch.py` (FR36, FR37, FR38, FR39, AC14, AC15, AC17).
- [x] M15-AC4: Implement skill text: `skills/implement/SKILL.md` "Closing the milestone branch" says that in a feature worktree the milestone's commits are on `feature/<name>`, on a combined branch they are on `combine/<...>`, and no `m<n>-<slug>` branch is made there, while elsewhere the milestone keeps its own `m<n>-<slug>` branch; and the skill says that when a first phase stops because a feature worktree is not on `feature/<name>`, it reports that sentence to the owner and stops. Text assertions in `.harness-dev/test-milestone-branch.py` (FR36, FR37, FR38, FR39, AC14, AC15, AC17).
- [x] M15-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the `.harness/guard-tests.md` entries covering `agents/orchestrator.md` (AC17).

### Baseline
e83d722a16d2ff159a162ed32432d7db0b5f3597 on m15-feature-branch-commits

### Evidence
- T1 — scripts/milestone-branch.py and git-fixture tests (AC1, AC2)   Mid (ORDINARY_IMPLEMENTATION: new script with git edge cases), attempt 3, PASS; commit 1149db2; `.harness/tasks/M15-T1.md`; verifier 11 OK, stop path runs read-only git only (`.harness/evidence/M15-T1-verifier.log`)
- T2 — orchestrator first-phase step, implement skill `STOPPED` and closing text, text assertions (AC3, AC4)   Mid (ORDINARY_IMPLEMENTATION: rewrite under the 720-line guard cap), attempt 3, PASS; commit dbaf048; `.harness/tasks/M15-T2.md`; verifier 21/3/6/4 OK, orchestrator.md 720 lines, diff confined to "Git discipline" section (`.harness/evidence/M15-T2-verifier.log`)
- C2 — F2: stop sentence for a missing `feature/<name>` (no catch-up offer)   Cheap (haiku, BOUNDED_LOW_RISK), attempt 1, PASS; commit 336287b; `.harness/tasks/M15-C2.md`; verifier 21 OK (`.harness/evidence/M15-C2-verifier.log`)
- C1 — F1: everyday-files test lets implement skill and orchestrator name `feature/`   Cheap (haiku, BOUNDED_LOW_RISK), attempt 1, PASS; commit 7164d97; `.harness/tasks/M15-C1.md`; five verifier dispatches interrupted by the 180 s foreground limit (not failed attempts); sixth verifier ran the file as 4 class groups covering all 29 classes, 56+12+25+25 = 118 OK, exit 0 each (`.harness/evidence/M15-C1-verifier-g1.log`..`-g4.log`, `-focused.log`; corroboration `-wholefile.log` Ran 118 OK)
- M15-AC1: TestBranchChoice test_feature_branch_kept, test_combine_branch_kept, test_main_checkout_creates_branch, test_non_feature_worktree_creates_branch (no-`m*` check uses `m[0-9]*`, since `main` matches `m*`)
- M15-AC2: TestBranchChoice test_ahead_branch_stops (`2 behind`), test_diverged_branch_stops, test_detached_head_stops; refs, worktree list, HEAD and status snapshots unchanged
- M15-AC3: TestOrchestratorText (5 tests); test-orchestrator-inventory 3 OK, test-commit-discipline 6 OK, test-combine-features TestOwnerOnlyText 4 OK
- M15-AC4: TestImplementSkillText (4 tests)
- M15-AC5: whole suite left to the reviewer

### Validation
- PASS `python3 .harness-dev/test-milestone-branch.py` (11 OK, M15-T1-verifier.log)
- PASS `python3 .harness-dev/test-milestone-branch.py && python3 .harness-dev/test-orchestrator-inventory.py && python3 .harness-dev/test-commit-discipline.py && python3 .harness-dev/test-combine-features.py TestOwnerOnlyText` (21/3/6/4 OK, M15-T2-verifier.log)
- PASS `python3 .harness-dev/test-combine-features.py` as 4 class groups covering all 29 classes (118 OK, M15-C1-verifier-g1..g4.log)
- Milestone validation for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
Cycle 1 — Mid (sonnet), report `.harness/reviews/M15-cycle1.md` (log `.harness/evidence/M15-review.log`) — CHANGES REQUIRED, Scope SUBSTANTIVE: AC1-AC4 PASS, AC5 FAIL; F1 BLOCKER (`.harness-dev/test-combine-features.py` `TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features` fails: `skills/implement/SKILL.md` and `agents/orchestrator.md` now contain `feature/`); F2 OPTIONAL (stop sentence for a missing `feature/<name>` says `/harness:combine-features` can catch it up).
Pre-correction: feea574ae7c2d22daaa426509ca06c79a2b70f83
Corrections (cycle 1): F1 → M15-C1 (Cheap, attempt 1, PASS, 7164d97); F2 → M15-C2 (Cheap, attempt 1, PASS, 336287b). Added `TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features` to `.harness/guard-tests.md`. C1 needed four continuations only because its verifier could not finish a ~300 s run in one foreground command; settled by a class-grouped run.
Correction files: `.harness-dev/test-milestone-branch.py`, `scripts/milestone-branch.py`, `.harness-dev/test-combine-features.py`
Not named by a finding: `.harness-dev/test-milestone-branch.py` (the test for F2's change to `scripts/milestone-branch.py`)
Failed last cycle: `.harness-dev/test-combine-features.py::TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features`
Cycle 2 — Mid (sonnet; corrections Cheap-routed, review floor), whole milestone e83d722..b852f7e (widened: correction touched `.harness-dev/test-milestone-branch.py`, not named by a finding) — PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. Reviewer ran all 33 `.harness-dev/test-*.py` at HEAD (test-combine-features.py as two class groups, 58 + 60 = 118 OK). No report file (PASS).

### Review Cycles
1

### Decisions
- T2: the orchestrator's stop is a new return value, `STOPPED` (not `BLOCKED`, which writes an escalation contract into `.harness/`); the implement skill reports its sentence to the owner and stops with the milestone unchanged; owner may revert.
- Planning: the branch choice is made by a new script, `scripts/milestone-branch.py`, rather than by orchestrator prose alone, so AC14 and AC15's git fixtures exercise real behaviour without running a model, and so the orchestrator step fits its 720-line cap; owner may revert.
- Planning: the stop (FR38) leaves `.harness/` unwritten as well as git untouched; the step session reports it through the existing `HUMAN — <sentence>` result line, so `RESULT_INSTRUCTION` in `scripts/implement-loop.py` needs no change; owner may revert.
- Cycle 1 (F1): `TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features` no longer forbids `feature/` in `skills/implement/SKILL.md` and `agents/orchestrator.md`, which M15 requires to name `feature/<name>`; `.features/` stays forbidden in all seven files and `feature/` in the other five; owner may revert.

### Follow-ups
- `agents/orchestrator.md` "Git discipline" lead sentence is one line past 80 columns; cosmetic.

## M16 — /harness:combine-features lists a feature left behind on another branch and, on the owner's yes, fast-forwards it and carries on

Status: DONE

### Outcome
`scripts/combine-features.py` with no names also lists a worktree at `<main>.features/<name>` for which a `feature/<name>` branch exists but is not checked out there, marked with the branch it is on (or detached `HEAD`) and how far `feature/<name>` is behind it, e.g. `on m223b-numbers-swipe, feature/squad-fixed-names 18 behind`, or that they have diverged; listing still changes nothing. Naming such a feature stops before anything is created: without the owner's yes, or when the branches have diverged, the worktree has uncommitted changes outside `.harness/loop/`, or its loop is running, it refuses with exit 1 and one plain `refused:` sentence naming the feature and the reason, moving nothing. With the owner's yes, passed as a new `--catch-up` flag (separate from `--yes`, which stays the unfinished-milestones consent), it fast-forwards `feature/<name>` to the worktree's `HEAD`, switches the worktree back onto it, keeps the branch it was on, and continues with the normal pre-checks and combine. This is the one exception to FR16's never-move rule. `skills/combine-features/SKILL.md` shows the marker, asks the owner, reruns with `--catch-up` only on an explicit yes, and states the exception; `README.md` describes both the M15 branch rule and the catch-up. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M16-AC1: Listing: in a git fixture with one feature worktree on `feature/<name>`, one at `<main>.features/<other>` on a milestone branch 3 commits ahead of `feature/<other>`, one diverged from its feature branch and one in detached `HEAD`, `python3 scripts/combine-features.py` with no names prints the existing line for the first unchanged, and one line each for the others marked `on <branch>, feature/<other> 3 behind`, diverged, or detached `HEAD`; refs, `git worktree list --porcelain` and every worktree's `HEAD` are unchanged. Test in `.harness-dev/test-combine-features.py` (FR40, AC16).
- [x] M16-AC2: No yes, no move: naming the left-behind feature with another ready feature and without `--catch-up` exits 1 with one `refused:` sentence naming the feature, the branch it is on, and that it can be caught up; no `combine/` branch or archive folder is created, `feature/<other>` and the worktree's branch and `HEAD` are unchanged. With `--catch-up`, the same is true, each with a reason naming the condition, when the branches have diverged, when the worktree has an uncommitted change outside `.harness/loop/`, and when its loop is running (faked as the existing tests do). Tests in `.harness-dev/test-combine-features.py` (FR41, FR42, AC16).
- [x] M16-AC3: Catch-up on yes: with `--catch-up`, `feature/<other>` is fast-forwarded to the worktree's `HEAD`, the worktree is checked out on `feature/<other>`, the milestone branch still exists at the same commit, and the combine then runs its normal pre-checks and completes, creating the combined branch with both features merged. Test in `.harness-dev/test-combine-features.py` (FR41, FR42, AC16).
- [x] M16-AC4: Skill and README text: `skills/combine-features/SKILL.md` says the no-name listing marks a feature not on its branch, that on that refusal it explains in plain words and asks the owner whether to catch the branch up, reruns with `--catch-up` only on an explicit yes, and that this fast-forward is the one exception to never moving a feature branch, while its never-list stays one sentence (`TestRerunText` passes); `README.md` says milestones in a feature worktree or on a combined branch commit to that branch, a feature worktree on the wrong branch stops the build, and `/harness:combine-features` can catch it up on the owner's yes. Text assertions in `.harness-dev/test-combine-features.py` (FR40, FR41, FR42, FR43, AC17).
- [x] M16-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC16, AC17).

### Baseline
d35a767c269534e32a631933a631fd7bef33e0ae on m16-combine-catch-up

### Evidence
- T1 — no-name listing marks left-behind feature worktrees (AC1)   Mid (ORDINARY_IMPLEMENTATION: new git-state detection plus fixture tests), attempt 3, PASS; commit fd74b65; `.harness/tasks/M16-T1.md`; verifier 7 OK, listing path runs read-only git only (`.harness/evidence/M16-T1-verifier.log`)
- T2 — `--catch-up` refusal and owner-approved fast-forward (AC2, AC3)   Mid (ORDINARY_IMPLEMENTATION: the one branch-moving path, refusal ordering), attempt 3, PASS; commit fcccdba; `.harness/tasks/M16-T2.md`; verifier 10+18 OK packet tests, related TestFresh TestUpdate 18 OK; catch-up is only `checkout feature/<name>` + `merge --ff-only` and runs after every pre-check (`.harness/evidence/M16-T2-verifier.log`)
- T3 — combine skill and README text, TestCatchUpText (AC4)   Cheap (haiku, BOUNDED_LOW_RISK), attempt 1, PASS; commit 7a688cc; `.harness/tasks/M16-T3.md`; verifier 29 OK, Red 9/9 fail on baseline text, no forbidden commands in skill body; related README-reading suites not completed by the verifier (180 s foreground limit), left to the AC5 whole-suite run (`.harness/evidence/M16-T3-verifier.log`)
- M16-AC1: TestLeftBehindListing.test_lists_left_behind_worktrees_and_changes_nothing (`3 behind`, `has diverged`, `detached HEAD`, first lines unchanged, full snapshot unchanged)
- M16-AC2: TestCatchUp test_no_catch_up_refuses, test_catch_up_refused_when_diverged, _when_dirty, _when_loop_running
- M16-AC3: TestCatchUp test_catch_up_fast_forwards_and_combines, test_later_refusal_moves_nothing
- M16-AC4: TestCatchUpText (9 tests) and TestRerunText; verifier notes the README "on a combined branch commits to it" and "stops the build" wording is only weakly pinned by assertions ("combined branch", "wrong branch")
- M16-AC5: whole suite left to the reviewer

### Validation
- `python3 .harness-dev/test-combine-features.py TestLeftBehindListing TestListing TestNoForbiddenCommands` — PASS, 7 OK (T1 verifier)
- `python3 .harness-dev/test-combine-features.py TestCatchUp TestLeftBehindListing TestNoForbiddenCommands` / `TestRefusals TestUnfinished TestAC1` / `TestFresh TestUpdate` — PASS, 10/18/18 OK (T2 verifier)
- `python3 .harness-dev/test-combine-features.py TestCatchUpText TestRerunText TestOwnerOnlyText TestNoFeatureProject TestConflictText TestCombineTestText` — PASS, 29 OK (T3 verifier)
- Milestone validation for the reviewer (M16-AC5): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — test-combine-features.py alone runs past 180 s; run it in class groups if a foreground limit applies

### Review
Cycle 1 — Mid (sonnet; T1, T2 Mid-routed, T3 Cheap-routed), whole milestone d35a767..acd74a4 — PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. Reviewer ran every `.harness-dev/test-*.py` at HEAD (test-combine-features.py 135 OK in 276 s); log `.harness/evidence/M16-review.log`. No report file (PASS).

### Review Cycles
0

### Decisions
- Planning: the owner's catch-up yes is a new `--catch-up` flag on `scripts/combine-features.py`, separate from `--yes`, so agreeing to combine unfinished milestones never also moves a branch; owner may revert.
- Planning: FR43 is owned here; the orchestrator and implement-skill text it requires is written and asserted in M15 (M15-AC3, M15-AC4), and this milestone adds the combine skill and README text.

- Implementation: the catch-up runs only after every pre-check (including the exit-3 unfinished-milestones stop) has passed, so a later refusal never leaves a feature branch moved; FR41's "then continues with the pre-checks" is met because the move changes nothing those checks inspect.

### Follow-ups
- README's 'combined branch commits to that branch' and 'wrong branch stops the build' points are pinned only by phrases that also appear elsewhere in README.md, and no assertion covers the README's description of the listing marker; tighten TestCatchUpText if this text matters (T3 verifier note).

## M17 — On a phone, a /harness:design options page has a pinned jump bar and option boxes shorter than the screen, and the skill checks the page at phone size before handing it over

Status: DONE

### Outcome
`skills/design/SKILL.md` step 6 tells the skill to build the options page so that, on a screen 600 px wide or less, a bar pinned to the top holds `Top`, `Current` (only when a Current screen is shown), `A`, `B` and `C`, each button bringing its option's letter, name and description into view just below the bar (scrolling a sideways row too), and every option box that scrolls on its own is shorter than the screen minus the bar; over 600 px the page is as today with no bar. Step 7 tells it to open the page at 390 x 844 before each handover, check the bar, `Top` and every option button, fix any failure, and say in one plain line when it could not run the check. `README.md`'s `/harness:design` entry mentions the jump bar. A sample options page built to the new step 6 lives under `.harness-dev/fixtures/` and is checked in a headless browser at 390 x 844 and at 1280 wide. Applies to pages made from now on; existing project pages are not redone. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M17-AC1: Skill text: `skills/design/SKILL.md` step 6 says that on a narrow screen (600 px wide or less) the page shows a bar pinned to the top that stays visible however far the page or an option is scrolled, holding `Top`, `Current` (only when the page shows a Current screen), `A`, `B` and `C`; that `Top` scrolls the page to its very top and each other button brings its option into view, scrolling a sideways row too, with its letter, name and one-line description just below the bar, not under it; that any option box that scrolls on its own is shorter than the screen height minus the bar and still scrolls inside at its designed width and stays clickable; and that on a wide screen (over 600 px) there is no bar and the layout is as before. Step 7 says that before handover the skill opens the page at 390 x 844 and checks, for each option, that the bar is still visible after scrolling to the bottom of the option's box, that `Top` returns the page to its top, and that the option's button lands on its letter, name and description; that any failure is fixed before handover; and that if the check cannot be run the handover message says in one plain line that the page was not checked at phone size. Text assertions in `.harness-dev/test-design-skill.py` (FR44, FR45, FR46, FR47, FR48, AC18).
- [x] M17-AC2: README text: `README.md`'s `/harness:design` entry says the options page has a jump bar on a phone. Text assertion in `.harness-dev/test-design-skill.py` (FR48, AC18).
- [x] M17-AC3: Phone-size check of a sample page: a sample options page built to the new step 6 (Current plus A, B and C in a sideways row, each a box that scrolls inside), saved under `.harness-dev/fixtures/design-options-page/`, is opened in a headless browser at 390 x 844 by a test in `.harness-dev/`: the bar is shown; every option box that scrolls inside is shorter than 844 px minus the bar's height; after option B's box is scrolled to its bottom the bar is still fully within the viewport; `Top` brings the page scroll to 0; and each of `Current`, `A`, `B` and `C` puts that option's header (letter, name and description) fully inside the viewport, with its top at or below the bar's bottom edge and no more than 40 px below it (FR44, FR45, AC18).
- [x] M17-AC4: Wide screen unchanged: the same sample page opened at 1280 px wide shows no bar (not displayed, or zero size), and Current, A, B and C sit side by side with their headers at the same top position. Same test (FR46, AC18).
- [x] M17-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), with the browser test of M17-AC3 and M17-AC4 recorded as run, not skipped (AC18).

### Baseline
ff7b9bdb0c1d6922b62f7882a5546f762127ed09 on m17-design-phone-jump-bar

### Evidence
- T1 — design skill steps 6-7 and README jump-bar text, PhoneJumpBar (AC1, AC2)   Cheap (haiku, BOUNDED_LOW_RISK), attempt 1, PASS; commit f9c6303; `.harness/tasks/M17-T1.md`; verifier 22 OK, Red 3 failures + 1 error reproduced on baseline text, test file additions only; related quick suites OK; test-combine-features.py not completed by the verifier (time limit), left to the AC5 whole-suite run (`.harness/evidence/M17-T1-verifier.log`)
- T2 — sample options page and headless-Chrome check (AC3, AC4)   Mid (sonnet, ORDINARY_IMPLEMENTATION: first headless-browser test, no pattern to copy). Mid attempt 3 FAIL (narrow probe measured 500x757, not 390x844: headless Chrome clamps window width, test asserted only innerWidth<=600) → Top attempt 4 (escalated), PASS; commit 7502666; `.harness/tasks/M17-T2.md`; probe runs inside an iframe of exactly 390x844 / 1280x900 with sizes asserted; verifier 7 OK twice (`.harness/evidence/M17-T2-verifier.log`)
- M17-AC1: PhoneJumpBar test_step6_narrow_screen_bar, test_step7_phone_size_check, test_check_comes_before_handover_message
- M17-AC2: PhoneJumpBar test_readme_names_the_jump_bar
- M17-AC3: test-design-options-page.py narrow tests at a measured 390x844: bar 48 px, buttons in order; boxes 780 < 796; bar in view after B's box and page scrolled to bottom; Top 563 → 0; each header top 56, gap 8, pressed from scrollY 563
- M17-AC4: test_wide_no_bar_and_options_side_by_side at a measured 1280x900: bar display none, headers same top, lefts increasing
- M17-AC5: reviewer cycle 1 re-ran the whole suite: 34 files pass, exit 0; browser test ran at a measured 390x844 and 1280x900, not skipped (`.harness/evidence/M17-review.log`)

### Validation
- `python3 .harness-dev/test-design-skill.py` — PASS, 22 OK (T1 verifier)
- `python3 .harness-dev/test-design-options-page.py -v` — PASS, 7 OK twice, "browser checks ran: ... at 390x844 and 1280x900 (measured inner viewport)" (T2 verifier)
- Milestone validation for the reviewer (M17-AC5): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — confirm test-design-options-page.py prints "browser checks ran", not SKIPPED; test-combine-features.py alone runs past 180 s, so run it in class groups if a foreground limit applies

### Review
- Cycle 1 — Top (opus), reason ESCALATED_TOP_TASK (T2 accepted on an escalated opus attempt); diff ff7b9bd..e5ad250, whole milestone. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 2 OPTIONAL (recorded under Follow-ups). No report file (PASS).

### Review Cycles
0

### Decisions
- Planning: headless browser for M17-AC3/AC4. No existing `.harness-dev/test-*.py` drives a browser, and no Python or Node browser package is installed (no `playwright` module, no `package.json`); Google Chrome 159 is installed at `/Applications/Google Chrome.app`. The test uses that Chrome through Python's standard library only (`--headless`, `--window-size`, a probe script added to a temporary copy of the sample page, results read back from `--dump-dom`), so no dependency is added. It finds Chrome from a `CHROME` environment variable, the macOS application path, or `google-chrome`/`chromium` on PATH, and skips with a printed reason when none exists, so the suite still passes elsewhere; M17-AC5 requires the recorded run not to have skipped. Owner may revert.
- Planning: AC18's "just below the bar" is made checkable in M17-AC3 as "top at or below the bar's bottom edge and no more than 40 px below it", with the header fully inside the viewport (a tightening, not a loosening); M17-AC3 also checks FR45's box height, which AC18's list did not name. Owner may revert.
- Planning: the task that adds the browser test adds the sample page to `.harness/page-tests.md` (page, its files, its test file).

### Follow-ups
- T2 measures the sample page inside an exact-size iframe rather than with device emulation; media queries and 100vh follow the frame size.
- Review OPTIONAL: the box-height test cannot fail for the sample page — its boxes are 420 px even on a wide screen, so removing the phone-size height limit still passes; make a sample box taller than 844 px (e.g. 900 px) so only the limit keeps it under 844 minus the bar (.harness-dev/fixtures/design-options-page/index.html, test_narrow_scrolling_boxes_shorter_than_screen_minus_bar).
- Review OPTIONAL: the six new step 6 bullets in skills/design/SKILL.md (lines 36-41) are indented 4 spaces where the surrounding bullets use 3; re-indent to match.
