---
name: tidy
description: List the spare copies (linked worktrees) of this project and remove the clean, already-merged ones the owner says yes to. Runs only when the owner invokes /harness:tidy themselves; never run it from the implement loop or the orchestrator.
---

Run this only when the owner invokes `/harness:tidy` themselves. The implement loop and the orchestrator never run it.

List the spare copies with `scripts/tidy.py`, then remove only the copies the owner says yes to, one at a time.
Run it from the main checkout (the project directory, not a linked worktree). Never delete a branch, merge, push, open a pull request, use `--force`, or remove a worktree that is not removable. Only an explicit yes for that copy removes it; no answer removes nothing.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tidy.py"` from the main checkout. With no arguments it lists and changes nothing.
2. Show the owner the listing: every spare copy with its path, its branch (or `no branch`), and whether it is `removable` or `kept` and why. If the output says there are no spare copies, tell the owner there is nothing to tidy and stop.
3. Ask the owner about each removable copy separately, one question per copy. For each, say in plain words what removing it does: the folder goes, including ignored files such as dependencies and build output, and the branch is kept. Do not ask about copies that are kept.
4. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tidy.py" --remove <path> [<path> ...]` from the main checkout, with only the paths the owner gave an explicit yes. Anything other than an explicit yes (no answer, a maybe, silence) removes nothing. With no yeses, do not run `--remove` at all.
5. Report each line the script printed to the owner in plain words:
   - `removed:` means the folder and its registration are gone and the branch is kept.
   - `refused:` means the copy was not removable when re-checked. Say why, in the script's words.
   - A failure line means git refused that removal. Give the path and git's reason in one plain sentence.
   A failure for one copy does not stop the others; the script still tries each named path. Say which copies were removed and which were not.
