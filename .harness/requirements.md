# Requirements

## Goal

Make each harness loop step faster and stop the loop asking the owner avoidable
questions, without reducing accuracy or quality. Evidence and measurements:
`.harness-dev/notes/2026-12-06-step-speed-analysis.md` (findings 1, 2, 3 and the
"criterion contradictory, unreachable or untestable" stop pattern), plus the owner's
request for page-level browser testing (6 Dec 2026).

## Functional Requirements

- [FR1] Longer command ceiling in loop sessions. The loop driver
  (`scripts/implement-loop.py`) sets `BASH_MAX_TIMEOUT_MS=1800000` (30 minutes) in
  every step session's environment. `start` takes an option to change the value, and
  the value used is recorded in `.harness/loop/config.json`.
- [FR2] Long commands run as one blocking call. Worker, verifier and reviewer run a
  long test or build command as a single foreground Bash call whose `timeout` covers
  it, up to the session's ceiling (read from `BASH_MAX_TIMEOUT_MS`; 600000 ms when it
  is unset). They never run a suite as serial shards to fit under a limit, and never
  wait on a run with fixed sleeps or repeated polling. A command expected to exceed
  the ceiling is split only into pieces that each fit, each run as one blocking call.
  This replaces the fixed "explicit timeout of 600000" rule in `agents/worker.md` and
  `agents/verifier.md`.
- [FR3] Re-reviews run the correction's tests. A second or later review cycle runs:
  the build and type checks; the unit tests related to the files the correction diff
  (`<Pre-correction>..HEAD`) changes; every test that failed in the previous cycle;
  and browser tests by the FR10 page rule applied to the correction diff. It runs the
  whole unit suite only when the correction touches shared test set-up, fixtures or
  test config, and says why.
- [FR4] Related tests before hand-back. A worker, and then its verifier, run the task
  packet's `Tests` plus the tests related to the files the task changed (the
  project's related-test command where its test runner has one, for example
  `vitest related` or `jest --findRelatedTests`; otherwise the test files that import
  a changed file) and every guard test (FR5) covering a changed area.
- [FR5] Harness-kept guard-test list. The harness keeps `.harness/guard-tests.md`
  in the project: tests that pin an exact list, shape or registry (every registered
  route, the exact public methods of a module, a full-object match on a shared type).
  It is seeded on first use by scanning the project's tests for such patterns. Whenever
  a review's blocking finding is an existing test outside the task's files that the
  milestone broke, the orchestrator adds that test with the finding as its reason. It
  is a plain file the owner can read and edit.
- [FR6] Guard tests in a task's allowed files. When a task adds to an area that a
  guard test pins, the orchestrator lists that guard test under the task packet's
  `Files Allowed To Change` and states why in its constraints.
- [FR7] Criteria checked at planning. When milestones are generated, every acceptance
  criterion must name how it is tested (a test, a command or a recorded check), be
  reachable in the project as it stands or after the milestone's own work, and not
  contradict another criterion in the plan. A criterion that fails is reworded before
  the plan is written, within the FR8 limits; one that cannot be fixed within them is
  a planning question for the owner.
- [FR8] Reword at pick-up instead of stopping. When a milestone is found, at pick-up
  or mid-build, to have a contradictory, unreachable or untestable criterion, the
  orchestrator applies its own recommended rewording and carries on, without setting
  the milestone `BLOCKED`, only if all hold: the requirement's intent is unchanged;
  no number or threshold is loosened; no check is dropped; it touches nothing about
  security, authentication, money or privacy; it does not contradict
  `.harness/requirements.md`. Otherwise the existing escalation rules apply unchanged.
- [FR9] Rewordings are recorded and announced. Each rewording is recorded in the
  milestone's `### Decisions` with the original wording, the new wording, the reason
  and "owner may revert". The loop's DONE notification for that milestone carries a
  short `reworded:` line for each one.
- [FR10] Page-level browser testing is the default for every project. In tasks and
  in every review cycle, browser (end-to-end) tests run only for: (a) pages whose own
  files changed; (b) every page that uses a changed shared part (component, layout,
  stylesheet); (c) every page that shows data from changed server, engine or rules
  code. When no page is affected, no browser tests run, and the review says so. A
  browser test file the diff adds or changes always runs. First-review rules for unit
  tests, type checks and the build are unchanged.
- [FR11] Harness-kept page-to-test map. The harness keeps `.harness/page-tests.md`
  in the project, mapping each page to the browser test files that cover it. It is
  seeded by scanning the browser tests for the pages they visit and updated whenever a
  task adds or changes a browser test. Orchestrator, worker, verifier and reviewer use
  it, together with import search, to apply FR10. The owner can read and edit it.
- [FR12] No automatic full browser run, except a per-batch full run the owner opts
  into. The harness never runs the whole browser suite automatically, with one
  exception: each time milestones are planned (a planning pass, which is a batch),
  the harness asks the owner whether to run the full browser suite once, in the review
  of the batch's last milestone. The question is carried in the planning hand-back the
  loop already stops on, so it adds no extra stop. Only an explicit "yes" turns it on,
  recorded as the first line of the batch's last milestone's `### Validation`:
  `Full suite: runs here (end of batch) — owner chose on <date>`. Without a yes, the
  batch stays page-level. The `.harness/settings.json` `full_suite` values
  (`per_batch`, `on_request`) and the `Deferred suite:` and
  `Full suite: requested by the human on <date>` Validation lines are retired: no
  longer written or honoured. `full_suite_command` stays, as the command the per-batch
  run and the full-run script (FR13) use.
- [FR13] Full-run script for people and CI/CD. `scripts/full-suite.py` (Python
  standard library only; no AI) runs the project's full browser suite command, taken
  from `full_suite_command` in `.harness/settings.json` or from `--command`, and
  writes a report to `.harness/full-suite/<timestamp>.md`: the command, start time,
  duration, exit status, the failing tests it can identify, and the log path. It exits
  non-zero when the suite fails, so a pipeline fails. The README shows how to call it
  from a pipeline.
- [FR14] `/harness:full-suite` skill. The skill runs the FR13 script. On failure it
  adds one fix milestone to the plan as the next milestone (`TODO`, in
  `.harness/milestones.md` and `.harness/state.json`, passing
  `scripts/check-state.py`), with one acceptance criterion per failing test
  ("<test> passes") and one that the full browser suite passes. It refuses to change
  the plan while the loop driver is running and says to stop the loop first. On
  success it reports and changes nothing.

## Acceptance Criteria

- AC1 (FR1): every step session's environment carries `BASH_MAX_TIMEOUT_MS=1800000`
  by default, and the `start` option's value when given; the value is in
  `config.json` — proven in `.harness-dev/test-implement-loop.py`.
- AC2 (FR2): `agents/worker.md`, `agents/verifier.md` and `agents/reviewer.md`
  require a single blocking call with a timeout up to the session ceiling and forbid
  serial shards and sleep or poll waits; the fixed 600000 rule is gone — text
  assertions in a `.harness-dev` test.
- AC3 (FR3): `agents/reviewer.md` (and `agents/references/fix-cycle.md` where it
  sets the second cycle's inputs) states the second-cycle test set and the
  shared-test-set-up exception — text assertions.
- AC4 (FR4): `agents/worker.md` and `agents/verifier.md` require related tests and
  the relevant guard tests — text assertions.
- AC5 (FR5, FR6): `agents/orchestrator.md` has the seed, grow-on-finding and
  allowed-files rules, and a template for `.harness/guard-tests.md` exists under
  `skills/implement/references/` — text assertions.
- AC6 (FR7): `agents/references/planning.md` requires each criterion's test method,
  a reachability check and a contradiction check — text assertions.
- AC7 (FR8, FR9): `agents/orchestrator.md`'s blocking section allows rewording only
  within the five limits and requires the Decisions record; a loop test shows the DONE
  notification carries `reworded:` lines taken from the milestone record.
- AC8 (FR10, FR11): orchestrator, worker, verifier and reviewer text states page
  rules (a), (b), (c), the no-page-means-no-browser-tests rule and the use of
  `.harness/page-tests.md`; a template for it exists — text assertions.
- AC9 (FR12): planning text asks the per-batch question in the planning hand-back
  and records only an explicit yes as the `Full suite: runs here (end of batch) —
  owner chose on <date>` line; the reviewer runs the full browser suite only on that
  line; no agent text writes or honours the retired `full_suite` values or the
  `Deferred suite:` / `Full suite: requested by the human` lines; the orchestrator
  size check (`test-orchestrator-inventory.py`) still passes.
- AC10 (FR13): script tests with a fake suite command prove a passing run (exit 0,
  report written), a failing run (non-zero exit, failing tests listed in the report),
  a missing command (clear error, exit 2), and both command sources (settings and
  `--command`).
- AC11 (FR14): tests prove the skill text adds one fix milestone with per-test
  criteria that passes `check-state.py`, refuses while the loop driver is running,
  updates an existing open full-suite fix milestone instead of adding a second, and
  changes nothing on success.
- AC12: every `.harness-dev/test-*.py` file passes.

## Constraints

- Stack-agnostic: harness rules name tools and commands only as examples.
- No new runtime infrastructure beyond the two project markdown files
  (`guard-tests.md`, `page-tests.md`), the full-run script and the skill.
- Keep agent instruction files within their existing size checks.
- Built in the `~/Tools/harness-in-dev` worktree on branch
  `step-speed-and-fewer-stops`, starting from PR #31's branch
  (`harness-design-and-handback-guards`). The stable harness in
  `~/Tools/AgenticCodingHarness` is what existing projects load and what builds this
  work; nothing here changes it until the owner merges.

## Non-Goals

- Flaky-test handling, the scripted-match migration, step-deadline awareness,
  running the as-built drawing alongside review, and parallel tasks (findings 4-7 in
  the analysis notes).
- Changing first-review rules for unit tests, type checks or the build.
- Other stop patterns: cosmetic design approvals, new requirements arriving mid-plan,
  balance baselines.
- Any automatic full browser run other than the owner-chosen per-batch run.

## Edge Cases

- A command expected to take longer than the 30-minute ceiling: split into pieces
  that each fit; never serial shards of one run.
- No related-test command for the project's test runner: use the test files that
  import a changed file.
- Empty or missing `guard-tests.md` or `page-tests.md`: seed it; if the scan finds
  nothing, carry on.
- A change with no page impact: no browser tests; the review states that.
- A shared part used by most pages: most of the browser suite runs; accepted.
- A rewording needed during a fix cycle: the same FR8 limits apply.
- The owner restarts the loop after planning without answering the per-batch
  question: no full run for that batch.
- The full-run script with no command configured and no `--command`: a clear error
  and exit 2.
- `/harness:full-suite` run while an earlier full-suite fix milestone is still
  `TODO`: update that milestone's failing-test list rather than add a second one.

## Decisions / Clarifications

Owner, 6 Dec 2026:

- Command ceiling for loop sessions: 30 minutes (not 60), changeable on `start` as
  the suite grows.
- Re-review: the correction's tests and the previous failures; widened by shared
  test set-up for unit tests, and by FR10 for browser tests; never an automatic full
  browser run.
- Guard-test list: kept by the harness (seeded by a scan, grown from review
  findings), not owner-maintained, and not replaced by a full unit run before every
  review.
- Rewording limit: same intent, nothing loosened, no dropped check; security,
  authentication, money and privacy always stop.
- Browser tests: page-level for every project by default. A server, engine or rules
  change runs the tests of the pages that show that data; a shared part runs every
  page that uses it.
- Full browser suite: never automatic in the harness, except a per-batch full run
  the owner is asked about at each planning pass ("Have it as an option to be asked
  when a batch is created"). Otherwise run by the owner through a skill, or in CI/CD
  through a plain script the skill wraps. A failing full run adds one fix milestone.
- Development happens in a separate `harness-in-dev` worktree so existing projects
  keep using the stable harness, and the stable harness builds the new version.

Decided by Claude (minor, owner not asked):

- The ceiling is set in the session environment by the driver rather than through an
  `env` block in `--settings`, because the docs do not confirm the latter reaches Bash.
- The `per_batch` and `on_request` settings are retired: the per-batch question and
  page-level default replace them.
- A second failing full run updates the existing open fix milestone.
- An unanswered per-batch question means no full run.

## Open Questions

None
