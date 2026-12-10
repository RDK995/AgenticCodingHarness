# M15 review, cycle 1 — CHANGES REQUIRED

Validation run by reviewer: `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`
(log: .harness/evidence/M15-review.log). test-milestone-branch (11), orchestrator-inventory (3),
commit-discipline (6) pass; `test-combine-features.py` FAILS (118 run, 2 failures).

| Criterion | Result |
|---|---|
| M15-AC1 | PASS (scripts/milestone-branch.py; TestBranchChoice) |
| M15-AC2 | PASS (stop path read-only; 3 stop tests) |
| M15-AC3 | PASS (orchestrator.md 720 lines; text tests pass) |
| M15-AC4 | PASS (SKILL.md closing text and STOPPED branch; text tests pass) |
| M15-AC5 | FAIL (whole suite not green) |

## Finding 1
Severity: BLOCKER

Problem: `.harness-dev/test-combine-features.py` `TestNoFeatureProject.test_everyday_skills_and_agents_do_not_require_features` fails for `skills/implement/SKILL.md` and `agents/orchestrator.md`. It asserts those files never contain the string `feature/` or `.features/`. M15's required text (AC3, AC4) names `feature/<name>` in both.

Evidence: .harness-dev/test-combine-features.py:488-505; log .harness/evidence/M15-review.log lines 13-30. Neither T1 nor T2 verifier ran the whole `test-combine-features.py` (only `TestOwnerOnlyText`).

Why it matters: M15-AC5 requires every `.harness-dev/test-*.py` to pass. The milestone cannot be DONE. The test also encodes a real constraint (everyday skills do not depend on feature worktrees) that M15 now deliberately relaxes, so the test must be updated, not ignored.

Suggested correction: Narrow the test. Drop `feature/` from the forbidden strings for `skills/implement/SKILL.md` and `agents/orchestrator.md` (keep `.features/`, which neither file now contains, and keep both strings forbidden for the other five files). Optionally assert those two files do not require the feature workflow. Record the change under the milestone's Decisions. Then rerun the whole suite.

## Finding 2
Severity: OPTIONAL

Problem: When `feature/<name>` does not exist, the stop sentence says `/harness:combine-features` can catch it up, which it cannot. The milestone already lists this as a follow-up, and it is outside the criteria.

Evidence: scripts/milestone-branch.py stop_sentence, first branch.

Why it matters: Misleading advice to the owner.

Suggested correction: Word that case differently (for example, "feature/<name> does not exist").
