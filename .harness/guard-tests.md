# Guard tests

Tests that pin an exact list, shape or registry — every registered route, the
exact public methods of a module, a full-object match on a shared type. A task
that changes an area one of these covers runs it before hand-back.

The harness keeps this file at `.harness/guard-tests.md` in the project: it seeds it by
scanning the project's tests, and adds a test when a review finds the milestone broke
it. It is a plain file — the owner may edit, add or remove entries at any time.

One entry per test:

- `<test file or test id>` — covers: <area, files or directories> — reason: <why it is a guard, or the review finding that added it>

## Tests

- `.harness-dev/test-implement-loop.py::test_builder_returns_locked_down_command` — covers: `scripts/implement-loop.py` `DENY_RULES` and the step-session environment — reason: asserts the exact deny-rule list and the exact environment dict.
- `.harness-dev/test-implement-loop.py::test_check_session_is_built_like_a_step_session` and the `REQUIRED_DENY` list — covers: `scripts/implement-loop.py` session command line, `RESULT_INSTRUCTION` and deny rules — reason: asserts the appended system prompt equals `RESULT_INSTRUCTION` and every required deny rule is present.
- `.harness-dev/test-implement-loop.py` notification label assertions (`test_check_subcommand_reports_without_starting`, `test_loop_announces_each_milestone_start_and_finish_once_in_order` and the `[{project.name}] ` label checks after them) — covers: `scripts/implement-loop.py` `prepare_message` and every notification text — reason: pins the exact `[<project>] ` label and message prefixes.
- `.harness-dev/test-orchestrator-inventory.py` — covers: `agents/orchestrator.md` — reason: caps the file at 720 lines (currently at the cap) and checks its inventory.
- `.harness-dev/test-state.py` — covers: `scripts/check-state.py`, `scripts/migrate-state.py`, `.harness/state.json` shape — reason: full-object matches on migrated state (`as_built`, criteria statuses, requirement map).
- `.harness-dev/test-combine-features.py::TestOwnerOnlyText.test_orchestrator_never_invokes_combine` — covers: `agents/orchestrator.md` Rules bullet "Never invoke `/harness:combine-features` either." and the 720-line cap — reason: M14 cycle-1 F1 BLOCKER, the M14 edit rewrote that exact sentence and broke this test.
- `.harness-dev/test-combine-features.py::TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features` — covers: `skills/implement/SKILL.md`, `skills/implement-loop/SKILL.md`, `skills/full-suite/SKILL.md`, `agents/orchestrator.md`, `agents/worker.md`, `agents/verifier.md`, `agents/reviewer.md` (no `.features/`; no `feature/` outside implement SKILL.md and orchestrator.md) — reason: M15 cycle-1 F1 BLOCKER, M15's orchestrator and implement-skill text added `feature/` and broke this test.
- `.harness-dev/test-review-runs.py::ReviewRunsStaysOutOfTheLoop` — covers: `agents/`, `skills/implement/`, `skills/implement-loop/`, the prompt `scripts/implement-loop.py` appends — reason: none of them may contain `review-runs` (M36-AC5).
- `.harness-dev/test-telemetry-events.py::NoAgentAsksForTelemetryTests.test_only_telemetry_and_review_runs_skills_mention_it` — covers: every file under `agents/` and `skills/` except `skills/telemetry/` and `skills/review-runs/` (none may contain `telemetry` or `langfuse`, script names included) — reason: M39 cycle-1 F1 BLOCKER, the DONE step named `scripts/telemetry-nudge.py` in `skills/implement/SKILL.md` and broke this test.
