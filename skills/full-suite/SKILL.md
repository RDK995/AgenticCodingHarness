---
name: full-suite
description: Run the project's full browser suite and, if it fails, turn the failures into one fix milestone in the plan. Use when the user asks to run the full browser suite or the full-suite check.
---

Run the full browser suite from the project directory, then act on the result.
Do not fix any failing test yourself.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/full-suite.py"`. Add `--command "<cmd>"` only if the user gave a command.
   - Exit 2 (no command configured, or settings unreadable): report the error and stop. Change nothing.
2. Exit 0 (PASS): On PASS, report the result line and the report path, and change no file under `.harness/` other than what the script itself wrote. Stop.
3. Exit 1 (FAIL): read the failing test names from the `## Failing tests` section of the report the script named.
4. Before changing the plan, run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/implement-loop.py" status`. If the first line is `running`, change nothing. Tell the owner to stop the loop first (`/harness:implement-loop` stop), then run `/harness:full-suite` again. Report the failing tests anyway.
5. Look for an open full-suite fix milestone: outcome exactly `The full browser suite passes again`.
   - Status `TODO`: update its failing-test list instead of adding a second. Replace its per-test criteria with one per currently failing test, keep the final "full browser suite passes" criterion if it has one, and record the new report path in its Outcome. Do this in both files. If it has no `Full suite:` line, ask the step 7 question.
   - Status `IN_PROGRESS`, `REVIEW` or `BLOCKED`: change nothing and tell the owner. A milestone under work is not rewritten.
6. Otherwise add one fix milestone, built from the templates below, then ask the step 7 question.
7. Ask the owner, in plain words, whether the fix milestone's review may run the whole browser suite once to prove it passes again. The reviewer runs it only on the owner's line, so this answer is what lets the final criterion be proven.
   - Explicit yes: write `Full suite: runs here (end of batch) — owner chose on <date>`, `<date>` being the day of the answer, as the first line of the fix milestone's `### Validation` in `.harness/milestones.md`.
   - No answer, or anything else: write nothing, and remove the final "full browser suite passes" criterion from both files, since no review may prove it. Tell the owner to run `/harness:full-suite` again once the milestone is DONE.
8. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check-state.py" .harness/state.json --milestones .harness/milestones.md --requirements .harness/requirements.md`. If it fails, say so and show the error.
9. Report what you did: passed, refused (loop running), added `<id>`, or updated `<id>`.

## Closing message

Each stop that ends this skill (step 1 exit 2, step 2 PASS, step 4 refusal and the step 9 report) ends with one more line: tell the owner to run `/clear` before the next step, so it starts in a fresh context. After a fix milestone is added or updated, the next step is `/harness:implement`. After a refusal the next step is `/harness:full-suite` again.
When the report follows the step 7 question, the owner answers that question first, so this session can record the yes. Only after that answer does the owner run `/clear`. Do not add the `/clear` line to the question itself.

## Fix milestone identity

- id `M<N>`: N is one more than the highest integer in any existing milestone id (ignore letter suffixes: `M6b` counts as 6). Renumber nothing.
- outcome: `The full browser suite passes again`. Status: `TODO`.
- Criteria `{id}-AC1` .. `{id}-AC<k>`: one per failing test, text exactly `` `<test>` passes ``. Then one final criterion: `` The full browser suite passes (`scripts/full-suite.py` exits 0) ``, kept only on the owner's yes (step 7). In state, every criterion is `status: PENDING`, `evidence: []`.
- `{criteria_md}` is one line per criterion: `- [ ] {id}-AC<n>: <text>`. `{criteria_json}` is the JSON array of the same criteria.

## Placement

Find `current_milestone` in `.harness/state.json`.

- If it names a milestone that is `IN_PROGRESS`, `REVIEW` or `BLOCKED`, insert the fix milestone directly after it, in the same position in `.harness/milestones.md` and in the `milestones` object of `.harness/state.json`. Leave `current_milestone` unchanged.
- Otherwise insert it directly before the first milestone whose status is `TODO` (at the end if none), and set `current_milestone` to the fix milestone's id.

## Markdown template

Replace `{id}`, `{report}` and `{criteria_md}` by plain text substitution.

```markdown
## {id} — The full browser suite passes again

Status: TODO

### Outcome
The full browser suite passes again; failures are listed in `{report}`.

### Architecture
N/A

### As-Built
N/A

### Acceptance Criteria
{criteria_md}

### Baseline

### Evidence

### Validation

### Review

### Review Cycles
0

### Decisions

### Follow-ups
```

## State template

The `.harness/state.json` entry for the milestone, under key `{id}` in `milestones`. Replace `{criteria_json}` with the criteria array.

```json
{
  "outcome": "The full browser suite passes again",
  "status": "TODO",
  "review_cycles": 0,
  "review_override": null,
  "baseline": {"commit": "", "branch": ""},
  "as_built": {"artifact": null, "result": "N/A"},
  "criteria": {criteria_json},
  "tasks": [],
  "reviews": [],
  "findings": [],
  "validation": [],
  "follow_ups": []
}
```
