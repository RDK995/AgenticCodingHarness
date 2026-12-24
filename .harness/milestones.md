# Milestones

## M1 — Planning is run by the owner through /harness:plan, and implement and the loop point to it

Status: DONE

Detail: `.harness/archive/M1.md`

## M2 — An approved feature split creates each feature's branch, worktree, requirements and plan, or refuses the whole split

Status: DONE

Detail: `.harness/archive/M2.md`

## M3 — /harness:plan suggests a feature split, acts only on the owner's yes, no or adjust, and files the main requirements

Status: DONE

Detail: `.harness/archive/M3.md`

## M4 — Two features combine onto a new combined branch with their harness state filed per feature

Status: DONE

Detail: `.harness/archive/M4.md`

## M5 — /harness:combine-features lists features and refuses unsafe combines, and only the owner runs it

Status: DONE

Detail: `.harness/archive/M5.md`

## M6 — Combining settles mechanical conflicts itself and stops on real ones with plain options, recording each

Status: DONE

Detail: `.harness/archive/M6.md`

## M7 — A combined branch is tested and either reported ready or given one fix milestone

Status: DONE

Detail: `.harness/archive/M7.md`

## M8 — Re-running a combine updates or starts fresh, and never touches main, remotes or existing branches

Status: DONE

Detail: `.harness/archive/M8.md`

## M9 — Loops in two feature worktrees run at once and each notification names its feature

Status: DONE

Detail: `.harness/archive/M9.md`

## M10 — The README documents planning, features and combining, and projects without features work as before

Status: DONE

Detail: `.harness/archive/M10.md`

## M11 — Older settled milestones shrink to one-line stubs with nothing lost, starting with this repository's own plan

Status: DONE

Detail: `.harness/archive/M11.md`

## M12 — Settling a milestone archives the one settled before it, and the harness's own instructions state the new rule

Status: DONE

Detail: `.harness/archive/M12.md`

## M13 — `/harness:tidy` lists every spare copy and removes only the clean, already-merged ones the owner says yes to

Status: DONE

Detail: `.harness/archive/M13.md`

## M14 — The README documents `/harness:tidy` as owner-only, and the loop and orchestrator say they never run it

Status: DONE

Detail: `.harness/archive/M14.md`

## M15 — A milestone run inside a feature worktree or on a combined branch commits to that branch, and one opened in a feature worktree on the wrong branch stops and says so

Status: DONE

Detail: `.harness/archive/M15.md`

## M16 — /harness:combine-features lists a feature left behind on another branch and, on the owner's yes, fast-forwards it and carries on

Status: DONE

Detail: `.harness/archive/M16.md`

## M17 — On a phone, a /harness:design options page has a pinned jump bar and option boxes shorter than the screen, and the skill checks the page at phone size before handing it over

Status: DONE

Detail: `.harness/archive/M17.md`

## M18 — The orchestrator takes a dispatched agent's report as the `Agent` call's result, ends its turn only for a backgrounded dispatch, and no longer mentions `TaskOutput`

Status: DONE

Detail: `.harness/archive/M18.md`

## M19 — When a loop step stops on a usage limit that resets within 12 hours, the loop waits, says so once, and starts the next step by itself

Status: DONE

Detail: `.harness/archive/M19.md`

## M20 — The closing messages of five owner-run skills tell the owner to `/clear` before the next step

Status: DONE

Detail: `.harness/archive/M20.md`

## M21 — `scripts/phase-brief.py <milestone>` prints everything a phase needs to start in one read-only call, and refuses inconsistent state with a plain message

Status: DONE

Detail: `.harness/archive/M21.md`

## M22 — `scripts/state.py` records a milestone's status, accepted tasks, evidence, baseline and handoff in both state files at once, or changes neither

Status: DONE

Detail: `.harness/archive/M22.md`

## M23 — The orchestrator's reference files live outside `agents/`, and the implementation phase reads a planning reference with no milestone-generation material

Status: DONE

Detail: `.harness/archive/M23.md`

## M24 — An orchestrator phase starts from one `phase-brief.py` call, records state only through `state.py`, and a continuation resumes from its handoff alone

Status: DONE

Detail: `.harness/archive/M24.md`

## M25 — A dev-only `measure-spend.py` reports token spend by role, model and milestone for given projects and dates, pricing each record by its own model

Status: DONE

Detail: `.harness/archive/M25.md`

## M26 — While earlier work is unfinished, newly agreed requirements go to a holding file that the loop ignores and never commits

Status: DONE

Detail: `.harness/archive/M26.md`

## M27 — With earlier work unfinished, an agreed holding file becomes its own feature worktree branched from main, and the current checkout is left exactly as it was

Status: DONE

Detail: `.harness/archive/M27.md`

## M28 — Once earlier work has finished, /harness:plan folds the holding file into the requirements and plans as before, flags new work that needs an unfinished milestone first, and the README explains both

Status: DONE

Detail: `.harness/archive/M28.md`

## M29 — With a telemetry config present, a session in a harness project is sent live through the plugin's hooks to a fake local Langfuse as one trace of its model calls and tool calls, subagents nested under their parent; without the config or `.harness/` nothing is sent

Status: DONE

Detail: `.harness/archive/M29.md`

## M30 — Every trace carries the FR73 labels and the harness version that produced it, and every model call a list-price cost from the harness's dated price table, with an unknown model sent unpriced and flagged

Status: DONE

Detail: `.harness/archive/M30.md`

## M31 — `/harness:telemetry` starts, stops, reports on and switches sending off and on, and refuses plainly when Docker is missing, the port is taken or the configured address is not on this computer (fake Docker, fake Langfuse)

Status: DONE

Detail: `.harness/archive/M31.md`

## M32 — A real run on this computer: `/harness:telemetry start` brings up a real local Langfuse, a real harness session appears in its web UI with its labels and nested subagents, and its data survives stop and start

Status: DONE

Detail: `.harness/archive/M32.md`

## M33 — Milestone status changes, verifier results, review verdicts, worker retries and tier escalations arrive as events on the trace of the run they happened in, derived only from what the harness already writes

Status: DONE

Detail: `.harness/archive/M33.md`

## M34 — Each loop step's result, each usage-limit wait and each action a guard hook blocks arrive as events on the right trace, and the guard hooks and the loop decide exactly as before

Status: DONE

Detail: `.harness/archive/M34.md`

## M35 — With Langfuse down, every telemetry hook still returns within a second and records wait in an owner-only outbox capped at 1 GB, then arrive once each and in order when it comes back, even from two sessions writing at once

Status: DONE

Detail: `.harness/archive/M35.md`

## M36 — `/harness:review-runs` reads the local Langfuse and writes a dated report in the per-user run-reviews folder with coverage, spend, recurring problems, the costliest runs and evidenced suggestions, and changes nothing else

Status: DONE

Detail: `.harness/archive/M36.md`

## M37 — The review compares its headline figures per milestone with the newest earlier report, from whichever project it was written, and lists the harness changes between the two reports' versions

Status: DONE

Detail: `.harness/archive/M37.md`

## M38 — The review gives each listed harness change and each earlier suggestion one verdict with before and after figures and trace links, splitting runs by harness version

Status: DONE

### Outcome
For each change M37 lists and each suggestion in the previous report, the review states the intended effect taken from what is already written and gives one verdict (worked, partly worked, no effect seen, made things worse, too little data, intent unclear) with before/after per-milestone figures and example trace links. Runs are split by their FR87 version label, not by date; batches arriving in one update share one joint verdict. The script computes the split, the figures, too little data, intent unclear and the joint grouping; the skill judges among the other verdicts from those figures. Depends on: M37. Operational-complexity signals: none.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [x] M38-AC1: With fixture traces from two harness versions, a previous report with suggestions and a fixture plugin git history, each listed change and each earlier suggestion gets its intended effect quoted from the batch goal, requirements, commit messages or earlier suggestion, exactly one of the six verdicts, before and after per-milestone figures and example trace links; text assertions show `skills/review-runs/SKILL.md` never guesses an intent — `.harness-dev/test-review-verdicts.py` (FR90, AC38).
- [x] M38-AC2: Runs whose dates overlap across the two versions are split into before and after by their version labels, not by date — same test (FR90, AC38).
- [x] M38-AC3: A change with fewer than 5 milestones on either side gets **too little data**, and one with no written intent gets **intent unclear** — same test (FR90, AC38).
- [x] M38-AC4: Two batches arriving in one harness update get one joint verdict that says plainly their effects cannot be told apart — same test (FR90, AC38).

### Baseline
446d50037083d54992c47b4162c3e7219c7d4fd6 on m38-review-verdicts

### Evidence
- T1 — Verdict entries for the listed harness changes, split by version label: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M38-T1-verifier.log`.
- T2 — Verdict entries for the previous report's suggestions, and the skill's rules for judging: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M38-T2-verifier.log`.
- M38-AC1: test-review-verdicts.py test_changes_and_both_suggestions_each_get_one_entry and test_one_batch_with_literal_figures_quotes_and_links: quoted intent, literal before/after rows, trace links and one Verdict line per entry (decided by the script, or one marker the skill replaces with one verdict); SkillText.test_verdicts: SKILL.md never guesses an intent (.harness/evidence/M38-T2-verifier.log, exit 0)
- M38-AC2: test-review-verdicts.py test_versions_decide_the_side_when_dates_overlap: an old-version run after the new version's runs and a new-version run inside the previous period, with literal figures a date split would get wrong (.harness/evidence/M38-T2-verifier.log, exit 0)
- M38-AC3: test-review-verdicts.py test_four_milestones_before, test_four_milestones_after, test_a_suggestion_with_under_five_milestones (too little data); test_a_change_without_written_intent, test_messages_that_state_nothing, test_a_suggestion_without_an_expected_benefit (intent unclear) (.harness/evidence/M38-T2-verifier.log, exit 0)
- M38-AC4: test-review-verdicts.py test_two_batches_in_one_update_get_one_joint_verdict: one entry, one verdict, 'their effects cannot be told apart' (.harness/evidence/M38-T2-verifier.log, exit 0)

### Validation
- `python3 .harness-dev/test-review-verdicts.py && python3 .harness-dev/test-review-compare.py && python3 .harness-dev/test-review-runs.py` (tasks T1, T2): PASS (verifier at T2: 27, 15 and 49 OK, exit 0)
- `for t in .harness-dev/test-*.py; do python3 "$t" || echo "FAIL $t"; done` (milestone (reviewer runs once)): PASS (cycle-1 review at ac5b3db, 59 files, no failures; `.harness/evidence/M38-review.log`)

### Review
Cycle 1 — Mid (sonnet), highest task Mid; whole milestone, 446d500..ac5b3db. Verdict PASS: AC1-AC4 PASS; 0 BLOCKER, 0 IMPORTANT, 3 OPTIONAL (recorded under Follow-ups). No report file (PASS). Log `.harness/evidence/M38-review.log`.

### Review Cycles
0

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Runs compared are those from the start of the previous report's period to the end of this one, read by version label; versions holding only part of a change, or not in the plugin's history, are on neither side and are named.
- Changes with the same set of versions holding them arrived in one harness update and share one joint verdict; ones with no written intent get their own **intent unclear** entry. Intent unclear is decided before too little data, since more runs would not cure it.
- A milestone with runs on both sides counts on both, and the entry says how many do.
- A commit message states an intent when it is not a merge and has at least three words beyond its milestone prefix and the harness's bookkeeping phrases. The skill may also write **intent unclear** when the quoted text states no effect, so it never has to guess.
- The commit that introduced a batch's requirements is listed with that batch (this also changes M37's list), so a batch and its own requirements are not taken for a joint update.
- A suggestion is compared across the whole update between the two reports' versions; the section says the verdict does not show which change caused the result.

### Follow-ups
- No check confirms that the skill replaced every `<!-- review-runs: verdict ... -->` marker in a finished report; the fixtures prove the script's entries and SKILL.md's wording, not a live judgement.
- M37 follow-ups on markers in commit subjects and on split milestones are fixed here. A project or other telemetry label holding a marker's literal text is still not escaped.
- Cycle-1 review (OPTIONAL): step 5 of `skills/review-runs/SKILL.md` writes **no effect seen** when the intended effect is stated but no figure measures it, which reads as "looked and nothing changed". **Too little data** or **intent unclear**, with the same sentence, would claim less; which one is the owner's choice.
- Cycle-1 review (OPTIONAL): a new `<old commit>-dirty` version counts as before for harness changes (`_split`) but after for suggestions (`_suggestion_split`, `older()`) in `scripts/review_verdicts.py`, even when no harness update took place. Put such a version on neither side for suggestions and name it.
- Cycle-1 review (OPTIONAL): a joint entry (`_change_entries` in `scripts/review_verdicts.py`) has no size limit: over this repository's last 80 commits one heading was about 9,100 characters with about 175,000 characters of quotes. Shorten the heading, list the names below it, and cap the quotes while saying how much was left out.

## M39 — Closing a milestone suggests `/harness:review-runs` once a review is due, and the README explains telemetry, its controls and the review

Status: REVIEW

### Outcome
When a milestone becomes `DONE` with telemetry on and, since the last review, at least 10 milestones have become `DONE` across all projects or at least 7 days have passed, the closing message carries one line suggesting `/harness:review-runs`, at most once a day. The README documents the whole batch, so it is written last. Depends on: M33 (status-change events counted as DONE), M36 (review date), M38. Operational-complexity signals: MULTIPLE_OUTCOMES (the nudge and the README); seam checked: the README describes every milestone of the batch, so it belongs at its end, and the nudge alone is too small for its own milestone.

### Architecture
N/A

### As-Built
N/A (no architecture.md)

### Acceptance Criteria
- [ ] M39-AC1: The nudge entry point used by the implement skill's DONE step prints the one suggestion line when, since the last review, 10 milestones have become `DONE` across fixture projects, or 7 days have passed; it prints nothing at 9 milestones and 6 days, and nothing when telemetry is off or there is no config — `.harness-dev/test-telemetry-nudge.py` (FR85, AC36).
- [ ] M39-AC2: A second milestone becoming `DONE` on the same day as a nudge prints no line; the next day it does again — same test (FR85, AC36).
- [ ] M39-AC3: Text assertions show the closing message of the DONE step in `skills/implement/SKILL.md` includes that line when the nudge prints one — same test (FR85, AC36).
- [ ] M39-AC4: Text assertions show `README.md` documents setup (`/harness:telemetry start`, Docker needed, memory use), what is sent (full text, kept on this computer), cost as a list-price estimate, `stop`, `status`, `off` and `on`, the outbox and its cap, where reports are kept, the review skill with its comparison with the previous report and its verdicts on harness changes, and the nudge — `.harness-dev/test-readme-telemetry.py` (FR86, AC37).
- [ ] M39-AC5: With no telemetry config, every `.harness-dev/test-*.py` passes, with the tests that existed before this batch unchanged — `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (FR71, AC37).

### Baseline
e1bacde8bed3a2ceb51ed633af9455ce5e11c810 on m39-review-nudge

### Evidence
- T1 — The nudge script and the DONE step that relays its line: Mid (sonnet), attempt 3 Mid PASS — routed Mid: ORDINARY_IMPLEMENTATION. Verifier: PASS. Logs: `.harness/evidence/M39-T1-verifier.log`.
- T2 — README section on telemetry, its controls, the review and the nudge: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M39-T2-verifier.log`.
- T3 — Proof that the tests from before the batch pass unedited; stricter README assertion for on: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M39-T3-verifier.log`.
- M39-AC1: T1 (8ac368c): test-telemetry-nudge.py 18 OK, classes Due and Silent (.harness/evidence/M39-T1-verifier.log)
- M39-AC2: T1 (8ac368c): test_once_a_day and test_two_processes_at_once_print_one_line (.harness/evidence/M39-T1-verifier.log)
- M39-AC3: T1 (8ac368c): class DoneStep over skills/implement/SKILL.md; the guard ReviewRunsStaysOutOfTheLoop still passes (.harness/evidence/M39-T1-verifier.log)
- M39-AC4: T2 (a588277) and T3: test-readme-telemetry.py 18 OK (.harness/evidence/M39-T2-verifier.log, .harness/evidence/M39-T3-verifier.log)
- M39-AC5: T3, partial: since f7f49f4 only test-implement-loop.py is modified among the earlier tests, and its original version passes unedited against this code with an empty HOME, 115 OK (.harness/evidence/M39-T3-verifier.log). The full loop over every test is left for the reviewer to run once
- M39-AC5: C1 (b6de513), after cycle-1 F1: test-telemetry-events.py 8 OK unedited, test-telemetry-nudge.py 18 OK, test-review-runs.py 49 OK (.harness/evidence/M39-C1-verifier.log). The cycle-1 review ran all 61 files and only test-telemetry-events.py failed (.harness/evidence/M39-review.log). The full loop has not been re-run since the correction
- C1 — F1: the nudge script renamed to scripts/review-nudge.py: Cheap (haiku), attempt 1 Cheap PASS — routed Cheap: BOUNDED_LOW_RISK. Verifier: PASS. Logs: `.harness/evidence/M39-C1-verifier.log`.

### Validation
- `python3 .harness-dev/test-telemetry-nudge.py && python3 .harness-dev/test-readme-telemetry.py` (tasks T1-T3): PASS (verifiers: 18 and 18 OK, exit 0)
- `for f in .harness-dev/test-*.py; do python3 "$f" || exit 1; done` (milestone (reviewer runs once)): FAIL in review cycle 1 (60 of 61 files pass; test-telemetry-events.py fails, F1); not re-run since the correction
- `python3 .harness-dev/test-telemetry-events.py && python3 .harness-dev/test-telemetry-nudge.py && python3 .harness-dev/test-review-runs.py` (correction C1): PASS (verifier: 8, 18 and 49 OK, exit 0)

### Review
- Cycle 1 — Mid (sonnet), whole milestone e1bacde..54af714. Verdict CHANGES REQUIRED: AC1-AC4 PASS, AC5 FAIL; 1 BLOCKER (F1). Report `.harness/reviews/M39-cycle1.md`, log `.harness/evidence/M39-review.log`.
Pre-correction: 54af714013046942c364470a46747579031c9ce0
Corrections: F1 → C1 (b6de513), Cheap (haiku) attempt 1 PASS: `scripts/telemetry-nudge.py` renamed to `scripts/review-nudge.py`; the guard test was not edited. Added it to `.harness/guard-tests.md`.
Files changed by corrections (`git diff --name-only 54af714 HEAD`, excluding `.harness/`): `scripts/telemetry-nudge.py` → `scripts/review-nudge.py`, `skills/implement/SKILL.md`, `.harness-dev/test-telemetry-nudge.py` (all F1). No correction changed a file that no finding named.
Failed last cycle: `.harness-dev/test-telemetry-events.py::NoAgentAsksForTelemetryTests.test_only_telemetry_and_review_runs_skills_mention_it`

### Review Cycles
1

### Decisions
- Planning: Batch constraint (telemetry, FR71-FR90): Python standard library only; Docker only to run the local Langfuse; no long-running harness process. Tests use a fake local Langfuse (a loopback stdlib HTTP server started by the test) and point `HOME` at a temporary directory, so they never read or write the owner's real `~/.config/harness/telemetry/` or reach a real Langfuse. Nothing in this milestone touches /Users/ryankenny/Tools/AgenticCodingHarness or any project under ~/Projects (owner rule: harness changes reach FootballGame only when the owner updates that copy). The loop's deny-list and the existing guard hooks' decisions are unchanged.
- Implementation: the milestones since the last review are counted by the nudge script itself, in the per-user `state.json` (`nudge_done`, `nudge_day`), not by reading status-change events back from Langfuse as the outcome's dependency note suggests. Langfuse may be stopped when a milestone closes, and events may still be waiting in the outbox. While telemetry is off nothing is counted (FR80).
- Implementation: "last review" is `last_review`, which every review sets, including one narrowed to a project or dates. With no review yet, the 7 days run from the first recorded milestone.
- Implementation: `skills/implement/SKILL.md` does not name the review command; the script's line does. The guard `ReviewRunsStaysOutOfTheLoop` (M36-AC5) forbids the name there.
- Implementation: AC5 "unchanged": M34 edited one earlier test, `test-implement-loop.py`, to give it a temporary HOME. So its original version was also run, unedited, against this code; it passes.

### Follow-ups
- The unattended loop: a step's closing message goes to the loop's log, not to the phone notification, so a line printed there can go unseen and still uses up that day's nudge. FR85 asks only for the closing message.
- The count starts with the first milestone closed by this version with telemetry on. Milestones that became DONE earlier are only in Langfuse and are not counted.
- If the DONE step is repeated for an old milestone after a review, that milestone counts once more.
