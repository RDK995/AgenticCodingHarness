# M11 review, cycle 1 (d4e9954..HEAD)

Verdict: CHANGES REQUIRED

| Criterion | Result | Implementation evidence | Test evidence |
|---|---|---|---|
| M11-AC1 | PASS | scripts/archive-milestones.py plan() | test_ac1_archives_all_but_last_settled; test-archive-milestones.py 16 OK (re-run) |
| M11-AC2 | PASS | scripts/archive-milestones.py (never touches state.json) | test_ac2_blocked_active_deferred_split_and_combined, test_deferred_last_settled_stays_full_predecessor_archived |
| M11-AC3 | PASS | plan() longer-stub branch, lost-line refusal, wc -l prints | six AC3 tests, all OK on re-run |
| M11-AC4 | PASS | .harness/milestones.md: M1-M9 stubs, M10-M12 full; archive M4-M9 byte-equal to d4e9954 sections (re-checked); check-state.py "OK: 12 milestone(s)" | .harness/evidence/M11-T3-line-check.py (238/238 lines) |

Every M11 criterion passes on its own evidence. The finding below comes from the milestone-wide command.

## Finding 1

Severity:
IMPORTANT

Problem:
The milestone-wide command `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` fails. `.harness-dev/test-design-skill.py` has 4 failures. test_readme_entry and test_requirement_text expect "canvas link ... artboard" wording, but `skills/design/SKILL.md` now says "artifact link". All other test files I ran passed.

Evidence:
`.harness-dev/test-design-skill.py:120` and `:139`. `skills/design/SKILL.md` step 11 and step 12. Neither file is in the M11 diff. The mismatch comes from commits cb900ae and 9998ae3, which are older than the M11 baseline.

Why it matters:
This is the stated completion command. A failure anywhere in the whole suite is a finding, even when the test belongs to another milestone. A red suite hides future regressions.

Suggested correction:
Update the stale assertions in test-design-skill.py to the current "artifact link" wording. The skill text itself looks deliberate. Alternatively, the owner may record the failure as known and out of scope for M11.
