# M48 README dictionary trace (M48-AC4, FR102, FR103)

- Sources read at commit `aa641c62619c691d373d46d275e8c329852a41a3`.
- README: the working copy after this task's corrections (uncommitted at the time of writing).
- Claims: 152. Supported: 152. Unsupported: 0.

## README wording changed

| README line | Change | Why |
|---|---|---|
| 34 | Opening sentence now explains `No` as well as `Yes` | Settled in the task: `No` was left unexplained |
| 49 | plan leaves a branch and folder also when you agree to plan requirements added while earlier work was unfinished | A held batch gets its own copy even when it is one feature (`skills/plan/SKILL.md:157-160`) |
| 51 | implement-loop "When to use it" adds "The plan is ready" and "or you want to check on or stop that loop" | `start` refuses until every agreed requirement has a milestone; the loop's description also covers checking on and stopping it (`skills/implement-loop/SKILL.md:3`) |
| 52 | "tests that use the app as a person would" became "end-to-end tests of your app" | No skill or agent file says the former |
| 52 | full-suite writes nothing also when the settings cannot be read | Exit 2 covers both cases |
| 52 | full-suite leaves the plan alone if the fix is already started or blocked | "under way" did not cover `BLOCKED` |
| 58 | combine-features can take unfinished features if you say yes | `--yes` on exit 3; the entry said finished features only |
| 59 | tidy "Old copies are piling up" became "You want spare copies cleared away" | No file says anything about age or number; tidy removes clean, merged copies however old |
| 65 | telemetry "When to use it" adds checking on it | `status` was listed but had no reason to use it |
| 70 | "the harness's commands start them" became "the harness starts them when you run a command" | Worker, verifier and navigator are started by the orchestrator agent, not directly by a command |
| 77 | reviewer runs again after fixes, except fixes only to the harness's own records | A record-only correction dispatches no reviewer |

## Claims

| # | README line | Statement | Source file:line | What the source says | Result |
|---|---|---|---|---|---|
| 1 | 34 | “Type these in Claude Code.” | `skills/design/SKILL.md:3`; `skills/plan/SKILL.md:3` | “Invoked as /harness:design.”; “runs /harness:plan.” | supported |
| 2 | 34 | “In the last column, `Yes` means the harness never starts that command by itself” | `skills/combine-features/SKILL.md:6` | “Run this only when the owner invokes `/harness:combine-features` themselves. The implement loop and the orchestrator never run it.” | supported |
| 3 | 34 | “`No` means its own instructions set no such limit” | `skills/implement/SKILL.md:3`; `skills/implement-loop/SKILL.md:33`; `skills/implement/SKILL.md:485` | “Use when the user asks to implement, build, or continue work on agreed requirements via the harness.”; “The driver runs it for each milestone.”; “Never run another harness skill from this session” — the `No` rows below show, file by file, that the command's own file sets no such limit; `skills/implement/SKILL.md:485` is a rule of the implement session about other skills, not of those commands | supported |
| 4 | 36 | “Agree what to build” | `skills/roast-requirements/SKILL.md:3`; `skills/design/SKILL.md:3`; `skills/architect/SKILL.md:3`; `skills/scope-mvp/SKILL.md:3` | “agreed, implementation-ready requirements”; “revises them with the owner, from typed feedback, until one is picked”; “Turns agreed requirements into an agreed architecture”; “Carves an agreed full-scope requirements document and architecture down” | supported |
| 5 | 40 | “`/harness:roast-requirements`” | `skills/roast-requirements/SKILL.md:2` | “name: roast-requirements” | supported |
| 6 | 40 | “Questions your rough idea until it is clear” | `skills/roast-requirements/SKILL.md:3`; `skills/roast-requirements/SKILL.md:56` | “by probing for material ambiguity”; “Keep asking (in as few rounds as possible) until:” | supported |
| 7 | 40 | “then writes it down” | `skills/roast-requirements/SKILL.md:3` | “before writing .harness/requirements.md” | supported |
| 8 | 40 | “You have a rough feature or bug description” | `skills/roast-requirements/SKILL.md:3` | “Use when the user gives a rough feature/bug description” | supported |
| 9 | 40 | “`.harness/requirements.md`” | `skills/roast-requirements/SKILL.md:93` | “If it prints `finished`, write `.harness/requirements.md`” | supported |
| 10 | 40 | “`.harness/next-requirements.md` if earlier work is unfinished” | `skills/roast-requirements/SKILL.md:94` | “If it prints a line starting `unfinished:`, earlier work in this checkout is not done, so leave `.harness/requirements.md` alone. Write the agreed requirements to `.harness/next-requirements.md` instead” | supported |
| 11 | 40 | “No” | `skills/roast-requirements/SKILL.md:3` | “description: Converts rough, ambiguous requirements” — no owner-only or owner-present rule in the file; search S1 | supported |
| 12 | 41 | “`/harness:design`” | `skills/design/SKILL.md:2` | “name: design” | supported |
| 13 | 41 | “Draws three clickable options for a screen or change” | `skills/design/SKILL.md:3`; `skills/design/SKILL.md:30` | “Draws three options (A, B, C) for a screen or change”; “Make each option clickable, not a still picture” | supported |
| 14 | 41 | “revises them with you until you pick one” | `skills/design/SKILL.md:3` | “revises them with the owner, from typed feedback, until one is picked” | supported |
| 15 | 41 | “You want to choose how a screen looks” | `skills/design/SKILL.md:3`; `skills/design/SKILL.md:6` | “Entry point for design options.”; “Design three options for one screen or change, show them side by side” | supported |
| 16 | 41 | “The options in `.harness/design/`” | `skills/design/SKILL.md:44` | “Always save the page and its source files under `.harness/design/<short-name>/`” | supported |
| 17 | 41 | “also a private claude.ai page, if publishing works” | `skills/design/SKILL.md:43`; `skills/design/SKILL.md:45` | “Publish that page as one private claude.ai artifact”; “If the page cannot be published” | supported |
| 18 | 41 | “after you pick, a reference picture” | `skills/design/SKILL.md:59` | “Once the owner picks, save a reference image of the chosen option” | supported |
| 19 | 41 | “and a note of the choice” | `skills/design/SKILL.md:61` | “Add an entry to `.harness/design/README.md`” | supported |
| 20 | 41 | “Yes” | `skills/design/SKILL.md:84` | “This skill runs only with the owner present to choose.” | supported |
| 21 | 42 | “`/harness:architect`” | `skills/architect/SKILL.md:2` | “name: architect” | supported |
| 22 | 42 | “Proposes the main parts of a system and its technology” | `skills/architect/SKILL.md:3` | “proposes components, boundaries and technology choices” | supported |
| 23 | 42 | “for you to agree” | `skills/architect/SKILL.md:97` | “Require explicit agreement.” | supported |
| 24 | 42 | “A new project” | `skills/architect/SKILL.md:3` | “when starting a new project rather than extending an existing codebase” | supported |
| 25 | 42 | “after agreeing requirements and before building” | `skills/architect/SKILL.md:3` | “Use after roast-requirements and before implement” | supported |
| 26 | 42 | “`.harness/architecture.md`” | `skills/architect/SKILL.md:110` | “Write `.harness/architecture.md` using the template” | supported |
| 27 | 42 | “marked agreed only when you agree it” | `skills/architect/SKILL.md:118` | “Set `AGREED` only after explicit human agreement.” | supported |
| 28 | 42 | “No” | `skills/architect/SKILL.md:3` | “description: Turns agreed requirements into an agreed architecture” — no owner-only or owner-present rule in the file; search S2 | supported |
| 29 | 43 | “`/harness:scope-mvp`” | `skills/scope-mvp/SKILL.md:2` | “name: scope-mvp” | supported |
| 30 | 43 | “Cuts the agreed scope down to the smallest version worth using” | `skills/scope-mvp/SKILL.md:6` | “Turn an agreed full scope into the smallest implementation that is worth using on” | supported |
| 31 | 43 | “The full scope is bigger than what you want first” | `skills/scope-mvp/SKILL.md:3` | “when the full scope is larger than the first thing worth having” | supported |
| 32 | 43 | “If you agree the cut” | `skills/scope-mvp/SKILL.md:258` | “Only after explicit agreement:” | supported |
| 33 | 43 | “smaller requirements (and architecture, if any)” | `skills/scope-mvp/SKILL.md:268`; `skills/scope-mvp/SKILL.md:274` | “Write .harness/requirements.md — the MVP scope”; “architecture.md — the MVP architecture” | supported |
| 34 | 43 | “`.harness/mvp.md` listing what was cut” | `skills/scope-mvp/SKILL.md:10` | “`.harness/mvp.md`, the record of what was cut and when it returns” | supported |
| 35 | 43 | “the full versions in `.harness/full/`” | `skills/scope-mvp/SKILL.md:3` | “preserving the full documents under .harness/full/” | supported |
| 36 | 43 | “No” | `skills/scope-mvp/SKILL.md:3` | “description: Carves an agreed full-scope requirements document” — no owner-only or owner-present rule in the file; search S3 | supported |
| 37 | 45 | “Plan and build” | `skills/plan/SKILL.md:3`; `skills/implement/SKILL.md:3`; `skills/implement-loop/SKILL.md:3`; `skills/full-suite/SKILL.md:3` | “turns agreed requirements into milestones”; “drives each milestone through implementation, testing, and fresh milestone review”; “unattended background loop that runs /harness:implement”; “turn the failures into one fix milestone in the plan” | supported |
| 38 | 49 | “`/harness:plan`” | `skills/plan/SKILL.md:2` | “name: plan” | supported |
| 39 | 49 | “Turns agreed requirements into milestones” | `skills/plan/SKILL.md:3` | “turns agreed requirements into milestones” | supported |
| 40 | 49 | “(testable chunks of work)” | `skills/implement/references/milestone-generation.md:33`; `skills/implement/references/milestone-generation.md:40` | “Milestones represent **observable outcomes**, not implementation steps.”; “names how it is tested” | supported |
| 41 | 49 | “then stops” | `skills/plan/SKILL.md:3` | “then stops” | supported |
| 42 | 49 | “Requirements are agreed” | `skills/plan/SKILL.md:3` | “Use when the user asks to plan the agreed requirements” | supported |
| 43 | 49 | “or you have added new ones” | `skills/plan/SKILL.md:3` | “(or adds a batch for new requirements)” | supported |
| 44 | 49 | “`.harness/milestones.md` and `.harness/state.json`” | `skills/implement/references/milestone-generation.md:8`; `skills/implement/references/milestone-generation.md:14` | “generate milestones into it”; “`.harness/state.json` using schema version 1” | supported |
| 45 | 49 | “if you agree to split the work” | `skills/plan/SKILL.md:125` | “Only on the owner's explicit yes to a shown split.” | supported |
| 46 | 49 | “or to plan requirements added while earlier work was unfinished” | `skills/plan/SKILL.md:156`; `skills/plan/SKILL.md:157`; `skills/plan/SKILL.md:160` | “It applies only when `.harness/next-requirements.md` exists and `held-requirements.py status` prints `unfinished:`”; “The batch always gets its own feature worktree”; “**yes**: follow "After the owner's yes to a feature split"” | supported |
| 47 | 49 | “a branch and folder with its own plan for each feature” | `skills/plan/SKILL.md:137`; `skills/plan/SKILL.md:145` | “For each `feature/<name> <worktree path>` line it prints, plan that feature”; “Commit the plan on `feature/<name>` in the worktree:” | supported |
| 48 | 49 | “Yes” | `skills/plan/SKILL.md:3`; `skills/implement-loop/SKILL.md:36` | “Owner-run planning step”; “the loop never plans” | supported |
| 49 | 50 | “`/harness:implement`” | `skills/implement/SKILL.md:2` | “name: implement” | supported |
| 50 | 50 | “Builds, tests and reviews the next milestone” | `skills/implement/SKILL.md:3`; `skills/implement/SKILL.md:275` | “drives each milestone through implementation, testing, and fresh milestone review”; “A successful finalisation stops this invocation.” | supported |
| 51 | 50 | “The plan is ready” | `skills/implement/SKILL.md:3` | “reads agreed requirements and a plan made by /harness:plan” | supported |
| 52 | 50 | “In a git project, commits on a branch” | `agents/orchestrator.md:512`; `agents/orchestrator.md:588` | “A milestone runs on one branch”; “If the target is not a git repository” | supported |
| 53 | 50 | “that it never pushes or merges” | `skills/implement/SKILL.md:483` | “Never push a milestone branch, merge it, delete it” | supported |
| 54 | 50 | “records of the checks in `.harness/`” | `skills/implement/SKILL.md:218`; `agents/orchestrator.md:57` | “record the verdict and the review tier under ### Review”; “record validation commands and” | supported |
| 55 | 50 | “No” | `skills/implement/SKILL.md:3` | “description: Primary workflow entry point” — no owner-only or owner-present rule in the file; search S4 | supported |
| 56 | 51 | “`/harness:implement-loop`” | `skills/implement-loop/SKILL.md:2` | “name: implement-loop” | supported |
| 57 | 51 | “Starts, checks or stops a background loop” | `skills/implement-loop/SKILL.md:3` | “Start, check on, or stop the unattended background loop” | supported |
| 58 | 51 | “that runs implement, milestone after milestone, unattended” | `skills/implement-loop/SKILL.md:3` | “unattended background loop that runs /harness:implement milestone after milestone” | supported |
| 59 | 51 | “The plan is ready” | `skills/implement-loop/SKILL.md:36-37` | “`start` refuses until every agreed requirement has a milestone” | supported |
| 60 | 51 | “you want building to carry on in the background” | `skills/implement-loop/SKILL.md:3` | “Use when the user wants the harness to keep implementing in the background” | supported |
| 61 | 51 | “or you want to check on or stop that loop” | `skills/implement-loop/SKILL.md:3` | “or asks for the status of or to stop that loop” | supported |
| 62 | 51 | “After a start, a process still running in the background” | `skills/implement-loop/SKILL.md:23` | “A detached driver keeps working in the background” | supported |
| 63 | 51 | “No” | `skills/implement-loop/SKILL.md:3` | “description: Start, check on, or stop” — no owner-only or owner-present rule in the file; search S5 | supported |
| 64 | 52 | “`/harness:full-suite`” | `skills/full-suite/SKILL.md:2` | “name: full-suite” | supported |
| 65 | 52 | “Runs all your browser tests” | `skills/full-suite/SKILL.md:3` | “Run the project's full browser suite” | supported |
| 66 | 52 | “(end-to-end tests of your app)” | `skills/full-suite/SKILL.md:3`; `agents/reviewer.md:88` | “Run the project's full browser suite”; “The whole browser (end-to-end) suite” | supported |
| 67 | 52 | “You want the whole set run” | `skills/full-suite/SKILL.md:3` | “Use when the user asks to run the full browser suite or the full-suite check.” | supported |
| 68 | 52 | “A report” | `skills/full-suite/SKILL.md:13` | “On PASS, report the result line and the report path” | supported |
| 69 | 52 | “nothing if no test command is set up or the settings cannot be read” | `skills/full-suite/SKILL.md:12` | “Exit 2 (no command configured, or settings unreadable): report the error and stop. Change nothing.” | supported |
| 70 | 52 | “if tests fail, one fix milestone added or updated in the plan” | `skills/full-suite/SKILL.md:17`; `skills/full-suite/SKILL.md:19` | “update its failing-test list instead of adding a second”; “Otherwise add one fix milestone” | supported |
| 71 | 52 | “the plan is left alone while the loop runs” | `skills/full-suite/SKILL.md:15` | “If the first line is `running`, change nothing.” | supported |
| 72 | 52 | “or if that fix is already started or blocked” | `skills/full-suite/SKILL.md:18` | “Status `IN_PROGRESS`, `REVIEW` or `BLOCKED`: change nothing and tell the owner.” | supported |
| 73 | 52 | “No” | `skills/full-suite/SKILL.md:3` | “description: Run the project's full browser suite” — no owner-only or owner-present rule in the file; search S6 | supported |
| 74 | 54 | “Work on several features” | `skills/combine-features/SKILL.md:3`; `skills/tidy/SKILL.md:3`; `skills/plan/SKILL.md:157` | “Combine two or more finished features into one combined branch”; “spare copies (linked worktrees) of this project”; “The batch always gets its own feature worktree” | supported |
| 75 | 58 | “`/harness:combine-features`” | `skills/combine-features/SKILL.md:2` | “name: combine-features” | supported |
| 76 | 58 | “Merges finished features” | `skills/combine-features/SKILL.md:3` | “Combine two or more finished features” | supported |
| 77 | 58 | “(unfinished ones only if you say yes)” | `skills/combine-features/SKILL.md:31` | “Rerun the same command with `--yes` added only if the owner gives an explicit yes.” | supported |
| 78 | 58 | “into one branch and tests them together” | `skills/combine-features/SKILL.md:3`; `skills/combine-features/SKILL.md:33` | “into one combined branch for a joint review”; “Test the combined branch.” | supported |
| 79 | 58 | “Two or more features are ready for a joint review” | `skills/combine-features/SKILL.md:3` | “Combine two or more finished features into one combined branch for a joint review.” | supported |
| 80 | 58 | “A combined branch” | `skills/combine-features/SKILL.md:17` | “report the combined branch name from stdout” | supported |
| 81 | 58 | “sometimes with a fix milestone” | `skills/combine-features/SKILL.md:37` | “Exit 5: one fix milestone was added to the combined branch.” | supported |
| 82 | 58 | “main is not changed” | `skills/combine-features/SKILL.md:36` | “Say that main is not changed” | supported |
| 83 | 58 | “With no feature names, only a list” | `skills/combine-features/SKILL.md:14` | “No names: run the script with no arguments (step 2). It lists every feature worktree and changes nothing.” | supported |
| 84 | 58 | “Yes” | `skills/combine-features/SKILL.md:3` | “Runs only when the owner invokes /harness:combine-features themselves” | supported |
| 85 | 59 | “`/harness:tidy`” | `skills/tidy/SKILL.md:2` | “name: tidy” | supported |
| 86 | 59 | “Lists spare copies of the project (git worktrees)” | `skills/tidy/SKILL.md:3` | “List the spare copies (linked worktrees) of this project” | supported |
| 87 | 59 | “and removes the ones you say yes to” | `skills/tidy/SKILL.md:3` | “the owner says yes to” | supported |
| 88 | 59 | “You want spare copies cleared away” | `skills/tidy/SKILL.md:3` | “remove the clean, already-merged ones the owner says yes to” | supported |
| 89 | 59 | “Approved, clean, already-merged copies are deleted” | `skills/tidy/SKILL.md:3` | “remove the clean, already-merged ones the owner says yes to” | supported |
| 90 | 59 | “with their ignored files” | `skills/tidy/SKILL.md:15` | “including ignored files such as dependencies and build output” | supported |
| 91 | 59 | “branches are kept” | `skills/tidy/SKILL.md:15` | “and the branch is kept” | supported |
| 92 | 59 | “Yes” | `skills/tidy/SKILL.md:3` | “Runs only when the owner invokes /harness:tidy themselves” | supported |
| 93 | 61 | “See how runs went” | `skills/review-runs/SKILL.md:3`; `skills/telemetry/SKILL.md:3` | “Review the runs recorded”; “owner's local Langfuse telemetry” | supported |
| 94 | 65 | “`/harness:telemetry`” | `skills/telemetry/SKILL.md:2` | “name: telemetry” | supported |
| 95 | 65 | “Controls Langfuse, a run recorder” | `skills/telemetry/SKILL.md:3` | “the owner's local Langfuse telemetry” | supported |
| 96 | 65 | “that uses Docker on your computer” | `skills/telemetry/SKILL.md:3` | “(run with Docker on this computer)” | supported |
| 97 | 65 | “start, stop, status, off, on” | `skills/telemetry/SKILL.md:12` | “`start`, `stop`, `status`, `off` or `on`” | supported |
| 98 | 65 | “You want your runs recorded, want that to stop” | `skills/telemetry/SKILL.md:16`; `skills/telemetry/SKILL.md:3` | “`off` and `on` switch sending of telemetry off and on”; “Start, stop, check, switch off or switch on” | supported |
| 99 | 65 | “or want to check on it” | `skills/telemetry/SKILL.md:16` | “`status` says whether it is up” | supported |
| 100 | 65 | “After `start`, Langfuse keeps running” | `skills/telemetry/SKILL.md:15`; `skills/telemetry/SKILL.md:16` | “`start` starts Langfuse with Docker”; “`stop` stops Langfuse” | supported |
| 101 | 65 | “`off` and `on` change whether run data is sent” | `skills/telemetry/SKILL.md:16` | “`off` and `on` switch sending of telemetry off and on” | supported |
| 102 | 65 | “Yes” | `skills/telemetry/SKILL.md:3` | “Runs only when the owner invokes /harness:telemetry themselves” | supported |
| 103 | 66 | “`/harness:review-runs`” | `skills/review-runs/SKILL.md:2` | “name: review-runs” | supported |
| 104 | 66 | “Studies the recorded runs” | `skills/review-runs/SKILL.md:3` | “Review the runs recorded in the owner's local Langfuse telemetry” | supported |
| 105 | 66 | “spend, repeated problems, causes and suggested changes” | `skills/review-runs/SKILL.md:3` | “with the spend, recurring problems, causes, evidenced suggestions” | supported |
| 106 | 66 | “You want to learn from past runs” | `skills/review-runs/SKILL.md:3` | “Review the runs recorded” | supported |
| 107 | 66 | “One dated report” | `skills/review-runs/SKILL.md:3` | “write a dated report” | supported |
| 108 | 66 | “nothing else is changed” | `skills/review-runs/SKILL.md:8` | “The script writes the report and changes nothing else.” | supported |
| 109 | 66 | “Yes” | `skills/review-runs/SKILL.md:6` | “This skill runs only when the owner invokes `/harness:review-runs` themselves.” | supported |
| 110 | 70 | “Agents are helpers that each do one job.” | `agents/orchestrator.md:9`; `agents/worker.md:10`; `agents/verifier.md:10`; `agents/reviewer.md:10`; `agents/navigator.md:10`; `agents/as-built.md:10` | “You coordinate; you do not implement.”; “exactly one bounded task packet”; “You check one task”; “You review someone else's finished work”; “You answer *where things are*”; “You draw the system as it was actually built” | supported |
| 111 | 70 | “You do not call agents directly” | `skills/plan/SKILL.md:66`; `agents/orchestrator.md:395-396`; `agents/orchestrator.md:477-478`; `skills/implement/SKILL.md:142`; `agents/orchestrator.md:242`; `skills/implement/SKILL.md:364` | “invoke harness:orchestrator to do reconnaissance and generate milestones”; “Dispatch everything that can run at once — the worker, and any navigator questions that do not depend on its result”; “Invoke the **verifier** subagent with the task packet's **path**”; “invoke a FRESH harness:reviewer at the tier derived below, scoped”; “Invoke the **navigator** subagent (Cheap, pinned).”; “If `.harness/architecture.md` exists, invoke `harness:as-built`”. The six quotes show the harness starts all six agents, so none is left for the user to call. | supported |
| 112 | 70 | “the harness starts them when you run a command” | `skills/plan/SKILL.md:66`; `agents/orchestrator.md:395-396`; `agents/orchestrator.md:477-478`; `skills/implement/SKILL.md:142`; `agents/orchestrator.md:242`; `skills/implement/SKILL.md:364` | “invoke harness:orchestrator to do reconnaissance and generate milestones”; “Dispatch everything that can run at once — the worker, and any navigator questions that do not depend on its result”; “Invoke the **verifier** subagent with the task packet's **path**”; “invoke a FRESH harness:reviewer at the tier derived below, scoped”; “Invoke the **navigator** subagent (Cheap, pinned).”; “If `.harness/architecture.md` exists, invoke `harness:as-built`” — the first, fourth and sixth are in the plan and implement commands; the rest are in the orchestrator, which those commands start | supported |
| 113 | 74 | “`orchestrator`” | `agents/orchestrator.md:2` | “name: orchestrator” | supported |
| 114 | 74 | “Splits the work into tasks, hands them out” | `agents/orchestrator.md:6` | “breaks work into tasks and routes every one of them to a worker by tier” | supported |
| 115 | 74 | “and checks the results” | `agents/orchestrator.md:6` | “verifies each result independently” | supported |
| 116 | 74 | “When a plan is written” | `agents/orchestrator.md:29`; `skills/plan/SKILL.md:66` | “No `.harness/milestones.md` yet”; “invoke harness:orchestrator to do reconnaissance and generate milestones” | supported |
| 117 | 74 | “when a milestone is built or fixed” | `agents/orchestrator.md:6` | “either its implementation or a single fix cycle” | supported |
| 118 | 74 | “Writes the code itself” | `agents/orchestrator.md:6` | “Implements nothing itself” | supported |
| 119 | 74 | “trusts an agent's word that work is done” | `agents/orchestrator.md:15` | “never trust an agent's assertion that” | supported |
| 120 | 75 | “`worker`” | `agents/worker.md:2` | “name: worker” | supported |
| 121 | 75 | “Carries out one task” | `agents/worker.md:10` | “exactly one bounded task packet” | supported |
| 122 | 75 | “following test-first steps” | `agents/worker.md:3` | “following Red-Green-Refactor” | supported |
| 123 | 75 | “For each task the orchestrator hands out” | `agents/orchestrator.md:263`; `agents/worker.md:3` | “**Every task is delegated.”; “delegated by the orchestrator” | supported |
| 124 | 75 | “Changes files outside its task's list” | `agents/worker.md:205` | “Change files outside `Files Allowed To Change`.” | supported |
| 125 | 75 | “declares a milestone done” | `agents/worker.md:206` | “Declare the overall milestone complete.” | supported |
| 126 | 76 | “`verifier`” | `agents/verifier.md:2` | “name: verifier” | supported |
| 127 | 76 | “Checks a task by running its tests” | `agents/verifier.md:3` | “Independently re-runs the validation for one already-implemented task” | supported |
| 128 | 76 | “seeing which files changed” | `agents/verifier.md:3` | “whether the change stayed inside the files it was allowed to touch” | supported |
| 129 | 76 | “After a worker finishes, before the result is recorded” | `agents/verifier.md:3` | “Invoke after a worker returns, before its result is recorded.” | supported |
| 130 | 76 | “Fixes anything” | `agents/verifier.md:3` | “Never fixes anything” | supported |
| 131 | 76 | “judges the milestone” | `agents/verifier.md:3` | “never judges the milestone” | supported |
| 132 | 77 | “`reviewer`” | `agents/reviewer.md:2` | “name: reviewer” | supported |
| 133 | 77 | “Checks a milestone's changes against the requirements” | `agents/reviewer.md:3` | “evidence-based review of one milestone's diff against requirements” | supported |
| 134 | 77 | “with no memory of the building” | `agents/reviewer.md:10` | “You review someone else's finished work with no memory of how it was produced.” | supported |
| 135 | 77 | “After a milestone is built” | `skills/implement/SKILL.md:131`; `skills/implement/SKILL.md:142` | “WHILE its Status is REVIEW:”; “invoke a FRESH harness:reviewer at the tier derived below” | supported |
| 136 | 77 | “and again after fixes” | `skills/implement/SKILL.md:316`; `skills/implement/references/fix-cycle.md:116` | “A cycle-1 review reads the whole milestone.”; “the work needs a fresh review” | supported |
| 137 | 77 | “(except fixes only to the harness's own records)” | `skills/implement/SKILL.md:298`; `agents/reviewer.md:399-401` | “A record-only correction dispatches”; “`RECORD_ONLY` is allowed only when every blocking finding concerns files under `.harness/` and no production code, test, requirement or architecture correction is requested” | supported |
| 138 | 77 | “Accepts a claim that something works without evidence” | `agents/reviewer.md:3` | “Never trusts implementation claims without evidence.” | supported |
| 139 | 78 | “`navigator`” | `agents/navigator.md:2` | “name: navigator” | supported |
| 140 | 78 | “Finds things in the project” | `agents/navigator.md:3` | “Locates things in a project's harness state and repository” | supported |
| 141 | 78 | “quotes them exactly” | `agents/navigator.md:3` | “returns them as pointers and verbatim excerpts” | supported |
| 142 | 78 | “When the orchestrator needs to locate something” | `agents/navigator.md:15`; `agents/navigator.md:3` | “whenever the caller needs to locate something”; “for the orchestrator” | supported |
| 143 | 78 | “Summarises” | `agents/navigator.md:3` | “never summarises” | supported |
| 144 | 78 | “judges” | `agents/navigator.md:3` | “Issues no verdict” | supported |
| 145 | 78 | “changes what it finds” | `agents/navigator.md:96` | “Modify anything.” | supported |
| 146 | 79 | “`as-built`” | `agents/as-built.md:2` | “name: as-built” | supported |
| 147 | 79 | “Draws a diagram of what a milestone really built” | `agents/as-built.md:3`; `agents/as-built.md:3` | “Draws what one milestone actually built.”; “writes a Mermaid diagram” | supported |
| 148 | 79 | “notes where that differs from the claim” | `agents/as-built.md:3` | “reports where the diff contradicts what the milestone claimed” | supported |
| 149 | 79 | “After a milestone passes review” | `skills/implement/SKILL.md:361` | “Run this only after the completion gate has passed” | supported |
| 150 | 79 | “if the project has an agreed architecture” | `skills/implement/SKILL.md:364`; `skills/implement/SKILL.md:40` | “If `.harness/architecture.md` exists, invoke `harness:as-built`”; “IF present AND Status != AGREED:” | supported |
| 151 | 79 | “Judges” | `agents/as-built.md:3` | “never judges, repairs” | supported |
| 152 | 79 | “repairs what it finds” | `agents/as-built.md:144` | “Never edit anything but your own file.” | supported |

## Searches behind the `No` cells

Each search covers the whole file.

- S1: `grep -niE "owner|only you|only when|only with|never run|never invoke|unattended|implement loop|orchestrator" skills/roast-requirements/SKILL.md` matched lines 40, 69, 70, 72, 87, 112, 125, 127. Lines 40 to 127 are about asking questions, offering the design skill, the requirements gate and the closing message. None says who may start this command. Its own steps need your agreement to finish (line 63), which is not a limit on starting it.
- S2: `grep -niE "owner|only you|only when|only with|never run|never invoke|unattended|implement loop|orchestrator" skills/architect/SKILL.md` matched lines 18. Line 18 is about who inspects an existing codebase. Its own steps need your agreement to finish (line 96), which is not a limit on starting it.
- S3: `grep -niE "owner|only you|only when|only with|never run|never invoke|unattended|implement loop|orchestrator" skills/scope-mvp/SKILL.md` matched lines 178, 197. Lines 178 and 197 use the words in an unrelated sense (a stub, ownership keys). Its own steps need your agreement to finish, which is not a limit on starting it.
- S4: `grep -niE "owner|only you|only when|only with|never run|never invoke|unattended|implement loop|orchestrator" skills/implement/SKILL.md` matched lines 8, 56, 58, 67, 73, 74, 100, 103, 114, 117, 119, 125, 137, 144, 145, 226, 245, 250, 259, 286, 308, 339, 385, 419, 461, 485. The matches are about dispatching agents, what to tell the owner, and (line 485) which other skills this session must not run. None limits who starts implement; the background loop starts it.
- S5: `grep -niE "owner|only you|only when|only with|never run|never invoke|unattended|implement loop|orchestrator" skills/implement-loop/SKILL.md` matched lines 3, 36, 39, 40, 42. Lines 36 to 42 limit planning, design, combining and tidying. None limits who starts the loop command.
- S6: `grep -niE "owner|only you|only when|only with|never run|never invoke|unattended|implement loop|orchestrator" skills/full-suite/SKILL.md` matched lines 15, 18, 20, 21, 22, 28, 29, 35. The matches are about what to ask or tell the owner once the command is running. None limits who starts it.

## Check

Run from the project root after the README was final. It also lists any words of the two sections that no statement covers.

```python
import re
from pathlib import Path
doc = Path('.harness/evidence/M48-dictionary.md').read_text()
readme = Path('README.md').read_text().split('\n')
rows = [l for l in doc.split('\n## Claims\n')[1].split('\n') if re.match(r'\| \d+ \|', l)]
bad = []
quotes = 0
seen = {}
for r in rows:
    n, line, stmt, src, says, result = [c.strip() for c in r.strip('|').split(' | ')]
    line = int(line)
    s = stmt[1:-1]
    text = readme[line - 1]
    ok = text.rstrip().endswith(f'| {s} |') if s in ('Yes', 'No') and text.startswith('|') else s in text
    if not ok:
        bad.append(f'#{n}: statement not at README line {line}')
    seen.setdefault(line, []).append(s)
    locs = re.findall(r'`([^`]+?\.md):(\d+)(?:-(\d+))?`', src)
    found = re.findall(r'“(.*?)”', says)
    if not locs or len(locs) != len(found):
        bad.append(f'#{n}: {len(locs)} sources but {len(found)} quotes')
    if not any(f.startswith(('skills/', 'agents/')) for f, a, b in locs):
        bad.append(f'#{n}: no skill or agent file')
    for (f, a, b), q in zip(locs, found):
        quotes += 1
        span = ' '.join(l.strip() for l in Path(f).read_text().split('\n')[int(a) - 1:int(b or a)])
        if q not in span:
            bad.append(f'#{n}: quote not at {f}:{a}')
    if result != 'supported':
        bad.append(f'#{n}: result {result}')

# Coverage: what is left of each cell in the two sections once its statements are taken out.
start = readme.index('## Commands')
end = readme.index('## Guides')
for number in range(start + 2, end + 1):
    text = readme[number - 1]
    if not text or text.startswith('## ') or text.startswith('|---') or text.startswith('| Command |') or text.startswith('| Agent |'):
        continue
    left = text[4:] if text.startswith('### ') else text
    if text.startswith('### ') and left not in seen.get(number, []):
        bad.append(f'README line {number}: heading not traced')
    for s in sorted(seen.get(number, []), key=len, reverse=True):
        if s not in ('Yes', 'No') or not text.startswith('|'):
            left = left.replace(s, '')
        else:
            left = left[: left.rstrip().rfind(s)] + '|'
    words = [w for w in re.findall(r'[A-Za-z]+', left) if w not in ('and', 'or', 'a', 'the', 'that', 'in', 'after', 'with', 'If', 'When', 'In')]
    if words:
        print(f'untraced words, README line {number}: {words}')

print(f'rows {len(rows)}, quotes checked {quotes}, problems {len(bad)}')
for b in bad:
    print(b)
```

Output:

```
rows 152, quotes checked 206, problems 0
```
