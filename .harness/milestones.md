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

Status: DONE

### Outcome
A new script `scripts/archive-milestones.py` (a script so the move is testable at script level, as AC9 and AC10 ask) reads the milestone statuses in `.harness/milestones.md`, treats `DONE` and `DEFERRED` (closed short of `DONE`; the settled statuses of `scripts/implement-loop.py`) as settled, keeps exactly one settled milestone in full (the most recently settled, by position in the file) never touches the active milestone or any `BLOCKED` one, and moves every other settled milestone's whole section into `.harness/archive/M<n>.md` unchanged, leaving only its `## M<n> — <title>` heading, `Status:` line and `Detail:` pointer. Older stubs that still carry an Outcome paragraph shrink to that form, the Outcome copied into the archive file first if it is not already there; the script reconciles `wc -l` and refuses rather than lose a line. It does not change `.harness/state.json`, the archive file format, or feature and requirements archiving (Non-Goals). It is then run on this repository: M1-M9 become stubs and M10 stays in full. Walking skeleton of the batch: the byte-exact move is the part most likely to be wrong, so it is proved first, on real data. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF (seam check: the live proof is one run on this repository's own local plan file, not a remote or production environment, with no concurrency or lifecycle change; one new production file; the single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M11-AC1: `python3 scripts/archive-milestones.py --root <fixture>` on a fixture whose `.harness/milestones.md` holds four settled milestones in full followed by an active one moves the first three settled milestones' whole sections into `.harness/archive/M<n>.md`, each byte-identical to its original section, leaves for each only its `## M<n> — <title>` heading, its `Status: <status>` line and a `Detail:` line pointing to `.harness/archive/M<n>.md`, keeps the fourth (most recently settled) in full, and `scripts/check-state.py` passes on the result — tests in `.harness-dev/test-archive-milestones.py` (FR25, FR26).
- [x] M11-AC2: In the same tests: the active milestone and every `BLOCKED` milestone are byte-unchanged and never archived; a milestone closed short of `DONE` (status `DEFERRED`) counts as settled, stays in full when it is the most recently settled and is archived otherwise; split parts (`M6a`, `M6b`) and a combined-branch `Built on feature/<name>` milestone are archived like any other; and `.harness/state.json` is byte-unchanged — tests in `.harness-dev/test-archive-milestones.py` (FR26).
- [x] M11-AC3: An existing longer stub (heading, `Status:`, `### Outcome` paragraph, `Detail:`) is shrunk to the FR25 form; when its Outcome text is missing from its archive file it is copied there before the stub is shrunk, and when it is present the archive file is byte-unchanged; the script prints `wc -l` of `.harness/milestones.md` before and after and of each archive file it wrote, and exits non-zero, changing no file, if any line it would remove from `.harness/milestones.md` would be absent from the archive files — tests in `.harness-dev/test-archive-milestones.py` (FR27).
- [x] M11-AC4: This repository's own `.harness/milestones.md` is migrated by running `python3 scripts/archive-milestones.py` at the project root while M11 is the active milestone: M1-M9 are left as FR25 stubs, M10 stays in full, the M11 and M12 sections are neither archived nor shrunk, `python3 scripts/check-state.py .harness/state.json --milestones .harness/milestones.md --requirements .harness/requirements.md` passes, and a recorded check saved under `.harness/evidence/` shows every line removed from `.harness/milestones.md` is present in `.harness/archive/M1.md`-`M9.md` (FR27, AC10).

### Baseline
d4e9954f1a1ed67d50c3b82da2966998a77d5c01 on m11-archive-stubs (plan commit d4e9954 = owner's /harness:plan output for M11-M12; tree clean after it)

### Evidence
- Tasks (packets `.harness/tasks/M11-T<n>.md`):
  - T1 archive script moves settled sections byte-exactly, three-line stubs; AC1/AC2 tests — Mid (ORDINARY_IMPLEMENTATION), attempt 3, PASS (b5aef54; M11-T1-verifier.log: 7 OK, red 6/7 without script, 4 mutants caught)
  - T2 longer-stub shrink with Outcome copy, `wc -l` output, no-loss refusal; AC3 tests — Mid (ORDINARY_IMPLEMENTATION), attempt 3, PASS (1363ef6; M11-T2-verifier.log: 16 OK, new tests red 6F+1E on b5aef54 script, 6 mutants caught)
  - T3 run on this repository + recorded line check — Cheap, attempt 1, PASS (0363907; M11-T3-migration.log, M11-T3-verifier.log)
- Criteria:
  - M11-AC1: `test_ac1_archives_all_but_last_settled` — archive/M1-M3.md equal independently sliced section bytes, exact stubs, M4/M5 and preamble unchanged, `check-state.py` exit 0 before and after.
  - M11-AC2: `test_ac2_blocked_active_deferred_split_and_combined`, `test_deferred_last_settled_stays_full_predecessor_archived` — BLOCKED/TODO/IN_PROGRESS byte-unchanged with no archive file; DEFERRED archived when not last, kept full when last; M6a/M6b and `Built on feature/auth` archived; `run_archive` asserts `state.json` bytes unchanged after every run; script never references state.json (grep).
  - M11-AC3: `test_outcome_present_shrinks_stub_archive_unchanged`, `test_outcome_missing_is_copied_then_stub_shrunk`, `test_missing_archive_file_is_created_with_the_block`, `test_wc_counts_are_printed`, `test_wc_counts_printed_on_noop`, `test_line_that_would_be_lost_refuses_and_changes_nothing` (exit non-zero, whole `.harness/` byte-identical). Archive files are written before `milestones.md` is replaced; no test observes that order.
  - M11-AC4: `python3 scripts/archive-milestones.py` at root with M11 IN_PROGRESS — exit 0, `milestones.md` 473 -> 175 lines; `.harness/evidence/M11-T3-line-check.py` PASS, 238/238 removed non-blank lines present in `archive/M1.md`-`M9.md`; verifier's independent check: M4-M9 archive bytes equal pre-migration slices, M10-M12 and preamble byte-identical, idempotent rerun on a copy prints `nothing to archive`; `check-state.py` OK; `state.json` shasum unchanged.

### Validation
- `python3 .harness-dev/test-archive-milestones.py` — PASS, 16 OK (M11-T2-verifier.log)
- `python3 .harness-dev/test-state.py` — PASS, 13 OK (M11-T2-verifier.log)
- `python3 .harness/evidence/M11-T3-line-check.py <before.md>` (before.md = `git show 1363ef6:.harness/milestones.md`) — PASS (M11-T3-verifier.log)
- `python3 scripts/check-state.py .harness/state.json --milestones .harness/milestones.md --requirements .harness/requirements.md` — PASS (M11-T3-verifier.log)
- Milestone command for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
Cycle 1 — Mid (sonnet; review-tier rule, highest task tier Mid), report `.harness/reviews/M11-cycle1.md` — CHANGES REQUIRED, Scope SUBSTANTIVE: AC1-AC4 PASS; F1 IMPORTANT (milestone command fails: `.harness-dev/test-design-skill.py` 4 failures, stale canvas/artboard assertions from pre-baseline commits cb900ae, 9998ae3).
Pre-correction: fd8efb738807a6f00229c8527095c9e74b96bb49
Corrections: F1 → M11-C1 (packet `.harness/tasks/M11-C1.md`), Cheap (haiku, BOUNDED_LOW_RISK: replacement strings stated in packet) attempt 1 PASS, verifier `.harness/evidence/M11-C1-verifier.log` (`python3 .harness-dev/test-design-skill.py` exit 0, 18 OK; red reproduced at HEAD 4 FAIL; assertIn count 80 before/80 after; all 12 new strings verbatim in `skills/design/SKILL.md`) — 5c7c90e. Edited assertions in test_presentation (5), test_choose_question_carries_the_link (3), test_readme_entry (1), test_requirement_text (1): canvas/artboard/pop-up-question wording → current artifact-link/typed-reply wording — reason: SKILL.md changed deliberately by cb900ae and 9998ae3 (commit messages state the intent); SKILL.md not edited. Not added to guard-tests.md: the milestone did not break this test (failure predates baseline d4e9954).
Whole dev suite not re-run in this cycle: the verifier's extra loop run was cut off at `test-combine-features.py` (runtime backgrounded it at 180s; stopped by pid, no exit status) — that is a tool time limit, not a test result; the reviewer's milestone command settles it.
Files changed by corrections (`git diff --name-only fd8efb7 HEAD`, excluding `.harness/`): `.harness-dev/test-design-skill.py` — F1. No changed file outside the finding.
Failed last cycle: `.harness-dev/test-design-skill.py` (SkillText.test_presentation, SkillText.test_choose_question_carries_the_link, SkillText.test_readme_entry, SkillText.test_requirement_text)
Cycle 2 (2026-12-09): PASS — tier sonnet (review floor; only correction task M11-C1 Cheap/haiku), correction diff fd8efb7..5ad1c18; per-criterion M11-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; reviewer re-ran `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (exit 0), `check-state.py` (OK) and `test-archive-milestones.py` (16 OK). F1 resolved.

### Review Cycles
1

### Decisions
- Planning: archiving is a script (`scripts/archive-milestones.py`) rather than prose in the implement skill, so AC9's byte-identical move and AC10's every-line-kept check can be tested at script level; M12 makes the settle step call it.
- Planning: the migration (AC10) is in this batch's first milestone because AC10 keeps M10 in full, which matches the archiving rule only while M10 is the most recently settled milestone, that is, while M11 is active.
- Planning: if the harness running this batch (still on the ~400-line rule) archives M4-M9 in the old Outcome-stub form before M11's tasks run, the M11 script shrinks those stubs under FR27 and AC10 is unaffected.

- Pick-up: milestones.md is 470 lines (past ~400), but no pre-planning archive pass was run: M11-AC4 is itself the migration of this file with the new script, and an old-form pass now would only be undone by it.

### Follow-ups

## M12 — Settling a milestone archives the one settled before it, and the harness's own instructions state the new rule

Status: DONE

### Outcome
`/harness:implement`'s DONE step in `skills/implement/SKILL.md` runs `scripts/archive-milestones.py` (built in M11) after setting the milestone `DONE` and before `check-state.py` and the `M<n> DONE` closing commit, so the previously settled milestone's move lands in that commit; the first milestone to settle archives nothing. The milestones template's "Archiving settled milestones" section and `agents/orchestrator.md` ("Before you plan" and the check before returning) drop the ~400-line threshold and state the settle-time rule, the one-line stub, the one most recently settled milestone kept in full, and active and `BLOCKED` milestones never archived; the template says an owner closing a milestone short of `DONE` runs the same command. `agents/navigator.md`'s opening brief stops reporting an archiving threshold. README text describing milestone archiving, if any (none found at planning), states the same rule. `agents/orchestrator.md` is at its 720-line cap, so its change replaces lines rather than adding them. Operational-complexity signals: SUBSYSTEMS_GT_3 (seam check: the implement skill, milestones template, orchestrator and navigator each get one restatement of the same rule, and the only behaviour is one command already built and tested in M11; splitting the text from the trigger would leave instructions describing a step that does not happen, so the single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M12-AC1: `skills/implement/SKILL.md`'s DONE step runs `scripts/archive-milestones.py` after setting the milestone `DONE` and before `check-state.py` and the `M<n> DONE` commit; a test takes the command from that step and runs it in a fixture where M2 has just been set `DONE`, with M1 settled earlier, M3 `TODO` and M4 `BLOCKED`: M1's archive file is byte-identical to its original section, only M1's FR25 stub is left in `.harness/milestones.md`, M2 stays in full, and M3 and M4 are byte-unchanged; the same holds when M2 was closed short of `DONE` (`DEFERRED`) — tests in `.harness-dev/test-archive-milestones.py` (FR24, FR26, AC9).
- [x] M12-AC2: When the first milestone of a fixture project settles, the same command archives nothing: `.harness/milestones.md` is byte-identical and no archive file is created — test in `.harness-dev/test-archive-milestones.py` (FR24).
- [x] M12-AC3: The milestones template's "Archiving settled milestones" section and `agents/orchestrator.md` state that a milestone's settling archives the previously settled one, the FR25 stub form, that exactly the most recently settled milestone stays in full, and that the active and `BLOCKED` milestones are never archived; neither file nor `agents/navigator.md` contains a ~400-line archiving threshold; any README text describing milestone archiving states the same rule; and `agents/orchestrator.md` stays within 720 lines (`.harness-dev/test-orchestrator-inventory.py` passes) — text assertions in `.harness-dev/test-archive-milestones.py` (FR28, FR24, AC11).
- [x] M12-AC4: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), and any existing assertion edited because the ~400-line threshold went is listed with its reason under this milestone's Evidence (FR28, AC11).

### Baseline
92069915b35e3ac5986b2e698ca55f515e843ed9 on m12-archive-on-settle

### Evidence
- T1 — DONE step runs archive-milestones.py (AC1, AC2)   Mid, attempt 3, PASS — routed Mid: ORDINARY_IMPLEMENTATION; commit da3b23a; `.harness/tasks/M12-T1.md`; verifier 19 OK, red 3/3 on HEAD SKILL.md (`.harness/evidence/M12-T1-verifier.log`)
- T2 — template/orchestrator/navigator settle-time rule (AC3)   Mid, attempt 3, PASS — routed Mid: ORDINARY_IMPLEMENTATION; commit a415cb7; `.harness/tasks/M12-T2.md`; verifier 22 OK + inventory 3 OK, red 3/3 on HEAD text, orchestrator 719 lines (`.harness/evidence/M12-T2-verifier.log`)
- M12-AC1: test_m12_ac1_done_step_archives_previous_settled, test_m12_ac1_done_step_with_deferred_milestone
- M12-AC2: test_m12_ac2_first_settled_milestone_archives_nothing
- M12-AC3: ArchivingRuleTextTests (3 tests); README has no milestone-archiving text
- M12-AC4: no existing assertion edited — no `.harness-dev` test asserted the ~400-line threshold (verifier stale-phrase scan); whole suite left to the reviewer

### Validation
- PASS `python3 .harness-dev/test-archive-milestones.py` (22 OK, M12-T2-verifier.log)
- PASS `python3 .harness-dev/test-commit-discipline.py` (6 OK, M12-T1-verifier.log)
- PASS `python3 .harness-dev/test-orchestrator-inventory.py` (3 OK, M12-T2-verifier.log)
- Milestone validation for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
- Cycle 1 (2026-12-09): PASS — tier sonnet (Mid; all tasks Mid, model sonnet, reason_code ORDINARY_IMPLEMENTATION), diff 9206991..c2429b0, whole milestone; per-criterion M12-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; reviewer ran `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (`.harness/evidence/M12-review.log`): one tempfile-cleanup error in `test-implement-loop.py` attributed to the reviewer's own concurrent commands; re-run alone 111 OK, and every later file re-run with no failures. No existing assertion edited. No report file (PASS).

### Review Cycles
0

### Decisions

### Follow-ups
- `docs/implementation-plan.md` ~line 1850 still mentions "the ~400-line archiving rule" in a historical narrative; outside FR28's named files, left unchanged.
- Orchestrator text assertions for the stub form and "active" are loose substring checks (verifier observation).

## M13 — `/harness:tidy` lists every spare copy and removes only the clean, already-merged ones the owner says yes to

Status: DONE

### Outcome
New `scripts/tidy.py` (run from the main checkout) lists every linked worktree of the repository except the main checkout — feature, hotfix, detached-HEAD and session copies alike — with its path, its branch or "no branch", and either `removable` or a one-line plain reason it is held back; listing changes nothing. A worktree is removable only when its `HEAD` is in main's history (`git merge-base --is-ancestor`), `git status --porcelain` is empty apart from the loop's ignored state under `.harness/loop/` (as `dirty_outside_loop` in `scripts/combine-features.py` judges it), no implement loop is running in it (read-only, as `loop_running` there), and it is not locked; the worktree the script runs from is never removable, a folder deleted outside git is listed as missing and not offered (nothing is pruned), and no linked worktrees prints that there are no spare copies. `scripts/tidy.py --remove <path> [<path> ...]` re-checks each path against the same rule and runs `git worktree remove <path>` without `--force` for each one that passes, keeping every branch where it is; a refusal or a git failure is reported as one plain sentence naming the path and the reason, and the remaining paths still run. New owner-run skill `skills/tidy/SKILL.md` shows the listing, asks about each removable worktree separately, and passes only the explicit yeses to `--remove`. Nothing under `skills/combine-features/` or `scripts/combine-features.py` changes: tidy may import or copy its helpers but not edit them (checked across the batch in M14-AC3). Operational-complexity signals: none (one new script and one new skill; no existing behaviour changes).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M13-AC1: Listing: in a git fixture with a main checkout and linked worktrees — a feature worktree on `feature/<name>` and a detached copy, both with `HEAD` in main and clean; one with an uncommitted change; one with an untracked file; one whose only changes are under `.harness/loop/`; one with a running loop (a live `.harness/loop/driver.pid`, as `.harness-dev/test-combine-features.py` fakes it); one locked with `git worktree lock`; and one whose `HEAD` is not in main — `python3 scripts/tidy.py` run from the main checkout names every linked worktree once with its path and branch ("no branch" for the detached one), does not list the main checkout, marks exactly the two clean in-main worktrees and the `.harness/loop/`-only one removable, and gives each held-back worktree a one-line reason — test in `.harness-dev/test-tidy.py` (FR30, FR31, AC12).
- [x] M13-AC2: Listing changes nothing and handles the odd cases: across the listing run `git worktree list --porcelain`, every `refs/heads/*` value and every worktree's `git status --porcelain` are unchanged; a worktree folder deleted outside git is listed as missing, not offered, and still registered afterwards (not pruned); run from a linked worktree, that worktree is listed as not removable; and a repository with no linked worktrees prints that there are no spare copies and exits 0 — tests in `.harness-dev/test-tidy.py` (FR30, FR31).
- [x] M13-AC3: Removal: `python3 scripts/tidy.py --remove <path> ...` removes each named removable worktree (its folder, ignored files included, is gone and it is no longer in `git worktree list`) while its branch still exists at the same commit; a named path that fails the removable rule (held back, the main checkout, or the worktree the script runs from) is refused and stays; a removal git fails on is reported as one line with the path and git's reason and the remaining paths are still removed; with no paths nothing is removed; and the script's source never passes `--force` (or `-f`) to `git worktree remove` and runs no `git branch -d/-D`, `git merge`, `git push` or `gh` — tests in `.harness-dev/test-tidy.py` (FR32, FR33, FR34, AC12).
- [x] M13-AC4: Skill text: `skills/tidy/SKILL.md` runs `scripts/tidy.py` from the main checkout to list, shows the listing, asks the owner about each removable worktree separately, passes only the worktrees given an explicit yes to `--remove` (no answer removes nothing), and states it never deletes a branch, merges, pushes, opens a pull request, uses `--force`, or removes a worktree that is not removable — skill-text assertions in `.harness-dev/test-tidy.py` (FR32, FR34, AC13).
- [x] M13-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC12).

### Baseline
0f6e2a7366561054a2d12551ce07c72326acb9b1 on m13-tidy

### Evidence
- T1 — tidy.py listing and removable rule (AC1, AC2)   Mid, attempt 3, PASS — routed Mid: ORDINARY_IMPLEMENTATION; commit 4e01790; `.harness/tasks/M13-T1.md`; verifier 5 OK, red 5/5 without the script, listing runs only read-only git commands (`.harness/evidence/M13-T1-verifier.log`)
- T2 — tidy.py --remove (AC3)   Mid, attempt 3, PASS — routed Mid: ORDINARY_IMPLEMENTATION; commit a00ed16; `.harness/tasks/M13-T2.md`; verifier 12 OK, red 6/7 removal tests on the T1 script, source test caught `--force` and `-f` mutations (`.harness/evidence/M13-T2-verifier.log`)
- T3 — skills/tidy/SKILL.md (AC4)   Cheap, attempt 1, PASS; commit 4ea0ba8; `.harness/tasks/M13-T3.md`; verifier 13 OK, red: skill-text test errors without SKILL.md, skill's output-line wording matches tidy.py (`.harness/evidence/M13-T3-verifier.log`)
- M13-AC1: ListingTests.test_ac1_listing
- M13-AC2: test_ac2_changes_nothing, test_ac2_missing_folder_listed_and_not_pruned, test_ac2_run_from_linked_worktree_keeps_it, test_ac2_no_linked_worktrees
- M13-AC3: RemovalTests (7 tests)
- M13-AC4: TestSkillText.test_skill_lists_asks_per_copy_and_removes_only_yeses
- M13-AC5: whole suite left to the reviewer

### Validation
- PASS `python3 .harness-dev/test-tidy.py` (13 OK, M13-T3-verifier.log)
- Milestone validation for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
- Cycle 1: PASS — tier Mid, model sonnet, reason ORDINARY_IMPLEMENTATION, diff 0f6e2a7..0bdbbb1. Per-criterion: M13-AC1..AC5 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL. Full suite (32 files) exit 0: `.harness/evidence/M13-review.log`.

### Review Cycles
0

### Decisions
- Planning: "main's history" (FR31(a)) is judged against the main checkout's current `HEAD` (the first `git worktree list` entry), the same base `scripts/start-features.py` and `scripts/combine-features.py` use for "main"; owner may revert.
- Planning: the owner's per-worktree yes is collected by the skill and passed to `scripts/tidy.py --remove`, so the script never prompts and the yes rule is enforced by the skill text (M13-AC4) while the removable rule is re-checked by the script (M13-AC3).
- T3: `skills/tidy/SKILL.md` already carries the owner-only frontmatter description and opening line, following the combine-features convention; the assertions for them remain M14-AC1's work.

### Follow-ups
- When several hold-back reasons apply, the listing reports only the first found (folder missing, running-from, locked, not in main, loop, uncommitted, untracked).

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
