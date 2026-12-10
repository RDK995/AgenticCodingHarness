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

## M15 — A milestone run inside a feature worktree or on a combined branch commits to that branch, and one opened in a feature worktree on the wrong branch stops and says so

Status: REVIEW

### Outcome
A new script, `scripts/milestone-branch.py <milestone-id> <slug>`, decides the branch at the open of a milestone's first phase and is what `agents/orchestrator.md` step 1 of "Git discipline in the target repository" runs instead of an unconditional `git checkout -b m<n>-<slug>`. In a feature worktree (a linked worktree whose parent directory is the main checkout's `<main>.features`, the same test `project_label()` in `scripts/implement-loop.py` uses) on `feature/<name>`, or on a `combine/<...>` branch, it creates nothing and names the current branch, so the milestone's Baseline is `<sha> on feature/<name>` (or `combine/<...>`) and every task commit lands there. In a feature worktree not on `feature/<name>` (another branch or detached `HEAD`) it changes nothing and prints one plain sentence: the branch it is on, how many commits `feature/<name>` is behind (or that they have diverged), and that `/harness:combine-features` can catch it up; the orchestrator then writes no Baseline, creates no branch, makes no commit and hands that sentence back, and the implement skill passes it to the owner and stops. Everywhere else it creates and switches to `m<n>-<slug>` exactly as today. `agents/orchestrator.md` must stay within its 720-line cap (it is at 720), so the step is rewritten rather than extended. Continuations and fix cycles, and the never push, merge, rebase, delete or rewrite rules, are unchanged. Operational-complexity signals: none (one new script, two instruction files; no lifecycle or concurrency change).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M15-AC1: Branch kept: in a git fixture with a main checkout and a feature worktree at `<main>.features/<name>` on `feature/<name>`, `python3 scripts/milestone-branch.py M1 demo` run in the worktree exits 0, names `feature/<name>`, and creates no branch; after a commit there, `feature/<name>` points at that commit and no `m*` branch exists. Run in the main checkout on a `combine/a+b` branch, it likewise exits 0, names `combine/a+b`, and creates no branch. Run in the main checkout on `main`, and in a linked worktree outside `<main>.features`, it creates and switches to `m1-demo` as today. Tests in `.harness-dev/test-milestone-branch.py` (FR36, FR37, FR39, AC14).
- [ ] M15-AC2: Wrong branch stops: in the same fixture, with the feature worktree on another branch that is 2 commits ahead of `feature/<name>`, then on a branch diverged from it, then in detached `HEAD`, `python3 scripts/milestone-branch.py M1 demo` exits non-zero and prints one sentence naming the branch it is on (or detached `HEAD`), `2 behind` or that they have diverged, and `/harness:combine-features`; `git for-each-ref refs/heads`, `git worktree list --porcelain`, the worktree's `HEAD` and its `git status --porcelain` are unchanged by the run. Tests in `.harness-dev/test-milestone-branch.py` (FR38, AC15).
- [ ] M15-AC3: Orchestrator text: `agents/orchestrator.md` says a first phase runs `scripts/milestone-branch.py` before any task; that in a feature worktree on `feature/<name>` or on a `combine/<...>` branch no `m<n>-<slug>` branch is created and Baseline is recorded `<sha> on` that branch; that on the script's stop it writes no Baseline, creates no branch, makes no commit and hands back the script's sentence; and that elsewhere it creates `m<n>-<slug>`. It keeps "A milestone gets one branch" and the never push, merge, rebase, delete, rewrite-history rules, stays within 720 lines, and `.harness-dev/test-orchestrator-inventory.py`, `.harness-dev/test-commit-discipline.py` and `.harness-dev/test-combine-features.py TestOwnerOnlyText` pass. Text assertions in `.harness-dev/test-milestone-branch.py` (FR36, FR37, FR38, FR39, AC14, AC15, AC17).
- [ ] M15-AC4: Implement skill text: `skills/implement/SKILL.md` "Closing the milestone branch" says that in a feature worktree the milestone's commits are on `feature/<name>`, on a combined branch they are on `combine/<...>`, and no `m<n>-<slug>` branch is made there, while elsewhere the milestone keeps its own `m<n>-<slug>` branch; and the skill says that when a first phase stops because a feature worktree is not on `feature/<name>`, it reports that sentence to the owner and stops. Text assertions in `.harness-dev/test-milestone-branch.py` (FR36, FR37, FR38, FR39, AC14, AC15, AC17).
- [ ] M15-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the `.harness/guard-tests.md` entries covering `agents/orchestrator.md` (AC17).

### Baseline
e83d722a16d2ff159a162ed32432d7db0b5f3597 on m15-feature-branch-commits

### Evidence
- T1 — scripts/milestone-branch.py and git-fixture tests (AC1, AC2)   Mid (ORDINARY_IMPLEMENTATION: new script with git edge cases), attempt 3, PASS; commit 1149db2; `.harness/tasks/M15-T1.md`; verifier 11 OK, stop path runs read-only git only (`.harness/evidence/M15-T1-verifier.log`)
- T2 — orchestrator first-phase step, implement skill `STOPPED` and closing text, text assertions (AC3, AC4)   Mid (ORDINARY_IMPLEMENTATION: rewrite under the 720-line guard cap), attempt 3, PASS; commit dbaf048; `.harness/tasks/M15-T2.md`; verifier 21/3/6/4 OK, orchestrator.md 720 lines, diff confined to "Git discipline" section (`.harness/evidence/M15-T2-verifier.log`)
- M15-AC1: TestBranchChoice test_feature_branch_kept, test_combine_branch_kept, test_main_checkout_creates_branch, test_non_feature_worktree_creates_branch (no-`m*` check uses `m[0-9]*`, since `main` matches `m*`)
- M15-AC2: TestBranchChoice test_ahead_branch_stops (`2 behind`), test_diverged_branch_stops, test_detached_head_stops; refs, worktree list, HEAD and status snapshots unchanged
- M15-AC3: TestOrchestratorText (5 tests); test-orchestrator-inventory 3 OK, test-commit-discipline 6 OK, test-combine-features TestOwnerOnlyText 4 OK
- M15-AC4: TestImplementSkillText (4 tests)
- M15-AC5: whole suite left to the reviewer

### Validation
- PASS `python3 .harness-dev/test-milestone-branch.py` (11 OK, M15-T1-verifier.log)
- PASS `python3 .harness-dev/test-milestone-branch.py && python3 .harness-dev/test-orchestrator-inventory.py && python3 .harness-dev/test-commit-discipline.py && python3 .harness-dev/test-combine-features.py TestOwnerOnlyText` (21/3/6/4 OK, M15-T2-verifier.log)
- Milestone validation for the reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`

### Review
Cycle 1 — Mid (sonnet), report `.harness/reviews/M15-cycle1.md` (log `.harness/evidence/M15-review.log`) — CHANGES REQUIRED, Scope SUBSTANTIVE: AC1-AC4 PASS, AC5 FAIL; F1 BLOCKER (`.harness-dev/test-combine-features.py` `TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features` fails: `skills/implement/SKILL.md` and `agents/orchestrator.md` now contain `feature/`); F2 OPTIONAL (stop sentence for a missing `feature/<name>` says `/harness:combine-features` can catch it up).
Pre-correction: feea574ae7c2d22daaa426509ca06c79a2b70f83
Corrections (cycle 1, in progress — CONTINUE): F2 → M15-C2 (packet `.harness/tasks/M15-C2.md`), Cheap (haiku, BOUNDED_LOW_RISK: exact sentence in packet) attempt 1 PASS, verifier `.harness/evidence/M15-C2-verifier.log` (`python3 .harness-dev/test-milestone-branch.py` exit 0, 21 OK; red reproduced against HEAD script; existing `test_missing_feature_branch_stops` strengthened in place, no assertion removed) — 336287b. F1 → M15-C1 (packet `.harness/tasks/M15-C1.md`), Cheap (haiku, BOUNDED_LOW_RISK) attempt 1 worker PASS (red 118 run/2 fail, green 118 OK); verifier was still running at handoff, so the change to `.harness-dev/test-combine-features.py` is uncommitted and NOT accepted. Continuation 1: diff read and matches the packet's suggested shape exactly (MAY_NAME_FEATURE_BRANCH exempts only the two files from `feature/`; `.features/` still checked in all seven); a second verifier dispatch also did not report before handoff, and its test run (pid 8021, `python3 .harness-dev/test-combine-features.py`) was stopped by the orchestrator so no attempt overlaps. `.harness/evidence/M15-C1-verifier.log` is from an interrupted run — not evidence. The next continuation must re-verify (verifier) before committing. Added `TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features` to `.harness/guard-tests.md`.
Continuation 2: diff unchanged and re-read; verifier dispatched early with its own log `.harness/evidence/M15-C1-verifier-final.log` (the older `.harness/evidence/M15-C1-verifier.log` is not evidence). At handoff that log showed the focused run `python3 .harness-dev/test-combine-features.py TestNoFeatureProject -v` Ran 3 OK, EXIT 0; the whole-file run (pid 28187, started 20:08:33) was still running and appends its `Ran N`/`EXIT` lines to the same log. It was left running (not stopped) so this run is not lost a third time; it writes only that log. C1 still NOT accepted and NOT committed.
Continuation 3: one fresh verifier dispatched with a single foreground whole-file run teeing to `.harness/evidence/M15-C1-verifier-wholefile.log` (pid 46404, started 20:13:40); at handoff it had passed ~98 of 118 tests with no failure marks and was still running, verifier not yet reported. C1 still NOT accepted and NOT committed. Next continuation: wait for pid 46404 to exit, then read `Ran N`/`OK`/`EXIT=` at the end of that log (not the older logs), and if Ran 118 OK / EXIT=0 with the verifier's report confirming it, accept C1.
Remaining: read the whole-file result from `.harness/evidence/M15-C1-verifier-wholefile.log` (wait for pid 46404 to exit first); if Ran 118 OK / EXIT 0, accept and commit C1; add C1/C2 task entries; record correction_files (`.harness-dev/test-combine-features.py`, `.harness-dev/test-milestone-branch.py`, `scripts/milestone-branch.py`), files_not_named_by_a_finding (`.harness-dev/test-milestone-branch.py` and `scripts/milestone-branch.py` were not named by F1 but are named by F2 — confirm against the report), Failed last cycle `.harness-dev/test-combine-features.py::TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features`; set Review Cycles to 1 in both files; check-state.py.

### Review Cycles
0

### Decisions
- T2: the orchestrator's stop is a new return value, `STOPPED` (not `BLOCKED`, which writes an escalation contract into `.harness/`); the implement skill reports its sentence to the owner and stops with the milestone unchanged; owner may revert.
- Planning: the branch choice is made by a new script, `scripts/milestone-branch.py`, rather than by orchestrator prose alone, so AC14 and AC15's git fixtures exercise real behaviour without running a model, and so the orchestrator step fits its 720-line cap; owner may revert.
- Planning: the stop (FR38) leaves `.harness/` unwritten as well as git untouched; the step session reports it through the existing `HUMAN — <sentence>` result line, so `RESULT_INSTRUCTION` in `scripts/implement-loop.py` needs no change; owner may revert.

### Follow-ups
- `agents/orchestrator.md` "Git discipline" lead sentence is one line past 80 columns; cosmetic.
- `scripts/milestone-branch.py`: when `feature/<name>` does not exist, its sentence still says `/harness:combine-features` can catch it up, which it cannot; outside the criteria.

## M16 — /harness:combine-features lists a feature left behind on another branch and, on the owner's yes, fast-forwards it and carries on

Status: TODO

### Outcome
`scripts/combine-features.py` with no names also lists a worktree at `<main>.features/<name>` for which a `feature/<name>` branch exists but is not checked out there, marked with the branch it is on (or detached `HEAD`) and how far `feature/<name>` is behind it, e.g. `on m223b-numbers-swipe, feature/squad-fixed-names 18 behind`, or that they have diverged; listing still changes nothing. Naming such a feature stops before anything is created: without the owner's yes, or when the branches have diverged, the worktree has uncommitted changes outside `.harness/loop/`, or its loop is running, it refuses with exit 1 and one plain `refused:` sentence naming the feature and the reason, moving nothing. With the owner's yes, passed as a new `--catch-up` flag (separate from `--yes`, which stays the unfinished-milestones consent), it fast-forwards `feature/<name>` to the worktree's `HEAD`, switches the worktree back onto it, keeps the branch it was on, and continues with the normal pre-checks and combine. This is the one exception to FR16's never-move rule. `skills/combine-features/SKILL.md` shows the marker, asks the owner, reruns with `--catch-up` only on an explicit yes, and states the exception; `README.md` describes both the M15 branch rule and the catch-up. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M16-AC1: Listing: in a git fixture with one feature worktree on `feature/<name>`, one at `<main>.features/<other>` on a milestone branch 3 commits ahead of `feature/<other>`, one diverged from its feature branch and one in detached `HEAD`, `python3 scripts/combine-features.py` with no names prints the existing line for the first unchanged, and one line each for the others marked `on <branch>, feature/<other> 3 behind`, diverged, or detached `HEAD`; refs, `git worktree list --porcelain` and every worktree's `HEAD` are unchanged. Test in `.harness-dev/test-combine-features.py` (FR40, AC16).
- [ ] M16-AC2: No yes, no move: naming the left-behind feature with another ready feature and without `--catch-up` exits 1 with one `refused:` sentence naming the feature, the branch it is on, and that it can be caught up; no `combine/` branch or archive folder is created, `feature/<other>` and the worktree's branch and `HEAD` are unchanged. With `--catch-up`, the same is true, each with a reason naming the condition, when the branches have diverged, when the worktree has an uncommitted change outside `.harness/loop/`, and when its loop is running (faked as the existing tests do). Tests in `.harness-dev/test-combine-features.py` (FR41, FR42, AC16).
- [ ] M16-AC3: Catch-up on yes: with `--catch-up`, `feature/<other>` is fast-forwarded to the worktree's `HEAD`, the worktree is checked out on `feature/<other>`, the milestone branch still exists at the same commit, and the combine then runs its normal pre-checks and completes, creating the combined branch with both features merged. Test in `.harness-dev/test-combine-features.py` (FR41, FR42, AC16).
- [ ] M16-AC4: Skill and README text: `skills/combine-features/SKILL.md` says the no-name listing marks a feature not on its branch, that on that refusal it explains in plain words and asks the owner whether to catch the branch up, reruns with `--catch-up` only on an explicit yes, and that this fast-forward is the one exception to never moving a feature branch, while its never-list stays one sentence (`TestRerunText` passes); `README.md` says milestones in a feature worktree or on a combined branch commit to that branch, a feature worktree on the wrong branch stops the build, and `/harness:combine-features` can catch it up on the owner's yes. Text assertions in `.harness-dev/test-combine-features.py` (FR40, FR41, FR42, FR43, AC17).
- [ ] M16-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC16, AC17).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: the owner's catch-up yes is a new `--catch-up` flag on `scripts/combine-features.py`, separate from `--yes`, so agreeing to combine unfinished milestones never also moves a branch; owner may revert.
- Planning: FR43 is owned here; the orchestrator and implement-skill text it requires is written and asserted in M15 (M15-AC3, M15-AC4), and this milestone adds the combine skill and README text.

### Follow-ups
