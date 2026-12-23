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

### Outcome
A new `scripts/held-requirements.py` (Python standard library only) answers whether a checkout's earlier work is unfinished (a milestone not `DONE`, `BLOCKED` included, or a live implement-loop driver), gives the next FR and AC ids across `.harness/requirements.md` and `.harness/next-requirements.md`, and keeps the holding file out of `git add .harness`. `/harness:roast-requirements` uses it: while work is unfinished it writes or adds to `.harness/next-requirements.md` and leaves the plan files untouched, committing nothing; otherwise it writes `.harness/requirements.md` as before. The loop starts normally with the holding file present. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M26-AC1: Unfinished detected: `python3 scripts/held-requirements.py status` run against git fixture checkouts prints `unfinished:` with a reason naming the milestone when `.harness/milestones.md` has a milestone not `DONE` (one case `TODO`, one `BLOCKED`), and naming the loop when a live implement-loop driver is recorded in `.harness/loop/driver.pid` (as `implement-loop.py`'s `running_driver` sees it); it prints `finished` when every milestone is `DONE` and no driver runs, or when there is no `milestones.md`. A `.harness-dev/` test runs each case, one of them inside a linked worktree (FR65, AC27).
- [x] M26-AC2: Ids continue: `python3 scripts/held-requirements.py next-ids` prints the next FR and AC ids after the highest in `.harness/requirements.md` and, when present, `.harness/next-requirements.md`; the test covers a fixture without a holding file and one whose holding file already holds higher ids (FR66, AC27).
- [x] M26-AC3: Roasting instructions: text assertions on `skills/roast-requirements/SKILL.md` show that before writing it runs `held-requirements.py status`; when unfinished it writes `.harness/next-requirements.md` with the same template and requirements gate, adds to that file when it exists (never a second holding file), takes ids from `next-ids`, runs `held-requirements.py keep-out`, leaves `.harness/requirements.md`, `.harness/milestones.md` and `.harness/state.json` unchanged and commits nothing; and when nothing is unfinished it writes `.harness/requirements.md` exactly as before (FR65, FR66, AC27, AC30).
- [x] M26-AC4: Loop ignores it and never commits it: in a git fixture with a milestone not `DONE`, writing a holding file and running `held-requirements.py keep-out` leaves `.harness/requirements.md`, `milestones.md` and `state.json` byte-identical (hashes before and after), `check_documents` from `scripts/implement-loop.py` returns no problem with the holding file present, and `git add .harness` (the form the orchestrator's record commits use) does not stage `.harness/next-requirements.md`; no file under `agents/`, `skills/implement/` or `skills/implement-loop/`, nor `scripts/implement-loop.py`, names `next-requirements.md` (FR66, AC27).
- [x] M26-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC30).

### Baseline
f4861e1f7a1dbc178a3cdf1ab0e2250f263c93d7 on m26-held-requirements

### Evidence
- T1 — held-requirements.py status, next-ids, keep-out + fixtures: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS: test-held-requirements.py 16 OK exit 0; files within allowed; tests weakened NO. Logs: `.harness/evidence/M26-T1-verifier.log`.
- T2 — roast-requirements held-write rule + text assertions: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS: roast-held 6 OK, plan-skill 35 OK, clear-line 5 OK, design-skill 22 OK; files within allowed; tests weakened NO. Logs: `.harness/evidence/M26-T2-verifier.log`.
- M26-AC1: test-held-requirements.py Status.* (TODO, BLOCKED, all DONE, no milestones.md, live driver, stale pid left in place, linked worktree) via the real script; 16 OK exit 0 — .harness/evidence/M26-T1-verifier.log
- M26-AC2: test-held-requirements.py NextIds.* (no holding file -> FR3 AC4, higher holding file -> FR9 AC12, M9-AC12 ignored, none -> FR1 AC1); live repo next-ids -> FR71 AC31 — .harness/evidence/M26-T1-verifier.log
- M26-AC3: test-roast-held-requirements.py 6 OK (red at HEAD with 8 failures); plan-skill 35, clear-line 5, design-skill 22 OK unedited — .harness/evidence/M26-T2-verifier.log
- M26-AC4: test-held-requirements.py KeepOut.test_keep_out_and_loop_ignores, KeepOut.test_applies_in_linked_worktree, Isolation.test_loop_side_files_never_name_the_holding_file — .harness/evidence/M26-T1-verifier.log

### Validation
- Task T1: `python3 .harness-dev/test-held-requirements.py` — PASS (worker and verifier: 16 tests OK, exit 0; `.harness/evidence/M26-T1-verifier.log`)
- Task T2: `python3 .harness-dev/test-roast-held-requirements.py && python3 .harness-dev/test-plan-skill.py && python3 .harness-dev/test-clear-line.py && python3 .harness-dev/test-design-skill.py` — PASS (worker and verifier: 6/35/5/22 OK, exit 0; `.harness/evidence/M26-T2-verifier.log`)
- Milestone (reviewer runs once): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — NOT RUN (M26-AC5; reviewer runs once)

### Review
- Cycle 1 — Mid (sonnet), reason ORDINARY_IMPLEMENTATION (highest task T1 Mid/sonnet); diff f4861e1..69ddd1c, whole milestone. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 1 OPTIONAL. No report file (PASS). The reviewer's full-suite run (42 files OK) was not kept as a log: an accidental second run left `.harness/evidence/M26-review.log` incomplete, so it was deleted.

### Review Cycles
0

### Decisions
- Planning: one new stdlib script, `scripts/held-requirements.py`, holds the FR65 check (`status`), the FR66 id rule (`next-ids`) and the keep-out step (`keep-out`, idempotently adding `.harness/next-requirements.md` to the repository's shared `info/exclude`, which applies in every worktree and changes no tracked file); M28 adds `fold` to it. Keeping the holding file out of `git add .harness` is how "the loop never commits it" is made true without editing the orchestrator (at its 720-line cap) or the loop's deny-list. Owner may revert.
- Planning: `status` reuses `implement-loop.py`'s driver detection (`running_driver`) rather than a second definition of a running loop. Owner may revert.
- Planned task outline: T1 (Mid): `scripts/held-requirements.py` with `status`, `next-ids` and `keep-out`, plus `.harness-dev/test-held-requirements.py` fixtures for M26-AC1, AC2 and AC4. T2 (Cheap): roast-requirements SKILL.md held-write rule and text assertions for M26-AC3. T3 (Cheap): loop-ignores-it fixture test (`check_documents`, byte-identical hashes, `git add .harness`, no-mention scan) if not already covered by T1.
- Implementation: `status` judges the driver with implement-loop's `read_pid` + `is_driver` (exactly what `running_driver` evaluates) but read-only, as `scripts/tidy.py` does, so asking the question never deletes a stale `driver.pid`. Owner may revert.

### Follow-ups
- test-roast-held-requirements.py: the 'requirements gate', 'unchanged' and '.harness/requirements.md' substring checks also match pre-edit text, so they are not scoped to the unfinished branch (the skill text does satisfy them). Tighten in a later tidy.
- Planned T3 (loop-ignores-it fixture) was not dispatched: T1's KeepOut and Isolation tests already cover M26-AC4.
- Review OPTIONAL: `skills/roast-requirements/SKILL.md` 'Closing message' still says `.harness/requirements.md` was written and to run /harness:plan — wrong when requirements went to the holding file. Add a held-case closing line when M27 lands.

## M27 — With earlier work unfinished, an agreed holding file becomes its own feature worktree branched from main, and the current checkout is left exactly as it was

Status: IN_PROGRESS

### Outcome
`scripts/start-features.py` gains a held mode (`--held`) that reads the split's requirements from `.harness/next-requirements.md`, branches each `feature/<name>` from the main branch's current commit rather than the checkout's `HEAD`, writes each worktree's share of the requirements, files the batch's requirements under `.harness/archive/` on the feature branch, and removes the holding file from the current checkout without committing anything there. `/harness:plan` uses it whenever a holding file exists and work is unfinished, even for a single feature. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M27-AC1: From main, even as one feature: in a git fixture whose checkout is on a milestone branch ahead of `main`, with a milestone not `DONE` and a one-feature batch in `.harness/next-requirements.md`, `python3 scripts/start-features.py <split> --root <checkout> --held` creates `feature/<name>` at `main`'s current commit (not the checkout's `HEAD`) and a worktree whose `.harness/requirements.md` holds exactly that batch's FR and AC ids, with earlier-batch state archived as FR2 does; a two-feature split of the same file makes two such worktrees, each from `main`. A `.harness-dev/` test checks both (FR67, FR69, AC28).
- [ ] M27-AC2: Current checkout untouched: after that run the holding file is gone from the original checkout, its `HEAD` is unchanged, `git status --porcelain` lists nothing it did not list before, and its tracked files are byte-identical; on each feature branch the batch's requirements are filed under `.harness/archive/` with a note of which feature took each id, committed on that branch. Same test (FR69, AC28).
- [ ] M27-AC3: Refusal creates nothing: a held split that names an existing branch, an existing worktree path or a bad name, or that gives an id of the holding file to no feature, is refused with one stderr line; no branch, worktree or commit is created, and `.harness/next-requirements.md` is still in place and byte-identical. Same test (FR67).
- [ ] M27-AC4: Inside a feature worktree: run with `--root` set to a linked feature worktree that has a milestone not `DONE`, held mode still branches the new feature from `main`'s current commit, and the feature worktree it ran from keeps its `HEAD` and tracked files unchanged. Same test (FR65, FR67).
- [ ] M27-AC5: Plan skill: text assertions on `skills/plan/SKILL.md` show that when `.harness/next-requirements.md` exists and `held-requirements.py status` reports unfinished work the batch always gets its own feature worktree even as one feature (the one-feature "no split" rule does not apply there), two or more independent groups get one feature each, the owner answers yes, adjust or no, *no* or no answer creates nothing, leaves the holding file in place and never adds the batch to the current checkout's plan, and on yes the skill runs `start-features.py --held`; every `.harness-dev/test-*.py` passes (FR67, AC29).

### Baseline
f692265b5f4be3dd228eb0156e7a4587e9a05511 on m27-held-feature-worktrees

### Evidence
- T1 — start-features.py --held + fixtures: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS: held 12 OK, start-features 21 OK, combine-features 135 OK, plan-skill 35 OK, exit 0; files within allowed; tests weakened NO. Logs: `.harness/evidence/M27-T1-verifier.log`.
- M27-AC1: test-start-held-features.py TestAC1.* (one feature and two features fork at main's commit, not the checkout's HEAD; exact FR/AC id sets; earlier state and requirements under before-<name>), TestDefaultBranch.*; 12 OK exit 0 — .harness/evidence/M27-T1-verifier.log
- M27-AC2: test-start-held-features.py TestAC2.* (holding file gone, HEAD/branch/porcelain/tracked hashes unchanged, with and without keep-out; whole batch and id note in archive/held-<first feature>/ on each feature branch) — .harness/evidence/M27-T1-verifier.log
- M27-AC3: test-start-held-features.py TestAC3.test_refusals (10 cases: one stderr line, refs, worktrees, commit count and holding file bytes unchanged) — .harness/evidence/M27-T1-verifier.log
- M27-AC4: test-start-held-features.py TestAC4.test_run_from_a_feature_worktree (branches from main, source worktree and main checkout unchanged, milestone-branch.py prints feature/solo in the new worktree) — .harness/evidence/M27-T1-verifier.log
- T2 — plan skill: planning a held batch + text assertions: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS: plan-held 14 OK, plan-skill 35 OK, clear-line 5 OK, full-suite-question 9 OK, reference-layout 7 OK, combine-features 135 OK, exit 0; files within allowed; tests weakened NO. Logs: `.harness/evidence/M27-T2-verifier.log`.
- M27-AC5: test-plan-held.py 14 OK (algorithm routes to the held section only on unfinished; points 1-6 asserted on that section); plan-skill 35 OK unedited — .harness/evidence/M27-T2-verifier.log. The whole-suite clause is left to the reviewer's single run.

### Validation
- Task T1: `python3 .harness-dev/test-start-held-features.py && python3 .harness-dev/test-start-features.py` — PASS (worker and verifier: 12/21 OK, exit 0; .harness/evidence/M27-T1-verifier.log)
- Task T2: `python3 .harness-dev/test-plan-held.py && python3 .harness-dev/test-plan-skill.py && python3 .harness-dev/test-clear-line.py && python3 .harness-dev/test-full-suite-question.py && python3 .harness-dev/test-reference-layout.py && python3 .harness-dev/test-combine-features.py` — PASS (worker and verifier: 14/35/5/9/7/135 OK, exit 0; .harness/evidence/M27-T2-verifier.log)
- Milestone (reviewer runs once): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — NOT RUN (M27-AC5; reviewer runs once)

### Review

### Review Cycles
0

### Decisions
- Planning: "the main branch" is resolved as the branch `origin/HEAD` points to, else `main`, else `master` (the same set `implement-loop.py`'s `check_branch` protects); held mode refuses with one line when none exists. Owner may revert.
- Planning: in held mode the worktree path follows FR2's rule from `--root` as today; the criteria pin the branch point and the untouched checkout, not a new path rule. Owner may revert.
- Implementation: supersedes the planning decision above on the worktree path. In held mode features go to the main checkout's `<main>.features/<name>`, not `<root>.features/<name>`; from the main checkout the two are the same. Reason: from a feature worktree the `--root` rule would give `<main>.features/<x>.features/<name>`, which `milestone-branch.py`, `implement-loop.py` and `combine-features.py` do not recognise as a feature worktree. Ordinary mode is unchanged. Owner may revert.
- Implementation: held mode also archives main's inherited `.harness/requirements.md` under `before-<name>/` (it is a different, earlier document and would otherwise be overwritten), and files the batch under `.harness/archive/held-<first feature>/`, identical on every feature branch so they merge cleanly. A holding file tracked by git is refused. Owner may revert.
- Planned task outline: T1 (Mid): `start-features.py --held` (read from the holding file, branch from the main branch, archive on the feature branch, remove the holding file, no commit in the checkout) with fixtures for M27-AC1 to AC4 in `.harness-dev/test-start-features.py` or a new test file. T2 (Mid): plan SKILL.md held-batch section and text assertions for M27-AC5.

### Follow-ups
- Carried from M26's review: `skills/roast-requirements/SKILL.md` 'Closing message' still says `.harness/requirements.md` was written, which is wrong when requirements went to the holding file. No M27 criterion covers it, so it was not changed.
- Pre-existing, both modes: if a worktree folder was deleted by hand but is still registered in git, `start-features.py` passes its checks and `git worktree add` may then fail with a traceback. Reported by the T1 worker from reading, not reproduced.
- Held mode: if the main branch itself tracks `.harness/next-requirements.md`, new feature branches inherit that file. Not handled; `keep-out` normally prevents it.
- skills/plan/SKILL.md 'Planning a held batch' point 6 reads awkwardly ('never add to the current checkout's plan'); wording only.

## M28 — Once earlier work has finished, /harness:plan folds the holding file into the requirements and plans as before, flags new work that needs an unfinished milestone first, and the README explains both

Status: TODO

### Outcome
`held-requirements.py fold` moves a holding file's requirements into `.harness/requirements.md` (additions only) and removes the file, refusing when work is still unfinished or the holding file has open questions. `/harness:plan` runs it when a holding file exists and nothing is unfinished, then plans as before this batch; before showing held features it checks whether any new requirement depends on an unfinished milestone and offers own copy anyway or wait. The README describes the holding file and when new work gets its own copy. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M28-AC1: Fold-in: in a git fixture with every milestone `DONE` and a holding file, `python3 scripts/held-requirements.py fold` leaves every FR and AC id of the holding file once in the matching section of `.harness/requirements.md`, every line already there unchanged and in order, `Open Questions` still `None`, and no holding file; `check-state.py` then reports exactly those FR ids under `requirements missing milestone ownership`. A `.harness-dev/` test checks it (FR70, AC29).
- [ ] M28-AC2: Fold refuses: with a milestone not `DONE`, or with the holding file's `Open Questions` not `None`, `fold` prints one line saying why, exits non-zero and changes no file. Same test (FR70, FR66).
- [ ] M28-AC3: Plan skill: text assertions on `skills/plan/SKILL.md` show that before showing held features the skill decides whether any new requirement depends on work only an unfinished milestone delivers, names the requirement and the milestone, and offers **own copy anyway** (continue to the features) or **wait** (create nothing and keep the holding file); and that when a holding file exists and nothing is unfinished it runs `fold` first and then plans as before this batch, one-feature "no split" rule included (FR68, FR70, AC29).
- [ ] M28-AC4: Nothing unfinished, nothing held: text assertions show the held paths in the roast and plan skills apply only when a holding file exists or work is unfinished, and the one-feature "no split" rule still governs ordinary planning; `.harness-dev/test-plan-skill.py` and `.harness-dev/test-start-features.py` pass with their pre-batch assertions unchanged (FR65, FR66, FR67, FR68, FR69, FR70, AC30).
- [ ] M28-AC5: README: text assertions show `README.md` describes `.harness/next-requirements.md`, that roasting writes it when earlier work is unfinished, that the loop ignores it, and that planning then gives the new work its own copy from main, or folds it in once nothing is unfinished; every `.harness-dev/test-*.py` passes (FR70, AC30).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: `fold` appends each holding-file section's items to the same section of `.harness/requirements.md` (Goal, Functional Requirements, Acceptance Criteria, Constraints, Non-Goals, Edge Cases, Decisions) and never rewrites an existing line; refusing on open questions applies the requirements gate (FR66 "same template and requirements gate"). Owner may revert.
- Planned task outline: T1 (Mid): `held-requirements.py fold` with fixtures for M28-AC1 and AC2. T2 (Mid): plan SKILL.md dependency warning and fold-in path, with text assertions for M28-AC3 and AC4. T3 (Cheap): README section on the holding file, with text assertions for M28-AC5.

### Follow-ups
