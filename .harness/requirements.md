# Requirements

## Goal

Make planning its own owner-run skill, `/harness:plan`, which suggests splitting
agreed requirements into independent features and creates feature copies only after
the owner's yes. Then let one project build several features at the same time. Each feature has its own
agreed requirements, its own milestone plan, its own git worktree and branch, and its
own implement loop, so two features take about as long as the slower one rather than
both added together. A new owner-run skill, `/harness:combine-features`, then brings
two or more features together on a new combined branch, settles merge conflicts
(asking the owner only where the features genuinely disagree), tests the result, and
either reports the branch ready or adds one fix milestone for what broke.

Projects that never use features keep working exactly as they do today.

Later batch (9 Dec 2026): spare working copies (feature worktrees, hotfix
worktrees, ad-hoc copies) pile up after their work reaches main, because nothing
ever prompts their removal. A new owner-run skill, `/harness:tidy`, lists them and
removes each one whose work is already in main, one owner yes at a time, keeping
its branch. `/harness:combine-features` is unchanged by this batch.

Later batch (10 Dec 2026): work built in a feature worktree, or in a fix
milestone on a combined branch, must land on that branch. Today every milestone
opens its own `m<n>-<slug>` branch and nothing ever moves `feature/<name>` (or
`combine/<...>`) forward, so `/harness:combine-features` silently leaves finished
features out of its listing, or would merge a stale branch. Milestones in a
feature worktree or on a combined branch now commit straight to that branch, and
the combine skill shows a feature branch left behind and offers, on the owner's
yes, to catch it up. Source: `.harness-dev/notes/2026-12-10-feature-branch-left-behind.md`.

Later batch (11 Dec 2026): the `/harness:design` options page is hard to use on a
phone. Each option is a phone-sized box that scrolls on its own and fills the whole
screen, so every swipe scrolls inside the box and the owner cannot get back up to
an option's name, description and "what can be clicked" notes (seen repeatedly on
Fives, e.g. `~/Projects/FootballGame/.harness/design/press-article/index.html`:
`.phone{height:800px;overflow-y:auto}` inside a sideways `.row`). On a narrow
screen the page gains a pinned jump bar and shorter option boxes, and the skill
checks the page at phone width before handing it over. Wide screens are unchanged.

Later batch (15 Dec 2026): cut token spend with low-risk changes, per
`.harness-dev/notes/2026-12-11-token-spend-review/reports/` (the deep dive and the
15 Dec assessment). Opus is ~88% of spend and the orchestrator ~40%; nearly half of
each orchestrator run's cost is spent before its first worker is dispatched,
rediscovering state by hand. This batch removes the dead `TaskOutput` waiting
procedure, gives the orchestrator a one-call phase brief and a state-writing
script, splits the planning reference and moves the reference files out of
`agents/`, has the loop resume by itself after a usage-limit reset, tells the owner
to `/clear` when an interactive skill finishes, and adds a dev-only script that
measures cost per milestone so the saving can be checked.

Later batch (22 Dec 2026): new requirements agreed while earlier planned work is
still unfinished, or while an implement loop is running, do not get their own
copy. Roasting writes them into the same `.harness/requirements.md` the loop reads,
so the loop stops at its next step ("run /harness:plan first"), and `/harness:plan`
appends a one-group batch to the current checkout's plan, queued behind the
unfinished work. From now on, while earlier work is unfinished, new requirements
are held in a separate file the loop never reads, and planning always gives them
their own feature worktree branched from main, even as a single feature.

Later batch (24 Dec 2026): send all harness telemetry, live, to a Langfuse that
runs on this computer, so the owner can watch runs and the harness can review
them. Every harness session, loop step and subagent becomes a Langfuse trace with
its full text, tool calls, tokens, cost and labels, plus harness events (status
changes, verifier results, review verdicts, retries, loop outcomes). A new
`/harness:telemetry start` runs Langfuse locally under Docker and sets up its keys. A new owner-run
skill, `/harness:review-runs`, reads the data and writes a dated improvement
report that compares with the previous report, lists the harness changes in
between and judges whether each had its intended effect; milestone closing
messages nudge the owner when a review is due. Records
that cannot be sent wait on disk and are sent later; telemetry never slows,
blocks or fails harness work.

Later batch (29 Dec 2026): stop slow tests being run again on unchanged code. Worker,
verifier and reviewer each run the same slow tests, often on identical code (one
15-minute test ran four times in a 68-minute session, three of them on the same
code). A slow test's pass is now saved with a fingerprint of the code, and the
verifier or reviewer reuses it when a script confirms nothing changed. Source:
`.harness-dev/notes/2026-12-29-slow-milestones-review.md` and
`~/.config/harness/telemetry/run-reviews/2026-12-29.md` ("Run each slow test once
per version of the code").

Later batch (1 Jan 2027): make the harness easy to take up. The README is about 450
lines, mostly fine print, and the harness must be loaded from a folder in every
session. A developer who uses Claude Code but has never seen the harness should be
able to install it, understand it and start a first piece of work from a short front
page, with a dictionary of skills and agents, two workflow diagrams, guide pages for
the detail, one real worked example and an install that lasts.

## Functional Requirements

### Planning and starting features: `/harness:plan`

- [FR1] New owner-run skill `skills/plan/SKILL.md`, invoked as `/harness:plan`. It
  refuses unless the requirements gate has passed (`## Open Questions` is `None`).
  It does the planning that `/harness:implement`'s first run does today: the
  orchestrator generates milestones (or adds a batch, `references/planning.md`
  "Adding a batch") and the per-batch full-suite question is asked. Then it stops.
  `skills/roast-requirements/SKILL.md` no longer offers to mark work as a feature;
  roasting, its questions and its gate are otherwise unchanged, and its closing
  message points to `/harness:plan`.
- [FR20] Before writing any plan, `/harness:plan` decides whether the agreed
  requirements fall into two or more groups that can each be built and tested
  without another group's unmerged work. If not, it plans everything as one piece
  without asking. If so, it shows the owner the suggested split before anything is
  created: for each feature, a name (lowercase letters, digits and hyphens), the
  requirement and acceptance-criterion ids it takes, and one line on why it stands
  alone. Every requirement and criterion goes to exactly one feature. Goal,
  constraints, non-goals and decisions are copied to every feature.
- [FR21] The owner answers **yes**, **no** or **adjust**. *Adjust* (move ids between
  features, rename one, merge two) shows the new split again for another answer.
  *No* plans everything as one piece in the current checkout, exactly as today. No
  answer creates nothing.
- [FR2] On yes, for each feature the skill: creates the branch `feature/<name>` at
  the main branch's current commit; creates its worktree outside the repository at
  `<project parent>/<project dir name>.features/<name>`; archives any earlier batch's
  state the worktree inherited from main under `.harness/archive/`, as the harness
  does today; writes that feature's share of the requirements to the worktree's
  `.harness/requirements.md`, keeping the original ids; plans the feature's
  milestones inside the worktree (FR1 planning, including that feature's full-suite
  question); and commits all of this on `feature/<name>`.
- [FR3] Every feature's name, branch and worktree path is checked before anything is
  created. If any `feature/<name>` branch or worktree path already exists, or a
  worktree's parent directory is not writable, the whole split is refused with a
  plain one-line reason and nothing is created.
- [FR22] After the feature copies are made, the split's requirements are moved
  out of the main checkout's `.harness/requirements.md` into `.harness/archive/`
  with a note mapping each requirement and criterion id to the feature that took
  it. When nothing else in main is planned this is the whole file; when the split
  covers only a new batch added to an existing plan, only that batch's ids are
  moved and the requirements the existing plan's milestones own stay in place.
  Only that change is committed in the main checkout; nothing else there changes.
- [FR23] `/harness:implement` and `/harness:implement-loop` no longer plan. When
  agreed requirements have no owning milestone (or `.harness/milestones.md` is
  missing), they stop with a plain message to run `/harness:plan` first. The loop's
  prompt and the orchestrator instructions say planning is owner-run.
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
  * (a) It refuses when fewer than two features are named, or when a named feature
    has no worktree or branch.
  * (b) It refuses when a named feature's loop is running.
  * (c) It refuses when a named feature's worktree has uncommitted changes outside
    the loop's ignored state.
  * (d) It refuses when the main checkout has uncommitted changes.
  * (e) When a named feature has milestones not DONE, it lists them and continues
    only on the owner's explicit yes.

  Each refusal names the feature and the reason in one plain sentence.
- [FR9] It creates the combined branch `combine/<feature>+<feature>[+...]` from the
  current main commit, in the main checkout. It then merges the features into it one
  at a time, in the order the owner gave.
- [FR10] Conflict resolution:
  * (a) **Mechanical conflicts** are resolved by the skill without asking. Both sides
    can be kept with neither feature's intended behaviour changed: for example, both
    added entries to the same list or imports to the same file, or one side's
    changes are untouched by the other's.
  * (b) **Real conflicts** are where the two sides produce different behaviour or
    output that either feature's requirements, acceptance criteria or tests rely on.
    For these the skill stops and explains, in plain words, what each feature wanted
    and what each choice would mean. It gives options with a recommendation, and
    applies the owner's choice.
  * (c) The skill never resolves a conflict by deleting or weakening a test or an
    assertion without the owner's explicit approval.
- [FR11] Every conflict is recorded in the combined branch's record
  (`.harness/combine.md`): the file, what each side did, how it was resolved, and
  who decided (skill or owner).
- [FR12] Harness state on the combined branch:
  * (a) Each feature's `requirements.md`, `milestones.md` and `state.json`, and its
    `evidence/`, `tasks/` and `reviews/`, are filed under
    `.harness/archive/features/<name>/` rather than merged line by line.
  * (b) The guard-test list (`.harness/guard-tests.md`) and the page-to-test map
    (`.harness/page-tests.md`) are combined as the union of main's and every
    feature's entries, without duplicates.
  * (c) The combined branch's active `.harness/requirements.md` states the combine:
    which features, in what order, and one requirement that every feature's
    acceptance-criteria tests pass together. That is what a fix milestone (FR14)
    is planned against.
- [FR13] Testing after all merges, all on the combined branch:
  * (a) It runs every test file each feature added or changed, found from its diff
    against the commit it started from.
  * (b) It runs the guard tests in the combined guard-test list.
  * (c) It runs the project's build and type checks, where the project has them.
  * (d) It asks the owner whether to also run the whole browser suite, using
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

- [FR18] A project with no feature worktrees behaves exactly as today, except that
  planning is now `/harness:plan` rather than `/harness:implement`'s first run (FR1,
  FR23). No existing skill, agent or script requires features to exist.
- [FR19] `README.md` documents `/harness:plan` and its split suggestion, features,
  running
  loops in parallel, and `/harness:combine-features`. The skill list names
  `/harness:combine-features` as owner-only.

### Archiving finished milestones straight away

- [FR24] As soon as a milestone settles (it reaches `DONE`, or the owner closes it
  short of `DONE` and that is recorded in the milestone), the step that records it
  as settled moves the previously settled milestone's whole section into
  `.harness/archive/M<n>.md`, unchanged. The ~400-line threshold in the milestones
  template and the orchestrator is removed.
- [FR25] An archived milestone leaves only its `## M<n> — <title>` heading, its
  `Status: <status>` line and `Detail: .harness/archive/M<n>.md` in
  `.harness/milestones.md`. There is no Outcome paragraph. `scripts/check-state.py`
  (status match, requirement ownership, all-DONE) keeps passing.
- [FR26] Exactly one settled milestone stays in full: the most recently settled
  one. The active milestone and any `BLOCKED` milestone are never archived. Split
  parts (`M6a`, `M6b`) and combined-branch `Built on feature/<name>` milestones are
  archived like any other.
- [FR27] Existing longer stubs (heading, status, Outcome, Detail) are shrunk to the
  FR25 form on the next archiving pass. If a stub's Outcome text is missing from its
  archive file, it is copied there before it is removed. Content is moved, never
  summarised or dropped, and the `wc -l` before/after reconcile rule stays.
- [FR28] The milestones template
  (`skills/implement/references/milestones-template.md`), `agents/orchestrator.md`
  and any README text describing archiving state the new rule.
  `agents/orchestrator.md` stays within its 720-line cap.

### Tidying spare copies: `/harness:tidy`

- [FR29] New owner-run skill `skills/tidy/SKILL.md`, invoked as `/harness:tidy`,
  run from the main checkout. It runs only when the owner invokes it: the implement
  loop, the orchestrator and every other skill never run it, and the loop's prompt
  and orchestrator instructions say so. `/harness:combine-features` is unchanged.
- [FR30] It lists every linked worktree of the repository (every entry of
  `git worktree list` except the main checkout), whatever made it: feature
  worktrees, hotfix worktrees, detached-HEAD copies and session scratch worktrees.
  For each: its path, its branch (or "no branch"), and whether it can be removed,
  with a one-line plain reason when it cannot. Listing changes nothing.
- [FR31] A worktree is removable only when all hold:
  * (a) its `HEAD` commit is already in main's history
    (`git merge-base --is-ancestor <HEAD> <main branch>` succeeds);
  * (b) it has no uncommitted changes and no untracked files
    (`git status --porcelain` is empty), ignoring only the loop's ignored state as
    `/harness:combine-features` FR8(c) does;
  * (c) no implement loop is running in it;
  * (d) it is not locked (`git worktree lock`).

  The main checkout, and the worktree the skill is run from, are never removable.
- [FR32] After the listing, the skill asks the owner about each removable worktree
  separately. Only an explicit yes for that worktree removes it; no answer removes
  nothing.
- [FR33] Removal runs `git worktree remove <path>` without `--force`. Ignored files
  inside the folder (dependencies, build output) go with it. The worktree's branch
  is never deleted, renamed or moved. If a removal fails, the skill reports the path
  and git's reason in one plain sentence and continues with the remaining yeses.
- [FR34] The skill never deletes a branch, merges, pushes, opens a pull request,
  uses `--force`, or removes a worktree that fails FR31.
- [FR35] `README.md` documents `/harness:tidy`: what it lists, when a copy can be
  removed, that each removal needs a yes, and that branches are kept. The skill
  list names it as owner-only.

### Milestones commit to the feature or combined branch

- [FR36] When a milestone's first phase opens in a feature worktree that is on its
  own `feature/<name>` branch, the orchestrator creates no `m<n>-<slug>` branch. It
  stays on `feature/<name>` and records `### Baseline` as `<sha> on
  feature/<name>`. A feature worktree is detected by the test
  `scripts/implement-loop.py` already uses: a linked worktree whose parent
  directory is the main checkout's `<main>.features`. Continuations and fix cycles
  stay on the same branch (the existing "a milestone gets one branch" rule). The
  milestone diff is still `git diff <Baseline> HEAD`.
- [FR37] The same applies when a milestone's first phase opens on a combined branch
  (`combine/<...>`): no `m<n>-<slug>` branch is created and the milestone commits
  straight to the combined branch.
- [FR38] When a milestone's first phase opens in a feature worktree that is not on
  `feature/<name>`, the orchestrator changes nothing (no branch, no commit, no
  Baseline). It stops and reports, in one plain sentence, the branch it is on, how
  many commits `feature/<name>` is behind (or that they have diverged), and that
  `/harness:combine-features` can catch it up.
- [FR39] Everywhere else (the main checkout on any branch other than
  `combine/<...>`, and non-feature linked worktrees) milestones keep creating
  `m<n>-<slug>` branches exactly as today. The rules never to push, merge, rebase,
  delete a branch or rewrite history are unchanged everywhere.
- [FR40] `/harness:combine-features` with no names also lists a feature worktree
  (a worktree under `<main>.features/<name>` with a `feature/<name>` branch) whose
  checked-out branch is not `feature/<name>`, marked with the branch it is on and
  how far `feature/<name>` is behind it, e.g.
  `on m223b-numbers-swipe, feature/squad-fixed-names 18 behind`, or that they have
  diverged.
- [FR41] When a named feature's worktree is not on `feature/<name>`, the combine
  stops before creating anything. When `feature/<name>` is an ancestor of the
  worktree's `HEAD`, the worktree has no uncommitted changes outside the loop's
  ignored state, and no loop is running there, it offers to catch the branch up.
  On the owner's explicit yes it fast-forwards `feature/<name>` to the worktree's
  `HEAD` and switches the worktree back onto `feature/<name>`, then continues with
  the FR8 pre-checks as normal. Without a yes, or when any condition fails, it
  refuses (exit 1) with the feature and reason in one plain sentence and moves
  nothing. The branch the worktree was on is kept.
- [FR42] FR16's "never move a feature branch" gains exactly the FR41 owner-approved
  fast-forward as its one exception. The rest of FR16 is unchanged.
- [FR43] `agents/orchestrator.md`, `skills/implement/SKILL.md` ("Closing the
  milestone branch"), `skills/combine-features/SKILL.md` and `README.md` describe
  the FR36–FR42 behaviour.


### Design options page on a phone: `/harness:design`

- [FR44] On a narrow screen (viewport 600 px wide or less), the step 6 options
  page shows a bar pinned to the top of the screen that stays visible however far
  the page or any option has been scrolled. It holds the buttons `Top`, `Current`
  (only when the page shows a Current screen), `A`, `B` and `C`. `Top` scrolls the
  page back to its very top. Each other button brings that option into view (also
  scrolling a sideways row when the page uses one) with its letter, name and
  one-line description visible just below the bar, not hidden under it.
- [FR45] On a narrow screen, any option box that scrolls on its own is shorter than
  the visible screen height minus the bar, so part of the page outside the box is
  always on screen to scroll the page itself. The box still scrolls inside and keeps
  its designed width and clickability (step 6's existing rule).
- [FR46] On a wide screen (over 600 px) the page has no jump bar and its layout is
  as today.
- [FR47] Before the step 7 handover, the skill opens the page at phone size
  (390 x 844) and checks, for each option: after scrolling to the bottom of the
  option's box, the bar is still visible; `Top` returns the page to its top; and
  the option's button lands on its letter, name and description. Any failure is
  fixed before handover. If the skill cannot run this check, the handover message
  says in one plain line that the page was not checked at phone size.
- [FR48] `skills/design/SKILL.md` (steps 6 and 7) states FR44–FR47, and
  `README.md`'s `/harness:design` entry says the options page has a jump bar on a
  phone.

### Lower token spend (15 Dec 2026)

- [FR49] `agents/orchestrator.md` no longer mentions `TaskOutput` or loading it
  with `ToolSearch`. It states that a dispatched subagent normally returns its
  report as the `Agent` call's result. If a dispatch instead returns only a
  "started in the background" notice, the orchestrator ends its turn and the
  completion notification delivers the report; that wake-up does not reset the
  20-turn count. Waiting by sleeping, polling a file or arming a Monitor stays
  forbidden, and ending a turn is allowed only to await such a backgrounded
  dispatch.
- [FR50] The rule against overlapping attempts relies on the completion notice
  (or the report having arrived), not on `TaskOutput`.
- [FR51] When a loop step stops on a usage limit whose reset time can be read
  and is no more than 12 hours away, the loop waits until 2 minutes after the
  reset and then starts the next step by itself. The wait is not a failure or a
  human stop.
- [FR52] When such a wait begins, the loop sends one notification naming the
  reset time. `status` reports "waiting for the usage limit to reset at <time>"
  during the wait, and `stop` ends the wait at once.
- [FR53] When the reset time cannot be read, or is more than 12 hours away, the
  loop stops exactly as it does today, with today's message.
- [FR54] `skills/implement-loop/SKILL.md` and `README.md` describe FR51–FR53.
- [FR55] The closing messages of `/harness:roast-requirements`, `/harness:plan`,
  `/harness:design`, `/harness:combine-features` and `/harness:full-suite` tell the
  owner to `/clear` before running the next step.
- [FR56] A read-only `scripts/phase-brief.py <milestone>` prints, in one call,
  everything a phase needs to start: the phase (from the milestone's status), the
  milestone's `milestones.md` section verbatim, its `state.json` record without
  bulky history, the full text of each requirement it owns, baseline git facts
  (branch, `HEAD`, baseline commit, uncommitted changes), accepted and remaining
  tasks, task packet paths, the review report path in a fix cycle, and the latest
  `### Handoff` block if any. It never truncates the milestone section or
  requirement text.
- [FR57] `phase-brief.py` exits non-zero with a plain message, printing no brief,
  when the milestone is not found, when the requirement ids it owns differ between
  `state.json` and `milestones.md`, or when an owned id is missing from
  `.harness/requirements.md`.
- [FR58] `scripts/state.py` records status changes, accepted tasks, evidence,
  baseline and the handoff block. Each command writes `state.json` and
  `milestones.md` together and then validates them as `check-state.py` does; if
  validation fails, both files are left exactly as they were and it exits
  non-zero.
- [FR59] `agents/orchestrator.md` and the fix-cycle reference start every phase
  with one `phase-brief.py` call in place of hand-written state probes, and record
  status, accepted tasks, evidence, baseline and handoff only through `state.py`.
  Hand edits are allowed only for free-text notes (decisions, follow-ups).
- [FR60] On `CONTINUE`, the orchestrator writes a structured `### Handoff` block
  through `state.py`: accepted tasks, remaining tasks, the next action and the
  baseline. A continuation starts from `phase-brief.py` alone and reads no
  reference file.
- [FR61] The 20-turn hand-off rule and `maxTurns: 30` are unchanged.
- [FR62] `planning.md` is split so the implementation phase reads only the
  material it uses. Milestone generation and "Adding a batch" material sit in a
  file read only for those jobs.
- [FR63] The orchestrator's reference files move out of `agents/`, so Claude Code
  no longer loads them as `harness:references:*` agent types. Every path to them
  in agents, skills, scripts, tests and `README.md` is updated.
- [FR64] A dev-only `.harness-dev/measure-spend.py` (referenced by no skill or
  agent) reports token spend for given project directories (including their
  feature worktrees) and a date range. It prices each record by the model id the
  record names, with separate 5-minute and 1-hour cache-write prices, from one
  dated price table, and deduplicates by message id. It reports the total, the
  split by role and model, milestones touched, cost per milestone, orchestrator
  cache rebuilds, orchestrator calls before the first worker, and the
  continuation share. Records from a model missing from the table are counted and
  named, not priced silently.

### New work while earlier work is unfinished (22 Dec 2026)

- [FR65] Earlier work in a checkout is *unfinished* when its
  `.harness/milestones.md` has any milestone whose status is not `DONE`
  (including `BLOCKED`), or when an implement loop is running in that checkout.
  The rules below apply in any checkout, including a feature worktree. When
  earlier work is not unfinished, roasting and planning behave exactly as before
  this batch.
- [FR66] While earlier work is unfinished, `/harness:roast-requirements` writes
  newly agreed requirements to `.harness/next-requirements.md` (same template and
  requirements gate), not to `.harness/requirements.md`. It leaves
  `.harness/requirements.md`, `.harness/milestones.md` and `.harness/state.json`
  unchanged and commits nothing. New FR and AC ids continue after the highest id
  in `.harness/requirements.md` and any existing `.harness/next-requirements.md`.
  If `.harness/next-requirements.md` already exists, roasting adds to it rather
  than starting a second file. The implement skill, the loop and the orchestrator
  never read it, and the loop never commits it.
- [FR67] When `.harness/next-requirements.md` exists and earlier work is
  unfinished, `/harness:plan` treats its requirements as the new batch and gives
  them their own feature worktree, each branched from the main branch's current
  commit (FR2 layout and checks, FR3). This applies even when the batch is a
  single feature: the one-feature "no split" rule does not apply here. Two or more
  independent groups still get one feature each (FR20). The owner sees each
  feature's name and ids and answers **yes**, **adjust** (FR21) or **no**. *No*,
  or no answer, creates nothing and leaves `.harness/next-requirements.md` in
  place; it never adds the batch to the current checkout's plan.
- [FR68] Before showing the features, `/harness:plan` decides whether any of the
  new requirements depends on work only an unfinished milestone delivers. If so it
  names the requirement and the milestone, and offers: **own copy anyway**
  (continue with FR67) or **wait** (create nothing and keep
  `.harness/next-requirements.md`).
- [FR69] After the feature worktrees are made from `.harness/next-requirements.md`,
  each worktree's `.harness/requirements.md` holds that feature's share (FR2), and
  the batch's requirements are archived under `.harness/archive/` on the feature
  branch, not in the current checkout. `.harness/next-requirements.md` is removed
  from the current checkout. Nothing is committed in the current checkout, and its
  `HEAD` and tracked files are unchanged.
- [FR70] When `.harness/next-requirements.md` exists but earlier work is no longer
  unfinished, `/harness:plan` first moves its requirements into
  `.harness/requirements.md` and removes the file, then plans as before this batch
  (new-batch rules, including the one-feature "no split" rule). The README
  describes the holding file and when new work gets its own copy.

### Telemetry to a local Langfuse (24 Dec 2026)

Sending

- [FR71] Telemetry is on for every project on this computer that uses the harness
  (has a `.harness/` directory), including feature and combined worktrees, once a
  per-user telemetry config exists (written by FR78), and off when it is absent or
  switched off (FR80). Sessions in a directory without `.harness/` are never sent.
  With telemetry off, harness behaviour is exactly as before this batch.
- [FR72] While on, telemetry is sent live, driven by Claude Code hooks. Each Claude
  Code session in a harness project (interactive, loop step, and every subagent)
  becomes one Langfuse trace; a subagent's trace is nested under the session that
  dispatched it. Each model call records the model id, input, output, cache-read
  and cache-write tokens, cost (FR75), its times as far as the session transcript
  shows them, and its text: the messages new since the previous call (prompt,
  tool results, answer), never the whole repeated context again. Each tool call
  records the tool name, full input, full output, duration and any error.
  Sending: a hook only appends records to the outbox (FR76) and, if no sender is
  already running (checked with a lock file), starts a short-lived
  detached sender that delivers the outbox in order and exits when it is empty or
  Langfuse cannot be reached. There is no long-running telemetry process.
- [FR73] Every trace is labelled with: project name, checkout kind and name (main,
  feature `<name>`, combined branch), git branch, milestone id, phase
  (implementation, fix cycle, review, planning, roasting, design, combine, full
  suite, tidy, other), agent role (main, orchestrator, worker, verifier, reviewer,
  navigator, as-built), model, worker tier and task id when known. The Langfuse
  session id groups all runs of one milestone (project + checkout name + milestone
  id, since feature checkouts number their milestones independently); runs with no
  milestone are grouped by project, checkout and skill.
  Amended 27 Dec 2026 (owner's choice): traces and harness subagents have readable
  names (`M3 · implementation`, `T1 · worker`), and a trace is tagged with the
  milestones, stages (build, fix, review) and task ids of its subagents. Inside a
  trace, an orchestrator, reviewer, as-built agent, or a worker or verifier with a
  known task sits under a stage folder, then a task folder where it has a task,
  instead of under the tool call that dispatched it, which its metadata names as
  `dispatched_by`. Correction tasks (`C1`) are task ids too. Other subagents, and
  those with no milestone, stay under that tool call.
- [FR74] Harness events are also sent, attached to the run they happened in:
  milestone status changes; each verifier result (task, command, exit status,
  pass/fail); each review verdict with finding count and review-cycle number;
  worker retries and tier escalations; each loop step's result (`BOUNDARY` or
  `HUMAN` and its sentence); usage-limit waits (FR51) with reset time; and actions
  blocked by the guard hooks, with the guard and reason. Events are derived from
  what the harness already writes, never from an agent being asked to report
  telemetry: status changes from writes to the harness state files; verifier
  results and review verdicts from those subagents' return contracts, read when
  they stop; retries and tier escalations from the orchestrator re-dispatching the
  same task id (same tier = retry, higher tier = escalation); loop step results and
  usage-limit waits from `implement-loop.py`; guard blocks from the guard hooks'
  own decisions, recorded without changing them.
- [FR75] Cost is computed by the harness from one dated price table shipped with
  it, keyed by model id, with separate 5-minute and 1-hour cache-write prices.
  Records from a model missing from the table are sent without a cost and flagged
  as unpriced, never priced silently. Cost is a list-price estimate of what the
  calls would cost on the API, and is labelled as such wherever it is shown, since
  the owner may be on a subscription.
- [FR76] Records wait in a per-user outbox on disk until sent, and when Langfuse
  cannot be reached they stay there and are sent in order once it is reachable
  again, with stable ids so that no record appears twice in Langfuse. Several
  sessions writing at once must not lose or corrupt records. The outbox is
  readable only by the owner and is capped at 1 GB; beyond the cap the oldest
  records are dropped and the number dropped is shown by `status` and in the
  review's coverage. Work carries on unchanged; the session shows at most one
  short warning that telemetry is waiting.
- [FR77] Telemetry never slows, blocks or fails harness work: a telemetry hook does
  no network wait inline, returns within 1 second, and on any internal error exits
  successfully without altering the tool call. The existing guard hooks' behaviour
  is unchanged.

Local Langfuse

- [FR78] A new owner-run skill, `/harness:telemetry`, backed by
  `scripts/telemetry.py`, takes `start`, `stop`, `status`, `off` or `on`. All
  per-user telemetry files (config, state, outbox, review reports) live under
  `~/.config/harness/telemetry/`, never inside a project. `start` checks that
  Docker is installed and running
  (plain message and no change if not), then starts a pinned Langfuse version with
  Docker Compose, reachable only from this computer, with data kept across
  restarts. On first start it creates the Langfuse account, project and API keys
  without manual steps and writes the address and keys to the per-user config
  file, readable only by the owner. It prints the web address and login. If the chosen port is taken it
  says so plainly.
- [FR79] `stop` stops Langfuse and keeps its data. `status` reports whether
  Langfuse is running and reachable, its address, the number of records waiting
  in the outbox, when records were last sent, and the date of the last review.
- [FR80] `off` and `on` switch sending off and on without removing the config,
  Langfuse or its data. While off nothing new is recorded or queued; records
  already in the outbox stay there and are sent after `on`.
- [FR81] Telemetry is sent only to an address on this computer (localhost /
  loopback). If the config names any other address, sending stays off and the
  harness says so plainly once per session.

Review

- [FR82] A new owner-run skill, `/harness:review-runs`, reads telemetry from the
  local Langfuse for all projects since the last review (or, if asked, one project
  or a given date range) and writes a dated report to the one per-user folder
  `~/.config/harness/telemetry/run-reviews/<YYYY-MM-DD>.md` (a second review on
  the same day gets `-2`, `-3`, …), whichever checkout it is run from. It records
  the review date in the per-user telemetry state.
- [FR83] The report states the period and data coverage (gaps, unpriced records,
  outbox backlog), then: spend by project, role and model and cost per milestone,
  compared with the previous review; recurring problems (verifier failures, review
  cycles beyond the first, `BLOCKED` milestones, worker retries and escalations,
  tool errors, guard blocks, usage-limit stops, continuations); the most expensive
  milestones and sessions with links to their Langfuse traces; and suggested
  improvements, each with its evidence (numbers and trace links), expected benefit
  and risk. It reads the full text of the traces it cites to explain causes.
- [FR84] The review changes nothing except writing the report and the review date.
  Its closing message names the report, suggests roasting any chosen suggestions
  with `/harness:roast-requirements`, and tells the owner to `/clear`. The loop and
  the orchestrator never run it.
- [FR85] When a milestone becomes `DONE` with telemetry on, and since the last
  review at least 10 milestones have become `DONE` across all projects or at least
  7 days have passed, the milestone's closing message includes one line suggesting
  `/harness:review-runs`. The line appears at most once per day.
- [FR86] `README.md` documents setup (`/harness:telemetry start`, Docker needed,
  memory use), what is sent (full text, kept on this computer), cost as a
  list-price estimate, `stop`/`status`/`off`/`on`, the outbox and its cap, where
  reports are kept, the review
  skill (including its comparison with the previous report and its verdicts on
  harness changes) and the nudge.

Comparing reviews and judging harness changes

- [FR87] Every trace is also labelled with the harness version that produced it:
  the harness's git commit when the plugin directory is a git repository,
  otherwise the plugin's version string. A commit with uncommitted changes to the
  plugin on top is labelled `<commit>-dirty`. Each review report states the
  harness version(s) it covers.
- [FR88] The review finds the newest earlier report in the per-user
  `run-reviews/` folder (FR82) and shows the headline figures side by side, previous
  and current: spend, cost per milestone, and the rate per milestone of each
  FR83 problem. Comparisons are normalised per milestone. With no earlier report,
  the report says it is the first review and has no comparison section.
- [FR89] The report lists the harness changes between the previous report's
  harness version and the current one. When the plugin directory is a git
  repository this is its commits in that range, grouped by requirements batch;
  otherwise it names both versions and says plainly that no change history is
  available.
- [FR90] For each listed change, and for each suggestion in the previous report
  (each FR83 suggestion states its expected benefit), the review states the
  intended effect taken from what is already written (the batch's goal and
  requirements, commit messages, or the earlier suggestion) and gives one verdict:
  **worked**, **partly worked**, **no effect seen**, **made things worse**, **too
  little data** (fewer than 5 milestones on either side), or **intent unclear**
  (it never guesses an intent). Each verdict shows the before and after figures
  and links to example traces. Runs are split into before and after by their
  FR87 harness version, not by date. When one harness update brings several
  batches at once, they share one before/after split; the report gives them a
  joint verdict and says plainly that their effects cannot be told apart.

### Reusing slow-test passes on unchanged code (29 Dec 2026)

- [FR91] A test file is **slow** when its last measured run took 1 minute or more.
  The harness measures this itself and keeps the list, with times, in the project,
  where every agent can read it. Browser test files are included. Quick tests,
  builds and type checks always run. A test file with no recorded time runs as
  normal and is timed.
- [FR92] When the verifier or reviewer passes a slow test, a script saves the
  result: test file, command, exit status, full log, time finished, who ran it,
  milestone, checkout and code fingerprint (FR93). A failed, stopped or timed-out
  run is never saved as a pass. If the fingerprint differs between the start and
  end of the run, nothing is saved.
- [FR93] The fingerprint covers the contents of every tracked file and every
  untracked file git does not ignore, committed or not. It depends on contents, not
  on the commit, so committing unchanged code keeps a pass valid.
- [FR94] Files under `.harness/` are left out of the fingerprint, except those the
  test itself uses, which are included. If a test appears to use `.harness/` files
  but the script cannot tell which, the answer is "run".
- [FR95] Before running a slow test, the verifier or reviewer asks a script, which
  answers "reuse" or "run" with a one-line reason. "Reuse" needs all of: same test
  file, same command, same fingerprint, same checkout, same milestone, a pass
  finished less than 24 hours ago, and a complete record with its log intact.
  Anything else, including any error in the script, means "run".
- [FR96] The worker runs the quick tests, plus a slow test only when needed to prove
  the fix. Its return names every slow test it left for the verifier. A worker's own
  slow pass is never saved for reuse.
- [FR97] The verifier does the slow run that counts. It reuses only a matching pass
  (FR95) from an earlier verifier or reviewer; otherwise it runs the test itself.
- [FR98] The reviewer reuses matching passes. In a milestone's first review, the run
  of the whole non-browser suite leaves out only the test files with a matching
  saved pass; every other test still runs. The same reuse applies to slow tests in
  later review cycles and to browser tests chosen by the page rule. The full browser
  suite run on the owner's per-batch line is never shortened by saved passes.
- [FR99] Verifier and reviewer reports list each reused pass separately from the
  tests they ran, with its test file, command, exit status, log, time finished and
  who ran it. A reused pass is never described as a fresh run. The orchestrator
  accepts a pass reused this way as evidence, and `agents/verifier.md`,
  `agents/reviewer.md`, `agents/worker.md`, `agents/orchestrator.md` and the README
  say the same thing about it.

### Easy uptake: README, guides and install (1 Jan 2027)

- [FR100] `README.md` is rewritten for a developer who uses Claude Code but has never
  seen the harness. It is at most 200 lines, including diagrams, and covers, in this
  order: what it is and why to use it; what you need; install; quick start; the
  journey diagram; commands; the build diagram; agents; what to do when it stops;
  what it does to your repository; links to the guides; licence. Harness words
  (such as milestone, loop, roast, worktree) are explained at first use.
- [FR101] The quick start is one path to copy: agree requirements, plan, build, with
  `/clear` between steps. Optional steps are marked as optional, with which suit a new
  project and which an existing one.
- [FR102] The command dictionary lists every skill in `skills/` (12 today), grouped by
  purpose. Each entry says what it does, when to use it, what it leaves behind, and
  whether only the owner can run it.
- [FR103] The agent dictionary lists every agent in `agents/` (6 today). Each entry
  says what it does, when it is used and what it never does. It says the user does not
  call agents directly.
- [FR104] The README has two Mermaid diagrams that match what the skills and agents
  really do. (a) The whole journey: rough idea to finished work, with optional steps
  and the points where the owner is needed. (b) Inside one build step: who does what,
  including failed reviews, fix cycles and the `BLOCKED` stop.
- [FR105] The README says plainly that the background loop works without asking
  permission, that runs use a meaningful amount of Claude usage, and what the harness
  never does (including push and merge into main).
- [FR106] The detail in the README as it stood before this batch, including the
  uncommitted notification-retry text, moves to guide pages under `docs/guides/`, each
  linked from the README. Every rule stays true and findable. Existing tests that
  check README wording follow the text to its new page and are not weakened.
- [FR107] One guide page is a worked example: a tiny project really built with the
  harness, from rough idea to `DONE`, shown with shortened real output. Cuts are
  marked. Personal details and local paths are removed.
- [FR108] The repository can be added to Claude Code as a marketplace and the harness
  installed from it, so that two commands install it for good. The docs also give the
  update and uninstall commands, and keep the load-from-a-folder method for developing
  the harness.
- [FR109] Every change merged to main is available as an update: the fixed `version`
  is removed from `.claude-plugin/plugin.json` and is not set in the marketplace
  entry. Telemetry still records which harness version ran, for an installed copy as
  well as a git checkout (FR87).
- [FR110] The repository has an MIT `LICENSE` file, copyright Ryan Kenny, named in the
  README and the plugin manifest.
- [FR111] An automatic test fails when a skill or agent is missing from the README's
  dictionaries, when a listed one does not exist, when a local link in the README or a
  guide leads nowhere, or when the README is over 200 lines.

## Acceptance Criteria

- AC1 (FR1–FR3, FR20–FR22): in a git fixture whose agreed requirements form two
  independent groups, `/harness:plan` shows the split and creates nothing before a
  yes. After yes, both `feature/<name>` branches start at main's commit, both
  worktrees exist at the FR2 paths, each holds only its own ids in
  `.harness/requirements.md` and a plan that passes `scripts/check-state.py`, all
  committed. The main checkout's requirements are archived with the id-to-feature
  note, and nothing else in the main checkout changes. Answering no produces a single
  plan in place. A clashing name refuses the whole split and creates nothing.
  Requirements that depend on each other produce no suggestion. These are shown by a
  script-level test where a step is a script, and by skill-text assertions for the
  instructions.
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
- AC8 (FR1, FR23): `/harness:implement` and the loop stop with the `/harness:plan`
  pointer when agreed requirements are unplanned, and roasting's text no longer
  offers a feature choice. Shown by tests and skill-text assertions.
- AC7 (FR18, FR19): the existing `.harness-dev/test-*.py` suite passes unchanged in
  meaning, and the README sections exist.
- AC9 (FR24, FR26): a test shows that when a milestone settles, its predecessor's
  archive file is byte-identical to its original section, only the FR25 stub is
  left in `milestones.md`, and the newly settled milestone stays in full. The
  active and `BLOCKED` milestones are untouched.
- AC10 (FR25, FR27): this repository's own `.harness/milestones.md` is migrated.
  M1–M9 become FR25 stubs and M10 stays in full. `check-state.py` passes, and every
  removed line is present in an archive file.
- AC11 (FR28): text assertions on the milestones template and orchestrator show
  the new rule and no 400-line threshold, the orchestrator line-cap check passes,
  and the existing `.harness-dev/test-*.py` suite still passes.
- AC12 (FR30–FR34): in a git fixture with a main checkout and linked worktrees —
  one feature worktree and one detached copy whose `HEAD` is in main, one with an
  uncommitted change, one with an untracked file, one with a running loop, one
  locked, and one whose `HEAD` is not in main — the listing names every linked
  worktree (and not the main checkout) and changes nothing. Only the two clean
  in-main worktrees are offered, each held-back one carrying its reason. A yes
  removes that worktree and its branch still exists at the same commit; a no or no
  answer removes nothing. A removal that git refuses is reported and the remaining
  yeses still run. Shown by a script-level test.
- AC13 (FR29, FR34, FR35): skill-text assertions show `/harness:tidy` is
  owner-only, the loop prompt and orchestrator say they never run it, the skill
  never deletes a branch or uses `--force`, `/harness:combine-features` text is
  unchanged by this batch, and the README section exists. The existing
  `.harness-dev/test-*.py` suite still passes.
- AC14 (FR36, FR37, FR39): in a git fixture, a milestone run in a feature worktree
  leaves `feature/<name>` at the milestone's last commit, creates no `m<n>-*`
  branch, and its Baseline names `feature/<name>`. Text assertions show the
  orchestrator and implement skill state the same rule for `combine/<...>`, and
  that plain projects still create `m<n>-<slug>`.
- AC15 (FR38): text assertions show that a first phase opening in a feature
  worktree not on `feature/<name>` stops and reports without creating a branch,
  commit or Baseline.
- AC16 (FR40–FR42): in a git fixture with a feature worktree on a milestone branch
  and `feature/<name>` behind it, the no-argument listing shows the "behind"
  marker. Naming it without a yes exits 1 and moves nothing. With a yes,
  `feature/<name>` fast-forwards to the worktree's `HEAD`, the worktree is back on
  it, and the milestone branch still exists. Catch-up is refused, moving nothing,
  when the branches have diverged, the worktree is dirty, or its loop is running.
  Shown by a script-level test in `.harness-dev/test-combine-features.py`.
- AC17 (FR43): text assertions on the orchestrator, implement skill, combine skill
  and README show the rule and the catch-up. The existing
  `.harness-dev/test-*.py` suite still passes.

- AC18 (FR44–FR48): text assertions on `skills/design/SKILL.md` show the narrow-
  screen bar and its buttons, the shorter boxes, the unchanged wide layout and the
  phone-size check (including the "not checked" line); `README.md` mentions the
  jump bar. A sample options page built to the new step 6 (Current plus A, B, C,
  each a box that scrolls inside) is opened in a headless browser at 390 x 844:
  after scrolling to the bottom of option B's box the bar is visible, `Top`
  brings the page scroll to 0, and each button puts its option's header just
  below the bar; at 1280 px wide no bar is shown. The existing
  `.harness-dev/test-*.py` suite still passes.

- AC19 (FR49, FR50): text assertions show `agents/orchestrator.md` has no
  `TaskOutput` or `ToolSearch` and states the direct-report rule, the
  background fallback and the unchanged turn count. `.harness-dev/test-dispatch-collect.py`
  is rewritten to these rules and passes.
- AC20 (FR51–FR54): a loop test with a fake `claude` and a controllable clock
  shows that a usage-limit stop with a reset 1 minute ahead leads to one
  notification, `status` reporting the wait, and the next step starting after
  reset plus 2 minutes. `stop` during the wait ends it promptly. A stop with no
  readable reset, or one 13 hours away, ends the loop with today's message. Text
  assertions cover the skill and the README.
- AC21 (FR55): text assertions show the `/clear` line in each of the five closing
  messages.
- AC22 (FR56, FR57): on a fixture project, `phase-brief.py` prints every FR56 part,
  with the milestone section byte-identical and each owned requirement's full
  text, and leaves every file byte-identical. Fixtures with mismatched ids, a
  missing requirement and an unknown milestone each exit non-zero with no brief.
- AC23 (FR58): each `state.py` command updates both files and `check-state.py`
  passes afterwards. A command that would make the state invalid exits non-zero
  and leaves both files byte-identical.
- AC24 (FR59–FR61): text assertions show the phase-brief opening, `state.py` as
  the only route for the FR59 fields, the handoff block, the continuation reading
  no reference, and the unchanged turn rule and `maxTurns: 30`. The orchestrator
  line-cap check passes. A fixture handoff written by `state.py` appears in the
  next `phase-brief.py` output.
- AC25 (FR62, FR63): no file under `agents/` lacks agent frontmatter, and no file
  in the repository refers to `agents/references/`. The implementation-phase
  reference contains no milestone-generation or batch section. The existing
  `.harness-dev/test-*.py` suite passes.
- AC26 (FR64): on a small fixture set of transcripts, `measure-spend.py` reproduces
  hand-computed dollar totals, prices 1-hour and 5-minute writes differently, and
  names an unknown model instead of pricing it.

- AC27 (FR65, FR66): in a fixture with a milestone not `DONE`, the roasting
  instructions direct new requirements to `.harness/next-requirements.md`;
  `.harness/requirements.md`, `milestones.md` and `state.json` stay byte-identical,
  and the loop's start check (`check_documents`) passes with the holding file
  present. Ids in the holding file continue after the existing highest ids.
- AC28 (FR67, FR69): in a fixture with unfinished work and a one-feature batch in
  `.harness/next-requirements.md`, starting the feature creates `feature/<name>`
  at the main branch's current commit with a worktree whose
  `.harness/requirements.md` holds that batch's ids; the holding file is gone from
  the original checkout, which has no new commit and unchanged tracked files.
- AC29 (FR67, FR68, FR70): text assertions show the plan skill's always-own-copy
  rule, *no* leaving the holding file in place, the dependency warning with **own
  copy anyway** and **wait**, and the fold-in path when nothing is unfinished. A
  fixture with every milestone `DONE` and a holding file ends with its ids in
  `.harness/requirements.md` and no holding file.
- AC30 (FR65–FR70): with no unfinished work and no holding file, roasting and
  planning behave as before (the one-feature "no split" rule still holds). The
  existing `.harness-dev/test-*.py` suite passes.

- AC31 (FR71–FR73, FR75): replaying a fixture set of transcripts (main session
  plus nested subagents) through the telemetry hooks against a fake local Langfuse
  produces one trace per session with subagents nested under their parent, and
  each model call carries model, all token kinds, the hand-computed cost, times and
  only its new messages (no repeated context); tool calls carry input, output,
  duration and error; labels match FR73, and two feature checkouts with the same
  milestone id get different session ids; an unknown model is flagged unpriced. A fixture directory without
  `.harness/`, or with no config, sends nothing.
- AC32 (FR74): fixture runs of a status change, a verifier pass and fail, a review
  verdict, a worker retry, a loop step result, a usage-limit wait and a guard block
  each produce the matching event on the right trace, derived as FR74 states (a
  re-dispatch at the same tier is a retry, at a higher tier an escalation), with
  no agent instruction asking for telemetry.
- AC33 (FR72, FR76, FR77): with the fake Langfuse down, every hook returns in
  under 1 second, records land in the outbox (owner-only permissions), one warning
  is shown, and at most one sender runs at a time; filling the outbox past its cap
  drops the oldest records and `status` shows the count dropped; when it comes back the records arrive
  in order with none duplicated, including from two sessions writing at once. A
  hook forced to raise internally exits successfully and the tool call proceeds;
  the existing guard-hook tests pass unchanged.
- AC34 (FR78–FR81): `/harness:telemetry start` with Docker missing prints a plain
  message and changes nothing; a non-local address in the config leaves sending
  off with one message; `off` stops new recording and queueing while records
  already queued are sent after `on`; `status` reports the FR79 fields. A real run
  on this computer is recorded as evidence: `start` brings up local Langfuse with
  keys written to the per-user config (owner-only permissions), a real harness
  session appears in its web UI with labels and nested subagents, and data
  survives `stop` then `start`.
- AC35 (FR82–FR84): against fixture data in the fake Langfuse, the review writes
  `~/.config/harness/telemetry/run-reviews/<date>.md` (a second same-day review
  gets `-2`) with every FR83 section and trace links, records the review date,
  and changes no other file, including nothing in the checkout it is run from; text assertions show the closing
  message and that no loop or orchestrator instruction runs it.
- AC36 (FR85): the nudge line appears at 10 milestones or 7 days since the last
  review, not below either, not when telemetry is off, and at most once per day.
- AC37 (FR86, FR71): README text assertions cover FR86's points. With no telemetry
  config, the existing `.harness-dev/test-*.py` suite passes unchanged.

- AC38 (FR87–FR90): with fixture traces from two harness versions, a previous
  report and a fixture git history of the plugin, the review shows labelled
  versions, a per-milestone side-by-side comparison, the commits between the two
  versions grouped by batch, and a verdict with before/after figures and trace
  links for each change and each earlier suggestion; a change with under 5
  milestones on one side gets **too little data**, one with no written intent
  gets **intent unclear**, and a split follows version labels when dates
  overlap; two batches arriving in one update get one joint verdict that says
  they cannot be told apart; a previous report written from a different project
  is still found and compared; a dirty plugin is labelled `<commit>-dirty`. With
  no previous report the comparison is omitted and the report says
  it is the first; with a non-git plugin directory it names both versions and
  says no history is available.

- AC39 (FR92, FR93, FR95): A slow test passed by the verifier is answered "reuse" on unchanged code,
  including after that code is committed and after a change only to `.harness/` files
  the test does not use.
- AC40 (FR93–FR95): The answer is "run" after any change to a tracked file, a new non-ignored
  file, a deleted file, or a `.harness/` file the test uses; and when the test appears
  to use `.harness/` files the script cannot identify.
- AC41 (FR95, FR96): The answer is "run" when the pass is 24 hours old or more, comes from another
  milestone, checkout or command, comes from a worker, or its record or log is missing
  or damaged; and when the script itself fails.
- AC42 (FR91, FR92): Failed, stopped and timed-out runs, and runs during which the code changed,
  are never saved as passes. Tests under 1 minute and tests with no recorded time
  always run.
- AC43 (FR91–FR99): In a small fixture project with one slow test, the worker leaves the slow
  test to the verifier and says so, the verifier runs it once, and the first review of
  the same code leaves it out, runs every other non-browser test, and reports the
  reused pass with the FR99 details. After a code change, the next check runs it again.

- AC44 (FR100–FR105): The README has every listed part in order, in at most 200 lines;
  both diagrams render without error, and each step in them is traced to the skill or
  agent file that does it.
- AC45 (FR106): A rule-by-rule comparison of the old README (including the
  notification-retry text) with the new README and guides shows nothing lost or
  changed in meaning, and every existing test passes.
- AC46 (FR108): In a clean, separate Claude Code configuration, the documented commands
  install the harness from a local git copy, its skills and agents are listed, and a
  harness script runs from the installed copy. The owner's own configuration is
  unchanged.
- AC47 (FR107): Every output shown in the worked example matches its saved real run,
  and the page holds no personal details or local paths.
- AC48 (FR110, FR111): The test fails for each kind of mistake in FR111 and passes on
  the finished pages. `LICENSE` exists and is named in the README and the manifest.
- AC49 (FR109): With no fixed version, telemetry names the harness version for both an
  installed copy and a git checkout; neither is "unknown".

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

- Token-spend batch (FR49–FR64): new scripts use the Python standard library
  only. No new runtime infrastructure, settings or hooks. The loop's deny-list is
  unchanged.

- Telemetry batch (FR71–FR90): this batch knowingly relaxes the first constraint
  ("no new runtime infrastructure, server, queue or database") for telemetry only:
  the local Langfuse (a server with its own databases, run under Docker) and the
  on-disk outbox (a queue) are allowed. Nothing else is: no long-running harness
  process, and no other server, queue or database. Harness scripts use the Python
  standard library only; Docker is needed only to run the local Langfuse, which
  uses several GB of memory while it runs. Tests use a fake local Langfuse, never the owner's real one. The
  loop's deny-list and the existing guard hooks are unchanged.

- Slow-test batch (FR91–FR99): scripts use the Python standard library only. No new
  runtime infrastructure, server or database. Any doubt means the test runs.

- Easy-uptake batch (FR100–FR111): how the harness plans, builds and reviews does not
  change; only installing and version reporting do. New scripts and tests use the
  Python standard library only. Tests never change the owner's Claude Code
  configuration. The worked example's run makes real model calls and is never part of
  an automated test.

## Non-Goals

- Merging the combined branch into main, pushing, or opening pull requests.
- Removing feature worktrees or branches after combining. (Removing spare
  worktrees is `/harness:tidy`'s job, FR29–FR34; combining still removes nothing.)
- Deleting branches, or detecting work carried into main by cherry-pick or squash
  merge (FR31(a) judges by history only).
- Running `/harness:tidy` unattended, or prompting the owner to run it at session
  start.
- A feature that depends on another feature's unmerged work.
- Predicting or warning up front that two features are likely to conflict.
- Running `/harness:combine-features` unattended or from the loop.
- Splitting requirements into features without the owner's yes.
- Planning from the implement loop or the orchestrator unprompted.
- Removing settled milestones from `.harness/state.json`, changing the archive file
  format, or changing feature or requirements archiving (FR24–FR28).
- Deleting or merging existing `m<n>-*` branches left by earlier feature runs.
- The orchestrator or loop catching up a stuck feature branch by itself (FR38
  stops; only the combine skill catches up, on the owner's yes).
- Detecting a combined branch already stuck behind an `m<n>-*` branch: in the main
  checkout a milestone branch is normal, so it gets no special handling.

- Redoing design pages already made in projects (e.g. Fives' existing pages); the
  change applies to pages the design skill makes from now on.
- Changing how options are picked, revised, recorded or turned into requirements.
- Changing the options page on a wide screen.

- Token-spend batch: the 1-hour subagent cache, a Sonnet orchestrator or loop
  driver, a scripted verifier, changes to worker routing, explicit `effort:` on
  helper agents, a pause between milestones or a cap per window, a context-size
  warning hook, and changing the 20-turn rule.
- Graphify (a code knowledge graph) as part of the harness. Measured on
  FootballGame (27 Nov–15 Dec), reading project code is about $35–40 of about
  $1,900 (~2%), so even a 70% cut saves ~1.5%. That would come at the cost of
  rebuilding the graph after every milestone and the risk of agents trusting a
  stale map.
- Token savings themselves are not an acceptance gate. They are measured with
  FR64 after about 10 milestones.

- Batch of 22 Dec 2026: adding new requirements to an unfinished plan in the same
  checkout; branching a new feature from unfinished work; combining or merging the
  new copy automatically.

- Telemetry batch: hosted or remote Langfuse; sending runs from before setup
  (backfill); custom Langfuse dashboards (Langfuse's own screens and the FR73
  labels are used); masking secrets in sent text (it stays on this computer); the
  review changing the harness or drafting requirements; the loop or orchestrator
  running the review; several users or computers.

- Slow-test batch: splitting FootballGame's `replay-check.test.ts`; moving slow tests
  to the final review only; changing how many tests run at once; changing the 3-hour
  step limit; reusing failures, quick tests, builds or type checks; sharing passes
  between checkouts.

- Easy-uptake batch: a website, video or screenshots; a "which command do I need?"
  chart or a several-features diagram; teaching Claude Code itself; listing the harness
  in someone else's marketplace; turning on automatic updates for users.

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
- **A worktree path's parent directory is not writable.** The whole split is
  refused with the reason, and nothing is created (FR3).
- **A suggested split has only one feature.** That is no split; it plans as one
  piece.
- **An acceptance criterion spans two groups.** Those groups are kept together in
  one feature.
- **A new batch is added to an existing plan.** `/harness:plan` applies the same
  split rules to the new batch's requirements only, and `scripts/start-features.py`
  accepts a split that covers only the unplanned ids (ids already owned by a
  milestone are neither required in nor allowed in the split).
- **The first milestone of a project settles.** There is no earlier settled
  milestone, so nothing is archived (FR24).
- **A milestone is settled short of `DONE`.** It counts as the most recently settled
  one and stays in full, and its predecessor is archived (FR26).
- **A hotfix carried into main by cherry-pick.** Its worktree's `HEAD` is not in
  main's history, so it is listed as not removable ("work not in main"); the owner
  removes it by hand (FR31(a)).
- **A worktree folder was deleted outside git.** It is listed as missing and not
  offered; the skill does not prune it.
- **No linked worktrees.** The skill says there are no spare copies and stops.
- **A feature worktree in detached `HEAD`.** It counts as not on `feature/<name>`:
  the orchestrator stops (FR38) and the combine listing marks it (FR40).
- **`feature/<name>` and the worktree's `HEAD` have diverged.** No fast-forward is
  possible; the combine refuses and says so, moving nothing (FR41).
- **A feature worktree mid-milestone under the old rule** (Baseline already names an
  `m<n>-*` branch). It continues on that branch as a continuation; the next first
  phase then stops under FR38 until the owner catches the branch up.

- **A new project with no Current screen**: the bar shows `Top`, `A`, `B`, `C` only.
- **Options that do not scroll inside** (shorter than the screen): FR45 is already
  met; the bar still appears on a narrow screen.
- **Three new options after a rejection** (step 8): the re-presented page keeps the
  bar and is checked again under FR47 before each handover.

- **Usage limit hit mid-milestone.** The cut-off step is treated like any
  interrupted step today; after the wait, the next step resumes from the
  recorded state.
- **Reset time already in the past when read.** The loop waits only the 2-minute
  margin, then continues.
- **A milestone recorded by hand before this batch** (no `### Handoff` block).
  `phase-brief.py` still prints it. `state.py` accepts the existing files and the
  continuation reads the record as today.
- **A milestone that owns no requirement ids** (e.g. a fix milestone). The brief
  says so; matching empty sets is not a mismatch.
- **A dispatch backgrounded by the runtime although the orchestrator did not ask.**
  This was seen in about 1 in 6 worker and verifier launches; FR49's fallback
  covers it.

- **Roasting again while a holding file exists.** It adds to that file; there is
  never a second holding file (FR66).
- **The loop starts while a holding file exists.** It ignores the file and starts
  normally (FR66).
- **The unfinished work finishes before planning.** Planning folds the holding file
  into `.harness/requirements.md` and plans as before (FR70).
- **New work depends on an unfinished milestone.** Planning warns and offers own
  copy anyway or wait (FR68).
- **Unfinished work inside a feature worktree.** Same rules; the new copy still
  branches from the main branch (FR65, FR67).

- **Langfuse not running or Docker stopped.** Records wait in the outbox; one
  warning per session (FR76).
- **Port already in use at `start`.** Plain message, nothing started (FR78).
- **A session started before setup, or before `on`.** Only records after telemetry
  turns on are sent; nothing earlier is backfilled.
- **Subagent transcript missing or cut short.** What exists is sent; the trace is
  marked incomplete, never failed.
- **Model missing from the price table.** Sent unpriced and flagged (FR75); the
  review lists it under coverage.
- **Review with no data since the last review.** The report says so and suggests
  nothing.
- **Feature or combined worktree.** Sent like any harness project, labelled with its
  checkout (FR71, FR73).
- **Session killed mid-way** (closed window, crash, Ctrl-C), so its last hook never
  fires. Records already in the outbox are sent; the next hook or `status` that
  finds the session's trace left open marks it incomplete, never failed.
- **Plugin edited but not committed.** Its runs are labelled `<commit>-dirty`
  (FR87) and the review treats them as a separate version.
- **Several batches in one harness update.** One joint verdict that says their
  effects cannot be told apart (FR90).
- **Outbox reaches its cap.** Oldest records dropped and counted (FR76).

- **Something outside the code changes** (a git-ignored settings file, installed
  software). The fingerprint cannot see it. The 24-hour, same-milestone limit reduces
  this risk but does not remove it; the README says so.
- **Later task changes the code after a slow pass.** The pass no longer matches, so
  the next check that needs the test runs it.
- **Slow test fails in the verifier.** The attempt fails as today; the worker may then
  run that test because it is needed to prove the fix (FR96).
- **Step stopped after a slow pass was saved.** The restarted step can reuse it if all
  FR95 conditions hold. A run stopped part-way saves nothing.
- **Test speeds up or slows down across the 1-minute line.** Its last measured time
  decides.

- **Install from GitHub before this batch is merged.** It cannot work until the
  marketplace file is on main. It is tested from a local git copy first; the owner
  does one final check from GitHub after merging.
- **Installed and also loaded from a folder.** The folder copy wins, silently; the
  install guide says so.
- **Harness updated while a loop is running.** Claude Code keeps the old installed copy
  for about 14 days, so the loop carries on with the copy it started from. The install
  guide says to restart the loop to pick up the update.
- **README already has uncommitted edits** (notification retries). That text is kept.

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
- ~~Each feature is roasted on its own~~ — superseded by the planning amendment
  below: work is roasted once and `/harness:plan` suggests the split. New work can
  still be roasted and planned while an earlier feature's loop runs.
- A failing combined test run becomes one fix milestone on the combined branch.
- Skill name: `/harness:combine-features`.

Owner decisions, 7 Dec 2026 (planning amendment):

- Planning becomes its own owner-run skill, `/harness:plan`; `/harness:implement`
  and the loop no longer plan and point to it instead.
- It suggests splitting work into features, and no feature copy is made without the
  owner's yes. The owner can answer yes, no or adjust.
- On yes, it makes each feature's copy and plans that feature's milestones inside it.
- The main copy's full requirements are filed in the archive with a note of which
  feature took which ids.
- Roasting no longer marks work as a feature.
- Milestones M1–M8 in `.harness/milestones.md` were planned against the earlier
  requirements (all TODO) and must be re-planned against this version.

Owner decision, 7 Dec 2026 (M3 escalation F2):

- A feature split of a new batch added to an existing plan is supported now, not
  deferred: `start-features.py` accepts a split covering only the unplanned ids, and
  main archives only that batch's share (FR22 and the new-batch edge case reworded
  accordingly; a script-level test proves it). Option (a), planning new batches as
  one piece, was declined.

Claude's decisions, presented to the owner with the requirements, 7 Dec 2026:

- Worktree location: `<project>.features/<name>`.
- Duplicate names are refused.
- Notifications carry the feature name.
- Unfinished milestones need the owner's yes to combine.
- Harness state is archived per feature, and the guard and page lists are unioned.
- An existing combined branch prompts update or start fresh.
- An abandoned combine leaves nothing half-merged.

Owner decisions, 9 Dec 2026 (archiving finished milestones):

- Finished milestones are archived as soon as each one settles, not only once the
  file passes ~400 lines.
- Each one leaves a one-line stub: title, status and archive pointer. The Outcome
  paragraph goes. Removing them from the file entirely was declined, because it
  would break the state check, requirement ownership and milestone numbering.
- The most recently settled milestone stays in full.

Owner decisions, 9 Dec 2026 (tidying spare copies):

- Spare copies whose work is already in main are offered for removal, one owner
  yes per folder; branches are always kept.
- It covers every spare copy (feature, hotfix, ad-hoc and session copies), not only
  feature worktrees.
- It is its own owner-run skill, not part of `/harness:combine-features` (combining
  is a different job) or `/harness:plan`; no session-start reminder for now
  (may be added later if the owner keeps forgetting to run it).
- Evidence (FootballGame, 9 Dec): both feature worktrees and four other copies had
  `HEAD` already in main and were still on disk.

Claude's decisions, presented to the owner, 9 Dec 2026 (no objection raised):

- "In main" is judged by history (`merge-base --is-ancestor`); hand-carried
  hotfixes are not detected and are removed by hand.
- Skill name `/harness:tidy` (proposed; the owner chose the option without
  renaming it).
- Removal never uses `--force`; ignored files go with the folder.

Owner decisions, 10 Dec 2026 (feature branch left behind):

- Inside a feature worktree, milestones commit straight to `feature/<name>`;
  catching the branch up at each milestone's end was declined.
- Combined branches get the same rule, so a fix milestone lands on the combined
  branch.
- A feature worktree found on another branch at a milestone's start stops and
  reports; self-repair by the build was declined.
- `/harness:combine-features` lists a left-behind feature and offers a
  fast-forward on the owner's yes, only when safe; this is FR16's one exception.
- Evidence (Fives, 10 Dec): `feature/squad-fixed-names` stayed 18 commits behind
  M223a/M223b's work and dropped out of the combine listing; `press-conferences`
  shows an agent improvising the switch back.
- Claude's decisions presented with the requirements (accepted): after a
  catch-up the combine continues with its normal pre-checks; the milestone branch
  is kept; detached `HEAD` counts as "not on the feature branch".

Owner decisions, 11 Dec 2026 (design page on a phone):

- Fix chosen: a pinned `Top · Current · A · B · C` bar plus option boxes shorter
  than the screen, still scrolling inside. Declined: one option at a time on a
  phone; full-length options with no inner scroll.
- Phone only; the wide-screen page is unchanged.
- Claude's decisions presented with the requirements (accepted): applies to new
  pages only; the skill checks the page at 390 x 844 before each handover and says
  so plainly when it cannot; "narrow" means 600 px wide or less.

Owner decisions, 15 Dec 2026 (token spend):

- Loop pacing: resume automatically after the usage limit resets. A pause
  between milestones and a cap per window were not chosen.
- Include a dev-only measuring script.
- `state.py` is required for status, accepted tasks, evidence, baseline and
  handoff; hand edits only for free-text notes.
- Graphify was asked about and is left out on the evidence above.
- Claude's decisions presented with the requirements (accepted): wait at most 12
  hours (longer means the weekly limit), with a 2-minute margin; no size-warning
  hook; `effort:` on helper agents dropped, because Claude Code docs show helpers
  on another model do not inherit the session's effort, so pinning it saves
  almost nothing; the background-dispatch fallback in FR49; the reference files
  leave `agents/` because the docs confirm subfolders load as agent types.

Owner decisions, 22 Dec 2026 (new work while earlier work is unfinished):

- While earlier work is unfinished, new requirements always get their own copy,
  even as one piece. Not chosen: ask each time; only when a loop is running.
- New requirements are kept apart from the running loop in a holding file. Not
  chosen: let the loop stop and restart it after planning.
- The new copy starts from main, with a warning when the new work needs unfinished
  work. Not chosen: always main without a check; branching from unfinished work.
- Claude's decisions presented with the requirements (accepted): "unfinished"
  includes `BLOCKED`; roasting again adds to the existing holding file; the same
  rules apply inside a feature worktree; nothing is committed in the checkout
  where the loop runs, and the batch's archive lives on the feature branch.

Owner decisions, 24 Dec 2026 (telemetry to Langfuse):

- Send full text (instructions, answers, tool input and output), with Langfuse run
  locally. Not chosen: numbers and labels only; text only when switched on.
- Send live as it happens. Not chosen: at milestone end; only on a command.
- The review writes a report for the owner. Not chosen: drafting requirements;
  changing the harness itself.
- The review runs on the owner's command, with a nudge. Not chosen: automatically
  every N milestones; a weekly timer.
- The harness ships a command that starts Langfuse locally and sets up its keys.
  Not chosen: the owner sets it up alone.
- All harness projects send once set up. Not chosen: per-project switch.
- Unsent records are kept and sent later. Not chosen: dropped; stopping the work.
- Claude's decisions presented with the requirements (accepted): sending only to
  an address on this computer; no backfill; no custom dashboards; no secret
  masking; tests use a fake Langfuse plus one recorded real check; report under
  `.harness/run-reviews/` in the checkout where it is run; nudge at 10 milestones
  or 7 days, at most once a day; standard library only, Docker only for Langfuse.

Owner decisions, 24 Dec 2026 (review compares and judges harness changes):

- Extend `/harness:review-runs` itself, shipped to every harness user. Not chosen:
  the same skill only in the harness's own repository; a second, deeper skill.
- A change's intent comes from what is already written (batch goal, requirements,
  commit messages, the earlier report's suggestions). Not chosen: a required
  "expected effect" line in every new batch.
- Claude's decisions presented with the requirements (accepted): version label on
  every trace; before/after split by version, not date; per-milestone
  normalisation; "too little data" below 5 milestones a side; no git history
  means versions named and no change list.

Owner decisions, 24 Dec 2026 (review of the telemetry requirements):

- The first constraint ("no new server, queue or database") is knowingly relaxed
  for telemetry only (Langfuse and the outbox). Not chosen: a lighter design that
  writes local files and loads them into Langfuse on demand.
- Review reports live in one per-user folder,
  `~/.config/harness/telemetry/run-reviews/`, so each review finds the previous
  one whichever project it is run from. Not chosen: reports inside each project.
- Before/after split by harness version stays as written. The owner's projects
  (FootballGame included, from 24 Dec 2026) run the `AgenticCodingHarness` copy,
  which changes only when the owner merges and pulls, while harness development
  happens in a separate copy. So each version covers many milestones. Only gap:
  batches arriving in one update share a joint verdict.
- Harness changes must not reach FootballGame until the owner chooses to update
  its copy. Telemetry still turns on for all harness projects once set up, but
  only for projects running a harness copy that includes it.
- Claude's fixes presented with the review (accepted): session ids include the
  checkout; a single `/harness:telemetry` skill for start/stop/status/off/on;
  hooks only write to the outbox and a short-lived sender delivers it; each model
  call stores only its new messages; events derived from existing harness output,
  never from agents reporting telemetry; outbox owner-only, capped at 1 GB, kept
  across `off`; hooks return within 1 second; cost labelled as a list-price
  estimate; dirty plugin versions labelled; killed sessions marked incomplete.

Owner decisions, 29 Dec 2026 (slow tests on unchanged code):

- Reuse saved passes only; never failures. Quick tests always run. Not chosen:
  splitting `replay-check.test.ts`; slow tests only at the final review.
- Slow means 1 minute or more, measured. Not chosen: 5 minutes; an owner-kept list.
- The first review's whole-suite run skips slow tests with a matching saved pass, and
  lists them. Accepted risk: a test that only passes sometimes gets one fewer chance
  to be caught. Not chosen: still running everything.
- A pass lasts within its milestone and for at most 24 hours. Not chosen: no time
  limit; reuse between milestones.
- Claude's decisions presented with the requirements (accepted): a worker's slow pass
  is never reused; the owner-approved full browser suite always runs in full; changes
  to git-ignored files and installed software are not detected.

Owner decisions, 1 Jan 2027 (easy uptake):

- Written for a newcomer who already uses Claude Code. Not chosen: mainly for the
  owner; for people new to Claude Code.
- Fine print moves to guide pages. Not chosen: one long page; cutting it.
- Two diagrams: the whole journey and inside one build step. Not chosen: several
  features at once; a "which command do I need?" chart.
- Install-once is included. Every merged change counts as an update, with no fixed
  version number. Not chosen: updates only when the owner raises the number.
- The worked example comes from a real run. Not chosen: a written sketch; none.
- An automatic check keeps the dictionaries and links correct.
- MIT licence in the name Ryan Kenny. Not chosen: no licence for now; Apache 2.0.

## Open Questions

None
