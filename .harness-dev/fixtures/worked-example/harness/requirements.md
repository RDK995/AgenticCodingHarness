# Requirements

## Goal

A small command-line tool, `wordcount.py`, that reads one text file and prints how many words it contains.

## Functional Requirements

- [FR1] The tool is run as `python3 wordcount.py <file>` and takes exactly one positional argument: the path to the file. It accepts no options or flags.
- [FR2] A word is any maximal run of characters that are not whitespace. The tool counts the words in the file and prints that count as a decimal integer followed by a single newline to standard output, and nothing else. It exits with status 0.
- [FR3] Files that are not valid UTF-8 text (e.g. binary files, or files with invalid byte sequences) are still counted: invalid bytes are skipped over rather than causing an error.
- [FR4] If the file does not exist or cannot be read (including when the path is a directory or permission is denied), the tool prints exactly one error line naming the file to standard error, prints nothing to standard output, shows no traceback, and exits with status 1.
- [FR5] If the tool is run with no arguments or with more than one argument, it prints exactly one usage line (e.g. `usage: python3 wordcount.py <file>`) to standard error, prints nothing to standard output, shows no traceback, and exits with status 1.

## Acceptance Criteria

- [AC1] For a file containing `hello world\n`, stdout is exactly `2\n`, stderr is empty, and the exit status is 0. (FR1, FR2)
- [AC2] For an empty file, stdout is exactly `0\n` and the exit status is 0. (FR2)
- [AC3] For a file containing only whitespace (spaces, tabs, newlines), stdout is exactly `0\n`. (FR2)
- [AC4] For a file containing `  one\ttwo\n\nthree  ` (mixed and repeated whitespace, no trailing newline), stdout is exactly `3\n`. (FR2)
- [AC5] Punctuation does not split words: `don't stop, — now` counts as 4. (FR2)
- [AC6] For a file containing invalid UTF-8 bytes between ASCII words (e.g. `b"alpha \xff\xfe beta"`), the tool exits 0, prints a single integer and newline to stdout, with no traceback; the words `alpha` and `beta` are counted. (FR3)
- [AC7] For a path that does not exist, stderr is a single line containing the path, stdout is empty, there is no traceback, and the exit status is 1. (FR4)
- [AC8] For a path that is a directory, stderr is a single line containing the path, stdout is empty, there is no traceback, and the exit status is 1. (FR4)
- [AC9] Run with no arguments, and run with two arguments, the tool prints a single usage line to stderr, nothing to stdout, no traceback, and exits 1. (FR5)
- [AC10] `python3 -m unittest` run from the project root discovers and passes tests covering AC1–AC9. (all FRs)

## Constraints

- Python 3, standard library only; no third-party packages.
- Single script named `wordcount.py` at the project root.
- Tests use `unittest` and are run with `python3 -m unittest` from the project root.
- No network access.

## Non-Goals

- More than one file per run.
- Reading from standard input.
- Counting lines, characters or bytes.
- Any command-line options or flags.
- A screen or graphical interface (so no design step).
- An architecture step or an MVP cut (project is too small; owner chose to skip both).

## Edge Cases

- Empty file → `0`.
- File of only whitespace → `0`.
- Repeated / mixed whitespace (spaces, tabs, newlines) between words.
- No trailing newline at end of file.
- Punctuation attached to words, apostrophes, standalone dashes — each whitespace-delimited token is one word.
- Invalid UTF-8 / binary content — counted anyway, garbled bytes skipped.
- Path is a directory, missing, or permission-denied — error line, exit 1.
- Wrong number of arguments — usage line, exit 1.

## Decisions / Clarifications

- Word definition: any run of non-whitespace characters (owner, 2027-01-01).
- Exactly one file; more than one file, stdin, line/character counting and options are out of scope (owner).
- Output is only the number plus a newline; empty file prints `0` (owner).
- Non-text / badly-encoded files: count anyway, skipping garbled parts (owner).
- Missing or unreadable file: one error line naming the file on stderr, exit status 1, no traceback (owner).
- Language Python 3, standard library only; tests with `unittest` via `python3 -m unittest` (owner).
- No screen → no design step; no architecture step or MVP cut (owner).
- Owner confirmed the full interpreted requirements as written (2027-01-01).
- Wrong argument count → one usage line on stderr, exit 1, no traceback (proposed by Claude, confirmed by owner 2027-01-01).

## Open Questions

None
