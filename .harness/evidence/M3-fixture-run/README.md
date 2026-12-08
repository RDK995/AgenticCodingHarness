# M3 fixture run — `/harness:plan` feature split (M3-AC4, AC1)

Run by the M3-T3 task worker on 2026-12-07 against harness commit `105f60f`
(`${CLAUDE_PLUGIN_ROOT}` = this repository). All fixtures lived under
`/tmp/m3-fixture-run.1o2r/`; nothing was created in this repository except the
builder and this directory.

**Stand-in disclosure.** The skill hands milestone generation to
`harness:orchestrator`. The task worker cannot spawn agents, so **every planning
step below (writing `.harness/milestones.md` and `.harness/state.json`) was done
by the task worker in place of an orchestrator invocation**, following
`agents/references/planning.md` "Generating milestones": the template headings,
schema version 1, every requirement id mapped to a milestone, `<M>-AC<n>`
criterion ids. The writer used is `/tmp/m3-tools/plan.py`; its full source is in
`commands.log`. Everything else (the decision, the split shown, `start-features.py`,
`check-state.py`, the commits) followed `skills/plan/SKILL.md` as written.

## Files

- `commands.log` — every command in order, with output and `[exit N]`.
- `split-shown.md` — the split shown to the owner, exactly as shown.
- `yes-path.txt` — the yes path: state before the answer, then git state after.
- `no-path.txt` — the no path on a second fresh build.
- `dependent.txt` — the dependent fixture: decision reasoning and plan in place.

## What was run, in order

1. `python3 .harness-dev/fixtures/plan-split/build.py /tmp/m3-fixture-run.1o2r/yes`
   (exit 0), the same again (exit 1, `refused: … already exists`), and
   `… build.py /tmp/m3-fixture-run.1o2r/no` (exit 0). Each build gives
   `independent/` and `dependent/`: git, branch `main`, local user, one commit
   with `app.py` and `.harness/requirements.md` (Open Questions = None).
2. **Yes path** on `yes/independent`: Algorithm — requirements present, Open
   Questions `None`, no `architecture.md`, no `state.json`, no `milestones.md` →
   "IF missing: first run Deciding on a feature split". Two groups,
   {FR1, FR2, AC1} temperature and {FR3, AC2} slugs, no criterion spanning both →
   split shown (`split-shown.md`). Before any answer: no `feature/*` branch, one
   worktree (main), no `independent.features` directory. Answer **yes**: split
   JSON written to `/tmp/m3-fixture-run.1o2r/splitfiles/split.json` (outside the
   repo); `start-features.py` exit 0, printing both `feature/<name> <path>` lines.
   Per worktree: plan (stand-in), `check-state.py` (exit 0), commit
   `plan <name>: milestones`. Full-suite question recorded per feature, not
   answered.
3. **No path** on `no/independent`: same checks, same split, answer **no** → both
   groups planned in place as one batch (M1 temperature, M2 slugs);
   `check-state.py` exit 0.
4. **Dependent** on `yes/dependent`: decision → no split, no suggestion; planned
   in place (M1); `check-state.py` exit 0.
5. Worktrees removed after recording (end of `commands.log`).

## AC4 clauses

| Clause | Result | Proof |
| --- | --- | --- |
| Builder committed with the tests makes an independent-groups repo and a dependent repo | PASS | `.harness-dev/fixtures/plan-split/build.py`; `commands.log` build steps (exit 0; refusal exit 1 on re-run) |
| First fixture: split shown | PASS | `split-shown.md` |
| No branch or worktree before the answer | PASS | `yes-path.txt` "BEFORE the answer": empty `branch --list 'feature/*'`, one worktree, `independent.features` absent, clean status, one commit |
| After yes, both `feature/<name>` branches start at main's commit | PASS | `yes-path.txt`: `merge-base feature/<name> main` = pre-split `9699630…` for both (`SAME`); each branch log is `9699630` + 2 commits |
| Both worktrees at the FR2 paths | PASS | `yes-path.txt` `git worktree list`: `/private/tmp/m3-fixture-run.1o2r/yes/independent.features/{temperature,slugs}` = `<parent>/<dir>.features/<name>` |
| Each holds only its own ids | PASS | `yes-path.txt`: temperature `[FR1] [FR2] AC1`; slugs `[FR3] AC2` |
| Each has a plan passing `check-state.py` | PASS | `yes-path.txt`: `OK: 1 milestone(s), state schema v1`, exit 0, both; template headings match |
| All committed | PASS | `yes-path.txt`: each worktree `status --porcelain` empty, HEAD `plan <name>: milestones` adding `milestones.md` + `state.json` |
| Main's requirements archived with the id note | PASS | `yes-path.txt`: `show --name-status HEAD` = `R100 .harness/requirements.md → .harness/archive/feature-split/requirements.md` + `A …/feature-split.md`; note maps FR1, FR2, AC1 → temperature and FR3, AC2 → slugs |
| Nothing else in main changes | PASS | `yes-path.txt`: `diff --stat <pre-split> HEAD` shows only those two paths; `status --porcelain` empty |
| Answering no → single plan in place | PASS | `no-path.txt`: `OK: 2 milestone(s)`, exit 0; no `feature/*` branch, one worktree, no `.features` dir; plan files in the main checkout's `.harness/` |
| Dependent fixture → no split suggestion | PASS | `dependent.txt`: rules 1 and 2 applied, nothing shown; plan in place `OK: 1 milestone(s)`; no `feature/*` branch or worktree |

AC1's "a clashing name refuses the whole split" is not part of M3-AC4 and was not
run here.

## Gaps and ambiguities found while following the skill

1. **The skill cannot be followed as written without the orchestrator.** Both the
   yes step 2 and the Algorithm hand generation to `harness:orchestrator`; this
   run stood in for it (see disclosure). This shows the skill's control flow and
   the scripts, not the orchestrator's own milestone judgement.
2. **"exactly as FR1 planning above" (After the owner's yes, step 2)** names a
   requirement id from the harness's own requirements, not a section of the
   skill. Read literally as "the Algorithm with the worktree as root", the
   Algorithm's `IF missing` branch would first run "Deciding on a feature split"
   again inside each feature. The skill does not say whether to. This run did
   not re-run it; for these features it would make no difference (each is one
   group, so no split), but for a feature that itself holds two groups the text
   is ambiguous.
3. **Commit asymmetry (not a contradiction).** The yes path commits each
   feature's plan (step 4); the no path and the dependent path leave
   `milestones.md`/`state.json` uncommitted in the main checkout, because the
   Algorithm has no commit step. Recorded as observed, not changed.
4. After yes, the main checkout has no `.harness/requirements.md`, so running
   `/harness:plan` there again would tell the owner to run roast-requirements.
   Expected by FR22; noted only.
