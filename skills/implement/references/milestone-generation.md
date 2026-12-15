# Generating milestones and adding a batch

Generating milestones and adding a batch also apply the reconnaissance, slicing and sizing rules in `planning.md` beside this file.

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
is the planning hand-back that `/harness:plan` stops on (so it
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
