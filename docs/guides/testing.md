# Testing guide

This page covers how the harness treats slow tests and how to run the full browser suite.

## Slow tests

A test file is slow when its last measured run took 1 minute or more. The harness
measures this itself and keeps the times in your project, under
`.harness/evidence/slow-tests/`, where every agent can read them. Browser test files
count too. A test file with no recorded time runs as normal and is timed.

The worker runs the quick tests, and runs a slow test only when it is needed to prove
the fix. It names every slow test it left for the verifier. The verifier does the slow
run that counts. The verifier's and the reviewer's slow passes are saved by the script,
and both may reuse a matching one. The first review leaves out only the slow test files
that have a matching saved pass. The worker's own slow pass is never saved for reuse.

A saved pass is reused only when every one of these is true:

- It is for the same test file.
- It is for the same command.
- The code is the same. The script takes a fingerprint of the contents of every tracked
  file and every untracked file that git does not ignore, committed or not. Files under
  `.harness/` are left out, except any the test itself uses. Committing unchanged code
  keeps a pass valid.
- It is from the same checkout.
- It is from the same milestone.
- It finished less than 24 hours ago.
- Its record is complete, and its log is still intact.

Any doubt or error means the test runs.

Failures, quick tests, builds, type checks and the full browser suite are never skipped.
A failed, stopped or timed-out run, or one during which the code changed, is never saved
as a pass.

A reused pass is listed under `Reused Passes:`, apart from the tests that were run. Each
entry gives the test file, the command, the exit status, the log, the time finished and
who ran it. A reused pass is never called a fresh run.

Changes to git-ignored files and to installed software are not detected.

## Running the full browser suite

`scripts/full-suite.py` runs your project's full browser suite. It uses only the
Python standard library and no AI. The suite command comes from
`full_suite_command` in `.harness/settings.json`, or from `--command` if you pass
it.

Each run writes a report and a log to `.harness/full-suite/<timestamp>.md` (the
log sits beside it with a `.log` extension). The report gives the result and,
where it can tell, the names of the failing tests.

Call it from a pipeline, for example as a GitHub Actions step:

```yaml
- name: Full browser suite
  run: python3 <path-to-harness>/scripts/full-suite.py --root .
```

Or from a plain shell:

```sh
python3 <path-to-harness>/scripts/full-suite.py --root /path/to/project
```

A failing suite exits non-zero, so it fails the pipeline. Exit status 0 means the
suite passed, 1 means the suite failed, and 2 means no suite command is
configured.
