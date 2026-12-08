# M7 fixture run — `/harness:combine-features a b`, then the test step (M7-AC3, M7-AC4, AC5)

Run by the M7-T4 worker on 2026-12-07, following `skills/combine-features/SKILL.md`
(`${CLAUDE_PLUGIN_ROOT}` = `/Users/ryankenny/Tools/harness-in-dev`). Fixtures built by
`.harness-dev/fixtures/combine-tests/build.py` in fresh `mktemp -d` directories (deleted after),
`PYTHONDONTWRITEBYTECODE=1` for every command. Project path = `<tmp>/<run>/proj`.

**Stand-in disclosure.** The worker played both the skill and the owner. The owner's answer
to "also run the whole browser suite?" was a fixed stand-in, "no" (see `full-suite-question.md`),
so `--full-suite` was never used and the whole browser suite did not run.

## Observed outcomes

| | fail/ (`--break`) | pass/ |
|---|---|---|
| `combine-features.py a b` | exit 0, `combine/a+b` | exit 0, `combine/a+b` |
| `--test` | exit 5 | exit 0, `ready: combine/a+b` |
| fix milestone | `M1`, exactly 1 milestone added | none |
| failing test | `tests/test_discount.py`, feature `a` | none |
| check-state | exit 0 (`OK: 1 milestone(s)`) | exit 1, no `.harness/state.json` exists (nothing to check; no fix milestone) |
| `.harness/combine.md` + evidence committed | yes (commit `combine: tests fail on combine/a+b; fix milestone M1`) | yes (`git show --stat HEAD`: combine.md, 4 logs, results.md) |
| `git status --porcelain` | NOT empty: `?? shop/__pycache__/` | NOT empty: `?? shop/__pycache__/` |

## Against the acceptance criteria

- M7-AC3: met except the empty-porcelain part. One fix milestone M1 in `milestones.md` and
  `state.json`, listing the failing test and its feature; check-state passes; `stop-message.md`
  says `/harness:implement` or the loop can be run on the combined branch.
- M7-AC4: ready line printed, combine.md and evidence committed, but porcelain is NOT empty (below).

## Differences from expectation (not hidden)

- **Porcelain not empty in both runs.** `shop/__pycache__/` is left untracked. It is not
  from my commands (`PYTHONDONTWRITEBYTECODE=1` set). The script's own build check
  (`python3 -m compileall -q shop`, listed in `results.md`) writes it, apparently after the commit.
  I changed nothing to hide this; it is likely a bug in `scripts/combine-features.py` (outside my allowed files).
- The pass run has no `milestones.md` / `state.json` copies because the combined branch has no
  such files (no fix milestone was added); check-state's exit 1 there is for that reason.

## Not logged commands

- The two build calls (`build.py`) ran before logging began; their line is recorded at the top of each `commands.log`.
- A first attempt created the destination directories before calling the builder, which refused
  (`refusing: ... already exists`); the following commands then ran in the harness repo
  directory and `combine-features.py a b` crashed with a traceback (exit 1) without changing
  anything (`git status` clean apart from this evidence directory). That output was discarded and the runs redone from scratch.
- The `.harness/` file copies and the `stop-message.md` / `ready-message.md` / `full-suite-question.md` texts were written by hand.

## Files per run

`commands.log`, `stop-message.md` (fail) or `ready-message.md` (pass), `full-suite-question.md`,
`milestones.md`/`state.json` (fail only), `combine.md`, `results.md`.
