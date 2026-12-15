# M14 review, cycle 1: CHANGES REQUIRED

## Acceptance criteria
- M14-AC1: PASS. RESULT_INSTRUCTION (scripts/implement-loop.py), skills/implement-loop/SKILL.md, agents/orchestrator.md (719 lines), skills/tidy/SKILL.md; tests TestNeverRunByLoopOrOrchestrator in .harness-dev/test-tidy.py.
- M14-AC2: PASS. README.md section "Tidying spare copies: /harness:tidy" and Workflow item 10; tests TestReadme.
- M14-AC3: PASS. `git diff 0f6e2a7 HEAD -- skills/combine-features/ scripts/combine-features.py` and the same from be5df50 both print 0 bytes.
- M14-AC4: FAIL. The whole suite stops at .harness-dev/test-combine-features.py: 1 failure in 118 tests (test_orchestrator_never_invokes_combine).

## Findings

Severity:
BLOCKER

Problem:
The orchestrator.md edit rewrote the sentence "Never invoke `/harness:combine-features` either." into "Never invoke `/harness:combine-features` or `/harness:tidy` either.". The M12 test `TestOwnerOnlyText.test_orchestrator_never_invokes_combine` asserts the old exact sentence, so it now fails. The full-suite loop (M14-AC4) exits 1.

Evidence:
.harness-dev/test-combine-features.py:786 (assertIn "Never invoke `/harness:combine-features` either."); agents/orchestrator.md line 86. Neither task verifier ran test-combine-features.py.

Why it matters:
M14-AC4 requires every .harness-dev/test-*.py to pass. This is a regression in an existing test that the milestone did not touch.

Suggested correction:
Keep the existing sentence intact so the combine test still passes, and add the tidy rule as a separate sentence in the same bullet. For example: "Never invoke `/harness:combine-features` either. Never invoke `/harness:tidy` either." Update the new assertion in .harness-dev/test-tidy.py (test_orchestrator_never_invokes_tidy_and_stays_within_720_lines) to match. If this adds a line, orchestrator.md must stay within 720 lines, so wrap carefully. Do not edit test-combine-features.py, since combine-features is meant to be unchanged across the batch. Then rerun the full loop.

Severity:
OPTIONAL

Problem:
README line "copy's branch is never deleted, renamed or moved. If a removal fails, the skill reports the" runs past the wrap width. The milestone's Follow-ups already notes this.

Evidence:
README.md tidy section.

Why it matters:
Cosmetic only.

Suggested correction:
Rewrap the paragraph.
