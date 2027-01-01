# Rough idea and owner answers

The owner's part was played with answers written beforehand. They are about this example project only.

## Rough idea (typed after the command)

a small command-line tool that counts the words in a text file

## Prepared answers

- Language: Python 3, standard library only. Tests use `unittest`, run with `python3 -m unittest`.
- How it is run: `python3 wordcount.py <file>`. It prints the number of words and a newline, nothing else.
- A word is any run of characters that are not whitespace.
- An empty file prints `0`.
- A missing or unreadable file prints one error line naming the file to standard error and exits with status 1, with no traceback.
- Out of scope: more than one file, reading standard input, counting lines or characters, any options.
- There is no screen, so no design step. It is a new project but too small for an architecture step or an MVP cut: skip both.
- When shown the written requirements: "Yes, I agree these requirements." if they match these answers; otherwise name the difference and ask for it to be fixed.
- Plan: one milestone if the plan allows it; do not split into features. Full browser suite question: "No" (there are no browser tests).
- Any approval to go ahead with the plan: "Yes, go ahead."

## Questions answered during the run that the prepared answers did not cover word for word

1. Roasting asked four questions in text (the pop-up was not available in a print-mode session). The answer typed was built from the prepared answers (word, one file, number only, the error rule, language, no design/architecture/MVP) plus, for the one question no prepared answer covered (what to do with a file that is not clean text), the session's recommended choice: "count it anyway and skip over the garbled parts". The full text is in `sessions/01-roast.txt`, prompt 2.
2. Roasting showed the written requirements, which added one rule of its own (no file or more than one file: one usage line to standard error, exit 1). This did not contradict the prepared answers; answered "Yes, I agree these requirements."
3. The plan came out as two milestones, not one (ten checks, more than one milestone holds). It was accepted as planned. The browser suite question was answered "No".
4. The last implement run refused `--all-done` because the harness left `current_milestone` set to the last milestone after it was DONE, and offered to clear it. Answered "Yes, go ahead." (the prepared approval), and the session made that one-line change itself and committed it.
