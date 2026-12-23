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

### Outcome
`held-requirements.py fold` moves a holding file's requirements into `.harness/requirements.md` (additions only) and removes the file, refusing when work is still unfinished or the holding file has open questions. `/harness:plan` runs it when a holding file exists and nothing is unfinished, then plans as before this batch; before showing held features it checks whether any new requirement depends on an unfinished milestone and offers own copy anyway or wait. The README describes the holding file and when new work gets its own copy. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M28-AC1: Fold-in: in a git fixture with every milestone `DONE` and a holding file, `python3 scripts/held-requirements.py fold` leaves every FR and AC id of the holding file once in the matching section of `.harness/requirements.md`, every line already there unchanged and in order, `Open Questions` still `None`, and no holding file; `check-state.py` then reports exactly those FR ids under `requirements missing milestone ownership`. A `.harness-dev/` test checks it (FR70, AC29).
- [x] M28-AC2: Fold refuses: with a milestone not `DONE`, or with the holding file's `Open Questions` not `None`, `fold` prints one line saying why, exits non-zero and changes no file. Same test (FR70, FR66).
- [x] M28-AC3: Plan skill: text assertions on `skills/plan/SKILL.md` show that before showing held features the skill decides whether any new requirement depends on work only an unfinished milestone delivers, names the requirement and the milestone, and offers **own copy anyway** (continue to the features) or **wait** (create nothing and keep the holding file); and that when a holding file exists and nothing is unfinished it runs `fold` first and then plans as before this batch, one-feature "no split" rule included (FR68, FR70, AC29).
- [x] M28-AC4: Nothing unfinished, nothing held: text assertions show the held paths in the roast and plan skills apply only when a holding file exists or work is unfinished, and the one-feature "no split" rule still governs ordinary planning; `.harness-dev/test-plan-skill.py` and `.harness-dev/test-start-features.py` pass with their pre-batch assertions unchanged (FR65, FR66, FR67, FR68, FR69, FR70, AC30).
- [x] M28-AC5: README: text assertions show `README.md` describes `.harness/next-requirements.md`, that roasting writes it when earlier work is unfinished, that the loop ignores it, and that planning then gives the new work its own copy from main, or folds it in once nothing is unfinished; every `.harness-dev/test-*.py` passes (FR70, AC30).

### Baseline
6192e99e36659bb256bc61f9d49fd3c6c18dc221 on m28-fold-held-requirements

### Evidence
- T1 held-requirements.py fold + fixtures: Mid (sonnet), passed first time; PASS: fold-held 18 OK, held-requirements 17 OK, plan-held 14 OK, roast-held 6 OK, start-held-features 12 OK, exit 0; files within allowed; tests weakened NO — .harness/evidence/M28-T1-verifier.log
- T2 plan skill: fold-in path and dependency check + text assertions: Cheap (haiku), passed first time; PASS: plan-fold 20 OK, plan-held 14 OK, plan-skill 35 OK, start-features 21 OK, roast-held 6 OK, clear-line 5 OK, full-suite-question 9 OK, reference-layout 7 OK, combine-features 135 OK, exit 0; files within allowed; tests weakened NO — .harness/evidence/M28-T2-verifier.log
- T3 README section on the holding file + text assertions: Cheap (haiku), passed first time; PASS: readme-held 10 OK, reference-layout 7 OK, combine-features 135 OK, other README-reading tests OK, exit 0; files within allowed; tests weakened NO — .harness/evidence/M28-T3-verifier.log

### Validation
- `python3 .harness-dev/test-fold-held.py && python3 .harness-dev/test-held-requirements.py` — task T1: PASS (verifier: 18/17 OK, exit 0; .harness/evidence/M28-T1-verifier.log)
- `python3 .harness-dev/test-plan-fold.py && python3 .harness-dev/test-plan-held.py && python3 .harness-dev/test-plan-skill.py && python3 .harness-dev/test-start-features.py && python3 .harness-dev/test-roast-held-requirements.py && python3 .harness-dev/test-clear-line.py && python3 .harness-dev/test-full-suite-question.py && python3 .harness-dev/test-reference-layout.py` — task T2: PASS (verifier: 20/14/35/21/6/5/9/7 OK, exit 0; .harness/evidence/M28-T2-verifier.log)
- `python3 .harness-dev/test-readme-held.py && python3 .harness-dev/test-reference-layout.py && python3 .harness-dev/test-combine-features.py` — task T3: PASS (verifier: 10/7/135 OK, exit 0; .harness/evidence/M28-T3-verifier.log)
- `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — milestone (reviewer runs once): PASS (reviewer, once, at 01ace2f: 47 files OK, 1 test skipped in test-state-cli.py, exit 0; .harness/evidence/M28-review.log)

### Review
- Cycle 1 — Mid (sonnet), reason ORDINARY_IMPLEMENTATION (highest task T1 Mid/sonnet); diff 6192e99..01ace2f, whole milestone. Verdict PASS: AC1-AC5 PASS; 0 BLOCKER, 0 IMPORTANT, 2 OPTIONAL. No report file (PASS). Full suite: .harness/evidence/M28-review.log.

### Review Cycles
0

### Decisions
- Planning: `fold` appends each holding-file section's items to the same section of `.harness/requirements.md` (Goal, Functional Requirements, Acceptance Criteria, Constraints, Non-Goals, Edge Cases, Decisions) and never rewrites an existing line; refusing on open questions applies the requirements gate (FR66 "same template and requirements gate"). Owner may revert.
- Planned task outline: T1 (Mid): `held-requirements.py fold` with fixtures for M28-AC1 and AC2. T2 (Mid): plan SKILL.md dependency warning and fold-in path, with text assertions for M28-AC3 and AC4. T3 (Cheap): README section on the holding file, with text assertions for M28-AC5.

- T1 also fixes `held-requirements.py status` to count split milestones such as `M6a`: it skipped them, so `fold` could have run with one unfinished (FR65, M28-AC2).
- T2 was routed Cheap, not Mid as outlined: the packet states the wording.

### Follow-ups
- fold: no test makes the final merge check in check_merge fire on changed existing lines; it is a safety net behind the tested refusals.
- fold: indented sub-bullets under a requirement in the holding file may be refused, because the shared id helper (requirements_ids.py) counts them as extra unlabelled requirements; check-state.py reads them the same way.
- The dependency check looks at milestones that are not DONE. Work that is DONE but not yet merged into main is also missing from a new copy, and FR68 does not cover it.
- Review OPTIONAL: `held-requirements.py fold` refuses holding files with indented sub-bullets with a misleading reason ('label every requirement', or 'ids already in requirements.md'); reproduced in both files' cases. Safe, nothing changes. Fix: count only column-0 bullets in requirements_ids.py, or name sub-bullets in the refusal.
- Review OPTIONAL: if earlier work finishes and the owner roasts again before `/harness:plan`, step 6 of skills/roast-requirements/SKILL.md does not number from `next-ids`, so new ids can repeat the holding file's and `fold` refuses. Fix: use `next-ids` whenever a holding file exists.
