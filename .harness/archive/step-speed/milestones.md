# Milestones

## M1 — Loop step sessions get a 30-minute command ceiling and agents run long commands as one blocking call

Status: DONE

### Outcome
A step started by `scripts/implement-loop.py start` runs with `BASH_MAX_TIMEOUT_MS` set (1800000 by default, or the `start` option's value), recorded in `.harness/loop/config.json`; worker, verifier and reviewer run a long test or build as a single foreground Bash call up to that ceiling instead of serial shards or sleep/poll waits. First slice because whether the driver-set environment variable reaches the session's Bash tool is the integration point most likely to be wrong. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M1-AC1: Every step session the driver launches carries `BASH_MAX_TIMEOUT_MS=1800000` in its environment by default, and the `start` option's value when given; the value used is written to `.harness/loop/config.json` — proven by tests in `.harness-dev/test-implement-loop.py` that run the driver against a fake `claude` executable (FR1, AC1).
- [x] M1-AC2: `agents/worker.md`, `agents/verifier.md` and `agents/reviewer.md` require a long test or build command to run as one foreground Bash call whose `timeout` covers it, up to the session ceiling read from `BASH_MAX_TIMEOUT_MS` (600000 ms when unset); forbid serial shards of one run and fixed-sleep or repeated-poll waits; and allow splitting only into pieces that each fit, each run as one blocking call — text assertions in a `.harness-dev` test (FR2, AC2).
- [x] M1-AC3: The fixed "explicit timeout of 600000" rule no longer appears in `agents/worker.md` or `agents/verifier.md` — text assertion in the same `.harness-dev` test (FR2, AC2).
- [x] M1-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12).

### Baseline
065fb453f268e167618db6503d52a7ebac88040a on step-speed-and-fewer-stops (requirements Constraints name this branch, so no separate m1-* branch; baseline commit holds the planning files and the analysis notes they cite)

### Evidence
- T1 — loop driver option + env (commit f832f8b): Cheap (haiku), attempt 1, PASS. Verifier re-ran `python3 .harness-dev/test-implement-loop.py` → exit 0, 98 tests OK; files within allowed set; tests weakened NO. Artifact: .harness/evidence/M1-T1-verifier.log
- T2 — agent long-command rule (commit 3a7a3d2): Mid (sonnet), attempt 3, PASS — routed Mid: agent-instruction prose that text assertions only partly verify. Verifier re-ran the six focused test files → exit 0; only the packet-authorised `explicit timeout of 600000` assertion removed from test-validation-ownership.py. Artifact: .harness/evidence/M1-T2-verifier.log
- M1-AC1: test-implement-loop.py `test_bash_max_timeout_defaults_to_thirty_minutes_and_is_listed_in_help`, `test_bash_max_timeout_option_sets_step_env_and_config`, `test_parent_bash_max_timeout_does_not_override_configured_value`, `test_config_without_bash_max_timeout_key_runs_with_default`, `test_bash_max_timeout_must_be_a_positive_integer`
- M1-AC2: test-long-commands.py `test_rule_present_in_each_agent`
- M1-AC3: test-long-commands.py `test_fixed_ten_minute_rule_retired`
- M1-AC4: milestone validation below, for the reviewer to run once

### Validation
Milestone: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M1-AC4) — PASS, run once by the cycle-1 reviewer on HEAD 8d4a675 (.harness/evidence/M1-review.log).
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1: PASS — reviewer tier Mid (sonnet), reason: highest routed tier in diff is Mid; diff 065fb45..8d4a675; per-criterion M1-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; no report file (PASS); log .harness/evidence/M1-review.log

### Review Cycles
0

### Follow-ups
- agents/reviewer.md: the new long-command paragraph (~lines 123-128) partly repeats the bold sentence above it, and its first line runs past the usual wrap width.
- `--bash-max-timeout-ms` is not yet documented in the implement-loop skill or README text.
- `session_command()` also sets BASH_MAX_TIMEOUT_MS for the pre-start sign-in check session (no practical effect).
- `test_config_without_bash_max_timeout_key_runs_with_default` checks the Driver attribute only, not a full step run.
- Not proven by tests: that Claude Code's Bash tool honours BASH_MAX_TIMEOUT_MS from the session environment (tests prove the variable reaches the claude process only); confirm on a live loop step.

## M2 — Workers and verifiers run related tests and harness-kept guard tests before hand-back

Status: DONE

### Outcome
Before hand-back a worker, and then its verifier, run the packet's `Tests`, the tests related to the files the task changed, and every guard test covering a changed area; the orchestrator keeps `.harness/guard-tests.md` (seeded by a scan, grown from review findings) and lists a pinning guard test under a task's `Files Allowed To Change`. Operational-complexity signals: none (agent text and one template).

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M2-AC1: `agents/worker.md` and `agents/verifier.md` require running the task packet's `Tests`, the tests related to the files the task changed (the runner's related-test command where it has one, given only as examples such as `vitest related` / `jest --findRelatedTests`; otherwise the test files that import a changed file), and every guard test listed in `.harness/guard-tests.md` that covers a changed area — text assertions in a `.harness-dev` test (FR4, AC4).
- [x] M2-AC2: `agents/orchestrator.md` (or a reference it directs the orchestrator to read) states the guard-test rules: seed `.harness/guard-tests.md` on first use by scanning the project's tests for exact list, shape or registry pins, carrying on when the scan finds nothing; add an existing test outside the task's files that a review's blocking finding shows the milestone broke, with the finding as its reason; and list a guard test pinning an area the task adds to under the packet's `Files Allowed To Change`, with the reason in its constraints — text assertions (FR5, FR6, AC5).
- [x] M2-AC3: A template for `.harness/guard-tests.md` exists under `skills/implement/references/`, as a plain owner-editable list with a reason per test — file-existence and text assertions (FR5, AC5).
- [x] M2-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12).

### Baseline
d5c32f5dc343f27ed3da39c2927b48cc1bfd987b on step-speed-and-fewer-stops (requirements Constraints name this branch, as for M1; tree clean at open)

### Evidence
- T1 — worker/verifier related + guard tests (commit 2467fb9): Mid (sonnet), attempt 3, PASS — routed Mid: agent-instruction prose that text assertions only partly verify. Verifier re-ran the packet's 8-file Tests chain → exit 0; files within allowed set; tests weakened NO. Artifact: .harness/evidence/M2-T1-verifier.log
- T2 — guard-tests template (commit 1c6e163): Cheap (haiku), attempt 1, PASS. Verifier re-ran `python3 .harness-dev/test-guard-tests.py` → exit 0, 5 tests OK; tests weakened NO. Artifact: .harness/evidence/M2-T2-verifier.log
- T3 — orchestrator guard-test rules (commit fcbbc4e): Mid (sonnet), attempt 3, PASS — routed Mid: rules across orchestrator.md, planning.md and fix-cycle.md under the 720-line cap. Verifier re-ran the packet's 9-file Tests chain → exit 0; orchestrator.md 712 lines; tests weakened NO. Artifact: .harness/evidence/M2-T3-verifier.log
- M2-AC1: test-guard-tests.py `RelatedAndGuardTestsInWorkerAndVerifier.test_runs_packet_tests_related_tests_and_guard_tests`
- M2-AC2: test-guard-tests.py `GuardTestRulesForOrchestrator` (`test_seed_rule_in_planning`, `test_grow_rule_in_fix_cycle`, `test_allow_rule_in_orchestrator`, `test_verifier_judgement_bullet`); seed rule in agents/references/planning.md, grow rule in agents/references/fix-cycle.md, allow rule and pointers in agents/orchestrator.md "Creating task packets"
- M2-AC3: skills/implement/references/guard-tests-template.md; test-guard-tests.py `GuardTestsTemplate`
- M2-AC4: milestone validation below, for the reviewer to run once

### Validation
Milestone: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M2-AC4) — PASS, run once by the cycle-1 reviewer on HEAD 0d6eb43 (.harness/evidence/M2-review.log).
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1: PASS — reviewer tier Mid (sonnet), reason: highest routed tier in diff is Mid; diff d5c32f5..0d6eb43; per-criterion M2-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; no report file (PASS); log .harness/evidence/M2-review.log

### Review Cycles
0

### Follow-ups
- Planning risk: `agents/orchestrator.md` is 707 lines against a 720-line cap in `.harness-dev/test-orchestrator-inventory.py`; M2, M3, M6 and M7 all add orchestrator rules, so the detail may need to live in an existing reference the orchestrator already reads rather than in the definition itself.
- agents/orchestrator.md: the reworded verifier-judgement bullet (~line 480) and the guard-test paragraph (~line 222) have lines past the usual wrap width; orchestrator.md is now 712/720 lines.
- planning.md seed rule re-seeds whenever `.harness/guard-tests.md` is "empty", so a project whose scan found nothing is re-scanned each implementation phase (consistent with the requirements edge case, but costs a scan).
- `GuardTestsTemplate.test_names_pin_kinds` is a bare substring match ("list" passes almost anywhere).

## M3 — Browser tests run page by page, from a harness-kept page-to-test map

Status: DONE

### Outcome
In tasks and in every review, browser tests run only for pages whose own files changed, pages using a changed shared part, and pages showing data from changed server, engine or rules code, plus any browser test file the diff adds or changes; with no affected page none run and the review says so. The harness keeps `.harness/page-tests.md`, seeded by scanning browser tests and updated when a task adds or changes one. Operational-complexity signals: SUBSYSTEMS_GT_3 is borderline (four agent files, text only); seam checked — the rule is one shared statement each role applies, so splitting by role would leave halves that cannot be reviewed alone.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M3-AC1: `agents/orchestrator.md`, `agents/worker.md`, `agents/verifier.md` and `agents/reviewer.md` each state page rules (a) pages whose own files changed, (b) every page using a changed shared part, (c) every page showing data from changed server, engine or rules code; that a browser test file the diff adds or changes always runs; and that no affected page means no browser tests, which the review states — text assertions in a `.harness-dev` test (FR10, AC8).
- [x] M3-AC2: Those four files direct their reader to use `.harness/page-tests.md` together with import search to apply the page rules, and the orchestrator text seeds the map by scanning the browser tests for the pages they visit (carrying on when the scan finds nothing) and updates it whenever a task adds or changes a browser test — text assertions (FR11, AC8).
- [x] M3-AC3: A template for `.harness/page-tests.md` exists under `skills/implement/references/`, mapping each page to its browser test files — file-existence and text assertions (FR11, AC8).
- [x] M3-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12), so the first-review rules for unit tests, type checks and the build asserted by existing tests are unchanged (FR10).

### Baseline
e4d7e25398ed55b042e90c8f233001eec828ba1f on step-speed-and-fewer-stops (requirements Constraints name this branch, as for M1/M2; tree clean at open)

### Evidence
- T1 — page-tests template (commit 95de7f4): Cheap (haiku), attempt 1, PASS. Verifier re-ran `python3 .harness-dev/test-page-tests.py` → exit 0, 6 tests OK. Artifact: .harness/evidence/M3-T1-verifier.log
- T2 — worker/verifier/reviewer page rule (commit ae4057d): Mid (sonnet), attempt 3, PASS — routed Mid: agent-instruction prose that text assertions only partly verify. Verifier re-ran the packet's 9-file Tests chain → exit 0; files within allowed set; tests weakened NO. Previous orchestrator was interrupted before judging; judged on resume from the log and the diff. Artifact: .harness/evidence/M3-T2-verifier.log
- T3 — orchestrator page rule, map update, seed (commit 5ef5b2b): Mid (sonnet), attempt 3, PASS — routed Mid: rules split across orchestrator.md and planning.md under the 720-line cap. Verifier re-ran the packet's 10-file Tests chain → exit 0; orchestrator.md 717 lines; files within allowed set; tests weakened NO. Artifact: .harness/evidence/M3-T3-verifier.log
- M3-AC1: test-page-tests.py `PageRulesInRoleAgents` (`test_each_file_states_page_rules`, `test_reviewer_states_it_in_the_report`) and `PageRulesForOrchestrator.test_orchestrator_states_rules_and_map_update`
- M3-AC2: test-page-tests.py `PageRulesInRoleAgents` and `PageRulesForOrchestrator` (`test_orchestrator_states_rules_and_map_update`, `test_planning_seeds_the_map`); seed rule in agents/references/planning.md "Page-to-test map."
- M3-AC3: test-page-tests.py `PageTestsTemplate`; skills/implement/references/page-tests-template.md
- M3-AC4: task-level chains exit 0 including test-orchestrator-inventory.py; whole `.harness-dev` run is the reviewer's

### Validation
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1: PASS — reviewer tier Mid (sonnet), reason: highest routed tier in diff is Mid; diff e4d7e25..1efe47c; per-criterion M3-AC1..AC4 all PASS; findings 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL; no report file (PASS); log .harness/evidence/M3-review.log

### Review Cycles
0

### Follow-ups
- orchestrator.md is at 717 of its 720-line cap after M3; M4-M6 edits to it will need compression or a reference split.
- The orchestrator's page-rule paragraph (agents/orchestrator.md ~line 365) has two lines over 100 columns, and does not say the map update happens when the accepted task is recorded; wording only, not asserted.

## M4 — Second and later reviews run the correction's tests rather than the milestone's

Status: DONE

### Outcome
A review cycle after the first runs the build and type checks, the unit tests related to files changed in `<Pre-correction>..HEAD`, every test that failed in the previous cycle, and browser tests by the page rule applied to the correction diff; the whole unit suite runs only when the correction touches shared test set-up, fixtures or test config, with the reason stated. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M4-AC1: `agents/reviewer.md` states the second-or-later-cycle test set: the build and type checks; the unit tests related to the files the `<Pre-correction>..HEAD` diff changes; every test that failed in the previous cycle; and browser tests by the page rule applied to the correction diff — text assertions in a `.harness-dev` test (FR3, AC3).
- [x] M4-AC2: `agents/reviewer.md` states that the whole unit suite runs in such a cycle only when the correction touches shared test set-up, fixtures or test config, and that the review then says why — text assertions (FR3, AC3).
- [x] M4-AC3: `agents/references/fix-cycle.md`, where it sets the next review's inputs, carries the same second-cycle test set (or points to the reviewer's statement of it) without contradicting it — text assertions (FR3, AC3).
- [x] M4-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12).

### Baseline
61708e38c84c72321a27f3d2492f839435582a9c on step-speed-and-fewer-stops (existing branch convention for this run; tree clean)

### Evidence
- T1 — reviewer second-cycle test set (commit c05a854): Mid (sonnet), attempt 3, PASS — routed Mid: rewrites the reviewer whole-suite rule; must read coherently with the suite-setting paragraphs. Verifier re-ran the packet's 9-file Tests chain → exit 0; files within allowed set; tests weakened NO; noted the 'say why' phrase matched older text (tightened in T2). Artifact: .harness/evidence/M4-T1-verifier.log
- T2 — fix-cycle records `Failed last cycle:` and points to the reviewer's set (commit d2216b8): Cheap (haiku), attempt 1, PASS. Verifier re-ran `python3 .harness-dev/test-rereview-tests.py && python3 .harness-dev/test-commit-discipline.py` → exit 0 (4 + 6 tests OK); tests weakened NO; no contradiction with reviewer.md. Artifact: .harness/evidence/M4-T2-verifier.log
- M4-AC1: test-rereview-tests.py `SecondCycleTestSetInReviewer` (`test_phrases_present`, `test_old_narrowed_cycle_whole_suite_wording_absent`)
- M4-AC2: test-rereview-tests.py `SecondCycleTestSetInReviewer` phrases "the whole unit suite only when the correction touches shared test set-up, fixtures or test config" and "and the review then says why"
- M4-AC3: test-rereview-tests.py `SecondCycleTestSetInFixCycle` (`test_phrases_present`, `test_whole_suite_wording_absent`); agents/references/fix-cycle.md "Record what failed last cycle."
- M4-AC4: task-level chains exit 0; orchestrator.md untouched by M4; whole `.harness-dev` run is the reviewer's

### Validation
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.
Milestone validation for the reviewer: `python3 .harness-dev/test-rereview-tests.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M4-AC4).

### Review
Cycle 1: PASS — reviewer tier Mid (`sonnet`, HIGHEST_DIFF_TIER_MID), diff `61708e3..d591ea4`; M4-AC1..AC4 all PASS; 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL. Log: `.harness/evidence/M4-review.log`.

### Review Cycles
0

### Follow-ups
- skills/implement/SKILL.md "What a second review sees" (~line 322) says the cycle-2 reviewer "re-runs the milestone's validation"; not contradicted outright, but could name the second-cycle test set. Outside M4's criteria.
- agents/reviewer.md page-rule paragraph still says "Apply it to the milestone diff (the review cycle's diff)"; consistent with the correction diff in a second cycle, wording only.

## M5 — The whole browser suite runs only when the owner says yes at planning, and the old full-suite settings are retired

Status: DONE

### Outcome
Each planning pass carries, in the hand-back the loop already stops on, a question whether to run the full browser suite once in the review of the batch's last milestone; only an explicit yes is recorded, as `Full suite: runs here (end of batch) — owner chose on <date>`, and the reviewer runs the full suite only on that line. The `full_suite` values `per_batch` and `on_request` and the `Deferred suite:` / `Full suite: requested by the human on <date>` lines are no longer written or honoured; `full_suite_command` stays. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M5-AC1: `agents/references/planning.md` (and the implement skill's planning hand-back, if that is where the orchestrator's return is surfaced) asks the per-batch full-browser-suite question in the planning hand-back, records only an explicit yes as the first line of the batch's last milestone's `### Validation` in the form `Full suite: runs here (end of batch) — owner chose on <date>`, and states that no answer means no full run — text assertions in a `.harness-dev` test (FR12, AC9).
- [x] M5-AC2: `agents/reviewer.md` runs the full browser suite only when that line is present, and otherwise applies the page-level rule — text assertions (FR12, AC9).
- [x] M5-AC3: No file under `agents/` or `skills/` writes or honours the `full_suite` values `per_batch` or `on_request`, or the `Deferred suite:` or `Full suite: requested by the human` Validation lines, while `full_suite_command` remains documented as the command the per-batch run and `scripts/full-suite.py` use — text assertions, with the existing assertions of the retired behaviour in `.harness-dev/test-validation-ownership.py` replaced (FR12, AC9).
- [x] M5-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12).

### Baseline
a60908bd4a24364329c772147c9e725ab73a9ed1 on step-speed-and-fewer-stops (requirements Constraints name this branch, as for M1-M4; tree clean at pick-up)

### Evidence
- T1 — reviewer owner-line rule (commit cddf1e5): Mid (sonnet), attempt 3, PASS — routed Mid: ORDINARY_IMPLEMENTATION, reviewer prose that text assertions only partly check. Verifier re-ran the packet's 10-file chain → exit 0; only authorised retired reviewer assertions removed from test-validation-ownership.py. Artifact: .harness/evidence/M5-T1-verifier.log
- T2 — planning question, orchestrator and skill (commit 64b1f29): Mid (sonnet), attempt 3, PASS — routed Mid: ORDINARY_IMPLEMENTATION, prose across planning.md, orchestrator.md and SKILL.md. Verifier re-ran the packet's 15-file chain → exit 0; independent grep found no retired string under agents/ or skills/; orchestrator.md 708 lines. Artifact: .harness/evidence/M5-T2-verifier.log
- M5-AC1: test-full-suite-question.py `PlanningAsksOwnerOncePerBatch.test_phrases_present`
- M5-AC2: test-full-suite-question.py `ReviewerRunsFullSuiteOnlyOnOwnersLine.test_phrases_present`, `test_retired_strings_absent`
- M5-AC3: test-full-suite-question.py `RetiredSuiteSettingsGone` (three tests); retired-behaviour methods removed from test-validation-ownership.py
- M5-AC4: milestone validation below, for the reviewer to run once

### Validation
Milestone: `python3 .harness-dev/test-full-suite-question.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M5-AC4) — to be run once by the reviewer.
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
Cycle 1: PASS — reviewer tier Mid (`sonnet`, HIGHEST_DIFF_TIER_MID), diff `a60908b..f458034`; M5-AC1..AC4 all PASS; 0 BLOCKER / 0 IMPORTANT / 0 OPTIONAL. Log: `.harness/evidence/M5-review.log`.

### Review Cycles
0

### Follow-ups
- agents/orchestrator.md Git discipline step 4 says "Only the owner's explicit yes at planning writes it"; planning.md says the implement skill or the owner writes the line after the yes. Consistent in intent; wording could name the writer. Outside M5's criteria.

## M6 — Planning checks every criterion, and a safely rewordable criterion no longer stops the loop

Status: DONE

### Outcome
When milestones are generated, every criterion names how it is tested, is reachable, and contradicts no other; at pick-up, mid-build or in a fix cycle, a contradictory, unreachable or untestable criterion is reworded by the orchestrator and work carries on, but only within five limits (intent unchanged, nothing loosened, no check dropped, nothing about security, authentication, money or privacy, no contradiction of `.harness/requirements.md`); otherwise escalation is unchanged. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M6-AC1: `agents/references/planning.md` requires that every acceptance criterion names how it is tested (a test, a command or a recorded check), is checked as reachable in the project as it stands or after the milestone's own work, and is checked against every other criterion in the plan for contradiction; a failing criterion is reworded within the rewording limits before the plan is written, and one that cannot be is a planning question for the owner — text assertions in a `.harness-dev` test (FR7, AC6).
- [x] M6-AC2: `agents/orchestrator.md`'s blocking section allows the orchestrator to apply its own rewording of a contradictory, unreachable or untestable criterion found at pick-up or mid-build and carry on without `BLOCKED` only when all five limits hold, and keeps the existing escalation rules otherwise — text assertions (FR8, AC7).
- [x] M6-AC3: `agents/references/fix-cycle.md` applies the same five limits to a rewording needed during a fix cycle — text assertion (FR8, edge case).
- [x] M6-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12).

### Baseline
5e24341e6a29fd9c60105ba7edf94fd8827581d4 on step-speed-and-fewer-stops (requirements Constraints name this branch, as for M1-M5; tree clean at pick-up)

### Evidence
- T1 — rewording limits in orchestrator, planning and fix-cycle (commit 20f6b71): Mid (sonnet), attempt 3, PASS — routed Mid: ORDINARY_IMPLEMENTATION, an escalation guardrail in agent prose that text assertions only partly check. Verifier re-ran the packet's 16-file chain → exit 0; existing test files untouched, agent diffs pure insertions; orchestrator.md 715 lines. Artifact: .harness/evidence/M6-T1-verifier.log
- M6-AC1: test-criterion-rewording.py `PlanningChecksEveryCriterion.test_phrases_present`, `test_heading_inside_generating_milestones`
- M6-AC2: test-criterion-rewording.py `OrchestratorRewordsWithinFiveLimits.test_phrases_present`, `test_phrases_inside_blocking_section`, `test_existing_blocking_rules_kept`
- M6-AC3: test-criterion-rewording.py `FixCycleUsesTheSameLimits.test_phrases_present`, `test_orchestrator_heading_still_exists`
- M6-AC4: milestone validation below, for the reviewer to run once

### Validation
Milestone: `python3 .harness-dev/test-criterion-rewording.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M6-AC4) — to be run once by the reviewer.
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1 (full milestone, diff 5e24341..5b4d6fa): PASS — reviewer tier Mid (sonnet), reason HIGHEST_DIFF_TIER_MID; M6-AC1..AC4 all PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. Validation re-run by the reviewer: .harness/evidence/M6-review.log

### Review Cycles
0

### Follow-ups
- `agents/orchestrator.md` is at 715 of its 720-line cap after M6; the new rewording paragraph is wrapped at ~116 columns (packet asked ~80) to fit. M7 must also add orchestrator text (the Decisions record), so it will need to stay within 5 lines, tighten existing text, or raise the cap deliberately with a reason in `test-orchestrator-inventory.py`.

## M7 — Every rewording is recorded in the milestone and announced in the loop's DONE notification

Status: DONE

### Outcome
Each rewording is recorded in the milestone's `### Decisions` with the original wording, the new wording, the reason and "owner may revert", and the loop's DONE notification for that milestone carries one `reworded:` line per rewording, taken from the milestone record. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M7-AC1: The milestones template in `skills/implement/references/milestones-template.md` gains a `### Decisions` heading (with `scripts/check-state.py`, `examples/milestones.example.md` and existing tests kept consistent), and `agents/orchestrator.md` requires each rewording to be recorded there with the original wording, the new wording, the reason and "owner may revert" — text assertions in a `.harness-dev` test (FR9, AC7).
- [x] M7-AC2: A test in `.harness-dev/test-implement-loop.py` drives the loop driver over a step that sets a milestone `DONE` whose `### Decisions` holds two rewordings, and shows the DONE notification carries one `reworded:` line for each, taken from the milestone record; a milestone with no rewordings gets no `reworded:` line (FR9, AC7).
- [x] M7-AC3: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12).

### Baseline
64979de1c6979df8a6e45daff71f5b1e5c242ff5 on step-speed-and-fewer-stops (requirements Constraints name this branch, as for M1-M6; tree clean at pick-up)

### Evidence
- M7-T1 — template `### Decisions` + orchestrator record rule  Cheap attempt 1 BLOCKED (packet error: example state/milestones are not a matching pair) → packet corrected → Cheap attempt 2 PASS. Verifier: `python3 .harness-dev/test-rewording-record.py && python3 .harness-dev/test-orchestrator-inventory.py && python3 .harness-dev/test-state.py` exit 0 (4, 3, 13 OK); orchestrator.md 717 lines. Commit 6a0a54c. Artifact `.harness/evidence/M7-T1-verifier.log` (M7-AC1).
- M7-T2 — DONE notification `reworded:` lines  Mid attempt 3 PASS (routed Mid: ordinary implementation). Verifier: `python3 .harness-dev/test-implement-loop.py` exit 0, 100 OK; new test `test_done_notification_carries_one_reworded_line_per_rewording` drives the real driver. Artifact `.harness/evidence/M7-T2-verifier.log` (M7-AC2).

### Validation
Milestone validation for the reviewer to run once: `python3 .harness-dev/test-rewording-record.py`, `python3 .harness-dev/test-implement-loop.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M7-AC3, not yet run at milestone level).
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1 (full milestone, diff 64979de..2eb2ed1): PASS — reviewer tier Mid (sonnet), reason HIGHEST_DIFF_TIER_MID; M7-AC1..AC3 all PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. Validation re-run by the reviewer (no log saved).

### Review Cycles
0

### Decisions
None.

### Follow-ups
Size check at pick-up: 3 criteria; shape: M7-AC2 drives the real loop driver entry point; operational-complexity signals: none.

## M8 — A plain script runs the full browser suite for people and CI/CD and writes a report

Status: DONE

### Outcome
`scripts/full-suite.py` (Python standard library only, no AI) runs the project's full browser suite command from `full_suite_command` in `.harness/settings.json` or from `--command`, writes `.harness/full-suite/<timestamp>.md` (command, start time, duration, exit status, failing tests it can identify, log path), and exits non-zero when the suite fails; the README shows a pipeline call. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M8-AC1: A test in a new `.harness-dev/test-full-suite.py` runs `scripts/full-suite.py` with a fake passing suite command and shows exit 0 and a report under `.harness/full-suite/<timestamp>.md` holding the command, start time, duration, exit status and log path (FR13, AC10).
- [x] M8-AC2: A test runs it with a fake failing suite command that prints identifiable failing test names and shows a non-zero exit and those failing tests listed in the report (FR13, AC10).
- [x] M8-AC3: A test runs it with no `full_suite_command` in `.harness/settings.json` and no `--command` and shows a clear error message and exit status 2 (FR13, AC10).
- [x] M8-AC4: Tests show the command is taken from `full_suite_command` in `.harness/settings.json`, and from `--command` when given, and that the script imports only the Python standard library (FR13, AC10).
- [x] M8-AC5: `README.md` shows how to call `scripts/full-suite.py` from a pipeline so a failing suite fails the pipeline — text assertion; and every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12).

### Baseline
fd44e661924341456ceaae83917dbcbbd045c78b on step-speed-and-fewer-stops (requirements Constraints name this branch, as for M1-M7; tree clean at open). Size check: 5 criteria; shape: AC1-AC4 run the script as a CLI; operational-complexity signals: none.

### Evidence
- M8-T1 — full-suite script + tests   Mid (ORDINARY_IMPLEMENTATION), attempt 3, PASS — commit 62ce18e; .harness/evidence/M8-T1-verifier.log (6 tests OK). AC1 test_passing_run; AC2 test_failing_run; AC3 test_missing_command; AC4 test_settings_source, test_command_flag_wins, test_standard_library_only.
- M8-T2 — README pipeline section     Cheap, attempt 1, PASS — commit 2f7e9ea; .harness/evidence/M8-T2-verifier.log (9 tests OK). AC5 text assertion: ReadmePipelineTests.

### Validation
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.
For the reviewer: `python3 .harness-dev/test-full-suite.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M8-AC5; not yet run by this phase).

### Review
- Cycle 1 (full milestone, diff fd44e66..c67460d): PASS — reviewer tier Mid (sonnet), reason HIGHEST_DIFF_TIER_MID; M8-AC1..AC5 all PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. Validation re-run by the reviewer: .harness/evidence/M8-review.log.

### Review Cycles
0

### Follow-ups
- README says exit 2 means no suite command is configured; the script also exits 2 when `.harness/settings.json` cannot be read or parsed (M8-T2 verifier). Optional wording fix.
- `test_standard_library_only` uses `sys.stdlib_module_names`, which needs Python 3.10+ (reviewer cycle 1 note).

## M9 — The /harness:full-suite skill runs the script and turns a failing run into one fix milestone

Status: DONE

### Outcome
`/harness:full-suite` runs `scripts/full-suite.py`; on failure it adds one `TODO` fix milestone as the next milestone in `.harness/milestones.md` and `.harness/state.json`, with one criterion per failing test and one that the full browser suite passes, updating an existing open full-suite fix milestone instead of adding a second; it refuses to change the plan while the loop driver runs; on success it reports and changes nothing. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
- [x] M9-AC1: `skills/full-suite/SKILL.md` exists, runs `scripts/full-suite.py`, and on success reports the result and changes no harness file — text assertions in a `.harness-dev` test (FR14, AC11).
- [x] M9-AC2: On a failing run the skill adds one fix milestone as the next milestone, `TODO`, in both `.harness/milestones.md` and `.harness/state.json`, with one criterion "<test> passes" per failing test and one that the full browser suite passes; a `.harness-dev` test fills the skill's literal fix-milestone template for two fake failing tests into a fixture plan and shows `scripts/check-state.py` passes on the result (FR14, AC11).
- [x] M9-AC3: The skill refuses to change the plan while the loop driver is running (as `scripts/implement-loop.py status` reports it) and tells the owner to stop the loop first, and updates the failing-test list of an existing open full-suite fix milestone instead of adding a second — text assertions (FR14, AC11, edge case).
- [x] M9-AC4: Every `.harness-dev/test-*.py` file passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), including the orchestrator size check `.harness-dev/test-orchestrator-inventory.py` (AC12).

### Baseline
646cba02011cba53f504a24894a66551df4c0110 on step-speed-and-fewer-stops (existing branch, per this repository's convention: every milestone runs on it)

### Evidence
- M9-T1 — skill + test        Mid (ORDINARY_IMPLEMENTATION), attempt 3, PASS — commit 68855cf; verifier .harness/evidence/M9-T1-verifier.log (`python3 .harness-dev/test-full-suite-skill.py` exit 0, 5 tests OK; files within allowance; tests weakened NO).
- M9-AC1: test_frontmatter_and_script, test_success_path_changes_nothing.
- M9-AC2: TemplateFill.test_filled_template_passes_check_state (templates read from skills/full-suite/SKILL.md; filled M3 for two fake failing tests before M2; scripts/check-state.py exit 0).
- M9-AC3: test_refuses_while_loop_runs, test_updates_existing_open_fix_milestone.
- M9-AC4: reviewer cycle-1 run on HEAD 9a579f8 — every .harness-dev/test-*.py PASS (.harness/evidence/M9-review.log).

### Validation
For the reviewer: `python3 .harness-dev/test-full-suite-skill.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (M9-AC4; not yet run by this phase).
Planned: the milestone's `.harness-dev` test file(s) named in its criteria, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (AC12). No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review
- Cycle 1 (full milestone, diff 646cba0..9a579f8): PASS — reviewer tier Mid (sonnet), reason HIGHEST_DIFF_TIER_MID; M9-AC1..AC4 all PASS; 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. Validation re-run by the reviewer: .harness/evidence/M9-review.log.

### Review Cycles
0

### Follow-ups
- test_refuses_while_loop_runs asserts the bare word "status", which appears elsewhere in SKILL.md; a tighter phrase would be stronger (M9-T1 verifier).
- The fix-milestone markdown template includes ### Decisions, following skills/implement/references/milestones-template.md; the packet heading list had omitted it.
- README.md does not mention /harness:full-suite; out of M9 criteria.
