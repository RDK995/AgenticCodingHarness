# M47 rule-by-rule comparison (M47-AC2, FR106, AC45)

- Old: `git show 98ec4316becb8c5250e05c4ab2da0160acff3489:README.md` (M45 baseline, 448 lines)
- New: `README.md` and `docs/guides/*.md` at commit `fe242389f1be908c4256d024f10faf3f91b71167`
- Judged by reading both sides; the mechanical check at the end supports it.

## Old section: Introduction (`# harness`)

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 1 | 1,3-4 | `harness` is a minimal Claude Code plugin turning rough requirements into reviewed, tested implementation through a controlled agentic workflow | `README.md` | `# harness` | kept |

## Old section: Install

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 2 | 8,11 | Point Claude Code at this repository folder: `claude --plugin-dir /path/to/this/repo` (now the development route) | `docs/guides/install.md` | `## Develop the harness from a folder` | permitted: P1 |
| 3 | 14,17 | In a running session, load it or pick up changes with `/reload-plugins` | `docs/guides/install.md` | `## Develop the harness from a folder` | permitted: P2 |
| 4 | 20 | No database, MCP server or other external runtime is required for the workflow | `README.md` | `## Install` | kept |
| 5 | 20 | The optional telemetry uses Docker | `README.md` | `## Install` | kept |

## Old section: Workflow

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 6 | 24 | Step 1: run `/harness:roast-requirements <your rough requirement>` | `docs/guides/workflow.md` | `## Workflow` | kept |
| 7 | 25-26 | Agree the requirements; the skill will not write `Open Questions: None` before you have answered | `docs/guides/workflow.md` | `## Workflow` | kept |
| 8 | 27-28 | A screen-changing requirement makes roasting offer `/harness:design`: three options in the project's theme, revised to your pick | `docs/guides/workflow.md` | `## Workflow` | kept |
| 9 | 29 | Design runs only with you present; the unattended loop never runs it | `docs/guides/workflow.md` | `## Workflow` | kept |
| 10 | 30 | On a phone, the options page has a jump bar pinned to the top | `docs/guides/workflow.md` | `## Workflow` | kept |
| 11 | 31-33 | New project: `/harness:architect` proposes components, boundaries and technology choices, draws a diagram, writes `.harness/architecture.md` once you agree | `docs/guides/workflow.md` | `## Workflow` | kept |
| 12 | 34-36 | Skip architect when adding to an existing codebase; the harness inspects it instead | `docs/guides/workflow.md` | `## Workflow` | kept |
| 13 | 37-41 | `/harness:scope-mvp` cuts scope to the smallest implementation carrying one real user to a wanted result, asks what documents cannot answer, records deferrals and their order | `docs/guides/workflow.md` | `## Workflow` | kept |
| 14 | 41-42 | Skip scope-mvp when scope is already minimal or nothing short of all of it is usable | `docs/guides/workflow.md` | `## Workflow` | kept |
| 15 | 43-45 | `/harness:plan` refuses before the requirements gate passes, makes milestones, asks the per-batch full-suite question, stops | `docs/guides/workflow.md` | `## Workflow` | kept |
| 16 | 45-46 | When requirements split into separately buildable groups, plan suggests features (cross-reference now a link) | `docs/guides/workflow.md` | `## Workflow` | kept |
| 17 | 47 | Step 6: run `/harness:implement` | `docs/guides/workflow.md` | `## Workflow` | kept |
| 18 | 48-49 | The harness implements, tests and fresh-reviews each planned milestone before the next | `docs/guides/workflow.md` | `## Workflow` | kept |
| 19 | 49-51 | With agreed requirements but no milestones, it stops and points to `/harness:plan` | `docs/guides/workflow.md` | `## Workflow` | kept |
| 20 | 52-54 | With every milestone `DONE`, it mechanically confirms requirement ownership and reports milestones, evidence and follow-ups; no extra project-wide review | `docs/guides/workflow.md` | `## Workflow` | kept |
| 21 | 55-57 | `/harness:combine-features <feature> <feature>` is owner-only and merges finished feature worktrees onto one branch for testing; the loop and harness never run it | `docs/guides/workflow.md` | `## Workflow` | kept |
| 22 | 58-60 | `/harness:tidy` is owner-only: lists spare working copies, removes clean already-merged ones you say yes to; the loop and harness never run it | `docs/guides/workflow.md` | `## Workflow` | kept |
| 23 | 62-63 | With an MVP, put it in front of someone before going further | `docs/guides/workflow.md` | `## Workflow` | kept |
| 24 | 63-65 | Then re-invoke `/harness:scope-mvp` to promote the next increment, reordering if needs differ from the plan | `docs/guides/workflow.md` | `## Workflow` | kept |
| 25 | 65-68 | If the first version did not deliver its outcome, return to `/harness:roast-requirements` rather than build a larger one | `docs/guides/workflow.md` | `## Workflow` | kept |
| 26 | 70-72 | With an agreed architecture, each completed milestone is drawn from its own diff into `.harness/as-built/M<n>.md` | `docs/guides/workflow.md` | `## Workflow` | kept |
| 27 | 72-73 | The milestone reviewer grades undeclared divergence and existing interfaces touched by that diff | `docs/guides/workflow.md` | `## Workflow` | kept |
| 28 | 73-74 | As-built records are not composed into a separate project-wide review | `docs/guides/workflow.md` | `## Workflow` | kept |
| 29 | 76-78 | `BLOCKED` is deliberate (unresolved ambiguity or two failed review cycles); only you can decide | `docs/guides/workflow.md` | `## Workflow` | kept |

## Old section: Planning: /harness:plan

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 30 | 82-83 | Plan is the owner-run planning step; refuses unless `Open Questions` is `None` | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 31 | 83-85 | It turns agreed requirements into milestones (or adds a batch), asks the per-batch full-suite question, stops | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 32 | 86-87 | `/harness:implement` and the loop no longer plan; without milestones they stop and point to plan | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 33 | 89-91 | Before planning it checks for a split into groups buildable and testable without another's unmerged work | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 34 | 91 | No split: plans as one piece without asking | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 35 | 92-94 | Split: suggests name, requirement and criterion ids, and one line of reason per feature; nothing created before you answer | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 36 | 96 | yes: creates the features | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 37 | 97-98 | no: plans as one piece in the current checkout; no branch or worktree | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 38 | 99-100 | adjust: move ids, rename or merge; the new split is shown again | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |
| 39 | 102 | No answer: nothing is created | `docs/guides/features.md` | `## Planning: /harness:plan` | kept |

## Old section: Features

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 40 | 106-108 | Per feature: branch `feature/<name>` from main's current commit and a worktree at `<project parent>/<project dir name>.features/<name>` | `docs/guides/features.md` | `## Features` | kept |
| 41 | 108-111 | The worktree gets its share of requirements (original ids), its own plan and full-suite question, committed on `feature/<name>` | `docs/guides/features.md` | `## Features` | kept |
| 42 | 111-113 | Main checkout archives the split requirements under `.harness/archive/` with an id-to-feature note; only that move is committed | `docs/guides/features.md` | `## Features` | kept |
| 43 | 115-117 | An existing branch or worktree path, or unwritable parent, refuses the whole split with one plain line; nothing created | `docs/guides/features.md` | `## Features` | kept |
| 44 | 119-122 | In a feature worktree implement, the loop, full-suite, review, guard-test and page-test lists work as normal | `docs/guides/features.md` | `## Features` | kept |
| 45 | 122-123 | A milestone there commits straight to `feature/<name>`, no milestone branch | `docs/guides/features.md` | `## Features` | kept |
| 46 | 123-125 | A first phase opening on a `combine/...` branch also commits straight to it | `docs/guides/features.md` | `## Features` | kept |
| 47 | 125-126 | A feature worktree off its `feature/<name>` branch is wrong: the build stops and says so | `docs/guides/features.md` | `## Features` | kept |
| 48 | 126-127 | `/harness:combine-features` can catch it up on your yes | `docs/guides/features.md` | `## Features` | kept |
| 49 | 127-128 | A project that never splits has no features and works as before | `docs/guides/features.md` | `## Features` | kept |

## Old section: New work while earlier work is unfinished

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 50 | 132-133 | Unfinished means any milestone not `DONE` (`BLOCKED` counts) or a running loop in this checkout | `docs/guides/features.md` | `## New work while earlier work is unfinished` | kept |
| 51 | 135-137 | In that state, roasting writes to `.harness/next-requirements.md`, not `requirements.md`, and commits nothing | `docs/guides/features.md` | `## New work while earlier work is unfinished` | kept |
| 52 | 137-139 | Roasting again adds to the file; the loop ignores it and never commits it | `docs/guides/features.md` | `## New work while earlier work is unfinished` | kept |
| 53 | 141-143 | Plan still runs, giving the new work its own feature worktree from main, even for one feature | `docs/guides/features.md` | `## New work while earlier work is unfinished` | kept |
| 54 | 143-146 | It shows features first; yes creates and removes the holding file; adjust reshows; no or silence creates nothing and keeps the file | `docs/guides/features.md` | `## New work while earlier work is unfinished` | kept |
| 55 | 148-150 | If new work needs an unfinished milestone, plan says which and offers **own copy anyway** or **wait** (creates nothing, keeps file) | `docs/guides/features.md` | `## New work while earlier work is unfinished` | kept |
| 56 | 152-154 | Once nothing is unfinished, plan folds the holding file into `requirements.md`, removes it, plans as usual (single feature in current checkout) | `docs/guides/features.md` | `## New work while earlier work is unfinished` | kept |

## Old section: Running loops in parallel

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 57 | 158-159 | Start `/harness:implement-loop` in each feature worktree; loops in different worktrees run at once | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 58 | 159-160 | A second loop in the same worktree is refused | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 59 | 162-164 | Feature worktree notifications are labelled `[<project> / <feature>]` | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 60 | 164 | Plain projects keep `[<project>]` | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 61 | 166-167 | If the ntfy connection fails, up to three tries in all | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 62 | 167-168 | A still-failing one is written to `.harness/loop/loop.log` as `notification not sent`; the loop carries on | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 63 | 170-172 | On a usage limit with a readable reset no more than 12 hours away, wait to 2 minutes after reset, then continue | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 64 | 172-173 | One notification naming the reset time when the wait begins | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 65 | 173-174 | `status` shows "waiting for the usage limit to reset at <time>"; `stop` ends the wait at once | `docs/guides/features.md` | `## Running loops in parallel` | kept |
| 66 | 174-175 | Otherwise the loop stops as before | `docs/guides/features.md` | `## Running loops in parallel` | kept |

## Old section: Combining features: /harness:combine-features

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 67 | 179-180 | Owner-only; the loop and harness never run it | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 68 | 182-184 | No names: lists each feature worktree (name, path, branch, DONE/total, loop running); changes nothing | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 69 | 184-186 | A worktree off `feature/<name>` is marked with its branch and how far the feature branch is behind, or diverged | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 70 | 188-191 | With two or more names, refuses with one sentence per problem: no worktree or branch, loop running, uncommitted changes in it or in main | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 71 | 191-192 | Unfinished milestones are listed; continues only on explicit yes | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 72 | 194-197 | A worktree on another branch stops the combine before creating anything; only on explicit yes fast-forwards, switches back, carries on | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 73 | 197-198 | This is the one exception to never moving a feature branch | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 74 | 198-200 | Catch-up refuses on divergence, running loop or uncommitted changes; the previous branch is kept | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 75 | 202-203 | Creates `combine/<a>+<b>` from main's commit in the main checkout and merges in the order given | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 76 | 203-204 | Mechanical conflicts resolved without asking | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 77 | 204-207 | A real conflict stops: explains both sides and choices, recommends, applies your choice | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 78 | 207-208 | Every conflict is recorded in `.harness/combine.md` on the combined branch | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 79 | 208-210 | Feature harness state filed under `.harness/archive/features/<name>/`; guard-test and page-test lists unioned | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 80 | 212-213 | A milestone in main's plan that the feature finished is marked DONE in the combined plan | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 81 | 213-215 | A missing requirement or finished work shown open stops the combine with problems listed, before testing or building | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 82 | 217 | Runs the features' tests, guard tests, build and type checks | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 83 | 218 | Whole browser suite only on a yes | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 84 | 219-220 | Any failure adds one fix milestone to the combined branch, run with implement or the loop | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 85 | 222-223 | Never merges into main, pushes, opens a pull request, or deletes a branch or worktree | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |
| 86 | 223-224 | Existing `combine/` for the same features: asks to update it or start a new `-2` branch | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | kept |

## Old section: Tidying spare copies: /harness:tidy

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 87 | 228-229 | Owner-only; the loop and harness never run it | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 88 | 229 | Run it from the main checkout | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 89 | 231-233 | Lists every linked worktree except main, whatever made it (feature, hotfix, detached-HEAD, scratch) | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 90 | 233-235 | Shows path, branch or "no branch", removability, and a one-line reason if not; listing changes nothing | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 91 | 237-239 | Removable only if its work is already in main | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 92 | 240-241 | No uncommitted or untracked files (the loop's ignored state does not count) | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 93 | 242 | No loop running in it | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 94 | 243 | Not locked | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 95 | 245-246 | Never removes the main checkout or the copy you run from | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 96 | 248-249 | Each removal is asked separately; only explicit yes removes; no answer removes nothing | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 97 | 251-252 | Removal deletes the folder including ignored files; runs without `--force` | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 98 | 252-253 | Branches are always kept, never deleted, renamed or moved | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 99 | 253-255 | A failed removal reports path and git's reason in one sentence and continues | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |
| 100 | 255 | Never merges, pushes or opens a pull request | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | kept |

## Old section: What it does to your repository

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 101 | 259-261 | Each milestone has its own branch `m<n>-<slug>` off `HEAD` when it opens; each accepted task is committed to it | `docs/guides/workflow.md` | `## What it does to your repository` | kept |
| 102 | 261-263 | Uncommitted work comes across and is committed first as its own commit; your old branch is left as found | `docs/guides/workflow.md` | `## What it does to your repository` | kept |
| 103 | 264-265 | A milestone's diff is `git diff <baseline> HEAD`; reviewer, verifier and as-built read it from git | `docs/guides/workflow.md` | `## What it does to your repository` | kept |
| 104 | 267-268 | Never pushes, merges, deletes a branch, squashes or rewrites history | `docs/guides/workflow.md` | `## What it does to your repository` | kept |
| 105 | 268-269 | Integrating a finished milestone is your decision | `docs/guides/workflow.md` | `## What it does to your repository` | kept |
| 106 | 269-270 | At `DONE` the verified per-task commits are kept | `docs/guides/workflow.md` | `## What it does to your repository` | kept |
| 107 | 270-272 | Not a git repository: says so once in the milestone record, runs without this, never runs `git init` | `docs/guides/workflow.md` | `## What it does to your repository` | kept |

## Old section: State

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 108 | 276-277 | Resume state is versioned structured state with Markdown views | `docs/guides/workflow.md` | `## State` | kept |
| 109 | 280-284 | Files: `requirements.md`, `architecture.md` (new only), `milestones.md`, `state.json` (authoritative), `mvp.md` (MVP only) | `docs/guides/workflow.md` | `## State` | kept |
| 110 | 285-286 | `.harness/full/` (MVP only, unedited full scope); `.harness/as-built/` (new only, per milestone) | `docs/guides/workflow.md` | `## State` | kept |
| 111 | 287-289 | `tasks/` and `reviews/` are scratch, not status; `evidence/` holds validation artifacts keyed by task/milestone and commit | `docs/guides/workflow.md` | `## State` | kept |
| 112 | 292 | `requirements.md` is the agreed, implementation-ready requirements | `docs/guides/workflow.md` | `## State` | kept |
| 113 | 293-296 | `architecture.md` is the agreed design plus a deviation log; milestones name the components they realise | `docs/guides/workflow.md` | `## State` | kept |
| 114 | 297-298 | `as-built/` records what was constructed, from the diff | `docs/guides/workflow.md` | `## State` | kept |
| 115 | 298-299 | `state.json` carries statuses, ids, ownership, review cycles, artifact paths | `docs/guides/workflow.md` | `## State` | kept |
| 116 | 299-301 | `milestones.md` is the human view, checked against state.json on every transition | `docs/guides/workflow.md` | `## State` | kept |
| 117 | 302-307 | `mvp.md`/`full/` exist only on carved projects; the main documents hold the MVP, the full scope waits under `full/` | `docs/guides/workflow.md` | `## State` | kept |
| 118 | 306-307 | `mvp.md` records what counts as delivered, manual steps, and the return order | `docs/guides/workflow.md` | `## State` | kept |
| 119 | 308-310 | `tasks/` packets are written once; nothing reads them for status | `docs/guides/workflow.md` | `## State` | kept |
| 120 | 310-311 | `examples/` shows what each looks like filled in | `docs/guides/workflow.md` | `## State` | kept |

## Old section: Slow tests

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 121 | 315 | A test file is slow when its last measured run took 1 minute or more | `docs/guides/testing.md` | `## Slow tests` | kept |
| 122 | 315-317 | The harness measures and keeps times under `.harness/evidence/slow-tests/`, readable by every agent | `docs/guides/testing.md` | `## Slow tests` | kept |
| 123 | 317-318 | Browser test files count; a file with no recorded time runs as normal and is timed | `docs/guides/testing.md` | `## Slow tests` | kept |
| 124 | 320-321 | Worker runs quick tests, slow only to prove the fix, and names each one left for the verifier | `docs/guides/testing.md` | `## Slow tests` | kept |
| 125 | 321-322 | The verifier does the slow run that counts | `docs/guides/testing.md` | `## Slow tests` | kept |
| 126 | 322-323 | Verifier's and reviewer's slow passes are saved; both may reuse a matching one | `docs/guides/testing.md` | `## Slow tests` | kept |
| 127 | 323-324 | The first review leaves out only slow files with a matching saved pass | `docs/guides/testing.md` | `## Slow tests` | kept |
| 128 | 324 | The worker's slow pass is never saved for reuse | `docs/guides/testing.md` | `## Slow tests` | kept |
| 129 | 326-329 | Reuse requires the same test file and same command | `docs/guides/testing.md` | `## Slow tests` | kept |
| 130 | 330-333 | Same code fingerprint (tracked and non-ignored untracked files, committed or not; `.harness/` excluded except files the test uses); committing unchanged code keeps it | `docs/guides/testing.md` | `## Slow tests` | kept |
| 131 | 334-337 | Same checkout, same milestone, under 24 hours old, complete record and intact log | `docs/guides/testing.md` | `## Slow tests` | kept |
| 132 | 339 | Any doubt or error means the test runs | `docs/guides/testing.md` | `## Slow tests` | kept |
| 133 | 341 | Failures, quick tests, builds, type checks and the full browser suite are never skipped | `docs/guides/testing.md` | `## Slow tests` | kept |
| 134 | 342-343 | A failed, stopped, timed-out or code-changed run is never saved as a pass | `docs/guides/testing.md` | `## Slow tests` | kept |
| 135 | 345-347 | Reused passes are listed under `Reused Passes:` with file, command, exit status, log, time, who ran; never called fresh | `docs/guides/testing.md` | `## Slow tests` | kept |
| 136 | 349 | Changes to git-ignored files and installed software are not detected | `docs/guides/testing.md` | `## Slow tests` | kept |

## Old section: Running the full browser suite

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 137 | 353-354 | `scripts/full-suite.py` runs the full browser suite with only the standard library and no AI | `docs/guides/testing.md` | `## Running the full browser suite` | kept |
| 138 | 354-356 | Command from `full_suite_command` in `.harness/settings.json` or `--command` | `docs/guides/testing.md` | `## Running the full browser suite` | kept |
| 139 | 358-360 | Each run writes `.harness/full-suite/<timestamp>.md` and a `.log` beside it; result and failing test names where known | `docs/guides/testing.md` | `## Running the full browser suite` | kept |
| 140 | 362-367 | Pipeline use: GitHub Actions step `python3 <path-to-harness>/scripts/full-suite.py --root .` | `docs/guides/testing.md` | `## Running the full browser suite` | kept |
| 141 | 369-373 | Shell use: `python3 <path-to-harness>/scripts/full-suite.py --root /path/to/project` | `docs/guides/testing.md` | `## Running the full browser suite` | kept |
| 142 | 375-377 | Failing suite exits non-zero; 0 passed, 1 failed, 2 no command configured | `docs/guides/testing.md` | `## Running the full browser suite` | kept |

## Old section: Telemetry and reviewing runs

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 143 | 381 | Telemetry is optional; without setup nothing is recorded and behaviour is unchanged | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 144 | 382 | Once set up it covers every project on the computer with `.harness/` | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 145 | 384-385 | Set up with `/harness:telemetry start`; Docker installed and running | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 146 | 386-389 | Starts local Langfuse using several GB of memory; prints address and login; port 3000, `--port` for another | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 147 | 391-392 | Full run text with tokens, times, labels is sent, unmasked, including secrets | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 148 | 393-394 | Sent only to a local Langfuse; the model provider still receives calls | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 149 | 396-397 | Cost is a list-price estimate; unpriced models are marked and add nothing | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 150 | 399 | Controls `stop`, `status`, `off`, `on` via `/harness:telemetry <control>` | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 151 | 401 | `stop` keeps data; records wait on disk for the next time it runs | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 152 | 402 | `status` shows running, reachable, waiting and dropped | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 153 | 403-404 | `off` stops sending, records nothing new, keeps waiting ones; `on` resumes and sends them | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 154 | 406 | Unlike `stop`, `off` leaves Langfuse running | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 155 | 407 | Work before setup or with sending off is never recorded, even if the session continues | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 156 | 409 | Langfuse Sessions page groups the runs of one milestone | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 157 | 410-412 | Folders: stage, task, agents; filter tags; a review is not under a task | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 158 | 414-416 | Unreachable: outbox at `~/.config/harness/telemetry/`, sent in order, 1 GB cap, oldest dropped and counted | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 159 | 418-419 | `/harness:review-runs` is owner-only; loop and orchestrator never run it | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 160 | 420-421 | Dated report with spend, problems and causes, suggestions, verdicts; compares per-milestone figures with the previous report | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 161 | 422-423 | Each harness change and previous suggestion gets one of six named verdicts | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 162 | 424 | Reports at `~/.config/harness/telemetry/run-reviews/<date>.md`, all projects | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 163 | 425-426 | Unsent records are covered again next time; a mid-flight session may appear in both | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 164 | 427 | Changes nothing but the report and review date | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |
| 165 | 429-430 | Closing message suggests review-runs (telemetry on, 10 DONE milestones or 7 days), at most once a day | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | kept |

## Old section: Philosophy

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 166 | 434-435 | Requirements, tests, diffs and evidence are authoritative; agent confidence is not | `README.md` | `## Philosophy` | kept |

## Old section: Measuring a run

| # | Old lines | Rule | New page | New heading | Result |
|---|---|---|---|---|---|
| 167 | 439-440 | `python3 .harness-dev/measure-context.py <session-dir> [more...] --json report.json` | `docs/guides/telemetry.md` | `## Measuring a run` | kept |
| 168 | 440-442 | Reports deduplicated token traffic, cost, splits, peak contexts, polling, repeats, duplicate validation, review/diff counts | `docs/guides/telemetry.md` | `## Measuring a run` | kept |
| 169 | 442 | The report includes the harness version and commit (now: the harness commit) | `docs/guides/telemetry.md` | `## Measuring a run` | permitted: P3 |
| 170 | 442-443 | Price assumptions replaceable with `--prices <json>` | `docs/guides/telemetry.md` | `## Measuring a run` | kept |
| 171 | 445-447 | After fixtures and gates, copy `examples/accuracy-evidence.example.json` and run `check-efficiency.py report.json --accuracy-evidence <file>` | `docs/guides/telemetry.md` | `## Measuring a run` | kept |
| 172 | 448 | It fails if any token-efficiency release threshold is missed | `docs/guides/telemetry.md` | `## Measuring a run` | kept |

## Permitted differences

### Install text replaced by M45

- P1 (old line 8). Old: "For local development/testing, point Claude Code at this plugin directory:" New (`docs/guides/install.md`, Develop the harness from a folder): "Use this to work on the harness itself. Point Claude Code at your checkout of this repository:"
- P2 (old line 14). Old: "Inside an already-running session, load it (or pick up changes) with:" New (same heading): "Inside a session that is already running, load your changes with:"

The two commands themselves are unchanged. The old section offered the folder route as the way to install; the marketplace commands are now the install route (`README.md` and `docs/guides/install.md`, Install).

### Version text made untrue by M46

- P3 (old line 442). Old: "counts, and the harness version and commit." New (`docs/guides/telemetry.md`, Measuring a run): "counts, and the harness commit."

## Cross-references that became links (kept)

- L1 (old lines 45-46). Old: "(see Planning below)" New (`docs/guides/workflow.md`, Workflow): "(see [Planning](features.md#planning-harnessplan))"

## Cross-references left as plain text (kept)

- Old line 20 "(see below)": unchanged in `README.md`; what is below it for telemetry is now the Guides list link to `docs/guides/telemetry.md`.
- Old line 96 "(see Features below)": unchanged; Features is still below on `docs/guides/features.md`.

## Mechanical check

Each non-blank old line, with wrapped lines joined into one unit per paragraph or list item (headings, fence markers and code lines are each their own unit), must appear in a new page or become present after applying only the listed differences above.

Command, run from the repository root: save the block below to a scratch file and run `python3 - < <file>`.

```python
import re, subprocess, pathlib
base = "98ec4316becb8c5250e05c4ab2da0160acff3489"
old = subprocess.check_output(["git", "show", base + ":README.md"], text=True)
pages = ["README.md"] + sorted(str(p) for p in pathlib.Path("docs/guides").glob("*.md"))
def units(text):
    out, cur, fence = [], [], False
    def flush():
        if cur:
            out.append(" ".join(" ".join(cur).split()))
            cur.clear()
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            flush(); fence = not fence; out.append(s)
        elif not s:
            flush()
        elif fence or s.startswith("#"):
            flush(); out.append(s)
        else:
            if re.match(r"(\d+\.|-) ", s):
                flush()
            cur.append(s)
    flush()
    return out
new = [u for p in pages for u in units(pathlib.Path(p).read_text())]
def found(u):
    if u.startswith("#") or u.startswith("```"):
        return u in new
    return any(u in n for n in new)
listed = {
    "P1": ("For local development/testing, point Claude Code at this plugin directory:",
           "Use this to work on the harness itself. Point Claude Code at your checkout of this repository:"),
    "P2": ("Inside an already-running session, load it (or pick up changes) with:",
           "Inside a session that is already running, load your changes with:"),
    "P3": ("the harness version and commit", "the harness commit"),
    "L1": ("(see Planning below)", "(see [Planning](features.md#planning-harnessplan))"),
}
used, missing, bad = [], [], []
old_units = units(old)
for u in old_units:
    if found(u):
        continue
    v, hit = u, []
    for key, (a, b) in listed.items():
        if a in v:
            v, hit = v.replace(a, b), hit + [key]
    missing.append(u)
    used += hit
    if not (hit and found(v)):
        bad.append(u)
print("old units:", len(old_units), "found verbatim:", len(old_units) - len(missing),
      "found after a listed difference:", len(missing) - len(bad), "unexplained:", len(bad))
print("listed differences used:", sorted(used))
for u in bad:
    print("UNEXPLAINED:", u)
raise SystemExit(1 if bad or sorted(used) != sorted(listed) else 0)
```

Result (exit 0):

```
old units: 134 found verbatim: 130 found after a listed difference: 4 unexplained: 0
listed differences used: ['L1', 'P1', 'P2', 'P3']
```

## Counts

- Rules: 172
- Kept: 169
- Permitted differences: 3
- Lost: 0
- Changed: 0
