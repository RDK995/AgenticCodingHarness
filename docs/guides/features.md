# Features and parallel work

This page covers planning, splitting work into features, running loops side by side, combining features and tidying spare copies.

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

## Phone alerts with ntfy

The background loop can send alerts to your phone through [ntfy](https://ntfy.sh).
It sends one when a milestone starts, when a milestone is done, when it begins
waiting for a usage limit to reset, when it stops, and when it refuses to start.
Alerts are optional: without the settings file below, the loop still runs and
writes each message to `.harness/loop/loop.log` instead.

To set it up, install the ntfy app, subscribe to a topic name of your choice,
and save this as `~/.config/harness-e2e/alert.json`:

```json
{
  "ntfy_server": "https://ntfy.sh",
  "ntfy_topic": "<your-topic>"
}
```

One file covers every project. To keep it somewhere else, set
`HARNESS_LOOP_ALERT_CONFIG` to its path. Choose a topic name that is hard to
guess: on the public server, anyone who knows it can read your alerts, which
include project names and milestone goals.

If the connection to ntfy fails, the loop tries the notification up to three
times in all. One that still fails is written to `.harness/loop/loop.log` as
`notification not sent`, and the loop carries on.

## Waiting for a usage limit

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
