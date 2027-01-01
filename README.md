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

1. Roast your rough requirement and agree the result:
   `/harness:roast-requirements <your rough requirement>`
2. For a new project, agree an architecture with `/harness:architect` (optional).
3. Carve a smaller first version with `/harness:scope-mvp` (optional).
4. Plan the agreed requirements into milestones: `/harness:plan`
5. Run implementation: `/harness:implement`. The harness works through the
   planned milestones, testing each one and getting it fresh-reviewed.

If the harness stops with `BLOCKED`, that is deliberate: it needs a decision
only you can make. The harness never pushes or merges.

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
| `/harness:review-runs` | Studies the recorded runs: spend, repeated problems, causes and suggested changes | You want to learn from past runs | One dated report; nothing else is changed | Yes |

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

## Guides

- [Install](docs/guides/install.md): install, update, uninstall, and work on the harness itself.
- [Workflow](docs/guides/workflow.md): every step, what the harness does to your repository, and the state it keeps.
- [Features](docs/guides/features.md): planning, feature copies, parallel loops, combining and tidying.
- [Testing](docs/guides/testing.md): slow tests and the full browser suite.
- [Telemetry](docs/guides/telemetry.md): recording, reviewing and measuring runs.

## Philosophy

Requirements, tests, diffs and evidence are authoritative.
Agent confidence is not.

## Licence

The harness is released under the [MIT licence](LICENSE).
