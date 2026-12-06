# Proposal: archived milestones leave a heading, not their Outcome (from Fives, 5 Dec 2026)

Owner decision, 5 Dec 2026, while roasting Fives' FR244: "Trim, and fix the harness too".

## Observation

Fives' `.harness/milestones.md` was 3,929 lines / 477 KB against the ~400-line
archive threshold, although archiving had run correctly: 300 settled milestones
were already moved to `.harness/archive/M<n>.md`. The bulk is the stub that
`skills/implement/references/milestones-template.md` §"Archiving settled
milestones" tells the archiver to leave behind: heading, Status, the full
`### Outcome` text and a `Detail:` pointer. Fives' Outcome paragraphs run
~1 KB each (release and testing decisions repeated per milestone), so the stubs
alone are ~350 KB and every session that reads the file pays for them.

Nothing machine-reads the stub's Outcome: `scripts/check-state.py`
`markdown_statuses()` needs only `## M<id> — ...` and `Status:`. The Outcome
is already in the archive file verbatim.

## Proposed harness change

1. Template: the archived stub is heading + `Status:` + `Detail:` only.
   The Outcome stays in the archive file (it already does).
2. Optionally, beyond a second threshold, roll archived stubs into a one-line
   index (`- M12 — DONE — archive/M12.md`) and teach `check-state.py` to read
   statuses from that index, so the file stays bounded as milestone count grows
   (the stub-only form still grows ~4 lines per milestone: ~1,200 lines at 300).
3. A migration note for existing projects: trim stubs only after a scripted
   word-for-word check that each archive file holds the removed text.

Fives applies (1) locally under its FR244; this repo is unchanged by that.
