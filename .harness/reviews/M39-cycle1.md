# M39 review, cycle 1

Verdict: CHANGES REQUIRED

Range: e1bacde8bed3a2ceb51ed633af9455ce5e11c810..54af714013046942c364470a46747579031c9ce0

## Validation run by this review

`for f in .harness-dev/test-*.py; do python3 "$f"; done` (all 61 files, not stopping at the first failure). Output: `.harness/evidence/M39-review.log`.

Result: 60 files exit 0. One fails: `.harness-dev/test-telemetry-events.py` (8 tests, 1 failure). The exact AC5 command, which stops at the first failure, therefore exits 1.

No browser tests: no page affected.

## Acceptance criteria

Acceptance Criterion:
M39-AC1: the nudge prints one line at 10 milestones or 7 days; nothing at 9 milestones and 6 days, when telemetry is off or with no config.

Implementation Evidence:
`scripts/telemetry-nudge.py` `reason`, `nudge`

Test Evidence:
`.harness-dev/test-telemetry-nudge.py` classes `Due` and `Silent`; passes in this run

Result:
PASS

Acceptance Criterion:
M39-AC2: no second line on the same day; a line again the next day.

Implementation Evidence:
`scripts/telemetry-nudge.py` `nudge` (`nudge_day` under `nudge.lock`)

Test Evidence:
`test_once_a_day`, `test_two_processes_at_once_print_one_line`

Result:
PASS

Acceptance Criterion:
M39-AC3: the DONE step's closing message includes the line.

Implementation Evidence:
`skills/implement/SKILL.md` step 6 of "Finalising a passing milestone", and the hand-back sentence in "Closing the milestone branch"

Test Evidence:
`.harness-dev/test-telemetry-nudge.py` class `DoneStep`

Result:
PASS

Acceptance Criterion:
M39-AC4: README documents the telemetry batch.

Implementation Evidence:
`README.md` "Telemetry and reviewing runs"; port, status, off/on and verdict statements agree with `scripts/telemetry.py` and `skills/review-runs/SKILL.md`

Test Evidence:
`.harness-dev/test-readme-telemetry.py`; passes in this run

Result:
PASS

Acceptance Criterion:
M39-AC5: with no telemetry config, every `.harness-dev/test-*.py` passes, with pre-batch tests unchanged.

Implementation Evidence:
none; one test file fails against this commit

Test Evidence:
`.harness/evidence/M39-review.log`: FAIL `NoAgentAsksForTelemetryTests.test_only_telemetry_and_review_runs_skills_mention_it`. The pre-batch half is covered by `.harness/evidence/M39-T3-prebatch.log` (original `test-implement-loop.py`, 115 OK).

Result:
FAIL

## Findings

Severity:
BLOCKER

Problem:
The new DONE step puts the word "telemetry" into `skills/implement/SKILL.md`, through the script name `telemetry-nudge.py`. The existing guard from M33 allows that word only under `skills/telemetry/` and `skills/review-runs/`, so it now fails.

Evidence:
`skills/implement/SKILL.md:381`; `.harness-dev/test-telemetry-events.py:208-222`; `.harness/evidence/M39-review.log` ("First extra element 0: 'skills/implement/SKILL.md'"). Line 381 is the only match in that file. The T1 test command (`.harness/tasks/M39-T1.md`) did not include this test file, and the whole loop had not been run before this review.

Why it matters:
M39-AC5 is not met and the project's test suite fails. The guard protects FR74: no agent is asked to report telemetry.

Suggested correction:
Rename the script so that its path does not contain "telemetry" or "langfuse" (for example `scripts/review-nudge.py`; it must not contain `review-runs` either, per `ReviewRunsStaysOutOfTheLoop`). Update step 6 of the skill and `SCRIPT`, the module loading and the command string in `.harness-dev/test-telemetry-nudge.py`. Keep the guard in `test-telemetry-events.py` as it is rather than widening it. Then run `test-telemetry-events.py`, `test-telemetry-nudge.py` and `test-review-runs.py`.

## For the fix cycle

Failed last cycle: `.harness-dev/test-telemetry-events.py`
