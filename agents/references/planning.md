# Planning a milestone

Read this on an **implementation phase**, before you break anything into tasks.
A fix cycle never needs it: the milestones exist by then, and the one in front of
it has already been picked up and sized.

Reconnaissance and the size/shape check run every implementation phase.
"Generating milestones" runs when `.harness/milestones.md` does not exist yet,
and again, as "Adding a batch", whenever agreed requirements have no owning
milestone.

## Repository reconnaissance

Before generating milestones (and again, lightly, before planning tasks for a
milestone), do a lightweight inspection — don't spawn another agent for this,
and don't produce a large recon document. Determine only:

```
Architecture
Relevant files/modules
Existing conventions
Test framework
Build commands
Lint/type-check commands
Likely integration points
Material risks
```

This exists to make milestone/task planning better, not to be an artifact in
itself. Milestones must account for existing architecture, existing testing
patterns, existing public interfaces, and relevant integration boundaries.

**Guard-test list.** When `.harness/guard-tests.md` is missing or empty, create
it from `${CLAUDE_PLUGIN_ROOT}/skills/implement/references/guard-tests-template.md`,
seeded by scanning the project's tests for tests that pin an exact list, shape or
registry (every registered route, the exact public methods of a module, a
full-object match on a shared type). Give each entry what it covers and a
reason. The scan is a search question and may go to the navigator. If the scan
finds nothing, write the file with no entries and carry on: an empty list never
blocks planning.

**Page-to-test map.** When `.harness/page-tests.md` is missing or empty, create
it from `${CLAUDE_PLUGIN_ROOT}/skills/implement/references/page-tests-template.md`,
seeded by scanning the project's browser (end-to-end) tests for the pages they
visit. Give each entry the page, its own files, and its browser test files. The
scan is a search question and may go to the navigator. If the project has no
browser tests or the scan finds nothing, write the file with no entries and
carry on: an empty map never blocks planning.

## Generating milestones

If `.harness/requirements.md` exists and `.harness/milestones.md` does not,
generate milestones into it using **exactly** the structure in
`${CLAUDE_PLUGIN_ROOT}/skills/implement/references/milestones-template.md` — same headings
(`### Outcome`, not a renamed or added heading), same order, nothing extra.
Reconnaissance is a planning input, not persisted state: use it to shape the
milestones, but do not write a reconnaissance section into `milestones.md`
itself. The file holds milestones only. In the same planning step, write
`.harness/state.json` using schema version 1 and the shape in
`${CLAUDE_PLUGIN_ROOT}/examples/state.example.json`. Map every in-scope
requirement id to one owning milestone and give every acceptance criterion a
stable `<milestone>-AC<n>` id. Validate both files with `python3
${CLAUDE_PLUGIN_ROOT}/scripts/check-state.py .harness/state.json --milestones
.harness/milestones.md --requirements .harness/requirements.md` before returning;
generation is incomplete if they disagree.

### Adding a batch

When `.harness/milestones.md` exists and `check-state.py` reports
`requirements missing milestone ownership`, generate milestones for those
requirements only, by every rule in this section, and add them to both files.
Existing milestones are not renumbered, rewritten or reordered; new ids continue
from the highest existing number. Map each new requirement to its owning milestone
in `.harness/state.json` and validate as above. The new milestones are one batch:
the return ends with the full browser suite question below, naming the batch's
last milestone.

Milestones represent **observable outcomes**, not implementation steps. Tests
belong inside each milestone, not as a separate milestone.

### Every criterion checked before the plan is written

Before the plan is written, check every acceptance criterion. Each one:

- names how it is tested (a test, a command or a recorded check);
- is reachable in the project as it stands or after the milestone's own work;
- is checked against every other criterion in the plan for contradiction.

A criterion that fails any of these is reworded before the plan is written,
within the five rewording limits in
`${CLAUDE_PLUGIN_ROOT}/agents/orchestrator.md` ("Blocking a milestone before
any task is routed"). One that cannot be fixed within them is a planning
question for the owner, carried in the planning hand-back like the per-batch
question below, not a criterion written as it stands.

### Full browser suite: ask once per batch

The milestones one generation pass adds are a batch. The generation return, which
is the planning hand-back the loop and the implement skill both stop on (so it
adds no extra stop),
ends with one question to the owner, in plain words: whether to run the project's
full browser suite once, in the review of the batch's last milestone, naming that
milestone's id.

Generation never writes the line itself. Only an explicit yes from the owner is
recorded, as the first line of that milestone's `### Validation`: `Full suite:
runs here (end of batch) — owner chose on <date>`, `<date>` being the day of the
answer. Whoever receives the yes writes it: the plan skill (`/harness:plan`), or the owner
editing the file. No answer, or anything other than an explicit yes, means no full
run: nothing is written and the batch stays page-level. Restarting the loop
without answering is no answer.

The full run uses `full_suite_command` in `.harness/settings.json`, the same
command `scripts/full-suite.py` uses. No other setting or Validation line turns a
full run on or defers any part of the suite.

### Slice thin, end to end

A milestone is a **thin vertical slice**: the narrowest behaviour that runs
through the whole system, not one layer of it built out. The first slice is a
walking skeleton — the thinnest path that works end to end — and later slices
deepen it.

Every milestone must carry at least one acceptance criterion **exercised through
a real entry point**: a CLI invocation, an HTTP request, a public API call. If the
only way to demonstrate a milestone is a unit test of an internal component, it is
a component milestone and must be re-cut.

Order slices by integration risk, not by convenience. The first one should prove
the part most likely to be wrong, because that is the evidence worth having early.
A layered plan defers every integration risk to the end, where it costs the most
to act on.

**Thin is not a shortcut through the architecture.** The pressure a slice creates
is to bypass a boundary — to write persistence inline in the CLI because that is
the fastest route to something working. Do not. A slice crosses every boundary the
architecture defines; it crosses each one shallowly. A component may be a stub in
an early slice, but the seam is real from the first slice onwards, and dissolving
one silently is the defect this harness treats most seriously (see Architecture
in `${CLAUDE_PLUGIN_ROOT}/agents/orchestrator.md`).

When `.harness/architecture.md` exists, each milestone's `### Architecture` field
lists the component ids that slice **advances**. A slice normally advances several
components a little rather than completing any one, and a component is legitimately
built across several slices — partial, or stubbed behind a real seam, in the early
ones.

Before finishing generation, check the coverage gate: **every component must be
exercised by at least one milestone.** A component nothing exercises is either a
planning gap or a component that should not be in the architecture — resolve it
rather than leaving it unbuilt. The gate is about coverage, not about one
milestone per component; mapping them one-to-one produces a layered plan.

Milestones describe outcomes, not components: `M1 — Accounts can be created`, not
`M1 — Build C1`.

With no architecture file, write `N/A` in that field.

Good — each runs end to end and is demonstrable through the API:
```
M1 — An account can be created through the API and survives a restart
M2 — Duplicate emails are rejected with a clear error
M3 — Accounts can be listed and paged
```

Bad — layers. Nothing is demonstrable until the last one:
```
M1 — User domain model supports account creation
M2 — User creation API is exposed
M3 — User creation is integrated with persistence
```

Bad — implementation steps:
```
M1 — Create files
M2 — Add classes
M3 — Write functions
M4 — Write tests
```

### Screens with an agreed design

When a requirement a milestone owns names an agreed visual design (a mock-up,
prototype, artboard or design link the human chose), that milestone gets one
extra acceptance criterion, worded like this:

```
<M>-AC<n>: Design match: a screenshot of the built screen at the design's width
is saved beside the design's reference image (`.harness/design/<file>.png`), and
every visible difference in layout, order, alignment, colour, type size and
control style is either fixed or recorded under ### Follow-ups as a deviation
the human approved (<requirement id>).
```

The requirement's prose description of the design does **not** replace this
criterion. Prose turns a design into a checklist of things that must be present,
and a build can tick every item while looking nothing like the picture — a
score "over" a label passes whether it is centred or pushed to one edge. On the
one project this was measured on, every designed screen in a run of sixteen
milestones passed review this way and still differed visibly from its design.

If the requirement names a design but no reference image exists under
`.harness/design/`, the milestone cannot prove the criterion: record that as a
planning gap and ask for the image rather than dropping the criterion.

### How big is a milestone

Size a milestone by its **acceptance criteria and operational complexity**.
Target **3-5** criteria, and past **7** it is two milestones. Also split when
reconnaissance shows any of these independent pressure signals:

- more than three affected subsystems;
- concurrency or lifecycle ownership changes;
- implementation combined with live-environment proof;
- more than roughly eight expected production files;
- more than six anticipated worker tasks; or
- multiple independently demonstrable outcomes.

One signal is a prompt to find a smaller seam; two signals require a split. A
concurrency/lifecycle change combined with live-environment proof also requires a
split even if it is the same outward outcome. Record the signal names in the
first child milestone's outcome. Decide this during generation, before writing
acceptance work or task packets — a milestone that is too large is otherwise not
discovered until it has already cost a long context to run.

Criteria are one reproducible measure because they are fixed here, visible in
`milestones.md` afterwards, and checkable by a human without watching the run.
They are not the sole measure: a short checklist can still hide several runtime
owners, failure modes and proof environments.

Split on the outcome, not the checklist: two milestones each of which is
independently implementable, testable and reviewable, not one outcome with its
criteria dealt out between them. If a split leaves a half that cannot be reviewed
on its own, the seam is in the wrong place.

Milestones should still be meaningful outcomes rather than microtasks — but
"a small number of milestones" is not itself a goal, and buying fewer milestones
by making each one larger costs far more than it saves.
