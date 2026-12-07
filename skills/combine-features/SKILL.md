---
name: combine-features
description: Combine two or more finished features into one combined branch for a joint review. Runs only when the owner invokes /harness:combine-features themselves; never run it from the implement loop or the orchestrator.
---

Run this only when the owner invokes `/harness:combine-features` themselves. The implement loop and the orchestrator never run it.

Combine the named features into one branch with `scripts/combine-features.py`.
Run it from the main checkout. Merge nothing into main yourself.

## Steps

1. Take the feature names from the owner's arguments, in the order given. That order is the merge order.
   - No names: run the script with no arguments (step 2). It lists every feature worktree and changes nothing. Show the owner that list (name, path, branch, milestones DONE, loop) and stop.
   - One name: run the script anyway. It refuses, and step 4 covers that.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/combine-features.py" <name> <name> ...` from the main checkout (the project directory, not a feature worktree). With no names, run it with no arguments.
3. Exit 0: report the combined branch name from stdout. Say that each feature's harness state is filed under `.harness/archive/features/<name>/`, that the guard-test and page-test lists are unioned, and that `.harness/requirements.md` and `.harness/combine.md` on the combined branch record the combine. Say that main is not changed and that merging the combined branch is the owner's decision.
4. Exit 1: show the `refused:` line to the owner in plain words and stop.
   - If it names a code conflict, say that this version does not settle conflicts yet. The merge was stopped cleanly, earlier merges stay on the combined branch, and the owner can settle the conflicting files themselves.
5. Exit 3: a named feature has milestones not DONE, and the script lists them on stderr. Show the owner those milestones in plain words and ask whether to combine anyway. Rerun the same command with `--yes` added only if the owner gives an explicit yes. On anything else, stop and create nothing.
6. Never edit, delete or weaken a test to make a combine go through.
