# Milestones

## M1 — /harness:design draws three options in the project's theme and revises them until the owner picks

Status: DONE

### Outcome
`/harness:design <screen or change>` is a plugin skill that reads the project's theme from `.harness/design/README.md` `## Theme` (deriving and confirming it from existing styles, or offering three whole themes when there is no UI), draws exactly three named options A/B/C at the theme's main width (390 px phone when none is recorded), publishes them side by side on a claude.ai design canvas with source files always saved under `.harness/design/<short-name>/` and a local side-by-side HTML page when the canvas cannot be published, and revises, mixes or replaces options until the owner picks one. Operational-complexity signals: none (one new skill file plus one new `.harness-dev` test; the plugin listing in M1-AC5 is a read-only check, not live-environment proof).

### Architecture
N/A

### As-Built
N/A — no `.harness/architecture.md` in this repository

### Acceptance Criteria
- [x] M1-AC1: `skills/design/SKILL.md` exists with valid skill frontmatter whose description makes it the entry point for design options for a screen or change in the current theme; it takes the screen or change as its argument or asks for it, reads the theme from `.harness/design/README.md` `## Theme`, designs exactly three named options A, B, C (each a materially different approach described in one line, realistic sample content marked as sample, the theme's shared rules honoured), and draws one drawing per option at the theme's main width or 390 px when none is recorded — text assertions in a new `.harness-dev/test-design-skill.py` (FR1, FR3, FR6, FR7, AC1).
- [x] M1-AC2: The skill text states that with no recorded theme and existing UI it derives the theme from the project's styles, writes it to `.harness/design/README.md` `## Theme` (creating the file if missing) and asks the owner to confirm before drawing any option; and that with no UI the three options are three distinct overall themes, the chosen one written to `## Theme` — text assertions (FR4, FR5, AC1, edge case "README missing").
- [x] M1-AC3: The skill text requires the options to be published side by side on a private claude.ai design canvas, their source files always saved under `.harness/design/<short-name>/`, and, when the canvas cannot be published, a single local HTML page showing the three options side by side in that folder whose path is given to the owner, without the step stopping for this alone — text assertions (FR8, AC3, edge case "canvas unavailable").
- [x] M1-AC4: The skill text lets the owner pick one option, change one, mix parts of two or more, or ask for three new options, and revises and re-presents with no limit until the owner picks — text assertions (FR9, AC1, edge case "rejects all options").
- [x] M1-AC5: The plugin lists the new skill as `/harness:design` (plugin listing evidence recorded), and every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC6, AC7).

### Baseline
880e031f8712a7756bfa37a65d6cf4c06f9b8a61 on design-options-skill (tree clean; the batch runs on its own branch per the requirements constraint, as the step-speed batch did)

### Evidence
- M1-T1 — skill + test: Mid (sonnet), attempt 3, PASS — commit 7201a2a; .harness/evidence/M1-T1-verifier.log (`python3 .harness-dev/test-design-skill.py` exit 0, 6 OK)
- M1-T3 — assertions tightened to rule sentences: Cheap (haiku), attempt 1, PASS — commit 0a8a39a; .harness/evidence/M1-T3-verifier.log (exit 0; mutation check fails tests when rule sentences removed)
- M1-T2 — plugin listing: Cheap (haiku), attempt 1, PASS — commit deebc1b; .harness/evidence/M1-AC5-plugin-listing.log (`SKILL:harness:design`, `PLUGIN_ERRORS: none`, exit 0), re-run in .harness/evidence/M1-T2-verifier.log; .harness/evidence/M1-AC5-plugin-validate.log (exit 0)
- AC1-AC4: test methods in .harness-dev/test-design-skill.py; AC5: listing logs above. Full test loop not run by the orchestrator: reviewer runs it.

### Validation
Planned: `python3 .harness-dev/test-design-skill.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC7). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1: PASS — reviewer tier Mid (sonnet), reason: highest routed tier in diff is Mid; diff 880e031..3738c70; per-criterion M1-AC1..AC5 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; no report file (PASS); log .harness/evidence/M1-review.log

### Review Cycles
0

### Follow-ups
- `claude plugin validate .` reports LICENSE_MISSING (directory-submission problem) and frontmatter warnings for `agents/references/*.md`; pre-existing, outside M1.

## M2 — The owner's pick is recorded and reaches the requirements through roasting, which offers the design skill

Status: DONE

### Outcome
Once the owner picks, `/harness:design` saves the reference image at the designed width to `.harness/design/<requirement id>-<short-name>.png`, adds or updates a CHOSEN entry in `.harness/design/README.md`, and produces FR224-form requirement text with a design-match criterion; started from `/harness:roast-requirements` it hands that record back to the roast, started directly it passes the record through the roast process. `/harness:roast-requirements` offers the design skill when a requirement changes how a screen looks with no agreed design, and continues unchanged if declined. Operational-complexity signals: none (two skill files and one test file).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M2-AC1: The skill text requires, once the owner picks, (a) a reference image of the chosen option at its designed width at `.harness/design/<requirement id>-<short-name>.png`, asking the owner to save a screenshot at the stated width to the stated path when no headless browser is available and not recording the pick complete until the file exists; (b) an added or updated `.harness/design/README.md` entry with status CHOSEN, the owner and date, the canvas link or local page path, the chosen file, the other options marked "kept for reference only", and which earlier pick it replaces if any; (c) requirement text in the FR224 form — the pick, the date, the canvas link and artboard, the local copy, the reference image and width, and an acceptance criterion comparing a screenshot at that width with the reference image with every visible difference fixed or approved by the owner — text assertions in `.harness-dev/test-design-skill.py` (FR10, AC4, edge cases "no headless browser", "supersedes an earlier pick").
- [x] M2-AC2: The skill text states that when started from roast-requirements it hands the FR10 record back to that roast, which writes it, and when started by the owner directly it passes the record through the roast-requirements process so the owner agrees the wording and the requirements gate applies — text assertions (FR11, AC4).
- [x] M2-AC3: `skills/roast-requirements/SKILL.md` offers the owner the design skill when a requirement changes how a screen looks and no agreed design covers it, before writing that requirement, and continues roasting unchanged if the owner declines — text assertions (FR2, AC2).
- [x] M2-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC7).

### Baseline
caab0472a961d0f015f5eddee098bc5bf09eb16f on design-options-skill (tree clean; same branch as M1 per the requirements constraint)

### Evidence
- M2-T1 — design skill records the pick and hands it to roasting: Mid (sonnet) attempt 3 FAIL (verifier: step-11 "the pick"/"the date" lines not caught by any test) → Top (opus) attempt 4, PASS — .harness/evidence/M2-T1-verifier.log (`python3 .harness-dev/test-design-skill.py` exit 0, 10 OK; per-line removal of steps 9-12: every line fails a test); commit 36e8862
- M2-T2 — roast-requirements offers /harness:design and writes its hand-back: Cheap (haiku) attempt 1, PASS — .harness/evidence/M2-T2-verifier.log (`python3 .harness-dev/test-design-skill.py` exit 0, 11 OK; blocks verbatim per packet); commit 7001e3e
- AC1: test_reference_image, test_readme_entry, test_requirement_text; AC2: test_into_requirements_through_roasting; AC3: RoastOffersDesign.test_offers_design_skill — all in .harness-dev/test-design-skill.py. AC4: full test loop not run by the orchestrator; the reviewer runs it.

### Validation
For the reviewer, diff caab047..HEAD: `python3 .harness-dev/test-design-skill.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC7). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1: PASS — reviewer tier Top (opus), reason: diff contains Opus-routed task M2-T1; diff caab047..3d52904; per-criterion M2-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 1 OPTIONAL; no report file (PASS); log .harness/evidence/M2-review.log

### Review Cycles
0

### Follow-ups
- skills/design/SKILL.md step 9 names the image `<requirement id>-<short-name>.png`, but when /harness:design is started directly the requirement has no id yet; add one clause saying where the id comes from (ask the owner, or next free FR number). Reviewer OPTIONAL, cycle 1.

## M3 — The unattended loop never runs the design skill, and the README lists it

Status: DONE

### Outcome
`skills/design/SKILL.md` says it runs only with the owner present to choose; `agents/orchestrator.md` (or the loop skill) says the unattended loop and the agents it runs never invoke `/harness:design` or choose a design on the owner's behalf, within the orchestrator's existing size check; the README's skill list mentions `/harness:design`. Operational-complexity signals: none (short text edits to three files plus the test; `agents/orchestrator.md` is at 717 of its 720-line cap, so its addition must fit in the remaining lines or be made in `skills/implement-loop/SKILL.md`).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M3-AC1: `skills/design/SKILL.md` states it runs only with the owner present to choose, and that the unattended loop (`/harness:implement-loop`, `scripts/implement-loop.py`) and the agents it runs never invoke it and never choose a design on the owner's behalf — text assertions in `.harness-dev/test-design-skill.py` (FR12, AC1).
- [x] M3-AC2: `agents/orchestrator.md` (or `skills/implement-loop/SKILL.md`) states the loop never runs the design skill or chooses a design, and the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` still passes — text assertions (FR12, AC5).
- [x] M3-AC3: The README's skill list mentions `/harness:design` — text assertion (AC6).
- [x] M3-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC7).

### Baseline
b842d0db9592a9d67b7d20fbea46e33acc08d881 on design-options-skill (tree clean; same branch as M1 and M2 per the requirements constraint)

### Evidence
Size/shape check: 4 criteria; entry points are the skill/agent texts and their test scripts, as in M1-M2; operational-complexity signals: none.
T1 — FR12 statements + README mention   Cheap (haiku) attempt 1, PASS — commit 0dab7ba; packet .harness/tasks/M3-T1.md
- M3-AC1: .harness/evidence/M3-T1-verifier.log: LoopNeverRunsDesign.test_skill_is_interactive_only passes and fails when the skills/design/SKILL.md Rules bullet is removed (commit 0dab7ba)
- M3-AC2: .harness/evidence/M3-T1-verifier.log: test_loop_skill_never_runs_design and test_orchestrator_never_runs_design pass and each fails when its text is removed; test-orchestrator-inventory.py exit 0, agents/orchestrator.md 719/720 lines (commit 0dab7ba)
- M3-AC3: .harness/evidence/M3-T1-verifier.log: test_readme_lists_design passes (mention inside ## Workflow) and fails when the README lines are removed (commit 0dab7ba)
- M3-AC4: Milestone validation for the reviewer: for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done (not run by the orchestrator)

### Validation
For the reviewer to run once: `python3 .harness-dev/test-design-skill.py` and `python3 .harness-dev/test-orchestrator-inventory.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC7). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1: PASS — reviewer tier Mid (sonnet), reason: review floor; only task M3-T1 was Cheap (haiku); diff b842d0d..42d4677; per-criterion M3-AC1..AC4 all PASS (AC4: full test-*.py loop run by reviewer, all exit 0); findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; no report file (PASS); log .harness/evidence/M3-review.log

### Review Cycles
0

### Follow-ups
