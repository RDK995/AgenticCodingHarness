---
name: roast-requirements
description: Converts rough, ambiguous requirements into agreed, implementation-ready requirements by probing for material ambiguity before writing .harness/requirements.md. Use when the user gives a rough feature/bug description and wants it turned into requirements, or explicitly asks to "roast" requirements.
---

Turn the user's rough input into agreed, implementation-ready requirements written to
`.harness/requirements.md`. Do not begin implementation work from this skill — its only
output is an agreed requirements document.

Use the template at [references/requirements-template.md](references/requirements-template.md)
for the exact file structure to write.

## Step 1 — Read the input

Read the user's rough requirement as given (in the conversation, or an existing
`.harness/requirements.md` if one is being revised).

## Step 2 — Look for gaps

Scan for:

- ambiguity
- contradictions
- unstated assumptions
- unclear system boundaries
- missing failure behaviour
- missing edge cases
- unclear integrations
- missing acceptance criteria
- unnecessary complexity
- security-sensitive behaviour
- material performance constraints

## Step 3 — Ask only what matters

Ask only questions whose answers could materially affect the implementation.
Prefer grouped questions over one-at-a-time.
Ask with the multiple-choice question tool (AskUserQuestion), up to four
questions per call, each with 2–4 options and the recommended one first.
Use plain text only when the tool is unavailable.

Do not ask implementation-detail questions you can reasonably decide later
(naming, internal data structure choice, private helper structure, etc.).

**Examples that should block / must be asked:**
- Should deleting an account permanently remove data?
- Who is authorised to perform this action?
- Does duplicate submission return the existing resource or an error?

**Examples that normally should NOT block / must not be asked:**
- What should this internal helper function be called?
- Should this private implementation use a map or array?

## Step 4 — Repeat until resolved

Keep asking (in as few rounds as possible) until:

> No unresolved question is likely to materially change the implementation.

## Step 5 — Confirm with the human

Present the interpreted requirements back to the human in full. Require explicit
agreement before treating requirements as complete. If the human pushes back or
introduces new information, return to Step 2.

### When a requirement changes how a screen looks

If a requirement changes how a screen looks and no agreed design covers it,
offer the owner the design skill (`/harness:design`) before writing that
requirement. If the owner accepts, run it for that screen; it hands back the
design record (reference image, `.harness/design/README.md` entry, and
requirement text), which you write as below. If the owner declines, continue
roasting unchanged.

### When the human chooses a visual design

Record in the requirement where the design lives, and save a **reference image**
of the chosen option at the width it was designed for under
`.harness/design/<requirement id>-<short-name>.png` (plus a local copy of its
source if it is a file). The image is what the build, the review and the design
-match criterion compare against. Agents later in the pipeline may not be able
to open an external link, and a written description of a design is not a
substitute for it.

When `/harness:design` hands back its record, write its requirement text and
design-match acceptance criterion into the requirements as given, after the
owner agrees the wording. The requirements gate below applies unchanged.

## Step 6 — Write the file

Before writing, run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py" status`.

- If it prints `finished`, write `.harness/requirements.md` as described below.
- If it prints a line starting `unfinished:`, earlier work in this checkout is not done, so leave `.harness/requirements.md` alone. Write the agreed requirements to `.harness/next-requirements.md` instead, using the same template and the same requirements gate. If `.harness/next-requirements.md` already exists, add the new requirements to it; never start a second holding file. Number new FR and AC ids from `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py" next-ids`. Then run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py" keep-out`. Leave `.harness/requirements.md`, `.harness/milestones.md` and `.harness/state.json` unchanged, and commit nothing.

Finished case:

Write `.harness/requirements.md` using the template. Set:

```
## Open Questions

None
```

only once the requirements gate below has passed. If material ambiguity remains
(the human hasn't confirmed, or a blocking question is unanswered), list the
open questions there instead and do not claim the gate has passed.

## Requirements Gate

Downstream implementation work (the `implement` skill / orchestrator) must not start while:

```
Open Questions != None
```

or while the implementing agent believes a material ambiguity remains, even if
not yet written down.
Minor technical decisions the human wasn't asked about do not block this gate.

## Closing message

Once the requirements gate has passed and `.harness/requirements.md` is written,
end by telling the owner, in plain words: the requirements are agreed, and the
next step is to run `/harness:plan`. Do not plan the work here.
Tell the owner to run `/clear` before that next step (`/harness:plan`), so it starts in a fresh context.
