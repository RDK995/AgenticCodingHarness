# M41 review, cycle 2

Range: `202379c3ed245a54556e4e2b46cf66e8a8307d87..e855400` on `m41-harness-files-in-fingerprint`.

## Validation

- `python3 .harness-dev/test-slow-tests.py`: PASS, 71 tests in 57s, exit 0. It is the only test file that uses `scripts/slow-tests.py`.
- Syntax check of both changed files: OK. The repository has no build or type check for them.
- No previous test failures (`Failed last cycle: none`).
- No page affected, so no browser tests run.
- Log and reviewer probes: `.harness/evidence/M41-review.log`.

The previous cycle's finding (seven wrong reuses) is corrected: all seven are tests in `CannotTell` and they pass.

## Acceptance criteria

Acceptance Criterion:
M41-AC1: Files the test uses (named file edited, deleted or created gives `run`; other `.harness/` file gives `reuse`; any change in a named folder gives `run`).

Implementation Evidence:
`scripts/slow-tests.py` `Uses.paths`, `Uses.entries`, `py_use`, `js_use`, `fingerprint`.

Test Evidence:
`.harness-dev/test-slow-tests.py` `NamedFiles`, `CannotTell.test_recognised_uses_are_reused`.

Result:
PASS

Acceptance Criterion:
M41-AC2: Indirect use (command only; project file imported directly or through another).

Implementation Evidence:
`Uses.command`, `Uses.follow`, `read_python`, `read_script`, `script_import`.

Test Evidence:
`IndirectUse`.

Result:
PASS

Acceptance Criterion:
M41-AC3: Cannot tell (`run` with a reason when a `.harness/` path is built while running or uses a wildcard, or imports are not followed).

Implementation Evidence:
`py_use`, `js_use`, `Uses.doubt`, `check_python`, `check_literal`, `check_variable`, `check_python_ways_round`.

Test Evidence:
`CannotTell`, including the seven earlier cases and `test_ways_round_the_recognised_uses`. Contrived forms that still slip through are F2 (OPTIONAL).

Result:
PASS

## Findings

### F1

Severity:
IMPORTANT

Problem:
The corrections made the fingerprint take time that grows with the square of the length of any long string in a JavaScript or TypeScript file the test reaches. `js_mask` replaces the inside of each string with `_`, which counts as a word character. `JS_REBINDS` and the third `JS_DEFINES` pattern start with an unanchored `[\w$]+`, so they retry from every position of that run.

Measured: one 20,000-character string takes 10.6s and a 60,000-character one 95s; both took 0.04s or less at 202379c. A project that never mentions `.harness`, whose test imports a file holding one 40,000-character string (an inline image), takes 42s.

Evidence:
`scripts/slow-tests.py`: `JS_REBINDS`, `JS_DEFINES[2]`, `js_mask`, and the first lines of `Uses.check_scripts`, which run whether or not any `.harness/` path is named. Timings in `.harness/evidence/M41-review.log`.

Why it matters:
This is a regression from the correction. `check` computes the fingerprint once and `run` computes it before and after the test. Inline images, fixture blobs and long generated strings are ordinary in JavaScript projects; at a few hundred thousand characters `check` takes many minutes or appears to hang, which costs more than the slow test it is meant to save.

Suggested correction:
Let a name start only at a name boundary: put `(?<![\w$])` before each leading `([\w$]+)` in `JS_REBINDS` (both alternatives) and `JS_DEFINES[2]`. Add a test to `.harness-dev/test-slow-tests.py` that fingerprints a script with a string of about 100,000 characters and fails if it takes more than a few seconds.

### F2

Severity:
OPTIONAL

Problem:
A few contrived forms still answer `reuse` after the file the code reaches has changed: an opened file or stream handed to a helper that reads `.name` or `.path` (`climb(open(D))`, `with open(D) as fh: climb(fh)`, `c(fs.createReadStream(D))`); a path taken from a command's output (`ls .harness/tasks/a.md`); and `parentPath` from `fs.readdirSync(..., {withFileTypes: true})`.

Evidence:
`py_use` and `js_use` treat `open`, `createReadStream` and `readdirSync` as plain reads; `only_reads` accepts `ls`. Probes in `.harness/evidence/M41-review.log`. The M41 `### Follow-ups` records the first kind only.

Why it matters:
Each is a wrong reuse in principle, but needs test code that climbs from a `.harness/` file to another one by an unusual route, and no reading of source can close every such route.

Suggested correction:
No code change needed for this milestone. Add the command-output and directory-listing forms to the follow-up line.
