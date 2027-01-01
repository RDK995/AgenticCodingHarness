# A worked example

This page shows the quick start in the [README](../../README.md) run for real on a tiny new project: a command-line word counter. It goes from a rough idea to every milestone `DONE`. The sessions loaded the harness plugin from this checkout.

Read it to see what each step asks you, what it answers, and where it stops.

What to know before you read:

- The output is shortened. A line that is exactly `[...]` means one or more lines were left out there. Every other line is copied exactly from the saved run. Each block names the saved file it comes from.
- The owner's answers were written beforehand for this example and given to the sessions. They were built into replies, not typed live. They are in [`prepared-answers.md`][f1].
- Each step ran as its own session, started by a script rather than by a person at a keyboard. The pop-up question tool was not available, so the questions came as plain text.
- Paths, names and ids in the saved run are replaced by placeholders: `<PROJECT>` (the scratch project folder), `<HARNESS>` (this checkout), `<HOME>` (other paths under the home folder), `<TMP>` (other temporary paths), `<USER>` (user name), `<HOST>` (host name), `<EMAIL>` (email address), `<SESSION-ID>` (session or agent id) and `<TOKEN>` (access token or API key).
- The run was made on 2027-01-01.

## The commands

These are the commands of the quick start, with the rough idea filled in. The first implement run builds the first milestone and the second builds the next. The last run finds nothing left to build and checks that everything is done.

```
/harness:roast-requirements a small command-line tool that counts the words in a text file
/clear
/harness:plan
/clear
/harness:implement
/clear
/harness:implement
/clear
/harness:implement
```

## Step 1: roast the idea

The harness asks questions until it is clear what to build. Here it asked four, with a suggested answer first in each.

From [`sessions/01-roast.txt`][f2]:

```text
PROMPT 1:
/harness:roast-requirements a small command-line tool that counts the words in a text file
[...]
**1. What counts as a word?**
Text contains things like "don't", "hello," and a lone dash "—". The tool needs one rule for what counts.
- **(Recommended)** Anything between spaces or line breaks is one word. That's the rule the standard word counter on your computer uses, so "don't", "hello," and "—" each count as 1. It's simple and predictable.
[...]
**4. What if the file isn't really text (like a photo, or a file with garbled characters)?**
- **(Recommended)** Count it anyway and skip over the garbled parts. It never refuses to run, but you get a meaningless number for a photo.
- Stop and show an error saying the file isn't readable text. This is stricter and safer, but it may reject files that are only slightly broken.
[...]
You can reply with something like "1a 2a 3a 4a", or tell me in your own words. Once you answer, I'll show you the full requirements to check before I mark them agreed.
```

The answer was built from the prepared answers. For the one question they did not cover (a file that is not clean text), it took the session's recommended choice.

From [`sessions/01-roast.txt`][f3]:

```text
PROMPT 2:
1. A word is any run of characters that are not whitespace. 2. Exactly one file; out of scope: more than one file, reading standard input, counting lines or characters, any options. 3. Just the number: `python3 wordcount.py <file>` prints the number of words and a newline, nothing else. An empty file prints `0`. 4. Recommended answer: count it anyway and skip over the garbled parts. Also: language is Python 3, standard library only; tests use `unittest`, run with `python3 -m unittest`. A missing or unreadable file prints one error line naming the file to standard error and exits with status 1, with no traceback. There is no screen, so no design step. It is a new project but too small for an architecture step or an MVP cut: skip both.
```

The harness then wrote the requirements out for the owner to check. It added one rule of its own and marked it.

From [`sessions/01-roast.txt`][f4]:

```text
- You run `python3 wordcount.py <file>` with exactly one file and no options.
- A word is anything between whitespace (spaces, tabs, line breaks).
- It prints only the number and a line break, then exits with 0. An empty file prints `0`.
- Files that aren't clean text still get counted, and the garbled parts are skipped.
- If the file is missing or can't be read (including when it's a folder or access is denied), it prints one error line naming the file to the error output, prints nothing else, shows no crash report, and exits with 1.
- **My rule:** if you give it no file or more than one, it prints one line showing how to use it to the error output, shows no crash report, and exits with 1.
[...]
**Is this right?**
- **(Recommended)** Yes, agreed as written, including my rule for no file or too many files. I'll mark the requirements finished, and you can move on to planning.
- Agreed, but change the "how to use it" case to exit with 2 instead of 1. Many command-line tools use 2 for "you typed the command wrong". This is a one-line change.
- Something else needs changing. Tell me what, and I'll update it and show you again.
```

The prepared answer was "Yes, I agree these requirements." The rule the harness added did not contradict the prepared answers.

From [`sessions/01-roast.txt`][f5]:

```text
PROMPT 3:
Yes, I agree these requirements.

ASSISTANT:
The requirements for the word-counting tool are agreed and saved in `.harness/requirements.md`, with no open questions left. I've noted in that file that you confirmed it all as written, including the rule for when no file or too many files are given. I haven't committed the file.
```

The saved file, at the start:

From [`harness/requirements.md`][f6]:

```text
A small command-line tool, `wordcount.py`, that reads one text file and prints how many words it contains.
[...]
- [FR1] The tool is run as `python3 wordcount.py <file>` and takes exactly one positional argument: the path to the file. It accepts no options or flags.
- [FR2] A word is any maximal run of characters that are not whitespace. The tool counts the words in the file and prints that count as a decimal integer followed by a single newline to standard output, and nothing else. It exits with status 0.
```

Then `/clear`, so the next step starts with a fresh context.

## Step 2: plan

The harness turns the agreed requirements into milestones. It made two, not one. It says why: the small script is one piece of work, but ten checks are too many for one milestone.

From [`sessions/02-plan.txt`][f7]:

```text
I've planned your word-count tool as two milestones. Nothing is built yet, and nothing is committed.

**The plan:**
- **M1: count the words in a text file from the command line.** This covers the basic command and what counts as a word. It has five checks: normal text, an empty file, a file of only spaces, messy spacing, and punctuation.
- **M2: fail cleanly on bad input.** This covers files with garbled characters, a file that doesn't exist, a folder given instead of a file, a file you're not allowed to read, and running the tool with the wrong number of inputs. Its last check is that `python3 -m unittest` passes every test.

It's one piece of work because it's all one small script. It's split in two only because ten checks is too many for one milestone.
[...]
**One question before you build.** I couldn't open the pop-up question tool in this session, so I'm asking here.

The harness can run a full browser test pass once at the end of M2, as a final safety net. Your tool has no screen and no browser tests, so that run would have nothing to check and would only add time.

- **No, skip it (Recommended).** Nothing changes.
- **Yes, run it once at the end of M2.** I'll add that to the plan.
[...]
PROMPT 2:
No
```

The plan is saved in `.harness/milestones.md`. Both milestones ended as `DONE`:

From [`harness/milestones.md`][f8]:

```text
## M1 — A text file's words are counted from the command line

Status: DONE
[...]
## M2 — Bad input and bad invocations fail cleanly, and the whole suite proves every requirement

Status: DONE
```

Then `/clear` again.

## Step 3: implement, first milestone

Each implement run finishes one milestone. The harness splits the milestone into tasks, a worker does each task with the test written first, a verifier runs the tests, and a fresh reviewer checks the result. Here M1 had one task. Its task file names the model tier chosen for it:

From [`harness/tasks/M1-T1.md`][f9]:

```text
Tier: Cheap (haiku) — reason_code: BOUNDED_LOW_RISK — a single small stdlib script with stated inputs and exact outputs, settled by subprocess tests.
```

The verifier's record of the check:

From [`harness/evidence/M1-T1-verifier.log`][f10]:

```text
command: python3 -m unittest -v test_wordcount
test_ac1_hello_world (test_wordcount.WordCountTests.test_ac1_hello_world) ... ok
[...]
Ran 5 tests in 0.128s

OK
exit status: 0
```

And the session's closing message after the review:

From [`sessions/03-implement.txt`][f11]:

```text
PROMPT 1:
/harness:implement
[...]
Milestone 1 is finished. `python3 wordcount.py <file>` now prints how many words are in a file, and all five of its checks passed an independent review on the first try.

- **What was built:** `wordcount.py` counts anything separated by spaces, tabs or newlines as a word. `test_wordcount.py` has one test per check, and each test runs the real command.
- **Review:** the reviewer passed all five checks with no problems found. The review finished very fast, so I ran the tests again myself before recording the pass: 5 tests, all OK. It took one round, and no fixes were needed.
[...]
Next, type `/clear` and run `/harness:implement` again to start Milestone 2.
```

## Step 4: implement, second milestone

After `/clear`, the second run started M2. Its tests were written first and failed for the expected reason before any code was changed:

From [`harness/evidence/M2-T1-red.log`][f12]:

```text
test_ac5_utf8_em_dash (test_wordcount.WordCountTests.test_ac5_utf8_em_dash) ... ok
test_ac6_invalid_utf8 (test_wordcount.WordCountTests.test_ac6_invalid_utf8) ... FAIL
test_ac7_missing_file (test_wordcount.WordCountTests.test_ac7_missing_file) ... FAIL
test_ac8_directory (test_wordcount.WordCountTests.test_ac8_directory) ... FAIL
test_ac9_no_arguments (test_wordcount.WordCountTests.test_ac9_no_arguments) ... FAIL
test_ac9_two_arguments (test_wordcount.WordCountTests.test_ac9_two_arguments) ... FAIL
test_fr4_permission_denied (test_wordcount.WordCountTests.test_fr4_permission_denied) ... FAIL
```

After the change, the verifier ran the whole suite:

From [`harness/evidence/M2-T1-verifier.log`][f13]:

```text
test_fr4_permission_denied (test_wordcount.WordCountTests.test_fr4_permission_denied) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.282s

OK
exit status: 0
```

The reviewer then passed the milestone, and the session said so:

From [`sessions/04-implement.txt`][f14]:

```text
M2 is done. The word counter now handles bad input cleanly, and an independent review passed it.
[...]
**Checks**
- The reviewer ran the full test suite itself: 11 tests, all passing.
- All six goals for this milestone passed, with no problems found.
[...]
Both milestones in the plan are now done. Run `/clear`, then `/harness:implement` once more. It should find nothing left and run the final check that everything required is finished.
```

## Step 5: the last implement run

This run found no milestone left to build, so it ran the final check that everything is done. The check refused. This is a fault in the harness. It is noted as a follow-up and is not fixed by this page.

After the last milestone reached `DONE`, the plan's current-milestone marker was still set to that milestone. The final check wants it cleared. The session would not edit the plan's record by hand and asked first.

From [`sessions/05-implement.txt`][f15]:

```text
PROMPT 1:
/harness:implement
[...]
**Why the final check refused**
The project's record still lists M2 as the stage being worked on, even though M2 is marked done. The check wants that entry cleared before it will say everything is finished. The step that closed M2 should have cleared it and didn't. That looks like a fault in the harness, not in your code.

I didn't fix it by hand. The rules say nothing may be written to the project's record after a stage is closed, and the check tells me to stop rather than guess. The fix would be a one-line change in `.harness/state.json` (set `current_milestone` to `null`) plus a small commit. Tell me if you want me to make it.
```

The prepared approval, "Yes, go ahead.", was given to this question. It was not an approval of a plan. The session then made the one-line change itself and committed it.

From [`sessions/05-implement.txt`][f16]:

```text
PROMPT 2:
Yes, go ahead.
[...]
- **The fix:** the record now says no stage is being worked on. It's a one-line change in `.harness/state.json`, where `current_milestone` went from `"M2"` to `null`.
- **Checks:** the normal check passes, and so does the final one that confirms everything is done. Every requirement belongs to a stage, both stages are done, all their checks passed, and no problems are left open.
- **Where it is:** commit `640a597` on branch `m2-bad-input`. Nothing else in the project changed. The branch is not pushed or merged, so that's yours to do when you're ready.
```

If you run the quick start on your own project, you may see the same refusal on the last run.

## The result

The final git log of the project. Each milestone has its own branch. Nothing was pushed or merged.

From [`git-log.txt`][f17]:

```text
* 640a597  (HEAD -> m2-bad-input) Harness: clear current_milestone after all milestones DONE
* dee9d8f  M2 DONE: bad input and bad invocations fail cleanly, and the whole suite proves every requirement
* af9964d  M2: implementation phase complete
* ac518c0  M2 T1: skip invalid UTF-8, fail cleanly on unreadable paths and wrong argument count
* 7385b13  (m1-word-count) M1 DONE: a text file's words are counted from the command line
* 67655a7  M1: implementation phase complete
* e52d49b  M1 T1: count whitespace-delimited words from the command line
* f3a9572  harness: baseline for M1
* 1ab6ea9  (main) Add gitignore
```

The saved run is in [`.harness-dev/fixtures/worked-example/`][f18]:

- `sessions/`: the five sessions, one file each.
- `harness/`: the project's final `.harness/` folder.
- `git-log.txt`: the log above, in full.
- `prepared-answers.md`: the rough idea and the prepared answers.
- `README.md`: how the run was made and the list of placeholders.

[f1]: ../../.harness-dev/fixtures/worked-example/prepared-answers.md
[f2]: ../../.harness-dev/fixtures/worked-example/sessions/01-roast.txt
[f3]: ../../.harness-dev/fixtures/worked-example/sessions/01-roast.txt
[f4]: ../../.harness-dev/fixtures/worked-example/sessions/01-roast.txt
[f5]: ../../.harness-dev/fixtures/worked-example/sessions/01-roast.txt
[f6]: ../../.harness-dev/fixtures/worked-example/harness/requirements.md
[f7]: ../../.harness-dev/fixtures/worked-example/sessions/02-plan.txt
[f8]: ../../.harness-dev/fixtures/worked-example/harness/milestones.md
[f9]: ../../.harness-dev/fixtures/worked-example/harness/tasks/M1-T1.md
[f10]: ../../.harness-dev/fixtures/worked-example/harness/evidence/M1-T1-verifier.log
[f11]: ../../.harness-dev/fixtures/worked-example/sessions/03-implement.txt
[f12]: ../../.harness-dev/fixtures/worked-example/harness/evidence/M2-T1-red.log
[f13]: ../../.harness-dev/fixtures/worked-example/harness/evidence/M2-T1-verifier.log
[f14]: ../../.harness-dev/fixtures/worked-example/sessions/04-implement.txt
[f15]: ../../.harness-dev/fixtures/worked-example/sessions/05-implement.txt
[f16]: ../../.harness-dev/fixtures/worked-example/sessions/05-implement.txt
[f17]: ../../.harness-dev/fixtures/worked-example/git-log.txt
[f18]: ../../.harness-dev/fixtures/worked-example/
