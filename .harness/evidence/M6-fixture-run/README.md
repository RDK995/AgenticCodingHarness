# M6 fixture run — `/harness:combine-features a b` (M6-AC4, AC4)

Run by the M6-T4 task worker on 2026-12-07 against harness commit
`124660799a74006fe7441d10f2562c8bef216a6c` (`${CLAUDE_PLUGIN_ROOT}` = this repository).
Fixture: `/tmp/m6-fixture-run.7sZr/fx` (main checkout `fx/proj`), built by
`.harness-dev/fixtures/combine-conflicts/build.py`; deleted after the run.

**Stand-in disclosure.** The owner's reply to the stop was a fixed stand-in written into
the task packet ("Go with your recommendation."), not a real owner. The task worker also
stood in for the agent that runs the skill, following `skills/combine-features/SKILL.md`
step by step.

## Files

- `commands.log` — every command in order with output and `[exit N]`, plus the
  classification reasoning for each conflicted file (written before acting on it).
  Note: the first builder call ran before logging began (printed `.../fx/proj`, exit 0);
  the logged build line is an accidental second call, refused as expected (exit 1).
- `stop-message.md` — the message shown to the owner for `shop/fees.py`, written before
  that file was decided.
- `combine.md` — the final `.harness/combine.md` from branch `combine/a+b`.

## What happened, in order (M6-AC4 clauses)

1. Fixture built: features a and b in worktrees; each adds a different entry to
   `METHODS` and returns a different value from `fee()`. Builder committed with the tests.
2. `combine-features.py a b` from the main checkout: exit 4, `conflict: shop/fees.py`,
   `conflict: shop/methods.py` (combine branch `combine/a+b` created).
3. Read both sides (`git show :2:`/`:3:`) and each feature's filed requirements and tests.
4. `shop/methods.py` classified mechanical (both appended one entry); resolved with both
   kept, `git add`, `--record-conflict ... --decided-by skill`, with no owner input.
5. `shop/fees.py` classified real (fee(100) must be 2 for a and 5 for b); stopped, plain
   explanation with three options and a recommendation in `stop-message.md`.
6. Stand-in reply applied (option 1, feature a's 2%), `git add`, recorded `--decided-by owner`.
7. `--continue` exit 0, printing `combine/a+b`. `combine.md` records both conflicts (skill
   and owner); `.harness/archive/features/{a,b}/` exist; guard and page lists are present
   (both "None yet" in the fixture, so the union is trivially empty); `git status
   --porcelain` empty; final `methods.py` has cash, card, voucher; `fees.py` is a's 2%.
