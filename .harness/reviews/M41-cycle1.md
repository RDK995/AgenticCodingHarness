# M41 review, cycle 1

Range: `d023c89589f5f1cae4520b89a26cb09d438b725d..HEAD` on `m41-harness-files-in-fingerprint`.

## Validation

- `for f in .harness-dev/test-*.py; do python3 "$f" || echo "FAIL $f"; done`: PASS. 64 test files, 64 `OK`, no `FAIL` line. `test-slow-tests.py` ran 64 tests in 52s. Log: `.harness/evidence/M41-review.log`.
- No page affected, so no browser tests run.
- Reviewer probes of `fingerprint()` are appended to the same log.

## Acceptance criteria

Acceptance Criterion:
M41-AC1: Files the test uses (named file edited, deleted or created gives `run`; other `.harness/` file gives `reuse`; any change in a named folder gives `run`).

Implementation Evidence:
`scripts/slow-tests.py` `Uses.paths`, `Uses.entries`, `fingerprint`.

Test Evidence:
`.harness-dev/test-slow-tests.py` `NamedFiles` (including `HarnessFiles.tracks`, `test_named_folder`, `test_real_command_line`).

Result:
PASS

Acceptance Criterion:
M41-AC2: Indirect use (command only; project file imported directly or through another).

Implementation Evidence:
`Uses.command`, `follow`, `read_python`, `read_script`, `script_import`.

Test Evidence:
`IndirectUse` (command only, Python imports, JS/TS imports, scripts by name).

Result:
PASS

Acceptance Criterion:
M41-AC3: Cannot tell (`run` when a `.harness/` path is built while running or uses a wildcard, or imports are not followed).

Implementation Evidence:
`py_joined`, `js_joined`, `Uses.check_python`, `Uses.check_scripts`. Direct joins, wildcards and unfollowed languages work. A path built from a named path after it has passed through a container, a return value, an argument or a working-directory change is not noticed.

Test Evidence:
`CannotTell` passes, but has no case for any of the forms in F1.

Result:
FAIL

## Findings

### F1

Severity:
IMPORTANT

Problem:
`check` answers `reuse` although the test reads a `.harness/` file that it reaches by building the path while running, and that file has changed. Reproduced with a test naming `.harness/tasks/a.md` or `.harness/tasks` and reading `.harness/other.md`:

1. `FILES = ['.harness/tasks/a.md']`, `for f in FILES: Path(f).parent.parent / 'other.md'`
2. `F = {'a': '.harness/tasks/a.md'}`, `Path(F['a']).parent.parent / 'other.md'`
3. `def p(): return '.harness/tasks/a.md'`, `Path(p()).parent.parent / 'other.md'`
4. `f('.harness/tasks/a.md')`, where `f` does `Path(x).parent.parent / 'other.md'`
5. `os.chdir('.harness/tasks')`, `open('../other.md')`
6. `subprocess.run(['cat', '../other.md'], cwd='.harness/tasks')`
7. JavaScript: `export default '.harness/tasks/a.md'`, imported as `p`, then `path.join(path.dirname(p), '..', 'other.md')`

All seven gave `REUSE` after `.harness/other.md` was edited.

Evidence:
`scripts/slow-tests.py`: `py_joined` returns `(False, set())` for a tuple or list whose parent is an assignment, a dict value, a `return`, and an argument to any call outside `PY_WRAPPERS`, so the value is no longer tracked. Nothing looks at `chdir` or `cwd=`, or at a separate `'../...'` string. `JS_BIND` does not bind `export default`. Probe output is at the end of `.harness/evidence/M41-review.log`. The third `### Follow-ups` line under M41 records only cases 3 and 4.

Why it matters:
This is a wrong reuse: a slow test is skipped when it should run. FR94 says that if the script cannot tell which `.harness/` files are used the answer is `run`, AC40 says the same, and the batch constraint is "any doubt means the test runs". A follow-up line does not change the requirement. List or dict constants of paths are ordinary test code.

Suggested correction:
Turn the rule round, so that doubt is the default. Treat a named path as safe only when every use of it is a recognised one (read or existence check, `open`, `Path(...)`, last argument of a join, assignment to a name that is followed in turn). Any other use (stored in a container, returned, passed to an unknown call, used as `cwd=` or with `chdir`, exported as a default) answers `run`. The command-string cases that must still reuse are those in `test_complete_names_are_reused`; for the `run("cat ...")` case there, a string that is a whole shell command may need to stay accepted. A simpler alternative is to fingerprint all of `.harness/` (without the saved passes) whenever a use is not recognised. Add the seven cases above to `CannotTell`, and remove or narrow the follow-up line. If the owner would rather accept some of these gaps, that has to be their recorded decision.
