# Milestones

## M1 — A feature can be started from roasting into its own worktree and branch

Status: TODO

### Outcome
The owner marks the work being roasted as a feature with a short name; once its requirements pass the gate, a new script `scripts/start-feature.py` (the step is a script so it can be tested at script level, as AC1 of the requirements asks) creates branch `feature/<name>` at the main branch's commit and a worktree at `<project parent>/<project dir name>.features/<name>`, files any inherited batch state under `.harness/archive/`, writes and commits the agreed `.harness/requirements.md` there, and leaves the main checkout untouched. Duplicate names, existing paths, invalid names and unwritable parents are refused with nothing created. Walking skeleton of the batch: every later milestone's fixtures start features this way. Operational-complexity signals: none (one new script, one skill edit, one new test file).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M1-AC1: Running `python3 scripts/start-feature.py demo <agreed requirements file>` in a git fixture creates branch `feature/demo` at the commit of the fixture's main branch and a worktree at `<fixture parent>/<fixture dir name>.features/demo` whose `.harness/requirements.md` equals the agreed file and is committed on `feature/demo`; the main checkout's `git status --porcelain` output and every file under its `.harness/` are identical before and after — `.harness-dev/test-start-feature.py` (FR2, AC1).
- [ ] M1-AC2: When main carries an earlier batch's state (`.harness/milestones.md`, `.harness/state.json`, `tasks/`, `evidence/`, `reviews/`), that state is moved in the new worktree into a new directory under `.harness/archive/` (no existing archive directory overwritten) and committed on `feature/demo` before or with the requirements, so the worktree's active `.harness/` holds only the new requirements and lists — `.harness-dev/test-start-feature.py` (FR2).
- [ ] M1-AC3: A start exits non-zero with one plain line naming the reason, and creates no branch, no worktree directory and no commit, when: `feature/<name>` already exists; the worktree path already exists; the name is not only lowercase letters, digits and hyphens; the worktree path's parent directory is not writable — one test per case in `.harness-dev/test-start-feature.py` (FR1 name rule, FR3, AC1, edge case "parent not writable").
- [ ] M1-AC4: `skills/roast-requirements/SKILL.md` lets the owner mark the work as a feature with a short name under the FR1 name rule, runs `scripts/start-feature.py` only after the requirements gate has passed, and otherwise keeps its steps, questions and requirements gate (the existing gate sentences are still present) — text assertions in `.harness-dev/test-start-feature.py` (FR1, AC1).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-start-feature.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`. No `.harness/settings.json` exists in this repository, so no full-suite line applies.

### Review

### Review Cycles
0

### Decisions
- Starting a feature is a script (`scripts/start-feature.py`) that the roast skill runs, so the git and file steps are testable at script level; the roast skill keeps the conversation (planning decision, 2026-12-07).
- Planning normalised `.harness/requirements.md` sub-items (FR8, FR10, FR12, FR13) from `  - (a)` to `  * (a)` bullets, wording unchanged, because the requirement-id parser (`scripts/requirements_ids.py`) synthesised duplicate FR ids from nested hyphen bullets (planning, 2026-12-07).

### Follow-ups
- `scripts/requirements_ids.py` treats nested `-` sub-bullets under a functional requirement as further requirements and reports duplicate ids; nested items currently have to use `*`. Outside this batch.

## M2 — Two features combine onto a new combined branch with their harness state filed per feature

Status: TODO

### Outcome
`/harness:combine-features <a> <b>` creates `combine/a+b` from current main in the main checkout and merges the features in the order given, filing each feature's harness state under `.harness/archive/features/<name>/` instead of merging it line by line, unioning the guard-test list and page-to-test map, and writing the combined branch's requirements. The mechanical steps live in a new `scripts/combine-features.py` that a first `skills/combine-features/SKILL.md` drives; this slice covers features whose code does not conflict. This is the batch's largest integration risk: every two features both change `.harness/` state, so their merge conflicts there unless the state is filed. Operational-complexity signals: none (one new script, one new skill, one new test file).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M2-AC1: In a fixture with two feature worktrees whose code changes touch different files, and one commit added to main after they started, `python3 scripts/combine-features.py` (the combine step, features `a b`) creates `combine/a+b` from current main's commit in the main checkout and merges `feature/a` then `feature/b` in that order (first-parent history: main's commit, then a's merge, then b's), so main's new commit is on the combined branch — `.harness-dev/test-combine-features.py` (FR9, edge case "main has moved on").
- [ ] M2-AC2: On `combine/a+b`, each feature's `.harness/requirements.md`, `milestones.md`, `state.json`, `evidence/`, `tasks/` and `reviews/` sit under `.harness/archive/features/<name>/` with their feature-branch contents, no file under `.harness/` contains a conflict marker, and no merge stopped on a `.harness/` state file — `.harness-dev/test-combine-features.py` (FR12a).
- [ ] M2-AC3: `.harness/guard-tests.md` and `.harness/page-tests.md` on the combined branch hold the union of main's and every feature's entries with no duplicate entry, and when both features add an entry for the same file both entries are kept — `.harness-dev/test-combine-features.py` (FR12b, edge case "same guard test or page mapping").
- [ ] M2-AC4: The combined branch's active `.harness/requirements.md` names the combined features and their merge order and has one functional requirement that every feature's acceptance-criteria tests pass together, and `scripts/requirements_ids.py` parses it without errors — `.harness-dev/test-combine-features.py` (FR12c).
- [ ] M2-AC5: A feature with no commits beyond its starting point combines as a no-op merge, and that is recorded in the combined branch's `.harness/combine.md` — `.harness-dev/test-combine-features.py` (edge case "a feature has no commits").

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions
- The mechanical steps of `/harness:combine-features` (listing, pre-checks, branch creation, merges, state filing, list union, test runs, fix milestone, records) go in `scripts/combine-features.py` so they are testable; judgement (classifying conflicts, asking the owner) stays in the skill (planning decision, 2026-12-07).

### Follow-ups

## M3 — /harness:combine-features lists features and refuses unsafe combines, and only the owner runs it

Status: TODO

### Outcome
With no feature names the skill lists every feature worktree with its name, path, branch, milestones DONE out of total and whether a loop runs there, changing nothing. Before creating anything it refuses unsafe combines (too few names, missing feature, running loop, dirty feature worktree, dirty main checkout) in one plain sentence each, and asks before combining a feature with unfinished milestones. The skill says it is owner-only, and the loop's instructions and the orchestrator say they never run it. `agents/orchestrator.md` is at its 720-line cap (`.harness-dev/test-orchestrator-inventory.py`), so its rule must extend an existing line (the `/harness:design` rule) rather than add lines. Operational-complexity signals: none (script and skill extended, two instruction files get one rule each, tests).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M3-AC1: `python3 scripts/combine-features.py` with no feature names (what the skill runs for `/harness:combine-features` with no arguments) prints, for every feature worktree of a fixture repository, its name, worktree path, branch, milestones DONE out of total (from its `.harness/state.json`) and whether a loop is running there (using `scripts/implement-loop.py`'s running-driver check), and leaves every branch, worktree and file unchanged — `.harness-dev/test-combine-features.py` (FR7, AC3).
- [ ] M3-AC2: Each FR8 refusal fires in a fixture with a non-zero exit and one plain sentence naming the feature and the reason, and creates no `combine/` branch: fewer than two names; a named feature with no worktree or branch; a named feature's loop running; a named feature's worktree with uncommitted changes outside `.harness/loop/`; uncommitted changes in the main checkout — one test per case in `.harness-dev/test-combine-features.py` (FR8a-d, AC3).
- [ ] M3-AC3: When a named feature has milestones not DONE, the pre-check lists them and creates nothing unless the owner's explicit yes is passed to the script; the skill text asks the owner and continues only on an explicit yes — test plus text assertion in `.harness-dev/test-combine-features.py` (FR8e, AC3).
- [ ] M3-AC4: `skills/combine-features/SKILL.md` has valid frontmatter that makes it `/harness:combine-features` and states it runs only when the owner invokes it; the loop's instructions (`skills/implement-loop/SKILL.md` and the system prompt `scripts/implement-loop.py` appends to each step session) and `agents/orchestrator.md` each state the skill is never run by them; `.harness-dev/test-orchestrator-inventory.py` still passes — text assertions in `.harness-dev/test-combine-features.py` (FR6, AC3).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, `python3 .harness-dev/test-orchestrator-inventory.py`, `python3 .harness-dev/test-implement-loop.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups
- The loop's deny-list blocks `git merge` in step sessions, but not `python3 scripts/combine-features.py`, which merges; FR6 is enforced by instruction only. A script-side refusal inside a loop session would be a further guard. Outside this batch's requirements.

## M4 — Combining settles mechanical conflicts itself and stops on real ones with plain options, recording each

Status: TODO

### Outcome
When a merge conflicts, `/harness:combine-features` resolves mechanical conflicts (both sides can be kept with neither feature's behaviour changed) without asking, and for real conflicts stops, explains in plain words what each feature wanted and what each choice would mean, gives options with a recommendation and applies the owner's choice. It never deletes or weakens a test or assertion without the owner's explicit approval, records every conflict in `.harness/combine.md`, and leaves nothing half-merged when the owner leaves mid-combine. Operational-complexity signals: IMPLEMENTATION_PLUS_LIVE_PROOF (seam check: the proof is a recorded fixture run of the skill on a local fixture repository, not a remote or production environment, and the conflict judgement cannot be shown any other way; no concurrency or lifecycle change, so the single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M4-AC1: `skills/combine-features/SKILL.md` defines mechanical conflicts (FR10a: resolved without asking, with the list and import examples) and real conflicts (FR10b: stop, explain in plain words what each feature wanted and what each choice would mean, give options with a recommendation, apply the owner's choice), and forbids resolving any conflict, including one inside a test file, by deleting or weakening a test or assertion without the owner's explicit approval — text assertions in `.harness-dev/test-combine-features.py` (FR10, edge case "real conflict inside a test file").
- [ ] M4-AC2: Every conflict is appended to `.harness/combine.md` with the file, what each side did, how it was resolved and who decided (`skill` or `owner`), through a recording step of `scripts/combine-features.py` that the skill text requires for every conflict — test of the recording step plus text assertion in `.harness-dev/test-combine-features.py` (FR11).
- [ ] M4-AC3: An abort step leaves nothing half-merged: run during a conflicted merge, it aborts the merge so `git status` reports no merge in progress, and the combined branch keeps only what was already committed — `.harness-dev/test-combine-features.py` (edge case "owner leaves mid-combine").
- [ ] M4-AC4: Fixture run: a fixture builder committed with the tests makes a repository whose two features add different entries to the same list (mechanical) and change the same function's return value differently (real); following `skills/combine-features/SKILL.md` on it resolves the list without asking, stops on the function with a plain explanation and options with a recommendation, and records both conflicts in `.harness/combine.md`; the commands run, the stop message and the resulting `combine.md` are saved under `.harness/evidence/M4-fixture-run/` (AC4).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, the recorded fixture run under `.harness/evidence/M4-fixture-run/`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups

## M5 — A combined branch is tested and either reported ready or given one fix milestone

Status: TODO

### Outcome
After all merges, `/harness:combine-features` runs on the combined branch every test file each feature added or changed, the combined guard tests, and the project's build and type checks where it has them, recording each command, exit status and output pointer under `.harness/evidence/`; it runs the whole browser suite through `scripts/full-suite.py` only on the owner's yes. On a failure it adds exactly one fix milestone, the way `/harness:full-suite` does, naming each failing test and its feature (or main), and stops; when everything passes it reports the branch ready and commits the record and evidence. Operational-complexity signals: none (script and skill extended, tests, one fixture run).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M5-AC1: After all merges the test step runs, on the combined branch, every test file each feature added or changed (found from `git diff` between the feature's starting commit and `feature/<name>`), every guard test in the combined `.harness/guard-tests.md`, and the project's build and type-check commands where it has them, and records each command, its exit status and a pointer to its output file under `.harness/evidence/` — `.harness-dev/test-combine-features.py` (FR13a-c).
- [ ] M5-AC2: The whole browser suite runs through `scripts/full-suite.py` only after the owner's explicit yes: the skill text asks the question, and the script's test step never invokes `scripts/full-suite.py` unless told the owner said yes — text assertion plus test in `.harness-dev/test-combine-features.py` (FR13d, AC5).
- [ ] M5-AC3: In a fixture whose combined result breaks one feature's test, exactly one fix milestone is added to the combined branch's `.harness/milestones.md` and `.harness/state.json`, built as `skills/full-suite/SKILL.md` builds its fix milestone and listing each failing test with the feature (or main) it came from; `scripts/check-state.py` passes on the result; and the skill stops telling the owner that `/harness:implement` or the loop can be run on the combined branch — test in `.harness-dev/test-combine-features.py` plus fixture-run evidence under `.harness/evidence/M5-fixture-run/` (FR14, AC5).
- [ ] M5-AC4: In a fixture where every check passes, the branch is reported ready for the owner's testing and `.harness/combine.md` and the evidence are committed on the combined branch, leaving `git status --porcelain` empty — test in `.harness-dev/test-combine-features.py` plus fixture-run evidence (FR15, AC5).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, the recorded fixture runs under `.harness/evidence/M5-fixture-run/`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups

## M6 — Re-running a combine updates or starts fresh, and never touches main, remotes or existing branches

Status: TODO

### Outcome
When the combined branch for the same features already exists, `/harness:combine-features` asks whether to update it (merging each feature's newer commits under the same conflict, record and test rules) or start fresh on `combine/<...>-<n>`, the next free number, renaming and deleting nothing. No step of the skill or its script merges into main, pushes, opens a pull request, or deletes or moves a feature branch, feature worktree or combined branch. Operational-complexity signals: none (script and skill extended, tests).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M6-AC1: When `combine/a+b` already exists, the skill text asks whether to update it or start fresh, and *start fresh* creates `combine/a+b-2` (the next free number: `-3` when `-2` exists) from current main, renaming and deleting nothing — test plus text assertion in `.harness-dev/test-combine-features.py` (FR17, AC6).
- [ ] M6-AC2: *Update* merges each feature's commits newer than the existing combined branch into it under the same conflict, record and test steps: a feature's new commit arrives on the existing branch and `.harness/combine.md` records the update — `.harness-dev/test-combine-features.py` (FR17).
- [ ] M6-AC3: Neither `skills/combine-features/SKILL.md` nor `scripts/combine-features.py` runs `git merge` with main checked out, `git push`, `gh pr`, `git branch -d`/`-D`/`-m`, or `git worktree remove`/`move` — text and source assertions — and in a fixture main's ref and every feature branch, feature worktree and earlier combined branch are unchanged after a combine and a start fresh — `.harness-dev/test-combine-features.py` (FR16, AC6).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups

## M7 — Loops in two feature worktrees run at once and each notification names its feature

Status: TODO

### Outcome
`scripts/implement-loop.py` runs one loop per feature worktree at the same time, keeps refusing a second loop in the same worktree, and labels every notification from a feature worktree `[<project> / <feature>]` while a project without features keeps `[<project>]`. The deny-list is unchanged. Operational-complexity signals: CONCURRENCY_LIFECYCLE (seam check: the start lock is already an flock on each worktree's own `.harness/` and the driver state lives in that worktree's `.harness/loop/`, so no lock or lifecycle ownership is expected to change; the milestone proves concurrency with tests and changes only the label; a single signal does not require a split).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M7-AC1: Two loops started with `python3 scripts/implement-loop.py start` (fake claude, as the existing tests use) in two feature worktrees of one fixture repository run at once: `status` in each worktree reports a running driver and neither start is refused — test in `.harness-dev/test-implement-loop.py` (FR4, AC2).
- [ ] M7-AC2: Every notification sent from a feature worktree is labelled `[<project> / <feature>]`, `<project>` being the main checkout's directory name and `<feature>` the feature's name (for example `[FootballGame / auction-v2]`) — test in `.harness-dev/test-implement-loop.py` (FR5, AC2).
- [ ] M7-AC3: A second `start` in a feature worktree whose loop is running is still refused with the existing reason — test in `.harness-dev/test-implement-loop.py` (FR4, AC2).
- [ ] M7-AC4: In a project with no feature worktrees the label stays `[<project>]`: the existing label tests in `.harness-dev/test-implement-loop.py` pass unedited, and `test_builder_returns_locked_down_command` passes unedited, so `DENY_RULES` is unchanged — `python3 .harness-dev/test-implement-loop.py` (Constraints: deny-list unchanged).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-implement-loop.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups

## M8 — The README documents features and combining, and projects without features work exactly as before

Status: TODO

### Outcome
`README.md` documents features, starting a feature from roasting, running loops in parallel and `/harness:combine-features`, and lists that skill as owner-only. A project with no feature worktrees behaves as today: the combine listing reports no features and changes nothing, roasting without a feature name is unchanged, and the existing `.harness-dev` suite passes unchanged in meaning. Operational-complexity signals: none (README and one test).

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M8-AC1: `README.md` has sections documenting features, starting a feature from roasting, running loops in parallel, and `/harness:combine-features`, and its skill list names `/harness:combine-features` as owner-only — text assertions in `.harness-dev/test-combine-features.py` (FR19, AC7).
- [ ] M8-AC2: In a repository with no feature worktrees, `python3 scripts/combine-features.py` with no names says there are no features and changes no branch or file, and `skills/roast-requirements/SKILL.md` makes the feature step optional so a roast without a feature name writes `.harness/requirements.md` in the current checkout as today — test plus text assertion in `.harness-dev/test-combine-features.py` (FR18).
- [ ] M8-AC3: Every `.harness-dev/test-*.py` passes (`for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`), and `git diff` from this plan's planning commit over the existing `.harness-dev/test-*.py` files only adds tests or edits an assertion whose change is listed with its reason under this milestone's Evidence (FR18, AC7).

### Baseline

### Evidence

### Validation
Planned: `python3 .harness-dev/test-combine-features.py`, then `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done`.

### Review

### Review Cycles
0

### Decisions

### Follow-ups
