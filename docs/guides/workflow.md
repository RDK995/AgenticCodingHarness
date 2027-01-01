# Workflow guide

This page covers the steps from a rough requirement to finished milestones, what the harness does to your repository, and the state it keeps.

## Workflow

1. Run requirement roasting: `/harness:roast-requirements <your rough requirement>`
2. Agree the requirements (answer whatever questions come back; the skill
   won't write `Open Questions: None` until you have)
   If a requirement changes how a screen looks, roasting offers
   `/harness:design`: three options in the project's theme, revised until you
   pick one. It runs only with you present; the unattended loop never runs it.
   On a phone, the options page has a jump bar pinned to the top of the screen.
3. For a **new** project, agree an architecture: `/harness:architect` — it
   proposes components, boundaries and technology choices from the requirements,
   draws them as a diagram, and writes `.harness/architecture.md` once you agree.
   Skip this when adding to
   an existing codebase, where the architecture already exists and the harness
   inspects it instead.
4. Carve an MVP if the full scope is bigger than the first thing worth having:
   `/harness:scope-mvp` — it cuts the agreed scope down to the smallest
   implementation that carries one real user from the entry point to a result
   they actually wanted, asks you whatever the documents can't answer, and
   records what was deferred and the order it comes back in. Skip it when the
   scope is already minimal, or when nothing short of all of it is usable.
5. Plan the agreed requirements: `/harness:plan` — it refuses until the
   requirements gate has passed, turns them into milestones, asks the per-batch
   full-suite question, and stops. When the requirements split into groups that
   can be built separately, it suggests features (see [Planning](features.md#planning-harnessplan)).
6. Run implementation: `/harness:implement`
7. The harness works through planned milestones on its own, implementing,
   testing, and getting each one fresh-reviewed before moving to the next. Each
   run of `/harness:implement` finishes one milestone and stops, so you run
   `/clear` and start it again, or let the background loop do that. If the
   agreed requirements have no milestones yet, it stops and points you to
   `/harness:plan`.
8. When every milestone is `DONE`, the harness mechanically confirms requirement
   ownership and reports the completed milestones, evidence and follow-ups. It
   does not run an additional project-wide review.
9. Combine features, owner-only: `/harness:combine-features <feature> <feature>`
   merges finished feature worktrees onto one branch for your testing. Only you
   run it; the unattended loop and the harness never run it.
10. Tidy spare copies, owner-only: `/harness:tidy` lists the project's spare
    working copies and removes the clean, already-merged ones you say yes to.
    Only you run it; the unattended loop and the harness never run it.

If you carved an MVP, put it in front of someone before going further — that is
what building the small version first was for. Then re-invoke
`/harness:scope-mvp` to promote the next increment back into scope, reordering
the expansion if what people actually needed wasn't what the plan predicted. If
the first version turned out not to deliver its outcome at all, go back to
`/harness:roast-requirements` with what you learned rather than building a larger
version of it.

When the project has an agreed architecture, each completed milestone also gets
drawn: what it *actually* built, derived from its own diff, into
`.harness/as-built/M<n>.md`. Its milestone reviewer grades undeclared divergence
and any existing interfaces touched by that diff. The records are not composed
into a separate project-wide review.

If the harness ever stops with `BLOCKED`, that's deliberate: it hit an
unresolved ambiguity or two failed review cycles, and it needs a decision only
you can make, rather than continuing to guess.

## What it does to your repository

Each milestone runs on its own branch — `m<n>-<slug>`, created when the
milestone opens, off whatever `HEAD` was — and every task the harness accepts is
committed to it. Uncommitted work already in your tree comes across to that
branch and is committed there first, as its own commit, so the branch you were
on is left exactly as you found it. If it is unclear whether a change belongs to
the job, the harness stops and asks you before committing it. The result is that
a milestone's diff is `git diff <baseline> HEAD` and nothing else: the reviewer,
the verifier and the as-built record all read it straight out of git rather than
reconstructing it.

The harness **never pushes, never merges, never deletes a branch, never squashes,
and never rewrites history.** Integrating a finished milestone is your decision,
and may be a pull request or a review it cannot see. At `DONE` it keeps the
independently verified per-task commits. If the target is not a git repository,
it says so once in the milestone record and runs without any of this rather than
running `git init` behind you.

## State

Everything the harness needs to resume lives in versioned structured state, with
compact Markdown views for people:

```
.harness/requirements.md
.harness/architecture.md   (new projects only)
.harness/milestones.md
.harness/state.json        (authoritative workflow state)
.harness/mvp.md            (only if you carved an MVP)
.harness/full/             (only if you carved an MVP — the unedited full scope)
.harness/as-built/         (new projects only — one file per milestone)
.harness/tasks/            (task packets for a milestone in flight — scratch, not status)
.harness/reviews/          (review reports a fix cycle is answering — scratch, not status)
.harness/evidence/         (validation artifacts keyed by task/milestone and commit)
```

`requirements.md` is the agreed, implementation-ready requirements.
`architecture.md` is the agreed design for a new project — its components,
boundaries and technology choices, plus a log of any deviation made while
building. Milestones say which components they realise, so progress against the
architecture is visible without a second status field to fall out of date.
`as-built/` records what each milestone actually constructed, drawn from its
diff rather than from what it claimed. `state.json` carries statuses, stable ids,
requirement ownership, review cycles and artifact paths. `milestones.md` is the
compact human-readable view and is checked against that authority on every
transition.
`mvp.md` and `full/` exist only on a project that was carved down to a first
useful version: `requirements.md` and `architecture.md` then hold the MVP, so
everything downstream implements it without needing to know it is one, and the
untouched full scope waits under `full/` to be folded back in an increment at a
time. `mvp.md` also records what counts as delivered, any step a person performs
that the full system would automate, and the order the rest returns in.
`tasks/` holds the task packets for the milestone being built, written once so a
packet is not re-sent to every worker, verifier and retry that needs it; nothing
reads them to learn project status. See `examples/` for what each looks
like once filled in.
