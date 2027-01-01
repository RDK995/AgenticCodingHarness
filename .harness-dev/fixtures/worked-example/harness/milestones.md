# Milestones

## M1 — A text file's words are counted from the command line

Status: DONE

Detail: `.harness/archive/M1.md`

## M2 — Bad input and bad invocations fail cleanly, and the whole suite proves every requirement

Status: DONE

### Outcome
Files with invalid UTF-8 are still counted with the bad bytes skipped (FR3); a missing, directory or unreadable path gives one error line naming it on stderr and exit 1 (FR4); a wrong argument count gives one usage line on stderr and exit 1 (FR5); none of these print to stdout or show a traceback. `python3 -m unittest` then covers and passes every requirements acceptance criterion AC1–AC9 (AC10).

### Architecture
N/A

### As-Built
N/A — no `.harness/architecture.md`, so no as-built record.

### Acceptance Criteria
- [x] M2-AC1: For a file containing the bytes `b"alpha \xff\xfe beta"`, the tool exits 0, stdout is exactly `2\n` (`alpha` and `beta` counted, the invalid bytes skipped), stderr shows no traceback — checked by a subprocess `unittest` test. (AC6; FR3)
- [x] M2-AC2: For a path that does not exist, stderr is a single line containing the path, stdout is empty, there is no traceback, and the exit status is 1 — checked by a subprocess `unittest` test. (AC7; FR4)
- [x] M2-AC3: For a path that is a directory, stderr is a single line containing the path, stdout is empty, there is no traceback, and the exit status is 1 — checked by a subprocess `unittest` test. (AC8; FR4)
- [x] M2-AC4: For a file whose read permission is removed, stderr is a single line containing the path, stdout is empty, there is no traceback, and the exit status is 1 — checked by a subprocess `unittest` test that is skipped (with a stated reason) when running as root, where permissions are not enforced. (FR4)
- [x] M2-AC5: Run with no arguments, and run with two arguments, the tool prints a single usage line to stderr, nothing to stdout, no traceback, and exits 1 — checked by subprocess `unittest` tests for both cases. (AC9; FR5)
- [x] M2-AC6: `python3 -m unittest` run from the project root discovers and passes tests covering AC1–AC9 (M1-AC1..M1-AC5 and M2-AC1..M2-AC5) — checked by running that command and mapping each AC to a named test. (AC10; all FRs)

### Baseline
7385b134059130822120bee1a080348727f35fcf on m2-bad-input

### Evidence
- T1 — FR3-FR5 bad input and invocation handling + tests: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS: python3 -m unittest -v test_wordcount exit 0, 11 tests OK, files in scope, no tests weakened. Logs: `.harness/evidence/M2-T1-verifier.log`.
- M2-AC1: test_wordcount.WordCountTests.test_ac6_invalid_utf8 passed (verifier, .harness/evidence/M2-T1-verifier.log)
- M2-AC2: test_wordcount.WordCountTests.test_ac7_missing_file passed (verifier, .harness/evidence/M2-T1-verifier.log)
- M2-AC3: test_wordcount.WordCountTests.test_ac8_directory passed (verifier, .harness/evidence/M2-T1-verifier.log)
- M2-AC4: test_wordcount.WordCountTests.test_fr4_permission_denied passed at uid 501, skipIf root with stated reason (verifier, .harness/evidence/M2-T1-verifier.log)
- M2-AC5: test_wordcount.WordCountTests.test_ac9_no_arguments and test_ac9_two_arguments passed (verifier, .harness/evidence/M2-T1-verifier.log)
- M2-AC6: Mapping: AC1-AC5 -> test_ac1_hello_world..test_ac5_utf8_em_dash; AC6 -> test_ac6_invalid_utf8; AC7 -> test_ac7_missing_file; AC8 -> test_ac8_directory; AC9 -> test_ac9_no_arguments, test_ac9_two_arguments. Full 'python3 -m unittest' discovery run is the reviewer's milestone validation.

### Validation
- Milestone validation: `python3 -m unittest` from the project root (exit 0; the tests for AC1–AC9 are discovered and pass).

### Review
- Cycle 1: PASS — tier Mid (sonnet), reason REVIEW_FLOOR (only task was Cheap), full-milestone scope, diff `7385b13..af9964d`. Per-criterion: M2-AC1..M2-AC6 all PASS. Findings: 0 BLOCKER, 0 IMPORTANT, 0 OPTIONAL. No report file (PASS).

### Review Cycles
0

### Decisions
- Reworded requirements AC6 into M2-AC1: "prints a single integer and newline to stdout … the words `alpha` and `beta` are counted" → "stdout is exactly `2\n` (`alpha` and `beta` counted, the invalid bytes skipped)" — reason: FR3 says invalid bytes are skipped, which leaves `alpha  beta`, so 2 is the only count consistent with it; an exact value gives the test an oracle. No check dropped or loosened; owner may revert.
- Added M2-AC4 (permission denied) because FR4 names that case but no requirements acceptance criterion covers it; it adds a check and removes none.
- "No traceback" is checked by asserting stderr does not contain `Traceback`.

### Follow-ups
- Size: 6 acceptance criteria (above the 3-5 target, within the run-it band).
- A file name containing a newline would make the FR4 error message span two lines; outside M2's criteria (worker note, M2-T1).
