---
name: plan
description: Owner-run planning step — turns agreed requirements into milestones (or adds a batch for new requirements), asks the per-batch full-browser-suite question, then stops. Use when the user asks to plan the agreed requirements or runs /harness:plan.
---

Plan `.harness/requirements.md` into milestones, then stop. This skill does the
planning that must happen before `/harness:implement`; it implements nothing.

## Algorithm

```
IF `.harness/next-requirements.md` exists:
    run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py --project <project root> status`
    IF it prints `unfinished:`, follow "Planning a held batch" below instead of the rest of this algorithm.
    IF it prints `finished`, first run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/held-requirements.py --project <project root> fold`, which moves the holding file's requirements into `.harness/requirements.md` and removes the file. If it exits non-zero, STOP and give the owner its one-line reason: nothing was changed. Otherwise go on with the rest of this algorithm: the folded requirements are planned as an ordinary new batch, including the one-feature "no split" rule in "Deciding on a feature split".

Read .harness/requirements.md

IF missing:
    tell the user to run the roast-requirements skill first
    STOP

IF Open Questions != None, or material ambiguity remains:
    STOP and tell the user what's unresolved

Read .harness/architecture.md

IF present AND Status != AGREED:
    STOP — the architecture is still DRAFT; tell the user to finish the
    architect skill and agree it

IF absent:
    proceed normally — architecture is optional, and its absence is expected
    when extending an existing codebase. Do not generate one; it needs human
    agreement, which is the architect skill's job.

IF `.harness/state.json` is missing but `.harness/milestones.md` exists:
    tell the user to run /harness:implement once to migrate the state, then
    re-run this skill
    STOP

Read .harness/milestones.md

IF present: run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check-state.py
.harness/state.json --milestones .harness/milestones.md --requirements
.harness/requirements.md`.
    IF it passes (every requirement is owned): there is nothing to plan.
    Tell the user to run /harness:implement. STOP.

    IF it reports `requirements missing milestone ownership`, agreed
    requirements have no milestone yet: they are a new batch. First run
    "Deciding on a feature split" below for those requirements only; on the
    owner's yes, continue with "after the owner's yes to a feature split" below
    instead of the rest of this branch; on no or no split, go on here. Invoke
    harness:orchestrator to generate milestones for those requirements only
    (`references/milestone-generation.md` "Adding a batch"), then handle its return exactly
    as for a missing plan below, from BLOCKED through the planning-boundary STOP.

    Any other check-state error: STOP and report it.

IF missing:
    first run "Deciding on a feature split" below; on the owner's yes, continue
    with "after the owner's yes to a feature split" below instead of the rest
    of this branch; on no or no split, go on here.

    invoke harness:orchestrator to do reconnaissance and generate milestones

    IF it returns BLOCKED: STOP and report to the human. Generation does not
    hand off — a milestones.md covering half the requirements is
    indistinguishable downstream from a complete one, so the orchestrator
    writes the plan in full or writes nothing. BLOCKED here means it could
    not, and the recon it recorded is what the next attempt starts from.

    The orchestrator's return ends with the per-batch full-browser-suite
    question. Put that question, in plain words, in what you report to the
    human. Record `Full suite: runs here (end of batch) — owner chose on <date>`
    as the first line of the named milestone's `### Validation` only on the
    human's explicit yes; no answer, or anything else, records nothing and means
    no full run.

    Confirm both files exist, every template heading is present, and
    `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check-state.py .harness/state.json
    --milestones .harness/milestones.md --requirements .harness/requirements.md`
    passes.

    Then STOP at the planning boundary: report the plan and the full-suite
    question, and do not implement. The answer must be able to reach the
    batch's last review, which in a one-milestone batch is the very next one.
    `/harness:implement` finds every requirement owned and enters its loop;
    record any yes before the owner runs it.
```

## Deciding on a feature split

Run this before any plan is written. For a new batch, use only that batch's
requirements (the ones no milestone owns yet), never the ones already planned.

1. Decide whether the requirements form two or more groups that can each be
   built and tested without another group's unmerged work.
2. Plan as one piece, without asking, when they do not; when the split would
   have only one feature (one feature is no split); and when an acceptance
   criterion spans two groups, which are kept together in one feature. If
   keeping them together leaves one feature, it is no split.
3. Otherwise show the owner the suggested split before anything is created. For
   each feature give its name (lowercase letters, digits and hyphens), the
   requirement and acceptance-criterion ids it takes (every id in exactly one
   feature; for a new batch, every id of that batch, and the ids the existing
   plan already owns are left out of the split), and one line on why it stands
   alone. Say that Goal, Constraints,
   Non-Goals and Decisions are copied to every feature. Create nothing — no
   branch, no worktree, no file, no commit — before the answer.
4. Act on the answer:
   - **yes**: continue with "after the owner's yes to a feature split" below.
   - **no**: plan everything as one piece in the current checkout, exactly as
     without a split (the planning in the Algorithm above). On **no**, or when
     there is no split, planning happens in the current checkout and creates no
     branch or worktree.
   - **adjust** (move ids between features, rename one, merge two): apply it,
     check the rules above again, and show the new split again for another
     answer.
   - no answer, or anything else: create nothing and STOP.

## After the owner's yes to a feature split

Only on the owner's explicit yes to a shown split. Nothing here runs before it.

1. Write the approved split as JSON (`{"features": [{"name", "requirements",
   "criteria", "why"}]}`) to a temporary file outside the repository, and run
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/start-features.py <split file> --root
   <project root>`. It checks every name, branch and worktree path first. If it
   exits non-zero, STOP and give the owner its one-line reason: nothing was
   created. The script also files the split's requirements under
   `.harness/archive/` with a note of which feature took each id, and commits
   only that move: the whole requirements file when nothing else is planned, or
   for a new batch only that batch's requirements, leaving the ones the existing
   plan owns in place. This skill changes nothing else in the main checkout.
2. For each `feature/<name> <worktree path>` line it prints, plan that feature
   inside its worktree exactly as FR1 planning above, with the worktree as the
   project root: invoke harness:orchestrator there to generate that feature's
   milestones, and ask that feature's per-batch full-browser-suite question,
   naming the feature.
3. In the worktree, run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check-state.py
   .harness/state.json --milestones .harness/milestones.md --requirements
   .harness/requirements.md`. If it fails, STOP and report it for that feature.
4. Commit the plan on `feature/<name>` in the worktree:
   `git add .harness && git commit -m "plan <name>: milestones"`.

Then STOP: report each feature's branch, worktree path, plan and full-suite
question. Do not implement.

STOP. Report the plan and the full-suite question. Do not implement anything and
do not run `/harness:implement` from this session.

## Planning a held batch

1. **Scope.** It applies only when `.harness/next-requirements.md` exists and `held-requirements.py status` prints `unfinished:`. The batch is the holding file's requirements only. If its Open Questions are not `None`, or `.harness/architecture.md` exists and is not AGREED, STOP and say what is unresolved.
2. **Own feature worktree.** The batch always gets its own feature worktree, branched from the main branch, even when it is one feature: the one-feature "no split" rule in "Deciding on a feature split" does not apply here. Two or more groups that can each be built and tested without another group's unmerged work get one feature each; a criterion that spans two groups keeps them together in one feature.
3. Before showing the features, read the milestones in this checkout's `.harness/milestones.md` that are not `DONE`, and decide whether any new requirement depends on work only one of those unfinished milestones delivers (the new copy starts from the main branch, so it would not have that work). If one does, name the requirement and the milestone in plain words, and ask the owner to choose: **own copy anyway** (continue to the features below) or **wait** (create nothing, keep `.harness/next-requirements.md`, and STOP; the owner runs `/harness:plan` again once that milestone is done). No answer counts as **wait**. If nothing depends on unfinished work, go straight to the features without asking.
   **Show before creating.** Before anything is created, show the owner each feature: its name (lowercase letters, digits and hyphens), its requirement and acceptance-criterion ids (every id of the holding file in exactly one feature), and one line on why it stands alone. Ask for **yes**, **adjust** or **no**.
4. **yes**: follow "After the owner's yes to a feature split", but run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/start-features.py <split file> --root <project root> --held`. This differs from a normal split: the batch is archived on each feature branch, the holding file is removed from this checkout, and nothing is committed here. The remaining steps there (plan each feature in its worktree, check-state, commit the plan on `feature/<name>`, STOP) are unchanged. If the script refuses, STOP with its one-line reason: nothing was created and the holding file is still in place.
5. **adjust**: apply it, check the rules above again, and show the features again for another answer.
6. **no**, no answer, or anything else: create nothing, leave in place `.harness/next-requirements.md`, and STOP. The batch is not planned here: never add to the current checkout's plan. Tell the owner the requirements are kept and `/harness:plan` can be run again.

## Closing message

Every STOP above that hands control back to the owner at the end of this skill (the planning boundary, a refusal, a failed check, no answer to the split question, and the final report) ends with one more line: tell the owner to run `/clear` before the next step (`/harness:implement`), so it starts in a fresh context. The next step depends on the stop. After the planning boundary or the final report, it is `/harness:implement`. After a refusal, a failed check, or no answer to the split question, no plan exists: the owner deals with the stated reason and then runs `/harness:plan` again. After **wait** or **no** on a held batch, no plan exists either: the requirements are kept, and the owner runs `/harness:plan` again later.
When the report includes a per-batch full-suite question, the owner answers that question first, so this session can record the yes. Only after that answer does the owner run `/clear` and then `/harness:implement`. Do not tell the owner to clear before answering. Do not add the `/clear` line to the feature-split question itself, which this skill still needs the answer to.
