# M36 review, cycle 1

Verdict: CHANGES REQUIRED

Range: `b126d510bf8d09e12fe61a38e4d1e19ddd892bb1..HEAD` (4ff00d1). Architecture: none. Design: none.

## Validation

Every `.harness-dev/test-*.py` was run once with a temporary HOME. All passed, with no `FAIL` lines. This includes `test-review-runs.py` (38 tests) and the three shared-fake telemetry tests (27, 16 and 20). Log: `.harness/evidence/M36-review.log`. No browser suite applies (no page affected, no browser tests run). There is no separate build or type-check step.

## Acceptance criteria

Acceptance Criterion:
M36-AC1: the review writes `run-reviews/<today>.md`, then `-2`, from main and feature-worktree checkouts into one folder, and records the review date.

Implementation Evidence:
`scripts/review-runs.py` `write_report` and `review` (state update).

Test Evidence:
`ReportFiles.test_reports_review_date_and_nothing_else_changes`, `test_first_report`.

Result:
PASS

Acceptance Criterion:
M36-AC2: every FR83 section with figures equal to hand-computed values, trace links, narrowing, and the no-data case.

Implementation Evidence:
`scripts/review_report.py`, `scripts/telemetry_read.py`.

Test Evidence:
`Figures`, `Narrowing`, `Coverage` and `NoData` pass. Their fixtures do not use the shapes real producers and agents emit for two of the figures (findings F1 and F2), and those two figures are wrong on real data.

Result:
FAIL

Acceptance Criterion:
M36-AC3: the skill is owner-run, reads each cited trace in full, states evidence, benefit and risk, and closes correctly.

Implementation Evidence:
`skills/review-runs/SKILL.md`.

Test Evidence:
`ReviewSkillText`.

Result:
PASS

Acceptance Criterion:
M36-AC4: only the new report and the review date change.

Implementation Evidence:
`scripts/review-runs.py` (writes only the report and `state.json`; no bytecode written); `telemetry_read.py` sends GET requests only.

Test Evidence:
`test_reports_review_date_and_nothing_else_changes` (path, mode and content snapshots of both checkouts, the plugin copy and the per-user folder).

Result:
PASS

Acceptance Criterion:
M36-AC5: nothing in the agents, implement skills or the loop prompt runs the review.

Implementation Evidence:
No mention in the diff or in those files.

Test Evidence:
`ReviewRunsStaysOutOfTheLoop`.

Result:
PASS

## Findings

### F1

Severity:
IMPORTANT

Problem:
"Review cycles beyond the first" does not count a later review cycle that passes. A `PASS` return says `Report: NONE`, so the real `review-verdict` event has `review_cycle: None` (and `milestone: None`). `cycle()` reads that as 0.

Evidence:
`scripts/review_report.py`, `_problems` (`cycle`, `cycles`); `scripts/telemetry_events.py` `_review_verdict` (cycle parsed only from the report file name); `agents/reviewer.md` ("On `PASS`, write no report ... `Report: NONE`"). Reproduced by passing two returns through the real `_review_verdict` and then `_problems`: cycle 1 `CHANGES REQUIRED` followed by a cycle 2 `PASS` gives a count of 0. The fixture in `.harness-dev/test-review-runs.py` hand-writes `review_cycle` on every verdict, all `CHANGES_REQUIRED`, so this case is never exercised.

Why it matters:
One failed review, a fix, then a pass is the normal shape of a second cycle. The report would say 0 for the most common occurrence of this FR83 problem, and M37 and M38 will compare that figure across versions.

Suggested correction:
Derive the cycle for a verdict that has none. For each milestone (project, checkout, id), a verdict that follows a `CHANGES REQUIRED` verdict of cycle n is cycle n+1. Decide how a `PASS` is handled when the earlier verdict falls before the period (for example, read the milestone's earlier verdicts). Add a test that builds its events with `telemetry_events._review_verdict`, including a passing second cycle.

### F2

Severity:
IMPORTANT

Problem:
Orchestrator continuations are mostly not counted. `says_continue` accepts `CONTINUE` only on a `Result:` or `Status:` line, but `agents/orchestrator.md` defines no such line for this return (it says only "return `CONTINUE`"). Real orchestrators answer with `CONTINUE: ...` or `CONTINUE — ...`.

Evidence:
`scripts/telemetry_read.py` `says_continue`; `agents/orchestrator.md` line 656. A local, read-only scan of this project's own subagent transcripts, applying `says_continue` to each final answer, matched only 2 of 6 orchestrator `CONTINUE` returns. The missed ones begin, for example, `CONTINUE: M15, fix cycle 1 (continuation 1)...` and `CONTINUE — M15 fix cycle 1 (continuation 3) is not finished.`

Why it matters:
"Continuations" is an FR83 figure. It is under-reported on the owner's real data, while the fixtures (`**Status: CONTINUE.**`) pass.

Suggested correction:
Also accept an answer whose first non-empty line, after stripping Markdown, starts with the upper-case word `CONTINUE`. Keep the current `Result:`/`Status:` rule for workers. Add fixtures using the two real shapes above, and a negative one where prose merely mentions the word.

### F3

Severity:
OPTIONAL

Problem:
A full review sets `reviewed_to` to "now". A record that started before then but had not been sent yet (a model call or tool call still in progress in a live session) is in no later default review. The recorded follow-up covers only records already in the outbox.

Evidence:
`scripts/review-runs.py` `review`; `scripts/telemetry_records.py` `_process` (the last message and unfinished tool calls are held back, and keep their earlier start time).

Why it matters:
A review run while a loop is working silently loses a few records, including possible tool errors.

Suggested correction:
Record this as a known limit, or end the default period a safe margin before now.

### F4

Severity:
OPTIONAL

Problem:
"Average per milestone" includes milestones whose calls are all unpriced, at $0.

Evidence:
`scripts/review_report.py` `_spend` (`costs` line).

Why it matters:
The average is understated, although the table shows such milestones as `unpriced`.

Suggested correction:
Leave all-unpriced milestones out of the average and say how many were left out.

### F5

Severity:
OPTIONAL

Problem:
"Records Langfuse refused" is an all-time count inside a report for one period, and unlike the dropped count it does not say so.

Evidence:
`scripts/review-runs.py` `refused_records`; `scripts/review_report.py` `_coverage`.

Why it matters:
The owner may read old refusals as gaps in the current period.

Suggested correction:
Label the line "since telemetry was set up".
