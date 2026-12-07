# Requirements

## Goal

Let one project build several features at the same time. Each feature has its own
agreed requirements, its own milestone plan, its own git worktree and branch, and its
own implement loop, so two features take about as long as the slower one rather than
both added together. A new owner-run skill, `/harness:combine-features`, then brings
two or more features together on a new combined branch, settles merge conflicts
(asking the owner only where the features genuinely disagree), tests the result, and
either reports the branch ready or adds one fix milestone for what broke.

Projects that never use features keep working exactly as they do today.

## Functional Requirements

### Starting a feature

- [FR1] `skills/roast-requirements/SKILL.md` lets the owner mark the work being
  roasted as a **feature** with a short name. The name must be lowercase letters,
  digits and hyphens. Roasting itself, its questions and its requirements gate are
  unchanged.
- [FR2] Once a feature's requirements pass the gate, the harness creates a git
  worktree for it on a new branch `feature/<name>`. The branch starts at the current
  commit of the project's main branch. The worktree sits outside the repository, at
  `<project parent>/<project dir name>.features/<name>`. The agreed requirements are
  written to that worktree's `.harness/requirements.md` and committed on
  `feature/<name>`. Any earlier batch's state inherited from main in that worktree
  is archived first, under `.harness/archive/`, as the harness does today. The main
  checkout's working tree and `.harness/` state are not modified.
- [FR3] Starting a feature is refused, with a plain one-line reason, when the
  `feature/<name>` branch already exists or the worktree path already exists.
  Nothing is created in that case.
- [FR4] Inside a feature worktree, `/harness:implement`, `/harness:implement-loop`,
  `/harness:full-suite` and the agents behave exactly as in a normal project.
  Planning, milestone branches, review, the per-batch full-suite question and the
  guard-test and page-to-test lists all apply to that worktree. Loops in different
  worktrees of the same repository can run at the same time. The existing
  one-loop-per-project check still holds within each worktree.
- [FR5] Every loop notification sent from a feature worktree names the feature as
  well as the project, for example `[FootballGame / auction-v2]`, so two concurrent
  loops can be told apart.

### Combining features: `/harness:combine-features`

- [FR6] New skill `skills/combine-features/SKILL.md`, invoked as
  `/harness:combine-features <feature> <feature> [...]`. It runs only when the owner
  invokes it. The implement loop and the orchestrator never run it, and the loop's
  prompt and orchestrator instructions say so.
- [FR7] Invoked with no feature names, it lists every feature worktree of the
  repository with: its name, its worktree path, its branch, its milestones DONE out
  of total, and whether a loop is running there. It changes nothing.
- [FR8] Pre-checks, before anything is created:
  - (a) It refuses when fewer than two features are named, or when a named feature
    has no worktree or branch.
  - (b) It refuses when a named feature's loop is running.
  - (c) It refuses when a named feature's worktree has uncommitted changes outside
    the loop's ignored state.
  - (d) It refuses when the main checkout has uncommitted changes.
  - (e) When a named feature has milestones not DONE, it lists them and continues
    only on the owner's explicit yes.

  Each refusal names the feature and the reason in one plain sentence.
- [FR9] It creates the combined branch `combine/<feature>+<feature>[+...]` from the
  current main commit, in the main checkout. It then merges the features into it one
  at a time, in the order the owner gave.
- [FR10] Conflict resolution:
  - (a) **Mechanical conflicts** are resolved by the skill without asking. Both sides
    can be kept with neither feature's intended behaviour changed: for example, both
    added entries to the same list or imports to the same file, or one side's
    changes are untouched by the other's.
  - (b) **Real conflicts** are where the two sides produce different behaviour or
    output that either feature's requirements, acceptance criteria or tests rely on.
    For these the skill stops and explains, in plain words, what each feature wanted
    and what each choice would mean. It gives options with a recommendation, and
    applies the owner's choice.
  - (c) The skill never resolves a conflict by deleting or weakening a test or an
    assertion without the owner's explicit approval.
- [FR11] Every conflict is recorded in the combined branch's record
  (`.harness/combine.md`): the file, what each side did, how it was resolved, and
  who decided (skill or owner).
- [FR12] Harness state on the combined branch:
  - (a) Each feature's `requirements.md`, `milestones.md` and `state.json`, and its
    `evidence/`, `tasks/` and `reviews/`, are filed under
    `.harness/archive/features/<name>/` rather than merged line by line.
  - (b) The guard-test list (`.harness/guard-tests.md`) and the page-to-test map
    (`.harness/page-tests.md`) are combined as the union of main's and every
    feature's entries, without duplicates.
  - (c) The combined branch's active `.harness/requirements.md` states the combine:
    which features, in what order, and one requirement that every feature's
    acceptance-criteria tests pass together. That is what a fix milestone (FR14)
    is planned against.
- [FR13] Testing after all merges, all on the combined branch:
  - (a) It runs every test file each feature added or changed, found from its diff
    against the commit it started from.
  - (b) It runs the guard tests in the combined guard-test list.
  - (c) It runs the project's build and type checks, where the project has them.
  - (d) It asks the owner whether to also run the whole browser suite, using
    `scripts/full-suite.py`, and runs it only on a yes.

  It records each command, its exit status, and a pointer to its output under
  `.harness/evidence/`.
- [FR14] On a failure in FR13, the skill adds one fix milestone to the combined
  branch's `.harness/milestones.md`. It does this the way `/harness:full-suite`
  does, listing each failing test and the feature (or main) it came from. It then
  stops and tells the owner that `/harness:implement` or the loop can be run on the
  combined branch to fix it.
- [FR15] When every FR13 check passes, the skill reports the combined branch as
  ready for the owner's testing. It commits the combine record and evidence on the
  combined branch.
- [FR16] The skill never merges into main, pushes, opens a pull request, or deletes
  or moves a feature branch, a feature worktree or the combined branch.
- [FR17] When `combine/<...>` for the same features already exists, the skill asks
  the owner whether to update it or start fresh. *Update* merges each feature's
  newer commits into the existing branch under FR10–FR15. *Start fresh* renames
  nothing and deletes nothing: it creates `combine/<...>-2` (next free number) from
  current main.

### Unchanged behaviour and documentation

- [FR18] A project with no feature worktrees behaves exactly as today. No existing
  skill, agent or script requires features to exist.
- [FR19] `README.md` documents features, starting a feature from roasting, running
  loops in parallel, and `/harness:combine-features`. The skill list names
  `/harness:combine-features` as owner-only.

## Acceptance Criteria

- AC1 (FR1–FR3): roasting a feature named `demo` in a git fixture creates the
  `feature/demo` branch at main's commit and a worktree at the FR2 path. The
  worktree holds the agreed `.harness/requirements.md`, committed. The main
  checkout's `git status` and `.harness/` are unchanged. A second start with the
  same name is refused and creates nothing. These are shown by a script-level test
  where the step is a script, and by skill-text assertions for the instructions.
- AC2 (FR4, FR5): two loops started in two feature worktrees of one fixture
  repository both run at once: `status` reports both running and neither refuses.
  Each loop's notifications carry `<project> / <feature>`. A second loop in the
  same worktree is still refused. These are shown by automated tests against
  `scripts/implement-loop.py`.
- AC3 (FR6–FR8): with no arguments the skill lists features as FR7 describes.
  Every FR8 refusal fires in a fixture and creates no branch. The loop prompt and
  the orchestrator say the skill is never run by them. These are shown by tests
  and skill-text assertions.
- AC4 (FR9–FR12): in a fixture where two features edit the same list (mechanical)
  and the same function's return value (real), the combine creates the FR9 branch
  and resolves the list without asking. It stops on the function with a plain
  explanation and options. Both conflicts are recorded in `.harness/combine.md`.
  Feature state is filed under `.harness/archive/features/` and the guard and page
  lists are unioned. This is shown by a fixture run with recorded evidence.
- AC5 (FR13–FR15): in a fixture combine whose merged result breaks one feature's
  test, exactly one fix milestone is added, naming that test and its feature, and
  the skill stops. In a passing fixture, the branch is reported ready and the
  record and evidence are committed. The whole browser suite runs only after a
  yes. This is shown by a fixture run with recorded evidence.
- AC6 (FR16, FR17): no step of the skill runs `git merge` into main, `git push`,
  `gh pr`, or deletes a branch or worktree. An existing combined branch triggers
  the update-or-fresh question, and *start fresh* creates `-2`. This is shown by
  skill-text assertions plus the fixture run.
- AC7 (FR18, FR19): the existing `.harness-dev/test-*.py` suite passes unchanged in
  meaning, and the README sections exist.

## Constraints

- Parallel work uses `git worktree`. No new runtime infrastructure, server, queue
  or database.
- The loop's deny-list is unchanged. In particular, the loop still may not run
  `git merge`. Merging happens only in the owner's interactive session, through
  `/harness:combine-features`.
- `.harness/requirements.md` stays the only persisted requirements state per
  worktree or branch (template rule).
- Existing requirement-id rules are unchanged. Feature ids are per-feature
  documents and are not renumbered when combined. They are archived, not merged.

## Non-Goals

- Merging the combined branch into main, pushing, or opening pull requests.
- Removing feature worktrees or branches after combining.
- A feature that depends on another feature's unmerged work.
- Predicting or warning up front that two features are likely to conflict.
- Running `/harness:combine-features` unattended or from the loop.
- Splitting one roast into several features automatically.

## Edge Cases

- **Main has moved on** since a feature started. The combined branch starts from
  current main, so main's new commits are included. Conflicts with main are handled
  by the same FR10 rules.
- **The owner leaves mid-combine.** No half-merged state is left: an in-progress
  merge is aborted, and the partially built combined branch is left with what is
  committed. Running the skill again offers update or start fresh (FR17).
- **A feature has no commits** beyond its starting point. It is listed, and
  combining it is a no-op merge that is recorded.
- **Both features add a guard test or page mapping for the same file.** The union
  keeps both entries.
- **A real conflict sits inside a test file.** FR10(b) and FR10(c) apply. No
  assertion is dropped without approval.
- **A worktree path's parent directory is not writable.** Starting the feature is
  refused with the reason, and nothing is created.

## Decisions / Clarifications

Owner decisions, 7 Dec 2026:

- Parallel features each get a separate working copy (git worktree), plan and loop,
  rather than one loop taking turns.
- Conflicts: settle mechanical ones automatically and ask the owner only on real
  disagreements.
- Testing after a combine: each feature's tests plus guard tests (and build/type
  checks). The whole browser suite runs only if the owner says yes.
- The result goes to a new combined branch. Main is untouched until the owner
  merges.
- Each feature is roasted on its own, and a second can be roasted while the first's
  loop runs.
- A failing combined test run becomes one fix milestone on the combined branch.
- Skill name: `/harness:combine-features`.

Claude's decisions, presented to the owner with the requirements, 7 Dec 2026:

- Worktree location: `<project>.features/<name>`.
- Duplicate names are refused.
- Notifications carry the feature name.
- Unfinished milestones need the owner's yes to combine.
- Harness state is archived per feature, and the guard and page lists are unioned.
- An existing combined branch prompts update or start fresh.
- An abandoned combine leaves nothing half-merged.

## Open Questions

None
