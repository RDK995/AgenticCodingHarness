# M50 live run: the README quick start on a tiny new project

- Date: 2027-01-01
- `claude --version`: 2.1.358 (Claude Code)
- Checkout HEAD: 313a99f22f1c7e190f61ba3c7f2ab5704215a013 (plugin loaded with `--plugin-dir` from this checkout)
- Scratch project: `/private/tmp/m50-live/project` (new folder, `git init`, local identity `Example Owner` / `owner@example.com`, one first commit holding only `.gitignore` with `__pycache__/`); raw files: `/private/tmp/m50-live/transcripts/`
- Overall result: the run reached every milestone `DONE` (2 of 2) and `check-state.py --all-done` passes on the saved copy. One harness fault found (below). One literal `@` remains in the saved folder (a Python decorator, see the grep).

Each session was started from the project root as (resumed turns added `--resume <session id>`):

~~~
claude -p "<prompt>" --plugin-dir /Users/ryankenny/Tools/harness-in-dev --output-format stream-json --verbose --allowedTools "Agent,Task,Skill,Read,Write,Edit,Bash,Grep,Glob" >> ../transcripts/<nn>-<step>.jsonl < /dev/null
~~~

No `--model` was passed. Each session's init event lists plugin `harness` at `/Users/ryankenny/Tools/harness-in-dev` (`harness@inline`). Models seen: claude-opus-5-5 (top-level sessions and most agents) and claude-sonnet-5-5 (reviewers). Telemetry: no telemetry or Langfuse setting found in `~/.claude/settings.json` or `settings.local.json`, and no OTEL/Langfuse environment variable set; I did not change any. (Whether the harness's own hooks sent the run to a local Langfuse was not observed.)

## Sessions

| # | Step | Session id | Turns (prompts) | Result | permission_denials |
|---|------|------------|-----------------|--------|--------------------|
| 01 | `/harness:roast-requirements a small command-line tool that counts the words in a text file` | a91dbbfe-f6ec-4d88-bd3c-dbeb1f6405c3 | 3 (2 resumed) | ok, requirements agreed | `[]` |
| 02 | `/harness:plan` | 4f665e9a-5483-4674-b010-304d72098541 | 2 (1 resumed) | ok, 2-milestone plan | `[]` |
| 03 | `/harness:implement` (M1) | 4d9ebfcd-9885-4ab8-a517-16d5f7fad2d6 | 1 | M1 DONE | `[]` |
| 04 | `/harness:implement` (M2) | 2c19bfd9-6562-4ebf-bbcc-bdb3c25f131c | 1 | M2 DONE | `[]` |
| 05 | `/harness:implement` (final check) | 98e1affc-03c3-4dd6-a8ad-c1bc2b3f11aa | 2 (1 resumed) | all DONE after a one-line state fix | `[]` |

Final project branch `m2-bad-input`; log saved in `git-log.txt` (9 commits, last `640a597`).

## Repeats

None. No step failed; nothing was run twice.

## Questions answered under step 4

1. Roasting (session 01) asked four questions as text (the pop-up tool was not available in print mode). Answered with the prepared answers word for word where they fit; for "what if the file is not clean text" no prepared answer fits, so the session's recommended choice was given ("count it anyway and skip over the garbled parts"). Full text in `sessions/01-roast.txt`.
2. Roasting showed the written requirements, with one rule of its own added (no file or more than one file: one usage line to standard error, exit 1). Not in conflict with the prepared answers; answered "Yes, I agree these requirements."
3. Plan (session 02) asked about the full browser suite: answered "No".
4. Final implement (session 05) stopped because `current_milestone` was still `M2`; it offered a one-line fix. Answered "Yes, go ahead." (the prepared approval). The session made the fix and committed it (`640a597`). I edited nothing in the scratch project.
- The plan came out as two milestones, not one. The plan said ten checks were too many for one milestone; accepted as planned (prepared answer was "one milestone if the plan allows it").

## Faults found in the harness

- After the last milestone is `DONE`, `/harness:implement` leaves `current_milestone` set to that milestone in `state.json`, so `check-state.py --all-done` fails with `ERROR: all-DONE check requires current_milestone to be null` until the pointer is cleared by hand. A newcomer would meet an unexplained stop at the end of the quick start. The harness was not changed; for Follow-ups.
- Minor: the sessions said the pop-up question tool was unavailable (print mode), so they asked as text; this is a property of the run method, not a fault.

## Saved files and private details

Saved in `.harness-dev/fixtures/worked-example/`: `sessions/01-roast.txt` .. `05-implement.txt`, `harness/` (whole final `.harness/`), `git-log.txt`, `prepared-answers.md`, `README.md`. Replacement script: `/private/tmp/m50-live/sanitize.py` (outside the checkout).

Grep of the saved folder for `/Users|ryankenny|RyansMac|/tmp/|/var/folders|@|sk-` and a UUID pattern, run from the saved folder:

~~~
harness/tasks/M2-T1.md:18:- M2-AC4: ... e.g. `@unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "running as root: ...")` ...
~~~

That single hit is the `@` of a Python decorator inside a task packet the session wrote, not an email. I did not edit it because the saved copies may only change by the step 7 replacements. Nothing else matched (no home path, user name, host name, temporary path, UUID or `sk-`). The fixed placeholders appear as `<PROJECT>`, `<HARNESS>`, `<TMP>/...`, `<HOME>` as applicable.

## Step 8 check

~~~
$ python3 scripts/check-state.py .harness-dev/fixtures/worked-example/harness/state.json --milestones .harness-dev/fixtures/worked-example/harness/milestones.md --requirements .harness-dev/fixtures/worked-example/harness/requirements.md --all-done
OK: 2 milestone(s), state schema v1
exit 0
~~~

## This checkout

`git status --porcelain` after the run equals the saved "before" file (`/private/tmp/m50-checkout-status-before.txt`) apart from the files this task saves: `.harness-dev/fixtures/worked-example/` and (this file) `.harness/evidence/M50-live.md`. No commit, push, merge or stash was made; `~/.claude/` was not touched.
