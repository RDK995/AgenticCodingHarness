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

## M18 — The orchestrator takes a dispatched agent's report as the `Agent` call's result, ends its turn only for a backgrounded dispatch, and no longer mentions `TaskOutput`

Status: REVIEW

### Outcome
`agents/orchestrator.md`'s "Collect what you dispatch" section and its overlap rule are rewritten: no `TaskOutput`, no `ToolSearch`. A dispatched subagent normally returns its report as the `Agent` call's result. If a dispatch instead returns only a "started in the background" notice, the orchestrator ends its turn and the completion notification delivers the report; that wake-up does not reset the 20-turn count. Waiting by sleeping, polling a file or arming a Monitor stays forbidden, and ending a turn is allowed only to await such a backgrounded dispatch. Overlapping attempts are prevented by the completion notice or the report having arrived. `.harness-dev/test-dispatch-collect.py` is rewritten to these rules. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M18-AC1: No `TaskOutput`, no `ToolSearch`: `agents/orchestrator.md` contains neither string. Text assertion in the rewritten `.harness-dev/test-dispatch-collect.py` (FR49, AC19).
- [ ] M18-AC2: Direct report and background fallback: `agents/orchestrator.md` states that a dispatched subagent normally returns its report as the `Agent` call's result; that when a dispatch returns only a "started in the background" notice the orchestrator ends its turn and the completion notification delivers the report; that this wake-up does not reset the 20-turn count; that waiting by sleeping, polling a file or arming a Monitor stays forbidden; and that ending a turn is allowed only to await such a backgrounded dispatch. Text assertions in `.harness-dev/test-dispatch-collect.py` (FR49, AC19).
- [ ] M18-AC3: No overlapping attempts: the orchestrator's rule against overlapping attempts names the completion notice, or the report having arrived, as what shows the earlier agent finished, and does not name `TaskOutput`. Text assertion in `.harness-dev/test-dispatch-collect.py` (FR50, AC19).
- [ ] M18-AC4: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the rewritten `.harness-dev/test-dispatch-collect.py` and the 720-line cap checks on `agents/orchestrator.md` (AC19).

### Baseline
73f98209ad78f2bbd2eeff7ce5d62226deedbb08 on m18-orchestrator-direct-report

### Evidence
- T1 — orchestrator collect section, overlap rule and test-dispatch-collect.py rewrite (AC1-AC3)   Cheap (haiku, BOUNDED_LOW_RISK), attempt 1, PASS; commit 50bad8f; `.harness/tasks/M18-T1.md`; verifier 13 OK, Red reproduced on baseline orchestrator.md (7 test methods fail); guard tests inventory, validation-ownership, archive-milestones, milestone-branch, tidy, plan-skill, combine-features TestOwnerOnlyText and TestNoFeatureProject OK; orchestrator.md 720 → 714 lines (`.harness/evidence/M18-T1-verifier.log`)
- M18-AC1: test_no_taskoutput_or_toolsearch
- M18-AC2: test_a_dispatch_returns_its_report_as_the_agent_result, test_a_background_notice_means_ending_the_turn, test_the_wake_up_does_not_reset_the_turn_count, test_waiting_by_sleeping_or_polling_is_forbidden, test_ending_the_turn_only_awaits_a_backgrounded_dispatch
- M18-AC3: test_the_overlap_rule_waits_for_notice_or_report, test_the_overlap_rule_does_not_use_taskoutput
- M18-AC4: pending the reviewer's whole-suite run

### Validation
- `python3 .harness-dev/test-dispatch-collect.py` — PASS, 13 OK (T1 verifier)
- Milestone validation for the reviewer (M18-AC4): `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` — test-combine-features.py alone runs past 180 s, so run it in class groups if a foreground limit applies

### Review

### Review Cycles
0

### Decisions
- Planning: guard tests that pin `agents/orchestrator.md` (`.harness-dev/test-orchestrator-inventory.py`, the 720-line cap in `test-archive-milestones.py` and `test-combine-features.py`, `TestOwnerOnlyText.test_orchestrator_never_invokes_combine`) go under each task packet's Files Allowed To Change; the file is at its 720-line cap, so the rewrite must not grow it.
- Planning: the rewritten `test-dispatch-collect.py` keeps its existing assertions that are not about `TaskOutput` (parallel dispatch, plugin-prefixed agent names, the skill and orchestrator agreeing on prefixes, the no-sleep/no-poll rule, the turn count surviving a wake-up).

### Follow-ups
- test_the_overlap_rule_waits_for_notice_or_report also passes on the baseline text (the old sentence already named the completion notice and a report); M18-AC3's discriminating check is test_the_overlap_rule_does_not_use_taskoutput.
- The baseline commit 73f9820's message says "FR49-FR68"; the planning record it commits covers FR49-FR64.

## M19 — When a loop step stops on a usage limit that resets within 12 hours, the loop waits, says so once, and starts the next step by itself

Status: TODO

### Outcome
`scripts/implement-loop.py`: when a step stops on a usage limit whose reset time can be read and is no more than 12 hours away, the loop waits until 2 minutes after the reset (only the 2-minute margin if the reset is already past) and starts the next step by itself; the wait is not a failure or a human stop. When the wait begins it sends one notification naming the reset time; `status` reports "waiting for the usage limit to reset at <time>" during the wait; `stop` ends the wait at once. With no readable reset, or one more than 12 hours away, the loop stops exactly as today, with today's message. `skills/implement-loop/SKILL.md` and `README.md` describe this. Operational-complexity signals: CONCURRENCY_LIFECYCLE (the driver gains a waiting state that `stop` and `status` must see). Seam check: the wait, its notification, `status` and `stop` are one outcome on one driver state, and splitting `stop`-during-wait from the wait would leave a wait that cannot be stopped; no smaller seam.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M19-AC1: Wait and resume: in a loop test in `.harness-dev/test-implement-loop.py` with a fake `claude` and the test clock, a first step that stops on a usage limit with a reset 1 minute ahead of the test clock leads to exactly one notification naming the reset time, no failure or human-stop notification for the wait, and the next step starting at or after reset plus 2 minutes of test-clock time and not before. A second case with the reset already in the past when read waits only the 2-minute margin, then starts the next step (FR51, FR52, AC20).
- [ ] M19-AC2: Status and stop during the wait: while the loop is waiting, `implement-loop.py status` reports "waiting for the usage limit to reset at <time>" with the reset time, and `implement-loop.py stop` ends the wait promptly (the driver is gone within 10 seconds of real time) with no further step started. Same test file (FR52, AC20).
- [ ] M19-AC3: Unchanged stop: a usage-limit stop with no readable reset time, and one whose reset is 13 hours ahead of the test clock, each end the loop after that one step with today's outcome text and today's stop notification, and no wait. Same test file (FR53, AC20).
- [ ] M19-AC4: Docs: `skills/implement-loop/SKILL.md` and `README.md` each say that after a usage-limit stop the loop waits for the reset when it is at most 12 hours away, then 2 minutes more, and carries on by itself; that it sends one notification naming the reset time; that `status` shows the wait and `stop` ends it; and that otherwise it stops as before. Text assertions in a `.harness-dev/` test (FR54, AC20).
- [ ] M19-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`); the existing usage-limit tests (the `resets 3pm (Europe/London)`, `|<epoch>` and bare `Usage limit reached` cases) still pass with the test clock pinned so their reset is unreadable or more than 12 hours away (AC20).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: "the test clock" is a seam read only by `scripts/implement-loop.py` and set only by tests, in the style of the existing `HARNESS_LOOP_CLAUDE` override (an environment variable naming a fake current time and/or a time scale), so a test can show a 1-minute reset plus a 2-minute margin without waiting 3 real minutes. It is a test seam, not a new setting. Owner may revert.
- Planning: a reset time counts as readable when it is the `|<epoch>` suffix, or a clock time after `resets` / `resets at` (e.g. `3pm`, `3:30pm`, `15:00`) with an optional `(Area/City)` zone read with the standard library's `zoneinfo`, taken as its next occurrence. Anything else takes the FR53 path. Owner may revert.
- Planning: the existing tests that expect a usage-limit stop (around `.harness-dev/test-implement-loop.py` lines 822-835 and 913) change only by pinning the test clock so FR53 applies; their expected outcome text is unchanged. That is a behaviour change required by FR51, not a weakened test.
- Planning: guard tests that pin `scripts/implement-loop.py` notification texts and the step-session command (`test_builder_returns_locked_down_command`, `test_check_session_is_built_like_a_step_session`, the notification label assertions) go under each task packet's Files Allowed To Change; the deny-list is unchanged by constraint.

### Follow-ups

## M20 — The closing messages of five owner-run skills tell the owner to `/clear` before the next step

Status: TODO

### Outcome
The closing (hand-back) messages of `/harness:roast-requirements`, `/harness:plan`, `/harness:design`, `/harness:combine-features` and `/harness:full-suite` each tell the owner to `/clear` before running the next step, so the next step starts in a fresh context. Only the five `SKILL.md` files and a `.harness-dev/` test change. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M20-AC1: `/clear` line: in each of `skills/roast-requirements/SKILL.md`, `skills/plan/SKILL.md`, `skills/design/SKILL.md`, `skills/combine-features/SKILL.md` and `skills/full-suite/SKILL.md`, the text of the skill's closing message to the owner includes a line telling the owner to run `/clear` before the next step. Text assertions in a `.harness-dev/` test, one per skill, each locating the closing message rather than matching `/clear` anywhere in the file (FR55, AC21).
- [ ] M20-AC2: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC21).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: a skill with more than one closing message (e.g. a stop on refusal and a stop on success) gets the `/clear` line on each message that hands control back to the owner at the end of the skill.

### Follow-ups

## M21 — `scripts/phase-brief.py <milestone>` prints everything a phase needs to start in one read-only call, and refuses inconsistent state with a plain message

Status: TODO

### Outcome
A new read-only `scripts/phase-brief.py <milestone>`, run from a project root, prints: the phase (from the milestone's status), the milestone's `milestones.md` section verbatim, its `state.json` record without bulky history, the full text of each requirement it owns, baseline git facts (branch, `HEAD`, baseline commit, uncommitted changes), accepted and remaining tasks, task packet paths, the review report path in a fix cycle, and the latest `### Handoff` block if any. It never truncates the milestone section or requirement text. It exits non-zero with a plain message and no brief when the milestone is not found, when the requirement ids it owns differ between `state.json` and `milestones.md`, or when an owned id is missing from `.harness/requirements.md`. Python standard library only. Nothing calls it yet (M24 wires it into the orchestrator). Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M21-AC1: Every part, nothing cut: on fixture projects a `.harness-dev/` test builds as temporary git repositories, `python3 scripts/phase-brief.py <milestone>` exits 0 and prints, for an implementation-phase milestone with accepted tasks, task packets and a `### Handoff` block: the phase; the milestone's `milestones.md` section byte-identical to the file; its `state.json` record with the history fields the script names as bulky left out; each owned requirement's full text byte-identical to `.harness/requirements.md`; the branch, `HEAD`, the baseline commit and the uncommitted changes; the accepted and remaining tasks; the task packet paths; and that `### Handoff` block. For a milestone at `REVIEW` with a review report recorded, it prints the fix-cycle phase and the report path (FR56, AC22).
- [ ] M21-AC2: Read-only: after each run every file in the fixture project is byte-identical (hashed before and after) and `git status --porcelain` is unchanged. Same test (FR56, AC22).
- [ ] M21-AC3: Refusals: fixtures with requirement ids that differ between `state.json` and `milestones.md`, with an owned id missing from `.harness/requirements.md`, and with an unknown milestone id each make the script exit non-zero with one plain message on stderr and nothing on stdout. Same test (FR57, AC22).
- [ ] M21-AC4: Older and id-less milestones: a milestone recorded before this batch (no `### Handoff` block, task records in the older shapes found in this repository's own `.harness/state.json`) still prints a brief that says there is no handoff; a milestone owning no requirement ids (e.g. a fix milestone) prints a brief that says it owns none and exits 0, since matching empty sets is not a mismatch. Same test (FR56, FR57).
- [ ] M21-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC22).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: "accepted and remaining tasks" come from the milestone's `state.json` `tasks` (an accepted task has `status: ACCEPTED` or a recorded commit, the older shapes in this repository included) and from the latest `### Handoff` block's remaining tasks; task packet paths are those recorded in `tasks[].packet` plus any `.harness/tasks/<milestone>-*.md` on disk. Owner may revert.
- Planning: the phase is derived as the orchestrator's dispatch table does: `TODO`/`IN_PROGRESS` → implementation; `REVIEW` with a review report recorded for the latest cycle → fix cycle; `REVIEW` without one → review (not an orchestrator phase); `DONE`/`BLOCKED` printed as they are.

### Follow-ups

## M22 — `scripts/state.py` records a milestone's status, accepted tasks, evidence, baseline and handoff in both state files at once, or changes neither

Status: TODO

### Outcome
A new `scripts/state.py` with one command each for status changes, accepted tasks, evidence, baseline and the handoff block. Each command writes `.harness/state.json` and `.harness/milestones.md` together and then validates them as `scripts/check-state.py` does; if validation fails, both files are left exactly as they were and it exits non-zero. The handoff command writes a `### Handoff` block (accepted tasks, remaining tasks, the next action, the baseline) into the milestone's section, and `skills/implement/references/milestones-template.md` names that block. It accepts milestones recorded by hand before this batch. Python standard library only. Nothing calls it yet (M24 wires it into the orchestrator). Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M22-AC1: Both files, then valid: in a `.harness-dev/` test, each `scripts/state.py` command (status, accepted task, evidence, baseline, handoff), run on a fixture copy of a `.harness/` directory, changes the named milestone in both `state.json` and `milestones.md` in the documented way, and `python3 scripts/check-state.py .harness/state.json --milestones .harness/milestones.md --requirements .harness/requirements.md` exits 0 afterwards (FR58, AC23).
- [ ] M22-AC2: All or nothing: a command that would make the state invalid (an unknown status, an unknown milestone, an accepted task without structured routing, and a case where the written pair fails the `check-state.py` validation) exits non-zero with a plain message and leaves both files byte-identical (hashed before and after). Same test (FR58, AC23).
- [ ] M22-AC3: Handoff block: the handoff command writes a `### Handoff` block holding accepted tasks, remaining tasks, the next action and the baseline into the milestone's `milestones.md` section, a later handoff replacing the earlier one, and `skills/implement/references/milestones-template.md` names `### Handoff` as the optional block only `state.py` writes. Same test, plus a text assertion on the template (FR58, FR60).
- [ ] M22-AC4: Older records accepted: run on a copy of this repository's own `.harness/` (milestones recorded by hand, archived stubs, older task shapes), a status command changes only the targeted milestone's status line and record, and every other line of both files is unchanged. Same test (FR58).
- [ ] M22-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including `.harness-dev/test-state.py` (AC23).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: `state.py` reuses `scripts/check-state.py`'s `validate` by import rather than copying it, so the two cannot drift; it writes each file through a temporary file and rename, and restores both originals if validation of the written pair fails.
- Planning: `.harness-dev/test-state.py` (a guard test on `check-state.py` and the `state.json` shape) goes under the packet's Files Allowed To Change for any task that touches `check-state.py`.

### Follow-ups

## M23 — The orchestrator's reference files live outside `agents/`, and the implementation phase reads a planning reference with no milestone-generation material

Status: TODO

### Outcome
`agents/references/planning.md` and `agents/references/fix-cycle.md` move to `skills/implement/references/`, and `agents/references/` is removed, so Claude Code no longer loads them as `harness:references:*` agent types. `planning.md` is split: the implementation-phase file keeps reconnaissance, the guard-test and page-test seeding and the slicing and sizing rules used at pick-up; a new `skills/implement/references/milestone-generation.md` holds "Generating milestones", "Adding a batch", "Every criterion checked before the plan is written" and "Full browser suite: ask once per batch", read only for those jobs. Every path to them in `agents/`, `skills/`, `scripts/`, `.harness-dev/test-*.py`, `docs/`, `fixtures/` and `README.md` is updated. Operational-complexity signals: none (about seven production files, most of them a path change).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M23-AC1: Nothing under `agents/` but agents: `agents/references/` no longer exists, and every file under `agents/` begins with agent frontmatter naming `name` and `description`. Assertion in a `.harness-dev/` test (FR63, AC25).
- [ ] M23-AC2: No stale path: no file under `agents/`, `skills/`, `scripts/`, `docs/` or `fixtures/`, no `.harness-dev/test-*.py`, and not `README.md` contains `agents/references/`; and every reference-file path named in `agents/orchestrator.md` and `skills/plan/SKILL.md` resolves to an existing file. Assertions in the same test (FR63, AC25).
- [ ] M23-AC3: Implementation phase reads only its own material: the implementation-phase planning reference contains no "Generating milestones", "Adding a batch", "Every criterion checked before the plan is written" or "Full browser suite: ask once per batch" section, and `skills/implement/references/milestone-generation.md` contains each of them; `agents/orchestrator.md`'s dispatch table sends milestone generation and adding a batch to the generation file and the implementation phase to the implementation-phase file only; `skills/plan/SKILL.md`'s "Adding a batch" pointer names the generation file. Assertions in the same test (FR62, AC25).
- [ ] M23-AC4: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`); existing tests that read `agents/references/*.md` now read the moved files, and none of their assertions is removed (AC25).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: destination `skills/implement/references/`, beside `milestones-template.md` and `engineering-practices.md` that the orchestrator already reads; skill `references/` folders are not loaded as agents or skills. Owner may revert.
- Reworded AC25: "no file in the repository refers to `agents/references/`" → "no file under `agents/`, `skills/`, `scripts/`, `docs/` or `fixtures/`, no `.harness-dev/test-*.py`, and not `README.md` refers to `agents/references/`" — reason: as written it cannot hold, because `.harness/requirements.md` itself (AC25's own text) and historical records (`.harness/evidence/*.log`, `.harness/tasks/M1-T*.md`, `.harness-dev/progress.md`, `.harness-dev/token-efficiency-plan.md`, archives and notes) quote the path, and rewriting evidence is not allowed; the reworded check covers every live file FR63 names (agents, skills, scripts, tests, README) plus docs and fixtures; owner may revert.
- Planning: the orchestrator's 720-line cap guard tests go under each task packet's Files Allowed To Change; path changes must not grow `agents/orchestrator.md`.

### Follow-ups

## M24 — An orchestrator phase starts from one `phase-brief.py` call, records state only through `state.py`, and a continuation resumes from its handoff alone

Status: TODO

### Outcome
`agents/orchestrator.md` and `skills/implement/references/fix-cycle.md` start every phase with one `scripts/phase-brief.py <milestone>` call in place of hand-written state probes (the navigator's opening state brief is no longer asked for), and record status, accepted tasks, evidence, baseline and handoff only through `scripts/state.py`; hand edits are allowed only for free-text notes (decisions, follow-ups). On `CONTINUE` the orchestrator writes a structured `### Handoff` block through `state.py` (accepted tasks, remaining tasks, next action, baseline), and a continuation starts from `phase-brief.py` alone and reads no reference file. The 20-turn hand-off rule and `maxTurns: 30` are unchanged, and the file stays within its 720-line cap. Builds on M21, M22 and M23. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M24-AC1: Phase-brief opening: `agents/orchestrator.md` and `skills/implement/references/fix-cycle.md` each say a phase starts with one `phase-brief.py <milestone>` call, in place of hand-written state probes, and the orchestrator no longer asks the navigator for the opening state brief. Text assertions in a `.harness-dev/` test (FR59, AC24).
- [ ] M24-AC2: `state.py` only: both files say that status, accepted tasks, evidence, baseline and handoff are recorded only through `state.py`, and that hand edits are allowed only for free-text notes (decisions, follow-ups). Text assertions in the same test (FR59, AC24).
- [ ] M24-AC3: Handoff and continuation: `agents/orchestrator.md` says that on `CONTINUE` it writes a `### Handoff` block through `state.py` with accepted tasks, remaining tasks, the next action and the baseline, and that a continuation starts from `phase-brief.py` alone and reads no reference file. Text assertions; and on a fixture project, a handoff written by `scripts/state.py` appears verbatim in the next `scripts/phase-brief.py` output. Same test (FR60, AC24).
- [ ] M24-AC4: Unchanged turn rule: `agents/orchestrator.md` keeps the "At 20" hand-off rule and `maxTurns: 30`, and stays at or under 720 lines; the existing checks in `.harness-dev/test-agent-guards.py`, `test-orchestrator-inventory.py` and the 720-line cap tests pass (FR61, AC24).
- [ ] M24-AC5: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`) (AC24).

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: the orchestrator is at its 720-line cap; the text that the phase brief and `state.py` replace (the navigator opening-brief list, hand-recording instructions) is removed in the same edit, so the file does not grow. The cap guard tests go under each packet's Files Allowed To Change.

### Follow-ups

## M25 — A dev-only `measure-spend.py` reports token spend by role, model and milestone for given projects and dates, pricing each record by its own model

Status: TODO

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

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions
- Planning: the script reads transcripts from a root it is given (defaulting to `~/.claude/projects/`) so the test never reads the owner's real transcripts; a project's feature worktrees are found by the transcript folder names Claude Code derives from the worktree paths. Owner may revert.
- Planning: each derived figure (milestone touched, cache rebuild, call before the first worker, continuation) is defined in the script's docstring and the fixture is built so each value can be counted by hand; the price table may be seeded from `.harness-dev/notes/2026-12-11-token-spend-review/scripts/agg.py` (an uncommitted note) and is dated where it is defined.

### Follow-ups
