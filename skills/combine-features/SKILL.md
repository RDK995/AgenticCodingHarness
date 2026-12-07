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
5. Exit 4: a feature's merge stopped on conflicts. Stderr has one `conflict: <path>` line per file. Settle every file before continuing. Earlier merges stay on the combined branch.
   - For each file, look at both sides: `git show :2:<path>` (the combined branch) and `git show :3:<path>` (the feature). Read what each feature's requirements, acceptance criteria and tests rely on, under `.harness/archive/features/<name>/`.
   - A mechanical conflict: both sides can be kept and neither feature's intended behaviour changes. For example, both added entries to the same list, both added imports to the same file, or one side's changes are untouched by the other's. Resolve it without asking: keep both sides, `git add <path>`, and record it with `--decided-by skill`.
   - A real conflict: the two sides produce different behaviour or output that a feature's requirements, acceptance criteria or tests rely on. Do not settle it yourself. Stop and explain it to the owner in plain words: what each feature wanted, and what each choice would mean. Give options with a recommendation. Wait for the owner. Apply the owner's choice, `git add <path>`, and record it with `--decided-by owner`. When unsure whether a conflict is mechanical or real, treat it as real.
   - Never settle a conflict, including one inside a test file, by deleting or weakening a test or an assertion without the owner's explicit approval. A conflict that could only be settled that way is a real conflict.
   - Record every conflict, mechanical or real, before continuing: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/combine-features.py" --record-conflict --file <path> --ours <text> --theirs <text> --resolution <text> --decided-by skill|owner`. Each entry names the file, what each side did, how it was resolved and who decided.
   - Then run the same script with `--continue`. If it exits 4 again, repeat this step for the new conflicts.
   - If the owner leaves, says stop, or does not choose, run the script with `--abort`. Tell the owner that the merges already committed stay on the combined branch and nothing is half-merged.
6. Exit 3: a named feature has milestones not DONE, and the script lists them on stderr. Show the owner those milestones in plain words and ask whether to combine anyway. Rerun the same command with `--yes` added only if the owner gives an explicit yes. On anything else, stop and create nothing.
7. Never edit, delete or weaken a test to make a combine go through.
