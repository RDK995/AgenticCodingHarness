---
name: combine-features
description: Combine two or more finished features into one combined branch for a joint review. Runs only when the owner invokes /harness:combine-features themselves; never run it from the implement loop or the orchestrator.
---

Run this only when the owner invokes `/harness:combine-features` themselves. The implement loop and the orchestrator never run it.

Combine the named features into one branch with `scripts/combine-features.py`.
Run it from the main checkout. Merge nothing into main yourself. Never merge into main, push, open a pull request, or delete, rename or move a feature branch, a feature worktree or a combined branch; merging the combined branch is the owner's decision.

## Steps

1. Take the feature names from the owner's arguments, in the order given. That order is the merge order.
   - No names: run the script with no arguments (step 2). It lists every feature worktree and changes nothing. Show the owner that list (name, path, branch, milestones DONE, loop) and stop. A feature whose worktree is not on its `feature/<name>` branch is listed too, marked with the branch it is on and how many commits `feature/<name>` is behind it, or that they have diverged.
   - One name: run the script anyway. It refuses, and step 4 covers that.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/combine-features.py" <name> <name> ...` from the main checkout (the project directory, not a feature worktree). With no names, run it with no arguments. Exit 6 is handled in step 9 and exit 7 in step 10.
3. Exit 0: report the combined branch name from stdout. Say that each feature's harness state is filed under `.harness/archive/features/<name>/`, that the guard-test and page-test lists are unioned, and that `.harness/combine.md` on the combined branch records the combine and its goal. `.harness/requirements.md` there is main's whole document with each feature's requirement changes merged in. Each feature is in the combined plan as one `Built on feature/<name>` milestone that owns its requirements; its own milestones stay in the archive. When main and a feature both changed the same requirement or section, that file is listed as a conflict like any other (step 5). Then go to step 8.
4. Exit 1: show the `refused:` line to the owner in plain words and stop.
   - Catching up a left-behind feature: when the `refused:` line says a feature's worktree is on another branch and can be caught up, explain it to the owner in plain words: the feature's work is on another branch, and its `feature/<name>` branch is N commits behind it. Then ask the owner whether to catch the branch up.
   - Rerun the same command with `--catch-up` added only on the owner's explicit yes. That fast-forwards `feature/<name>` to the worktree's branch, switches the worktree back onto `feature/<name>`, and the combine carries on. On anything else, stop and change nothing.
   - If the refusal says the branches have diverged, a loop is running there, or the worktree has uncommitted changes, say so to the owner in plain words and stop. `--catch-up` does not cover those.
   - This owner-approved fast-forward of `feature/<name>` is the one exception to never moving a feature branch. The branch the worktree was on is kept.
5. Exit 4: a feature's merge stopped on conflicts. Stderr has one `conflict: <path>` line per file. Settle every file before continuing. Earlier merges stay on the combined branch.
   - For each file, look at both sides: `git show :2:<path>` (the combined branch) and `git show :3:<path>` (the feature). Read what each feature's requirements, acceptance criteria and tests rely on, under `.harness/archive/features/<name>/`.
   - A mechanical conflict: both sides can be kept and neither feature's intended behaviour changes. For example, both added entries to the same list, both added imports to the same file, or one side's changes are untouched by the other's. Resolve it without asking: keep both sides, `git add <path>`, and record it with `--decided-by skill`.
   - A real conflict: the two sides produce different behaviour or output that a feature's requirements, acceptance criteria or tests rely on. Do not settle it yourself. Stop and explain it to the owner in plain words: what each feature wanted, and what each choice would mean. Give options with a recommendation. Wait for the owner. Apply the owner's choice, `git add <path>`, and record it with `--decided-by owner`. When unsure whether a conflict is mechanical or real, treat it as real.
   - Never settle a conflict, including one inside a test file, by deleting or weakening a test or an assertion without the owner's explicit approval. A conflict that could only be settled that way is a real conflict.
   - Record every conflict, mechanical or real, before continuing: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/combine-features.py" --record-conflict --file <path> --ours <text> --theirs <text> --resolution <text> --decided-by skill|owner`. Each entry names the file, what each side did, how it was resolved and who decided.
   - Then run the same script with `--continue`. If it exits 4 again, repeat this step for the new conflicts. If it exits 0, go to step 8.
   - If the owner leaves, says stop, or does not choose, run the script with `--abort`. Tell the owner that the merges already committed stay on the combined branch and nothing is half-merged.
6. Exit 3: a named feature has milestones not DONE, and the script lists them on stderr. Show the owner those milestones in plain words and ask whether to combine anyway. Rerun the same command with `--yes` added only if the owner gives an explicit yes. On anything else, stop and create nothing.
7. Never edit, delete or weaken a test to make a combine go through.
8. Test the combined branch. Do this after a combine exits 0 (step 3) or a `--continue` exits 0 (step 5).
   - First ask the owner in plain words whether to also run the whole browser suite once, through `scripts/full-suite.py`. It can take a long time. Add `--full-suite` only on the owner's explicit yes. On no answer or anything else, leave it out.
   - Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/combine-features.py" --test` from the main checkout, with `--full-suite` only on an explicit yes. It runs the build check first, then the type check, then each feature's changed test files and the guard tests, and records each one. Each test file runs with the first matching `test_file_commands` entry in `.harness/settings.json` (`{"glob", "command"}`; files sharing a command run in one process), else `test_file_command`; only `.py` files fall back to `python3 <file>`. A failed build means no test runs.
   - Exit 0: report the combined branch as ready for the owner's testing. Say that `.harness/combine.md` and the evidence in `.harness/evidence/combine-tests/` are committed on the combined branch. Say that main is not changed and that merging is the owner's decision.
   - Exit 5: one fix milestone was added to the combined branch. Tell the owner which one (the first line of stdout, `fix milestone: <id>`). List each failing test in plain words, with the feature (or main) it came from. Then stop, and tell the owner that `/harness:implement` or `/harness:implement-loop` can be run on the combined branch to fix it. Do not fix failing tests yourself.
   - Exit 1: show the `refused:` line to the owner in plain words and stop. It refuses before running anything when a test file has no command, or a `package.json` has a `build` script and `build_command` is not set: say which setting the project needs, and do not add it yourself. A `test command misconfigured` refusal means every test failed with the same runner error and nothing was committed: tell the owner the test command is wrong, not the code.
9. Exit 6: a combined branch for these features already exists. The script changes nothing and prints one `exists:` line on stderr.
   - Tell the owner in plain words that a combined branch for these features already exists. Ask whether to update it (bring in each feature's newer work) or start fresh (a new branch with the next number, leaving the existing one untouched). Either way, nothing is renamed or deleted.
   - Rerun the same command with `--update` or `--fresh`, only on the owner's explicit choice. On no answer, stop and change nothing.
   - Handle the rerun's exit code as for a first combine: exit 0 goes to step 3 and then step 8; exits 1, 3 and 4 follow steps 4, 6 and 5.
   - `--fresh` refuses with exit 1 when the main checkout is on a combined branch. Tell the owner they need to switch their main checkout back to the main branch first. Do not switch it yourself; stop.
10. Exit 7: the features are merged and committed, but the combined plan has problems. Stderr has one `plan: <problem>` line for each. Do not test or build on the branch yet.
   - Look up each problem in the feature's own records under `.harness/archive/features/<name>/` and on its `feature/<name>` branch.
   - A requirement, section or milestone record the combine left behind, or a feature's DONE milestone still open here: restore it word for word from the feature. Change only files under `.harness/`, never a requirement's wording. Commit it by path, and tell the owner what was restored.
   - Anything else, or when it is unclear which side is right: explain it to the owner in plain words and wait.
   - Then go to step 8. `--test` makes the same check first and exits 7 again until the plan is right.

## Closing message

Every stop that ends this skill and hands control back to the owner (the reports in steps 5, 8 and 9, and every refusal or stop in steps 4, 6, 8 and 9) ends with one more line: tell the owner to run `/clear` before the next step, so it starts in a fresh context. The next step depends on the stop. After the reports in steps 5, 8 and 9, it is the owner's testing of the combined branch, or after the exit 5 report `/harness:implement` or `/harness:implement-loop` on the combined branch. After a refusal or stop (step 4 exit 1, step 6 stop, step 9 stops), the owner deals with the stated reason and runs `/harness:combine-features` again. After an abort (step 5 `--abort`), the owner may test what is already on the combined branch instead. Do not add the `/clear` line to a question this skill is waiting on (steps 4, 5, 6, 8 and 9); the owner answers it first.
