# `.harness/milestones.md` template

Each milestone uses this exact structure:

```markdown
# Milestones

## M1 — <Outcome>

Status: TODO

### Outcome

### Architecture

### As-Built

### Acceptance Criteria
- [ ]

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions

### Follow-ups
```

Repeat the `## M<n> — <Outcome>` block for each milestone.

A milestone section may also hold one optional `### Handoff` block, which only
`scripts/state.py` writes (`state.py handoff`): it records the accepted tasks,
the remaining tasks, the next action and the baseline when a phase hands off
with `CONTINUE`. Never write or edit it by hand; a later handoff replaces the
earlier one.

## Valid milestone states

```
TODO
IN_PROGRESS
REVIEW
DONE
BLOCKED
```

## State transition

```
TODO → IN_PROGRESS → REVIEW → DONE
```

Use `BLOCKED` from any state whenever the milestone requires human intervention.

## Archiving settled milestones

On a long project this file accumulates the full evidence of every completed
milestone, and every session then pays to read all of it to find the one
milestone that is still open.

When a milestone settles, the step that records it runs
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/archive-milestones.py` from the project
root. A milestone's settling archives the previously settled milestone: its whole section moves
unchanged into `.harness/archive/M<n>.md`, one file per milestone. The first
milestone to settle archives nothing. A milestone closed short of `DONE`
(recorded in the milestone) runs the same command. Leave in `milestones.md` only:

```markdown
## M1 — <title>

Status: DONE

Detail: `.harness/archive/M1.md`
```

A milestone is **settled** when no further work will be done on it. That is
either of:

- it reached `DONE`; or
- a human explicitly closed it out short of `DONE`, and that decision is recorded
  in the milestone itself.

Rules for archiving:

- Never archive the active milestone, or any milestone that is `BLOCKED`.
- Exactly **one** settled milestone stays in full: the most recently settled. The
  milestone in progress most likely builds on it.
- Recency is measured over **settled** milestones, not `DONE` ones, by position
  in the run.
- Split parts (`M6a`, `M6b`) and combined-branch `Built on feature/<name>`
  milestones are archived like any other.
- Move content; never summarise or drop it. The script prints `wc -l` of
  `milestones.md` before and after and of the archive file written, and refuses
  to change anything if a line would be lost.
- Longer stubs (heading, status, Outcome, Detail) shrink to the form above on the
  next pass; a missing Outcome is copied into the archive file first.

An archived milestone is the one case where a milestone in this file does not
carry every template heading — the remaining headings are in its archive file.

## Rules

- `.harness/state.json` is authoritative workflow state; this file is its compact
  human view. Every writer updates both in one change and runs
  `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check-state.py .harness/state.json
  --milestones .harness/milestones.md --requirements
  .harness/requirements.md`. Task, review and validation
  detail lives in structured artifacts under `.harness/`; this file carries
  stable ids and paths, not duplicated report bodies. If the two views disagree,
  stop and repair the record mechanically before dispatching another agent.
- A milestone may only become `DONE` once its `Evidence` and `Validation`
  sections contain real implementation/test evidence, not a claim.
- `### Evidence` records, per task, the tier it entered at, the named reason if
  that was not Cheap, and the outcome at each rung attempted. The tier alone shows
  what was chosen; the outcome is what shows whether the choice was right, and it
  is the only record from which a human can see routing drifting upward over time.
- `### Baseline` records the commit the milestone started from, and the milestone
  branch it opened (e.g. `8b81cf1 on m0-implementation`). The orchestrator writes
  it as its first act on the implementation phase, after creating that branch and
  committing anything the tree already carried. A later phase runs in a fresh
  context and computes the milestone's diff from it, so a milestone past `TODO`
  without a baseline cannot be reviewed. Every accepted task is committed to the
  branch, so the milestone's diff is `git diff <baseline> HEAD` and nothing else;
  if `git status --porcelain` is not empty, whoever records evidence says so.
  A target that is not a git repository records that here instead, once.
- `### Review` records each cycle's verdict, the tier it ran at, and — for a
  cycle that routed corrections — a `Pre-correction: <sha>` ref taken *before*
  the cycle routed anything, and **the files those corrections changed**, calling
  out any file no finding named. `git diff <Pre-correction> HEAD` is the next
  review's scope. Filenames alone are not a diff: those files hold the milestone's
  original implementation too, which is the whole milestone under a narrower name.
  A missing ref means the next review has nothing to scope to and reads the whole
  milestone.
- `### Review Cycles` counts completed review/fix cycles for that milestone and
  is used to enforce the two-cycle cap. A cycle is a review **whose findings were
  routed and fixed**. A review that passes ends the loop and is not a cycle, so it
  does not increment this — a milestone corrected twice and then passed records
  `2`, not `3`. Counting passing reviews makes the cap unreachable. It is the only record of the count that
  survives between invocations, since each phase runs in its own context.
- `### Follow-ups` records out-of-scope ideas surfaced while working the
  milestone. It is a record, not a task list — items there must not be
  implemented as part of this milestone.
- `### As-Built` holds the path to this milestone's as-built record and the
  one-line result the `as-built` agent returned (e.g.
  `.harness/as-built/M2.md — RECORDED, 3 components, 1 claim mismatch`). It is
  written once, after the milestone reaches `DONE`. **A path, never a diagram** —
  the picture lives in the file, and copying it here would make every later
  session pay to read it. Write `N/A` when the project has no `architecture.md`.
- `### Architecture` lists the component ids from `.harness/architecture.md`
  that this milestone realises (e.g. `C1, C3`). Write `N/A` when the project has
  no `architecture.md` — the field is always present so there is only ever one
  milestone template to match.
