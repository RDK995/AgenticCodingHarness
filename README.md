# harness

A full agentic, self-improving coding harness for Claude Code. It takes a rough software idea all the way to reviewed, tested code, using a team of agents that plan, build, check and review the work.

Why use it:

- It roasts your idea first: it asks you questions until it is clear what to build.
- It splits the work into milestones, which are testable chunks, and builds one at a time.
- A fresh reviewer, with no memory of the building, checks each milestone.
- An optional background loop can build milestone after milestone while you do other things.
- It improves from its own runs: with recording switched on, `/harness:review-runs` finds what cost too much or went wrong, suggests changes with evidence, and checks whether earlier changes worked. You decide which changes go in.

Requirements, tests, diffs and evidence are authoritative.
Agent confidence is not.

## What you need

- [Claude Code](https://claude.com/claude-code). The harness is a plugin for it.
- Python 3, run as `python3`, for the harness scripts.
- git, for branches and commits. In a folder that is not a git repository the harness still builds, but with no branches or commits.
- Optional: Docker, only for recording your runs (telemetry).

## Install

Add this repository as a marketplace, then install the harness from it. Run these in a terminal, once:

```
claude plugin marketplace add RDK995/AgenticCodingHarness
claude plugin install harness@agentic-harness
```

To update, uninstall, or work on the harness itself, see the [install guide](docs/guides/install.md).

No database, MCP server, or other external runtime is required for the workflow; the optional telemetry (see below) uses Docker.

## Quick start

Type these in Claude Code, in your project, one at a time:

```
/harness:roast-requirements <your rough idea>
/clear
/harness:plan
/clear
/harness:implement
```

Each implement run finishes one milestone and stops. Type `/clear` and run `/harness:implement` again for the next. If you let `/harness:plan` split the work into features, run implement in each feature's folder.

To see what this looks like for real, read the [worked example](docs/guides/worked-example.md): a tiny project taken from rough idea to done.

Optional steps, with `/clear` between steps as above:

- Optional: `/harness:design`, for either a new or an existing project, when a screen changes. Roasting offers it; you can also run it yourself before planning.
- Optional: `/harness:architect`, for a new project, after roasting and before planning. Skip it on existing code: the harness inspects the code instead.
- Optional: `/harness:scope-mvp`, for either a new or an existing project, when the scope is bigger than the first useful version. Run it after roasting (and architect) and before planning.

Before you start, know this:

- To build every milestone unattended, run `/harness:implement-loop start` instead of `/harness:implement`. The background loop works without asking permission. It will not start on `main`, so switch to a working branch first.
- Runs use a meaningful amount of Claude usage.

### Build features in parallel, with phone alerts

- **Parallel building:** `/harness:plan` can split the work into features. Each gets its own branch and its own folder (a git worktree). Start a loop in each folder and they build at the same time. Then `/harness:combine-features` joins them for testing. See [parallel loops](docs/guides/features.md#running-loops-in-parallel).
- **Phone alerts:** the background loop can message your phone through [ntfy](https://ntfy.sh) when a milestone starts or finishes, when it waits for a usage limit, and when it stops. Each alert names its project and feature. See [set up phone alerts](docs/guides/features.md#phone-alerts-with-ntfy).

## The whole journey

```mermaid
flowchart TD
  idea["Your rough idea"] --> roast["Roast: You answer questions<br/>and agree the result"]
  roast -->|"screen changes,<br/>no design yet"| design["optional: design<br/>You pick a look"]
  design --> roast
  roast --> arch["optional: architect (new project)<br/>You agree it"]
  roast --> scope["optional: scope-mvp<br/>You agree the cut"]
  roast --> plan["Plan into milestones<br/>You answer its questions"]
  arch --> scope
  arch --> plan
  scope --> plan
  plan --> hand["Build by hand:<br/>You run implement"]
  plan --> loop["optional: background loop<br/>You start it"]
  hand -->|"more milestones"| hand
  hand -->|"stuck"| blocked["BLOCKED: it stops.<br/>You make a decision"]
  loop -->|"stuck"| blocked
  hand -->|"last one passes"| done["All milestones DONE"]
  loop -->|"last one passes"| done
  done --> merge["You review and merge"]
```

## Commands

Type these in Claude Code. In the last column, `Yes` means the harness never starts that command by itself; `No` means its own instructions set no such limit.

### Agree what to build

| Command | What it does | When to use it | What it leaves behind | Only you can run it? |
|---|---|---|---|---|
| `/harness:roast-requirements` | Questions your rough idea until it is clear, then writes it down | You have a rough feature or bug description | `.harness/requirements.md`, or `.harness/next-requirements.md` if earlier work is unfinished | No |
| `/harness:design` | Draws three clickable options for a screen or change and revises them with you until you pick one | You want to choose how a screen looks | The options in `.harness/design/` (also a private claude.ai page, if publishing works); after you pick, a reference picture and a note of the choice | Yes |
| `/harness:architect` | Proposes the main parts of a system and its technology, for you to agree | A new project, after agreeing requirements and before building | `.harness/architecture.md`, marked agreed only when you agree it | No |
| `/harness:scope-mvp` | Cuts the agreed scope down to the smallest version worth using | The full scope is bigger than what you want first | If you agree the cut: smaller requirements (and architecture, if any), `.harness/mvp.md` listing what was cut, and the full versions in `.harness/full/` | No |

### Plan and build

| Command | What it does | When to use it | What it leaves behind | Only you can run it? |
|---|---|---|---|---|
| `/harness:plan` | Turns agreed requirements into milestones (testable chunks of work), then stops | Requirements are agreed, or you have added new ones | `.harness/milestones.md` and `.harness/state.json`; if you agree to split the work, or to plan requirements added while earlier work was unfinished, a branch and folder with its own plan for each feature | Yes |
| `/harness:implement` | Builds, tests and reviews the next milestone | The plan is ready | In a git project, commits on a branch that it never pushes or merges; records of the checks in `.harness/` | No |
| `/harness:implement-loop` | Starts, checks or stops a background loop that runs implement, milestone after milestone, unattended | The plan is ready and you want building to carry on in the background, or you want to check on or stop that loop | After a start, a process still running in the background | No |
| `/harness:full-suite` | Runs all your browser tests (end-to-end tests of your app) | You want the whole set run | A report (nothing if no test command is set up or the settings cannot be read); if tests fail, one fix milestone added or updated in the plan (the plan is left alone while the loop runs, or if that fix is already started or blocked) | No |

### Work on several features

| Command | What it does | When to use it | What it leaves behind | Only you can run it? |
|---|---|---|---|---|
| `/harness:combine-features` | Merges finished features (unfinished ones only if you say yes) into one branch and tests them together | Two or more features are ready for a joint review | A combined branch, sometimes with a fix milestone; main is not changed. With no feature names, only a list | Yes |
| `/harness:tidy` | Lists spare copies of the project (git worktrees) and removes the ones you say yes to | You want spare copies cleared away | Approved, clean, already-merged copies are deleted, with their ignored files; branches are kept | Yes |

### See how runs went

| Command | What it does | When to use it | What it leaves behind | Only you can run it? |
|---|---|---|---|---|
| `/harness:telemetry` | Controls Langfuse, a run recorder that uses Docker on your computer: start, stop, status, off, on | You want your runs recorded, want that to stop, or want to check on it | After `start`, Langfuse keeps running; `off` and `on` change whether run data is sent | Yes |
| `/harness:review-runs` | Studies the recorded runs: spend, repeated problems, causes and suggested changes | You want to learn from past runs | One dated report and an updated review date; nothing else is changed | Yes |

## Inside one build step

This is one milestone inside `/harness:implement`.

```mermaid
flowchart TD
  split["orchestrator splits<br/>the milestone into tasks"] --> work["worker does one task"]
  work --> check{"verifier checks it"}
  check -->|"fails: retry, stronger<br/>model if needed"| work
  check -->|"retries run out"| blocked["BLOCKED:<br/>your decision"]
  check -->|"passes"| commit["orchestrator commits the task"]
  commit -->|"next task"| work
  commit -->|"all tasks done"| review{"fresh reviewer"}
  review -->|"changes needed"| fix["fix cycle: orchestrator,<br/>worker, verifier"]
  fix --> review
  review -->|"still failing after<br/>2 fix cycles"| blocked
  review -->|"PASS"| done["DONE<br/>as-built draws it if there<br/>is an agreed architecture"]
```

The drawing leaves out side paths, such as fixes only to the harness's own records after every criterion has passed, which need no new review.

## Agents

Agents are helpers that each do one job. You do not call agents directly: the harness starts them when you run a command.

| Agent | What it does | When it is used | What it never does |
|---|---|---|---|
| `orchestrator` | Splits the work into tasks, hands them out and checks the results | When a plan is written, and when a milestone is built or fixed | Writes the code itself, or trusts an agent's word that work is done |
| `worker` | Carries out one task, following test-first steps | For each task the orchestrator hands out | Changes files outside its task's list, or declares a milestone done |
| `verifier` | Checks a task by running its tests and seeing which files changed | After a worker finishes, before the result is recorded | Fixes anything, or judges the milestone |
| `reviewer` | Checks a milestone's changes against the requirements, with no memory of the building | After a milestone is built, and again after fixes (except fixes only to the harness's own records) | Accepts a claim that something works without evidence |
| `navigator` | Finds things in the project and quotes them exactly | When the orchestrator needs to locate something | Summarises, judges or changes what it finds |
| `as-built` | Draws a diagram of what a milestone really built and notes where that differs from the claim | After a milestone passes review, if the project has an agreed architecture | Judges or repairs what it finds |

## When it stops

If the harness stops with `BLOCKED`, that is deliberate: it needs a decision only you can make, rather than continuing to guess. There are two reasons:

- a question is unresolved; or
- work is still failing after the allowed tries (a task's retries, or two review and fix cycles).

The problem and a recommended decision are in the milestone's entry in `.harness/milestones.md`. Read it, decide, then tell Claude Code your decision and ask it to record it and reopen the milestone. No command does that for you, and running `/harness:implement` again before then stops at the same milestone.

## What it does to your repository

- In a git project, each milestone runs on its own branch, `m<n>-<slug>`. In a feature folder or on a combined branch, it stays on that branch.
- Each accepted task is one commit.
- Uncommitted work you already had comes across to that branch. If it clearly belongs to the job, it is committed there first, as its own commit. If that is unclear, the harness asks you.
- Its records live in `.harness/`.
- It never pushes and never merges into main. It never rewrites history. Merging your finished work is your decision.
- `/harness:combine-features`, which only you can run, does merge features into a separate combined branch; main is not changed.
- `/harness:tidy`, which only you can run, removes the spare project folders you say yes to; branches are kept.

More in the [workflow guide](docs/guides/workflow.md#what-it-does-to-your-repository).

## Guides

- [Install](docs/guides/install.md): install, update, uninstall, and work on the harness itself.
- [Workflow](docs/guides/workflow.md): every step, what the harness does to your repository, and the state it keeps.
- [Features](docs/guides/features.md): planning, feature copies, parallel loops, combining and tidying.
- [Testing](docs/guides/testing.md): slow tests and the full browser suite.
- [Telemetry](docs/guides/telemetry.md): recording, reviewing and measuring runs.
- [Worked example](docs/guides/worked-example.md): a tiny project really built with the harness, from rough idea to every milestone done, with shortened real output.

## Licence

The harness is released under the [MIT licence](LICENSE).
