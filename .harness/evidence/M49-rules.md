# M49 rule-by-rule comparison (M49-AC4, FR100, FR106, AC45)

- Commit read: `b5e589ceba0ea62f541626966e3dbb9b8539a101` plus the uncommitted M49-T4 edits to `README.md` line 117 and `docs/guides/workflow.md`
- Old: `git show 98ec4316becb8c5250e05c4ab2da0160acff3489:README.md` (M45 baseline, 448 lines)
- M47: `git show ea2d67a:README.md`
- Finished: `README.md` and `docs/guides/*.md`
- Rule numbers, old lines and rule wording are M47's (`.harness/evidence/M47-rules.md`). Headings and line numbers are those of the finished pages.
- Judged by reading both sides. The mechanical check at the end only supports it.

## Result: no rule lost or changed

A first pass at `b5e589c` marked rules 18, 102 and 164 CHANGED. M49-T4 corrected the pages, and the three were judged again by reading the pages as they now are.

## Found and corrected

The two guide edits (rules 18 and 102) are **additions to the old text**: every old sentence is word for word and one sentence follows it. They are clarifications, not one of the permitted differences P1-P3, so a reviewer should judge them.

**A. Rule 18: one milestone per run.**
- Old text (old README 48-49; `docs/guides/workflow.md` 31-32): "The harness works through planned milestones on its own, implementing, testing, and getting each one fresh-reviewed before moving to the next."
- Contradicted by `README.md` line 47: "Each implement run finishes one milestone and stops. Type `/clear` and run `/harness:implement` again for the next."
- Edit (`workflow.md` 32-34, added after the old sentence): "Each run of `/harness:implement` finishes one milestone and stops, so you run `/clear` and start it again, or let the background loop do that."
- Follows `skills/implement/SKILL.md`: "A successful finalisation stops this invocation."
- Judged again: kept. "On its own" and "moving to the next" are now qualified on the same page, and agree with the README.

**B. Rule 102: uncommitted work.**
- Old text (old README 261-263; `workflow.md` 69-71): "Uncommitted work already in your tree comes across to that branch and is committed there first, as its own commit, so the branch you were on is left exactly as you found it."
- Contradicted by `README.md` line 166: "If it clearly belongs to the job, it is committed there first, as its own commit. If that is unclear, the harness asks you."
- Edit (`workflow.md` 71-72, added after the old sentence): "If it is unclear whether a change belongs to the job, the harness stops and asks you before committing it."
- Follows `agents/orchestrator.md`: "If ownership or scope of a source change is unclear, stop and ask the human; a branch does not grant authority to claim their work."
- Judged again: kept. The old sentence stands as the ordinary case, and the guide now states the same exception as the README.

**C. Rule 164: what a run review changes.**
- Old text (old README 427; `docs/guides/telemetry.md` 53): "The review changes nothing but the report and the review date."
- Contradicted by `README.md` line 117: "One dated report; nothing else is changed", which dropped the review date.
- Edit (same line): "One dated report and an updated review date; nothing else is changed".
- Follows `skills/review-runs/SKILL.md` ("The script writes the report and changes nothing else. You then add the causes, suggestions and verdicts to that one report and nothing more.") and `scripts/review-runs.py` line 2-4 and lines 138-143, which write the report and record the review date. The skill's sentence does not mention the date; the script does record it.
- Judged again: kept.

## Judged kept, with a point to note

- **D. Rule 1.** The M49 opening reads "A small Claude Code plugin that turns a rough software idea into reviewed, tested code." "minimal", "requirements", "implementation" became "small", "idea", "code", and "through a controlled agentic workflow" is gone. The bullets under "Why use it" (questions until clear, milestones, fresh reviewer) and lines 12-13 describe that control. It is a description, not a behaviour rule.
- **E. Rule 4.** The sentence is unchanged at line 33, but "What you need" (line 18) now lists Python 3. Read as "no external service is required" both hold. A reader who counts Python as a "runtime" would see a tension.
- **F. Rule 29.** `README.md` lines 155-158 add a task's retries running out to the reasons for `BLOCKED`. The old two reasons both remain. The old and guide wording ("an unresolved ambiguity or two failed review cycles") is incomplete rather than made false for the cases it names; `agents/orchestrator.md` does block when a task's retries run out.

## README sentences that restate old rules

| README line | README says | Old rule(s) | Meaning |
|---|---|---|---|
| 3 | A small plugin turning a rough idea into reviewed, tested code | 1 | Same (D) |
| 7 | Roasts your idea first: asks questions until it is clear | 7 | Same |
| 8 | Splits the work into milestones and builds one at a time | 18, 31 | Same |
| 9 | A fresh reviewer checks each milestone | 18 | Same |
| 10 | An optional background loop builds milestone after milestone | 57 | Same |
| 12-13 | Requirements, tests, diffs and evidence are authoritative | 166 | Same, verbatim |
| 17 | Claude Code; the harness is a plugin for it | 1 | Same |
| 18 | Python 3 is needed | 4, 137 | See E |
| 19 | git for branches and commits; without a repository it still builds | 107 | Same. Omits "says so once" and "never runs `git init`", which contradicts nothing |
| 20 | Docker is optional, only for telemetry | 5, 143, 145 | Same |
| 37-45 | Roast, plan, implement, with `/clear` between | 6, 15, 17 | Same |
| 47 (first) | Each implement run finishes one milestone and stops | 18 | Same; the guide now says it too (A) |
| 47 (second) | If plan split into features, run implement in each feature's folder | 44 | Same |
| 51 | Design when a screen changes; roasting offers it | 8, 9 | Same. "You can run it yourself" adds to the rule |
| 52 | Architect for a new project; skip on existing code, which is inspected | 11, 12 | Same |
| 53 | Scope-mvp when scope is bigger than the first useful version | 13, 14 | Same. "Before planning" is the first cut; rule 24 (re-invoke later) is still in the guide |
| 57-58 | Loop works without asking permission, will not start on `main`; runs use real usage | none | New statements; no old rule contradicted |
| 155 | `BLOCKED` is deliberate; only you can decide | 29 | Same |
| 157-158 | A question is unresolved, or work still fails after the allowed tries | 29 | Widened, not contradicted (F) |
| 160 | Problem and recommendation are in `milestones.md`; you decide; implement stops there until reopened | 29 | Consistent; adds detail |
| 164 | Each milestone on branch `m<n>-<slug>`; a feature or combined branch stays put | 101, 45, 46 | Same |
| 165 | Each accepted task is one commit | 101, 106 | Same |
| 166 (first) | Uncommitted work comes across to that branch | 102 | Same |
| 166 (rest) | Committed first if it clearly belongs to the job; otherwise asks | 102 | Same; the guide now says it too (B). Does not say the old branch is left as found; that is still in the guide |
| 167 | Records live in `.harness/` | 108, 109 | Same |
| 168 | Never pushes, never merges into main, never rewrites history; merging is your decision | 104, 105 | Same. Omits "never deletes a branch, never squashes", still in the guide; "into main" allows for line 169 |
| 169 | Combine-features, owner-only, merges into a separate combined branch | 67, 75, 85 | Same |
| 170 | Tidy, owner-only, removes the spare folders you say yes to; branches kept | 22, 96, 98 | Same. The clean-and-already-merged limit is not repeated here (it is at line 110 and in the guides) |

The Commands, Agents and diagram sections were also read for contradictions. Nothing contradicts an old rule: line 101 ("the next milestone") agrees with line 47, and line 117 now names the review date (C). No guide page contradicts an old rule.

## ea2d67a README rules removed or reworded by M48 or M49

| ea2d67a lines | Rule | Where it is now |
|---|---|---|
| 3-4 | Introduction: minimal plugin, rough requirements, controlled agentic workflow | Reworded at `README.md` 3-13 (D) |
| 21-22 | Roast the rough requirement and agree the result | `README.md` 7, 40, 91; `docs/guides/workflow.md` 7-9 |
| 23 | Architect, new project, optional | `README.md` 52, 93; `workflow.md` 14-19 |
| 24 | Scope-mvp carves a smaller first version, optional | `README.md` 53, 94; `workflow.md` 20-25 |
| 25 | Plan the agreed requirements into milestones | `README.md` 42, 100; `workflow.md` 26-29 |
| 26-27 | Implement works through the planned milestones, testing and fresh-reviewing each | Testing and fresh review: `README.md` 9, 101; `workflow.md` 30-34. "Works through the milestones" is replaced at `README.md` 47 by one milestone per run (A) |
| 29-30 | `BLOCKED` is deliberate; only you can decide | `README.md` 155; `workflow.md` 61-63 |
| 30 | The harness never pushes or merges | `README.md` 101, 168 ("never merges into main"); `workflow.md` 77 ("never pushes, never merges") |
| 40-43 | Philosophy: evidence is authoritative, agent confidence is not | `README.md` 12-13, verbatim; the `## Philosophy` heading is gone |

## All 172 rules

### Old section: Introduction (`# harness`)

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 1 | 1,3-4 | `harness` is a minimal Claude Code plugin turning rough requirements into reviewed, tested implementation through a controlled agentic workflow | `README.md` | `# harness` | 3,12-13 | kept (reworded, see D) |

### Old section: Install

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 2 | 8,11 | Point Claude Code at this repository folder: `claude --plugin-dir /path/to/this/repo` (now the development route) | `docs/guides/install.md` | `## Develop the harness from a folder` | 41,44 | permitted: P1 |
| 3 | 14,17 | In a running session, load it or pick up changes with `/reload-plugins` | `docs/guides/install.md` | `## Develop the harness from a folder` | 47,50 | permitted: P2 |
| 4 | 20 | No database, MCP server or other external runtime is required for the workflow | `README.md` | `## Install` | 33 | kept (see E) |
| 5 | 20 | The optional telemetry uses Docker | `README.md` | `## Install` | 33 | kept |

### Old section: Workflow

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 6 | 24 | Step 1: run `/harness:roast-requirements <your rough requirement>` | `docs/guides/workflow.md` | `## Workflow` | 7 | kept |
| 7 | 25-26 | Agree the requirements; the skill will not write `Open Questions: None` before you have answered | `docs/guides/workflow.md` | `## Workflow` | 8-9 | kept |
| 8 | 27-28 | A screen-changing requirement makes roasting offer `/harness:design`: three options in the project's theme, revised to your pick | `docs/guides/workflow.md` | `## Workflow` | 10-11 | kept |
| 9 | 29 | Design runs only with you present; the unattended loop never runs it | `docs/guides/workflow.md` | `## Workflow` | 12 | kept |
| 10 | 30 | On a phone, the options page has a jump bar pinned to the top | `docs/guides/workflow.md` | `## Workflow` | 13 | kept |
| 11 | 31-33 | New project: `/harness:architect` proposes components, boundaries and technology choices, draws a diagram, writes `.harness/architecture.md` once you agree | `docs/guides/workflow.md` | `## Workflow` | 14-16 | kept |
| 12 | 34-36 | Skip architect when adding to an existing codebase; the harness inspects it instead | `docs/guides/workflow.md` | `## Workflow` | 17-19 | kept |
| 13 | 37-41 | `/harness:scope-mvp` cuts scope to the smallest implementation carrying one real user to a wanted result, asks what documents cannot answer, records deferrals and their order | `docs/guides/workflow.md` | `## Workflow` | 20-24 | kept |
| 14 | 41-42 | Skip scope-mvp when scope is already minimal or nothing short of all of it is usable | `docs/guides/workflow.md` | `## Workflow` | 24-25 | kept |
| 15 | 43-45 | `/harness:plan` refuses before the requirements gate passes, makes milestones, asks the per-batch full-suite question, stops | `docs/guides/workflow.md` | `## Workflow` | 26-28 | kept |
| 16 | 45-46 | When requirements split into separately buildable groups, plan suggests features (cross-reference now a link) | `docs/guides/workflow.md` | `## Workflow` | 28-29 | kept |
| 17 | 47 | Step 6: run `/harness:implement` | `docs/guides/workflow.md` | `## Workflow` | 30 | kept |
| 18 | 48-49 | The harness implements, tests and fresh-reviews each planned milestone before the next | `docs/guides/workflow.md` | `## Workflow` | 31-32 | kept (old text plus an added sentence, see A) |
| 19 | 49-51 | With agreed requirements but no milestones, it stops and points to `/harness:plan` | `docs/guides/workflow.md` | `## Workflow` | 34-36 | kept |
| 20 | 52-54 | With every milestone `DONE`, it mechanically confirms requirement ownership and reports milestones, evidence and follow-ups; no extra project-wide review | `docs/guides/workflow.md` | `## Workflow` | 37-39 | kept |
| 21 | 55-57 | `/harness:combine-features <feature> <feature>` is owner-only and merges finished feature worktrees onto one branch for testing; the loop and harness never run it | `docs/guides/workflow.md` | `## Workflow` | 40-42 | kept |
| 22 | 58-60 | `/harness:tidy` is owner-only: lists spare working copies, removes clean already-merged ones you say yes to; the loop and harness never run it | `docs/guides/workflow.md` | `## Workflow` | 43-45 | kept |
| 23 | 62-63 | With an MVP, put it in front of someone before going further | `docs/guides/workflow.md` | `## Workflow` | 47-48 | kept |
| 24 | 63-65 | Then re-invoke `/harness:scope-mvp` to promote the next increment, reordering if needs differ from the plan | `docs/guides/workflow.md` | `## Workflow` | 48-50 | kept |
| 25 | 65-68 | If the first version did not deliver its outcome, return to `/harness:roast-requirements` rather than build a larger one | `docs/guides/workflow.md` | `## Workflow` | 50-53 | kept |
| 26 | 70-72 | With an agreed architecture, each completed milestone is drawn from its own diff into `.harness/as-built/M<n>.md` | `docs/guides/workflow.md` | `## Workflow` | 55-57 | kept |
| 27 | 72-73 | The milestone reviewer grades undeclared divergence and existing interfaces touched by that diff | `docs/guides/workflow.md` | `## Workflow` | 57-58 | kept |
| 28 | 73-74 | As-built records are not composed into a separate project-wide review | `docs/guides/workflow.md` | `## Workflow` | 58-59 | kept |
| 29 | 76-78 | `BLOCKED` is deliberate (unresolved ambiguity or two failed review cycles); only you can decide | `docs/guides/workflow.md` | `## Workflow` | 61-63 | kept (see F) |

### Old section: Planning: /harness:plan

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 30 | 82-83 | Plan is the owner-run planning step; refuses unless `Open Questions` is `None` | `docs/guides/features.md` | `## Planning: /harness:plan` | 7-8 | kept |
| 31 | 83-85 | It turns agreed requirements into milestones (or adds a batch), asks the per-batch full-suite question, stops | `docs/guides/features.md` | `## Planning: /harness:plan` | 8-10 | kept |
| 32 | 86-87 | `/harness:implement` and the loop no longer plan; without milestones they stop and point to plan | `docs/guides/features.md` | `## Planning: /harness:plan` | 11-12 | kept |
| 33 | 89-91 | Before planning it checks for a split into groups buildable and testable without another's unmerged work | `docs/guides/features.md` | `## Planning: /harness:plan` | 14-16 | kept |
| 34 | 91 | No split: plans as one piece without asking | `docs/guides/features.md` | `## Planning: /harness:plan` | 16 | kept |
| 35 | 92-94 | Split: suggests name, requirement and criterion ids, and one line of reason per feature; nothing created before you answer | `docs/guides/features.md` | `## Planning: /harness:plan` | 17-19 | kept |
| 36 | 96 | yes: creates the features | `docs/guides/features.md` | `## Planning: /harness:plan` | 21 | kept |
| 37 | 97-98 | no: plans as one piece in the current checkout; no branch or worktree | `docs/guides/features.md` | `## Planning: /harness:plan` | 22-23 | kept |
| 38 | 99-100 | adjust: move ids, rename or merge; the new split is shown again | `docs/guides/features.md` | `## Planning: /harness:plan` | 24-25 | kept |
| 39 | 102 | No answer: nothing is created | `docs/guides/features.md` | `## Planning: /harness:plan` | 27 | kept |

### Old section: Features

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 40 | 106-108 | Per feature: branch `feature/<name>` from main's current commit and a worktree at `<project parent>/<project dir name>.features/<name>` | `docs/guides/features.md` | `## Features` | 31-33 | kept |
| 41 | 108-111 | The worktree gets its share of requirements (original ids), its own plan and full-suite question, committed on `feature/<name>` | `docs/guides/features.md` | `## Features` | 33-36 | kept |
| 42 | 111-113 | Main checkout archives the split requirements under `.harness/archive/` with an id-to-feature note; only that move is committed | `docs/guides/features.md` | `## Features` | 36-38 | kept |
| 43 | 115-117 | An existing branch or worktree path, or unwritable parent, refuses the whole split with one plain line; nothing created | `docs/guides/features.md` | `## Features` | 40-42 | kept |
| 44 | 119-122 | In a feature worktree implement, the loop, full-suite, review, guard-test and page-test lists work as normal | `docs/guides/features.md` | `## Features` | 44-47 | kept |
| 45 | 122-123 | A milestone there commits straight to `feature/<name>`, no milestone branch | `docs/guides/features.md` | `## Features` | 47-48 | kept |
| 46 | 123-125 | A first phase opening on a `combine/...` branch also commits straight to it | `docs/guides/features.md` | `## Features` | 48-50 | kept |
| 47 | 125-126 | A feature worktree off its `feature/<name>` branch is wrong: the build stops and says so | `docs/guides/features.md` | `## Features` | 50-51 | kept |
| 48 | 126-127 | `/harness:combine-features` can catch it up on your yes | `docs/guides/features.md` | `## Features` | 51-52 | kept |
| 49 | 127-128 | A project that never splits has no features and works as before | `docs/guides/features.md` | `## Features` | 52-53 | kept |

### Old section: New work while earlier work is unfinished

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 50 | 132-133 | Unfinished means any milestone not `DONE` (`BLOCKED` counts) or a running loop in this checkout | `docs/guides/features.md` | `## New work while earlier work is unfinished` | 57-58 | kept |
| 51 | 135-137 | In that state, roasting writes to `.harness/next-requirements.md`, not `requirements.md`, and commits nothing | `docs/guides/features.md` | `## New work while earlier work is unfinished` | 60-62 | kept |
| 52 | 137-139 | Roasting again adds to the file; the loop ignores it and never commits it | `docs/guides/features.md` | `## New work while earlier work is unfinished` | 62-64 | kept |
| 53 | 141-143 | Plan still runs, giving the new work its own feature worktree from main, even for one feature | `docs/guides/features.md` | `## New work while earlier work is unfinished` | 66-68 | kept |
| 54 | 143-146 | It shows features first; yes creates and removes the holding file; adjust reshows; no or silence creates nothing and keeps the file | `docs/guides/features.md` | `## New work while earlier work is unfinished` | 68-71 | kept |
| 55 | 148-150 | If new work needs an unfinished milestone, plan says which and offers **own copy anyway** or **wait** (creates nothing, keeps file) | `docs/guides/features.md` | `## New work while earlier work is unfinished` | 73-75 | kept |
| 56 | 152-154 | Once nothing is unfinished, plan folds the holding file into `requirements.md`, removes it, plans as usual (single feature in current checkout) | `docs/guides/features.md` | `## New work while earlier work is unfinished` | 77-79 | kept |

### Old section: Running loops in parallel

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 57 | 158-159 | Start `/harness:implement-loop` in each feature worktree; loops in different worktrees run at once | `docs/guides/features.md` | `## Running loops in parallel` | 83-84 | kept |
| 58 | 159-160 | A second loop in the same worktree is refused | `docs/guides/features.md` | `## Running loops in parallel` | 84-85 | kept |
| 59 | 162-164 | Feature worktree notifications are labelled `[<project> / <feature>]` | `docs/guides/features.md` | `## Running loops in parallel` | 87-89 | kept |
| 60 | 164 | Plain projects keep `[<project>]` | `docs/guides/features.md` | `## Running loops in parallel` | 89 | kept |
| 61 | 166-167 | If the ntfy connection fails, up to three tries in all | `docs/guides/features.md` | `## Running loops in parallel` | 91-92 | kept |
| 62 | 167-168 | A still-failing one is written to `.harness/loop/loop.log` as `notification not sent`; the loop carries on | `docs/guides/features.md` | `## Running loops in parallel` | 92-93 | kept |
| 63 | 170-172 | On a usage limit with a readable reset no more than 12 hours away, wait to 2 minutes after reset, then continue | `docs/guides/features.md` | `## Running loops in parallel` | 95-97 | kept |
| 64 | 172-173 | One notification naming the reset time when the wait begins | `docs/guides/features.md` | `## Running loops in parallel` | 97-98 | kept |
| 65 | 173-174 | `status` shows "waiting for the usage limit to reset at <time>"; `stop` ends the wait at once | `docs/guides/features.md` | `## Running loops in parallel` | 98-99 | kept |
| 66 | 174-175 | Otherwise the loop stops as before | `docs/guides/features.md` | `## Running loops in parallel` | 99-100 | kept |

### Old section: Combining features: /harness:combine-features

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 67 | 179-180 | Owner-only; the loop and harness never run it | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 104-105 | kept |
| 68 | 182-184 | No names: lists each feature worktree (name, path, branch, DONE/total, loop running); changes nothing | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 107-109 | kept |
| 69 | 184-186 | A worktree off `feature/<name>` is marked with its branch and how far the feature branch is behind, or diverged | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 109-111 | kept |
| 70 | 188-191 | With two or more names, refuses with one sentence per problem: no worktree or branch, loop running, uncommitted changes in it or in main | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 113-116 | kept |
| 71 | 191-192 | Unfinished milestones are listed; continues only on explicit yes | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 116-117 | kept |
| 72 | 194-197 | A worktree on another branch stops the combine before creating anything; only on explicit yes fast-forwards, switches back, carries on | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 119-122 | kept |
| 73 | 197-198 | This is the one exception to never moving a feature branch | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 122-123 | kept |
| 74 | 198-200 | Catch-up refuses on divergence, running loop or uncommitted changes; the previous branch is kept | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 123-125 | kept |
| 75 | 202-203 | Creates `combine/<a>+<b>` from main's commit in the main checkout and merges in the order given | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 127-128 | kept |
| 76 | 203-204 | Mechanical conflicts resolved without asking | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 128-129 | kept |
| 77 | 204-207 | A real conflict stops: explains both sides and choices, recommends, applies your choice | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 129-132 | kept |
| 78 | 207-208 | Every conflict is recorded in `.harness/combine.md` on the combined branch | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 132-133 | kept |
| 79 | 208-210 | Feature harness state filed under `.harness/archive/features/<name>/`; guard-test and page-test lists unioned | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 133-135 | kept |
| 80 | 212-213 | A milestone in main's plan that the feature finished is marked DONE in the combined plan | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 137-138 | kept |
| 81 | 213-215 | A missing requirement or finished work shown open stops the combine with problems listed, before testing or building | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 138-140 | kept |
| 82 | 217 | Runs the features' tests, guard tests, build and type checks | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 142 | kept |
| 83 | 218 | Whole browser suite only on a yes | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 143 | kept |
| 84 | 219-220 | Any failure adds one fix milestone to the combined branch, run with implement or the loop | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 144-145 | kept |
| 85 | 222-223 | Never merges into main, pushes, opens a pull request, or deletes a branch or worktree | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 147-148 | kept |
| 86 | 223-224 | Existing `combine/` for the same features: asks to update it or start a new `-2` branch | `docs/guides/features.md` | `## Combining features: /harness:combine-features` | 148-149 | kept |

### Old section: Tidying spare copies: /harness:tidy

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 87 | 228-229 | Owner-only; the loop and harness never run it | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 153-154 | kept |
| 88 | 229 | Run it from the main checkout | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 154 | kept |
| 89 | 231-233 | Lists every linked worktree except main, whatever made it (feature, hotfix, detached-HEAD, scratch) | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 156-158 | kept |
| 90 | 233-235 | Shows path, branch or "no branch", removability, and a one-line reason if not; listing changes nothing | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 158-160 | kept |
| 91 | 237-239 | Removable only if its work is already in main | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 162-164 | kept |
| 92 | 240-241 | No uncommitted or untracked files (the loop's ignored state does not count) | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 165-166 | kept |
| 93 | 242 | No loop running in it | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 167 | kept |
| 94 | 243 | Not locked | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 168 | kept |
| 95 | 245-246 | Never removes the main checkout or the copy you run from | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 170-171 | kept |
| 96 | 248-249 | Each removal is asked separately; only explicit yes removes; no answer removes nothing | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 173-174 | kept |
| 97 | 251-252 | Removal deletes the folder including ignored files; runs without `--force` | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 176-177 | kept |
| 98 | 252-253 | Branches are always kept, never deleted, renamed or moved | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 177-178 | kept |
| 99 | 253-255 | A failed removal reports path and git's reason in one sentence and continues | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 178-180 | kept |
| 100 | 255 | Never merges, pushes or opens a pull request | `docs/guides/features.md` | `## Tidying spare copies: /harness:tidy` | 180 | kept |

### Old section: What it does to your repository

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 101 | 259-261 | Each milestone has its own branch `m<n>-<slug>` off `HEAD` when it opens; each accepted task is committed to it | `docs/guides/workflow.md` | `## What it does to your repository` | 67-69 | kept |
| 102 | 261-263 | Uncommitted work comes across and is committed first as its own commit; your old branch is left as found | `docs/guides/workflow.md` | `## What it does to your repository` | 69-72 | kept (old text plus an added sentence, see B) |
| 103 | 264-265 | A milestone's diff is `git diff <baseline> HEAD`; reviewer, verifier and as-built read it from git | `docs/guides/workflow.md` | `## What it does to your repository` | 72-75 | kept |
| 104 | 267-268 | Never pushes, merges, deletes a branch, squashes or rewrites history | `docs/guides/workflow.md` | `## What it does to your repository` | 77-78 | kept |
| 105 | 268-269 | Integrating a finished milestone is your decision | `docs/guides/workflow.md` | `## What it does to your repository` | 78-79 | kept |
| 106 | 269-270 | At `DONE` the verified per-task commits are kept | `docs/guides/workflow.md` | `## What it does to your repository` | 79-80 | kept |
| 107 | 270-272 | Not a git repository: says so once in the milestone record, runs without this, never runs `git init` | `docs/guides/workflow.md` | `## What it does to your repository` | 80-82 | kept |

### Old section: State

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 108 | 276-277 | Resume state is versioned structured state with Markdown views | `docs/guides/workflow.md` | `## State` | 86-87 | kept |
| 109 | 280-284 | Files: `requirements.md`, `architecture.md` (new only), `milestones.md`, `state.json` (authoritative), `mvp.md` (MVP only) | `docs/guides/workflow.md` | `## State` | 90-94 | kept |
| 110 | 285-286 | `.harness/full/` (MVP only, unedited full scope); `.harness/as-built/` (new only, per milestone) | `docs/guides/workflow.md` | `## State` | 95-96 | kept |
| 111 | 287-289 | `tasks/` and `reviews/` are scratch, not status; `evidence/` holds validation artifacts keyed by task/milestone and commit | `docs/guides/workflow.md` | `## State` | 97-99 | kept |
| 112 | 292 | `requirements.md` is the agreed, implementation-ready requirements | `docs/guides/workflow.md` | `## State` | 102 | kept |
| 113 | 293-296 | `architecture.md` is the agreed design plus a deviation log; milestones name the components they realise | `docs/guides/workflow.md` | `## State` | 103-106 | kept |
| 114 | 297-298 | `as-built/` records what was constructed, from the diff | `docs/guides/workflow.md` | `## State` | 107-108 | kept |
| 115 | 298-299 | `state.json` carries statuses, ids, ownership, review cycles, artifact paths | `docs/guides/workflow.md` | `## State` | 108-109 | kept |
| 116 | 299-301 | `milestones.md` is the human view, checked against state.json on every transition | `docs/guides/workflow.md` | `## State` | 109-111 | kept |
| 117 | 302-307 | `mvp.md`/`full/` exist only on carved projects; the main documents hold the MVP, the full scope waits under `full/` | `docs/guides/workflow.md` | `## State` | 112-117 | kept |
| 118 | 306-307 | `mvp.md` records what counts as delivered, manual steps, and the return order | `docs/guides/workflow.md` | `## State` | 116-117 | kept |
| 119 | 308-310 | `tasks/` packets are written once; nothing reads them for status | `docs/guides/workflow.md` | `## State` | 118-120 | kept |
| 120 | 310-311 | `examples/` shows what each looks like filled in | `docs/guides/workflow.md` | `## State` | 120-121 | kept |

### Old section: Slow tests

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 121 | 315 | A test file is slow when its last measured run took 1 minute or more | `docs/guides/testing.md` | `## Slow tests` | 7 | kept |
| 122 | 315-317 | The harness measures and keeps times under `.harness/evidence/slow-tests/`, readable by every agent | `docs/guides/testing.md` | `## Slow tests` | 7-9 | kept |
| 123 | 317-318 | Browser test files count; a file with no recorded time runs as normal and is timed | `docs/guides/testing.md` | `## Slow tests` | 9-10 | kept |
| 124 | 320-321 | Worker runs quick tests, slow only to prove the fix, and names each one left for the verifier | `docs/guides/testing.md` | `## Slow tests` | 12-13 | kept |
| 125 | 321-322 | The verifier does the slow run that counts | `docs/guides/testing.md` | `## Slow tests` | 13-14 | kept |
| 126 | 322-323 | Verifier's and reviewer's slow passes are saved; both may reuse a matching one | `docs/guides/testing.md` | `## Slow tests` | 14-15 | kept |
| 127 | 323-324 | The first review leaves out only slow files with a matching saved pass | `docs/guides/testing.md` | `## Slow tests` | 15-16 | kept |
| 128 | 324 | The worker's slow pass is never saved for reuse | `docs/guides/testing.md` | `## Slow tests` | 16 | kept |
| 129 | 326-329 | Reuse requires the same test file and same command | `docs/guides/testing.md` | `## Slow tests` | 18-21 | kept |
| 130 | 330-333 | Same code fingerprint (tracked and non-ignored untracked files, committed or not; `.harness/` excluded except files the test uses); committing unchanged code keeps it | `docs/guides/testing.md` | `## Slow tests` | 22-25 | kept |
| 131 | 334-337 | Same checkout, same milestone, under 24 hours old, complete record and intact log | `docs/guides/testing.md` | `## Slow tests` | 26-29 | kept |
| 132 | 339 | Any doubt or error means the test runs | `docs/guides/testing.md` | `## Slow tests` | 31 | kept |
| 133 | 341 | Failures, quick tests, builds, type checks and the full browser suite are never skipped | `docs/guides/testing.md` | `## Slow tests` | 33 | kept |
| 134 | 342-343 | A failed, stopped, timed-out or code-changed run is never saved as a pass | `docs/guides/testing.md` | `## Slow tests` | 34-35 | kept |
| 135 | 345-347 | Reused passes are listed under `Reused Passes:` with file, command, exit status, log, time, who ran; never called fresh | `docs/guides/testing.md` | `## Slow tests` | 37-39 | kept |
| 136 | 349 | Changes to git-ignored files and installed software are not detected | `docs/guides/testing.md` | `## Slow tests` | 41 | kept |

### Old section: Running the full browser suite

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 137 | 353-354 | `scripts/full-suite.py` runs the full browser suite with only the standard library and no AI | `docs/guides/testing.md` | `## Running the full browser suite` | 45-46 | kept |
| 138 | 354-356 | Command from `full_suite_command` in `.harness/settings.json` or `--command` | `docs/guides/testing.md` | `## Running the full browser suite` | 46-48 | kept |
| 139 | 358-360 | Each run writes `.harness/full-suite/<timestamp>.md` and a `.log` beside it; result and failing test names where known | `docs/guides/testing.md` | `## Running the full browser suite` | 50-52 | kept |
| 140 | 362-367 | Pipeline use: GitHub Actions step `python3 <path-to-harness>/scripts/full-suite.py --root .` | `docs/guides/testing.md` | `## Running the full browser suite` | 54-59 | kept |
| 141 | 369-373 | Shell use: `python3 <path-to-harness>/scripts/full-suite.py --root /path/to/project` | `docs/guides/testing.md` | `## Running the full browser suite` | 61-65 | kept |
| 142 | 375-377 | Failing suite exits non-zero; 0 passed, 1 failed, 2 no command configured | `docs/guides/testing.md` | `## Running the full browser suite` | 67-69 | kept |

### Old section: Telemetry and reviewing runs

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 143 | 381 | Telemetry is optional; without setup nothing is recorded and behaviour is unchanged | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 7 | kept |
| 144 | 382 | Once set up it covers every project on the computer with `.harness/` | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 8 | kept |
| 145 | 384-385 | Set up with `/harness:telemetry start`; Docker installed and running | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 10-11 | kept |
| 146 | 386-389 | Starts local Langfuse using several GB of memory; prints address and login; port 3000, `--port` for another | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 12-15 | kept |
| 147 | 391-392 | Full run text with tokens, times, labels is sent, unmasked, including secrets | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 17-18 | kept |
| 148 | 393-394 | Sent only to a local Langfuse; the model provider still receives calls | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 19-20 | kept |
| 149 | 396-397 | Cost is a list-price estimate; unpriced models are marked and add nothing | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 22-23 | kept |
| 150 | 399 | Controls `stop`, `status`, `off`, `on` via `/harness:telemetry <control>` | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 25 | kept |
| 151 | 401 | `stop` keeps data; records wait on disk for the next time it runs | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 27 | kept |
| 152 | 402 | `status` shows running, reachable, waiting and dropped | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 28 | kept |
| 153 | 403-404 | `off` stops sending, records nothing new, keeps waiting ones; `on` resumes and sends them | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 29-30 | kept |
| 154 | 406 | Unlike `stop`, `off` leaves Langfuse running | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 32 | kept |
| 155 | 407 | Work before setup or with sending off is never recorded, even if the session continues | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 33 | kept |
| 156 | 409 | Langfuse Sessions page groups the runs of one milestone | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 35 | kept |
| 157 | 410-412 | Folders: stage, task, agents; filter tags; a review is not under a task | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 36-38 | kept |
| 158 | 414-416 | Unreachable: outbox at `~/.config/harness/telemetry/`, sent in order, 1 GB cap, oldest dropped and counted | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 40-42 | kept |
| 159 | 418-419 | `/harness:review-runs` is owner-only; loop and orchestrator never run it | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 44-45 | kept |
| 160 | 420-421 | Dated report with spend, problems and causes, suggestions, verdicts; compares per-milestone figures with the previous report | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 46-47 | kept |
| 161 | 422-423 | Each harness change and previous suggestion gets one of six named verdicts | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 48-49 | kept |
| 162 | 424 | Reports at `~/.config/harness/telemetry/run-reviews/<date>.md`, all projects | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 50 | kept |
| 163 | 425-426 | Unsent records are covered again next time; a mid-flight session may appear in both | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 51-52 | kept |
| 164 | 427 | Changes nothing but the report and review date | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 53 | kept (see C) |
| 165 | 429-430 | Closing message suggests review-runs (telemetry on, 10 DONE milestones or 7 days), at most once a day | `docs/guides/telemetry.md` | `## Telemetry and reviewing runs` | 55-56 | kept |

### Old section: Philosophy

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 166 | 434-435 | Requirements, tests, diffs and evidence are authoritative; agent confidence is not | `README.md` | `# harness (opening)` | 12-13 | kept |

### Old section: Measuring a run

| # | Old lines | Rule | Finished page | Heading now | Line now | Result |
|---|---|---|---|---|---|---|
| 167 | 439-440 | `python3 .harness-dev/measure-context.py <session-dir> [more...] --json report.json` | `docs/guides/telemetry.md` | `## Measuring a run` | 60-61 | kept |
| 168 | 440-442 | Reports deduplicated token traffic, cost, splits, peak contexts, polling, repeats, duplicate validation, review/diff counts | `docs/guides/telemetry.md` | `## Measuring a run` | 61-62 | kept |
| 169 | 442 | The report includes the harness version and commit (now: the harness commit) | `docs/guides/telemetry.md` | `## Measuring a run` | 63 | permitted: P3 |
| 170 | 442-443 | Price assumptions replaceable with `--prices <json>` | `docs/guides/telemetry.md` | `## Measuring a run` | 63-64 | kept |
| 171 | 445-447 | After fixtures and gates, copy `examples/accuracy-evidence.example.json` and run `check-efficiency.py report.json --accuracy-evidence <file>` | `docs/guides/telemetry.md` | `## Measuring a run` | 66-68 | kept |
| 172 | 448 | It fails if any token-efficiency release threshold is missed | `docs/guides/telemetry.md` | `## Measuring a run` | 69 | kept |

## Permitted differences

- P1 (rule 2, old line 8): "For local development/testing, point Claude Code at this plugin directory:" became "Use this to work on the harness itself. Point Claude Code at your checkout of this repository:" (`docs/guides/install.md`).
- P2 (rule 3, old line 14): "Inside an already-running session, load it (or pick up changes) with:" became "Inside a session that is already running, load your changes with:" (same page).
- P3 (rule 169, old line 442): "the harness version and commit" became "the harness commit" (`docs/guides/telemetry.md`).
- L1 (rule 16, kept): "(see Planning below)" became a link.

## Mechanical check

M47's script, adapted: it also runs against the ea2d67a README, and it accepts only the lines named in `explained` as not found. `A18` and `A102` are the two added sentences (A and B): an added sentence splits an old paragraph, so they are listed or the old paragraph would show as not found. They are not permitted differences. The script finds missing text, not contradictions.

Command, from the repository root: save the block to a scratch file outside the repository and run `python3 - < <file>`.

```python
import re, subprocess, pathlib
base = "98ec4316becb8c5250e05c4ab2da0160acff3489"
show = lambda r: subprocess.check_output(["git", "show", r + ":README.md"], text=True)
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
    "A18": ("before moving to the next.",
            "before moving to the next. Each run of `/harness:implement` finishes one milestone and stops, "
            "so you run `/clear` and start it again, or let the background loop do that."),
    "A102": ("exactly as you found it.",
             "exactly as you found it. If it is unclear whether a change belongs to the job, "
             "the harness stops and asks you before committing it."),
}
# Lines M49 reworded or removed on purpose; each is explained in the text below.
explained = ("A minimal Claude Code plugin", "## Philosophy", "1. Roast your", "2. For a new project",
             "3. Carve a smaller", "4. Plan the agreed", "5. Run implementation", "If the harness stops with `BLOCKED`, that")
failed = False
for name, rev in (("M45 baseline", base), ("M47 README", "ea2d67a")):
    used, missing, bad = [], [], []
    old_units = units(show(rev))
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
    print(name, "units:", len(old_units), "found verbatim:", len(old_units) - len(missing),
          "found after a listed difference:", len(missing) - len(bad), "not found:", len(bad))
    print("listed differences and additions used:", sorted(used))
    for u in bad:
        print("NOT FOUND:", u)
    failed = failed or any(not u.startswith(explained) for u in bad)
raise SystemExit(1 if failed else 0)
```

Result (exit 0):

```
M45 baseline units: 134 found verbatim: 126 found after a listed difference: 6 not found: 2
listed differences and additions used: ['A102', 'A18', 'L1', 'P1', 'P2', 'P3']
NOT FOUND: A minimal Claude Code plugin that turns rough software requirements into reviewed, tested implementation through a controlled agentic workflow.
NOT FOUND: ## Philosophy
M47 README units: 27 found verbatim: 19 found after a listed difference: 0 not found: 8
listed differences and additions used: []
NOT FOUND: A minimal Claude Code plugin that turns rough software requirements into reviewed, tested implementation through a controlled agentic workflow.
NOT FOUND: 1. Roast your rough requirement and agree the result: `/harness:roast-requirements <your rough requirement>`
NOT FOUND: 2. For a new project, agree an architecture with `/harness:architect` (optional).
NOT FOUND: 3. Carve a smaller first version with `/harness:scope-mvp` (optional).
NOT FOUND: 4. Plan the agreed requirements into milestones: `/harness:plan`
NOT FOUND: 5. Run implementation: `/harness:implement`. The harness works through the planned milestones, testing each one and getting it fresh-reviewed.
NOT FOUND: If the harness stops with `BLOCKED`, that is deliberate: it needs a decision only you can make. The harness never pushes or merges.
NOT FOUND: ## Philosophy
```

Every line not found:

- Introduction sentence (both passes): reworded by M49; see D.
- `## Philosophy` (both passes): heading removed; its two sentences are at `README.md` 12-13.
- ea2d67a items 1 to 5 of Workflow: replaced by the Quick start, the optional steps and the Commands table; see the ea2d67a table. Item 5 is also the subject of A.
- ea2d67a `BLOCKED` paragraph: replaced by "When it stops" (lines 155-160) and "What it does to your repository" (line 168).

## "Line now" check

Run the same way as the mechanical check. For each of the 172 rows it fails if a cited line is not under the row's heading on the row's page. It also lists rows whose cited lines hold under 80% of the words of the cited old lines, for reading by hand.

```python
import re, subprocess, pathlib
old = subprocess.check_output(["git", "show", "98ec4316becb8c5250e05c4ab2da0160acff3489:README.md"], text=True).splitlines()
def nums(s):
    out = []
    for part in s.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out
words = lambda s: set(re.findall(r"[a-z0-9_]{3,}", s.lower()))
rows, badsection, weak = 0, [], []
for line in pathlib.Path(".harness/evidence/M49-rules.md").read_text().splitlines():
    c = [x.strip() for x in line.split("|")]
    if len(c) != 9 or not c[1].isdigit():
        continue
    rows += 1
    n, page, heading = int(c[1]), c[4].strip("`"), c[5].strip("`").replace(" (opening)", "")
    text = pathlib.Path(page).read_text().splitlines()
    under, cur, fence = [], "", False
    for l in text:
        if l.startswith("```"):
            fence = not fence
        elif not fence and l.startswith("#"):
            cur = l
        under.append(cur)
    cited, source = nums(c[6]), nums(c[2])
    if any(i > len(text) or under[i - 1] != heading for i in cited):
        badsection.append(n)
        continue
    a = words(" ".join(old[i - 1] for i in source))
    b = words(" ".join(text[i - 1] for i in cited))
    share = len(a & b) / len(a) if a else 1.0
    if share < 0.8:
        weak.append((n, round(share, 2)))
print("rows:", rows)
print("line now outside its heading or page:", badsection)
print("under 80% of the old lines' words in the cited lines:", weak)
raise SystemExit(1 if badsection or rows != 172 else 0)
```

Result (exit 0):

```
rows: 172
line now outside its heading or page: []
under 80% of the old lines' words in the cited lines: [(1, 0.61), (2, 0.62), (16, 0.6), (19, 0.57), (168, 0.64), (170, 0.23)]
```

The six listed rows were read and each cites the right lines: 1 is reworded (D), 2 is P1, 16 became a link, and for 19, 168 and 170 the old line range also holds parts of neighbouring rules (168 also includes P3).

## Counts

- Rules: 172
- Kept: 169 (two of them, 18 and 102, with an added sentence)
- Permitted differences: 3 (P1, P2, P3)
- Lost: 0
- Changed: 0
