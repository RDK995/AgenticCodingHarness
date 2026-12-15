# M7 fixture run: `/harness:combine-features a b` then the test step (M7-AC3, M7-AC4, AC5)

Run by the M7-T4 task worker (attempt 4) on 2026-12-07 against harness commit 44df6ad plus the
T5 fixture fix (87f2299 is an ancestor). `${CLAUDE_PLUGIN_ROOT}` = `/Users/ryankenny/Tools/harness-in-dev`.
Fixtures built by `.harness-dev/fixtures/combine-tests/build.py` into a fresh `mktemp -d`
(`fail` built with `--break`), `PYTHONDONTWRITEBYTECODE=1` on every command. Temp dirs removed afterwards.
The worker stood in for the agent running `skills/combine-features/SKILL.md` and for the owner
(answer to the browser-suite question: "no", no `--full-suite`). No test was fixed.

## fail/ (M7-AC3)
- `combine-features.py a b`: exit 0, printed `combine/a+b`.
- `--test`: exit 5; stdout `fix milestone: M1` and `failing: tests/test_discount.py passes (from feature a)`.
- Exactly one fix milestone added (M1; milestones.md has only M1, state.json holds one milestone). It lists one acceptance criterion naming `tests/test_discount.py` from feature `a`.
- `check-state.py`: exit 0 (`OK: 1 milestone(s), state schema v1`).
- `git status --porcelain`: empty (exit 0). HEAD is `combine: tests fail on combine/a+b; fix milestone M1`.
- results.md: Result FAIL; discount (feature a) exit 1; prices and tax (feature b) exit 0; build check exit 0; type check not configured.
- stop-message.md says the fix milestone, the failing test with its feature, and that `/harness:implement` or `/harness:implement-loop` can be run on the combined branch.

## pass/ (M7-AC4)
- combine exit 0 (`combine/a+b`); `--test` exit 0, stdout `ready: combine/a+b`.
- `git show --stat HEAD`: commit `combine: tests pass on combine/a+b` contains `.harness/combine.md` and `.harness/evidence/combine-tests/` (4 logs + results.md).
- `git status --porcelain`: empty (exit 0).

## Not logged commands / notes
- My first attempt this session passed an existing directory to build.py and then ran the combine from the repo (cwd bug in my shell loop); it failed with git errors and changed nothing in the repository. Its output was deleted and both runs redone from scratch; commands.log shows only the clean runs.
- The artifact copies (milestones/state/combine/results), message files and question files were written by hand/`cp` after the runs.
- In pass/, the fixture has no `.harness/state.json` or `milestones.md` (the script adds them only on failure), so `check-state.py` exited 1 (file not found); recorded as observed and not applicable to AC4. Hence no milestones.md/state.json copies in pass/.
