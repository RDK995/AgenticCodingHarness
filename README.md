# harness

A minimal Claude Code plugin that turns rough software requirements into
reviewed, tested implementation through a controlled agentic workflow.

## Install

Add this repository as a marketplace, then install the harness from it. Run these in a terminal, once:

```
claude plugin marketplace add RDK995/AgenticCodingHarness
claude plugin install harness@agentic-harness
```

To update, uninstall, or work on the harness itself, see the [install guide](docs/guides/install.md).

No database, MCP server, or other external runtime is required for the workflow; the optional telemetry (see below) uses Docker.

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
   can be built separately, it suggests features (see Planning below).
6. Run implementation: `/harness:implement`
7. The harness works through planned milestones on its own, implementing,
   testing, and getting each one fresh-reviewed before moving to the next. If the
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

## Planning: /harness:plan

`/harness:plan` is the owner-run planning step. It refuses until the requirements
gate has passed: `Open Questions` must be `None`. Then it turns the agreed
requirements into milestones (or adds a batch of milestones for new
requirements), asks the per-batch full-suite question, and stops.
`/harness:implement` and the implement loop no longer plan. If the requirements
have no milestones yet, they stop and point you here.

Before planning, `/harness:plan` checks whether the requirements split into two
or more groups that can each be built and tested without another group's
unmerged work. If they do not, it plans everything as one piece without asking.
If they do, it suggests a split: for each feature, a name, the requirement and
acceptance-criterion ids it takes, and one line on why it stands alone. Nothing
is created before you answer:

- **yes**: create the features (see Features below).
- **no**: plan everything as one piece in the current checkout. No branch or
  worktree is created.
- **adjust**: move ids between features, rename one, or merge two. The new split
  is shown again for another answer.

If you give no answer, nothing is created.

## Features

On a yes, `/harness:plan` does this for each feature. It creates the branch
`feature/<name>` from the main branch's current commit, and a worktree outside
the repository at `<project parent>/<project dir name>.features/<name>`. The
worktree gets that feature's share of the requirements, with the original ids,
and its own plan, including its own full-suite question. All of it is committed
on `feature/<name>`. In the main checkout, the split's requirements are archived
under `.harness/archive/` with a note mapping each id to its feature, and only
that move is committed.

If any of the feature branches or worktree paths already exists, or a worktree's
parent folder is not writable, the whole split is refused with one plain line,
and nothing is created.

Inside a feature worktree, everything works as in a normal project:
`/harness:implement`, the implement loop and `/harness:full-suite` behave the
same way, and review, and the guard-test and page-test lists all apply there
too. A milestone run in a feature worktree commits straight to `feature/<name>`;
it creates no separate milestone branch. A milestone whose first phase opens on
a combined branch (`combine/...`) also commits straight to that combined branch,
with no milestone branch. A feature worktree that is not on its `feature/<name>`
branch is the wrong branch: the build stops and says so. `/harness:combine-features`
can catch it up on your yes. A project that never splits has no features and
works as before.

## New work while earlier work is unfinished

Earlier work is unfinished when any milestone in this checkout is not `DONE`
(a `BLOCKED` milestone counts too), or when an implement loop is running in it.

While earlier work is unfinished, `/harness:roast-requirements` writes newly
agreed requirements to a holding file, `.harness/next-requirements.md`, instead
of `.harness/requirements.md`, and commits nothing. Roasting again adds to the
same file. The implement loop ignores `.harness/next-requirements.md` and never
commits it.

`/harness:plan` still runs while work is unfinished, and gives the new work its
own copy: a feature worktree branched from the main branch, even for a single
feature. `/harness:plan` shows the features first, and asks for one of three
answers. **yes** creates them and removes the holding file; **adjust** changes
them and shows them again; **no** or no answer creates nothing and keeps the
file.

If a new requirement needs work that only an unfinished milestone delivers,
`/harness:plan` says which, and offers **own copy anyway** or **wait** (create
nothing and keep the file).

Once nothing is unfinished, `/harness:plan` first folds the holding file into
`.harness/requirements.md`, removes the file, and plans as usual, so a single
feature is planned in the current checkout.

## Running loops in parallel

Start `/harness:implement-loop` in each feature worktree you want built. Loops
in different worktrees of the same repository run at the same time. A second
loop in the same worktree is still refused.

Every notification from a feature worktree is labelled `[<project> / <feature>]`,
for example `[FootballGame / auction-v2]`, so two loops running at once can be
told apart. Plain projects keep the `[<project>]` label.

If the connection to ntfy fails, the loop tries the notification up to three
times in all. One that still fails is written to `.harness/loop/loop.log` as
`notification not sent`, and the loop carries on.

If a loop step stops on a usage limit and the reset time can be read and is no
more than 12 hours away, the loop waits until 2 minutes after the reset, then
starts the next step and carries on by itself. It sends one notification naming
the reset time when the wait begins. While it waits, `status` shows "waiting for
the usage limit to reset at <time>", and `stop` ends the wait at once. Otherwise
the loop stops as before.

## Combining features: /harness:combine-features

This is owner-only. Only you run it; the unattended loop and the harness never
run it.

With no names, `/harness:combine-features` lists every feature worktree: its
name, path, branch, milestones DONE out of total, and whether a loop is running
there. It changes nothing. A feature whose worktree is on another branch, not
`feature/<name>`, is marked too, with the branch it is on and how far
`feature/<name>` is behind it, or that they have diverged.

With two or more names, it checks first. It refuses, with one plain sentence per
problem, if a named feature has no worktree or branch, if its loop is running,
if its worktree has uncommitted changes, or if the main checkout has uncommitted
changes. If a named feature has milestones that are not DONE, it lists them and
continues only on your explicit yes.

If a named feature's worktree is on another branch, the combine stops before
creating anything and asks whether to catch the branch up. Only on your explicit
yes does it fast-forward `feature/<name>` to the worktree's branch, switch the
worktree back onto `feature/<name>`, and carry on. This is the one exception to
never moving a feature branch. It refuses if the branches have diverged, a loop
is running there, or the worktree has uncommitted changes. The branch the
worktree was on is kept.

Then it creates `combine/<a>+<b>` from main's current commit, in the main
checkout, and merges the features in the order you gave. Mechanical conflicts,
such as both sides adding to the same list, are resolved without asking. A real
conflict, where the two sides behave differently, stops the skill: it explains
what each feature wanted and what each choice would mean, gives a
recommendation, and applies your choice. Every conflict is recorded in
`.harness/combine.md` on the combined branch. Each feature's harness state is
filed under `.harness/archive/features/<name>/`, and the guard-test and page-test
lists are combined as a union.

A milestone that was already in main's plan when a feature branched, and that the
feature finished, is marked DONE in the combined plan too. Then the combined plan is
checked: a requirement that went missing, or finished work that shows as open, stops
the combine with the problems listed, before anything is tested or built on it.

It then runs the features' tests, the guard tests, and the build and type checks.
It asks whether to also run the whole browser suite, and runs it only on a yes.
If anything fails, it adds one fix milestone to the combined branch. You can then
run `/harness:implement` or the loop there to fix it.

The skill never merges into main, pushes, opens a pull request, or deletes a
branch or worktree. If `combine/` already exists for the same features, it asks
whether to update that branch or start fresh with a new branch numbered `-2`.

## Tidying spare copies: /harness:tidy

This is owner-only. Only you run it; the unattended loop and the harness never
run it. Run it from the main checkout.

It lists every spare copy of the project: each linked worktree except the main
checkout, whatever made it. That covers feature copies, hotfix copies,
detached-HEAD copies and session scratch copies. For each one it shows the
path, its branch (or "no branch"), and whether it can be removed. A copy that
cannot be removed gets a one-line reason. Listing changes nothing.

A copy can be removed only when all of these hold:

- its work is already in main;
- it has no uncommitted changes and no untracked files (the loop's own ignored
  state does not count);
- no loop is running in it;
- it is not locked.

The main checkout is never removed, and neither is the copy you run the skill
from.

Each removal needs your yes. The skill asks about each removable copy
separately, and only an explicit yes removes it: no answer removes nothing.

Removal deletes the copy's folder, including ignored files such as dependencies
and build output. It runs without `--force`. In every case, branches are kept: a
copy's branch is never deleted, renamed or moved. If a removal fails, the skill
reports the path and git's reason in one sentence and carries on with the
remaining yeses. It never merges, pushes, or opens a pull request.

## What it does to your repository

Each milestone runs on its own branch — `m<n>-<slug>`, created when the
milestone opens, off whatever `HEAD` was — and every task the harness accepts is
committed to it. Uncommitted work already in your tree comes across to that
branch and is committed there first, as its own commit, so the branch you were
on is left exactly as you found it. The result is that a milestone's diff is
`git diff <baseline> HEAD` and nothing else: the reviewer, the verifier and the
as-built record all read it straight out of git rather than reconstructing it.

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

## Telemetry and reviewing runs

Telemetry is optional: without setup the harness behaves as before and records nothing.
Once you set it up, it covers every project on this computer that has a `.harness/` directory.

To set it up, run `/harness:telemetry start`.
Docker must be installed and running.
The command starts Langfuse on this computer, a local web app that holds the runs.
Langfuse uses several GB of memory while it runs.
The command prints the web address and the login.
The default port is 3000; pass `--port` to use another.

What is sent is the full text of each run: prompts, tool inputs and outputs, and answers, with their tokens, times and labels.
It is not masked, so any secrets that appear in a run are in it.
The record stays on this computer: it is sent only to a Langfuse address on this computer.
The model provider still receives the calls, as any Claude Code session does.

The cost is a list-price estimate of what the calls would cost on the API, not a bill.
A call to a model that is not in the price table is marked unpriced and adds nothing to the cost.

The controls are `stop`, `status`, `off` and `on`, each run as `/harness:telemetry <control>`.

- `stop` stops Langfuse and keeps its data; records made while it is stopped wait on disk and are sent once it runs again.
- `status` shows whether Langfuse is running, whether it can be reached, how many records are waiting and how many were dropped.
- `off` stops sending; nothing new is recorded, and waiting records stay where they are.
- `on` resumes sending, and the waiting records go out.

Unlike `stop`, `off` leaves Langfuse running.
What a session does before telemetry is set up, or while sending is off, is never recorded, even if the session carries on afterwards.

In Langfuse, the Sessions page groups the runs of one milestone.
Inside a run, the work is in folders: the stage (build, fix or review), then the task, then the agents that worked on it.
Runs can also be filtered by tag, such as `milestone:M3`, `stage:review` or `task:T1`.
A review covers the whole milestone, so it is not under a task.

When Langfuse cannot be reached, records wait on disk in the outbox at `~/.config/harness/telemetry/`.
They are sent in order later.
The outbox is capped at 1 GB; beyond that the oldest records are dropped, and `status` shows how many.

Reviewing runs is a separate step: `/harness:review-runs` is run only by the owner.
The implement loop and the orchestrator never run it.
It writes a dated report with the spend, the recurring problems and their causes, suggestions with their evidence, and verdicts on harness changes.
It compares the spend and the problem rates per milestone with the previous report.
Each harness change since then, and each suggestion of the previous report, gets one verdict.
The six verdicts are: worked, partly worked, no effect seen, made things worse, too little data, and intent unclear.
Reports are kept in `~/.config/harness/telemetry/run-reviews/<date>.md`, for all projects together.
If records are still waiting to be sent, the next full review covers the same period again, so they are not missed.
If a session is in the middle of something, the next review starts from that point, so a little work can appear in both.
The review changes nothing but the report and the review date.

When a milestone becomes DONE with telemetry on, and since the last review either 10 milestones have become DONE across all projects or 7 days have passed, the milestone's closing message gets one line suggesting `/harness:review-runs`.
That line appears at most once a day.

## Philosophy

Requirements, tests, diffs and evidence are authoritative.
Agent confidence is not.

## Measuring a run

Use `python3 .harness-dev/measure-context.py <session-dir> [more...] --json report.json`
to produce deduplicated token traffic, estimated cost, role/milestone splits,
peak contexts, polling, repeated commands, duplicate validation, review/diff
counts, and the harness version and commit. Price assumptions are replaceable
with `--prices <json>`.

After the behavioural fixtures and independent gates are confirmed, copy
`examples/accuracy-evidence.example.json` and run
`python3 .harness-dev/check-efficiency.py report.json --accuracy-evidence <file>`.
This fails if any release threshold in the token-efficiency plan is missed.

## Licence

The harness is released under the [MIT licence](LICENSE).
