# Requirements

## Goal

Add a `/harness:design` skill that takes a project's current visual theme and
designs three UI options for a screen or change, lets the owner choose, and records
the chosen option in `.harness/requirements.md` the same way FootballGame records
design picks today (for example FR224: canvas link, artboard, local copy, reference
image at the designed width, and a design-match acceptance criterion). Source of the
existing practice: `~/Projects/FootballGame/.harness/design/README.md`,
`.harness/design/<name>/` canvases (`*.dc.html` artboards + `canvas.json`), and
FR224 / its criterion in that project's requirements.

## Functional Requirements

- [FR1] New skill `skills/design/SKILL.md`, invoked as `/harness:design`, with a
  description that makes it the entry point for "design options for this screen /
  change in the current theme". It takes the screen or change to design as its
  argument (or asks for it if none is given).
- [FR2] Offered from requirements roasting. `skills/roast-requirements/SKILL.md`
  says: when a requirement changes how a screen looks and no agreed design covers
  it, offer the owner the design skill before writing that requirement. If the owner
  declines, roasting continues unchanged.
- [FR3] Theme source. The skill reads the project's recorded theme from
  `.harness/design/README.md` (its `## Theme` section: colours, fonts, logo, shared
  rules such as touch-target size or "never colour alone", and the main screen
  width). All three options must use that theme.
- [FR4] No recorded theme, existing UI. If no theme is recorded but the project has
  UI, the skill derives the theme from the project's existing styles, writes it to
  `.harness/design/README.md` `## Theme`, and asks the owner to confirm it before
  drawing any option.
- [FR5] No recorded theme, no UI. If the project has no UI yet, the three options
  are three distinct overall themes (rather than three layouts in one theme); the
  chosen one is written to `## Theme`.
- [FR6] Three distinct options. The skill designs exactly three options (A, B, C),
  each a materially different approach, each named and described in one line. They
  use realistic sample content (marked as sample) and honour the theme's shared
  rules.
- [FR7] Screen width. Options are drawn at the project's main width as recorded in
  the theme; phone width (390 px) when none is recorded. One drawing per option.
- [FR8] Presentation: online canvas with local fallback. The options are published
  side by side on a private claude.ai design canvas (the Design artifact type, as
  FootballGame uses today), and their source files are always also saved under
  `.harness/design/<short-name>/`. If the canvas cannot be published, the skill
  instead writes a single local HTML page showing the three options side by side
  under the same folder, tells the owner its path, and continues.
- [FR9] Choosing and revising. The owner can pick one option, ask for changes to
  one, ask for a mix of parts of two or more, or ask for three new options. The
  skill revises and re-presents until the owner picks one.
- [FR10] Recording the pick. Once the owner picks, the skill: (a) saves a reference
  image of the chosen option at its designed width to
  `.harness/design/<requirement id>-<short-name>.png` (the existing roast rule);
  (b) adds or updates an entry in `.harness/design/README.md` with status CHOSEN,
  the owner and date, the canvas link (or local page path), the chosen file, and the
  other options marked "kept for reference only"; (c) produces the requirement text
  in the FootballGame FR224 form: the pick, the date, the canvas link and artboard,
  the local copy, the reference image and width, and an acceptance criterion that
  compares a screenshot at that width with the reference image, with every visible
  difference fixed or approved by the owner.
- [FR11] Into requirements through roasting. When started from roast-requirements,
  the skill hands the FR10 record back to that roast, which writes it. When started
  by the owner directly, the skill passes the record through the roast-requirements
  process, so the owner agrees the requirement wording and the requirements gate
  applies as usual.
- [FR12] Interactive only. The skill runs only with the owner present to choose.
  The unattended loop (`/harness:implement-loop`, `scripts/implement-loop.py`) and
  the agents it runs never invoke it and never choose a design on the owner's
  behalf; the skill text and the orchestrator say so.

## Acceptance Criteria

- AC1 (FR1, FR3–FR7, FR9, FR12): `skills/design/SKILL.md` exists with valid skill
  frontmatter and states the theme source, the derive-and-confirm rule, the
  three-themes rule, exactly three options, the width rule, the revise loop and the
  interactive-only rule — text assertions in a new `.harness-dev/test-design-skill.py`.
- AC2 (FR2): `skills/roast-requirements/SKILL.md` offers the design skill when a
  requirement changes how a screen looks and continues if declined — text
  assertions.
- AC3 (FR8): the skill text requires the online canvas, the local copy under
  `.harness/design/<short-name>/`, and the local side-by-side HTML fallback when the
  canvas cannot be published — text assertions.
- AC4 (FR10, FR11): the skill text requires the reference image path and width, the
  `.harness/design/README.md` entry fields, the FR224-form requirement text with a
  design-match criterion, and the hand-back / pass-through to roast-requirements —
  text assertions.
- AC5 (FR12): `agents/orchestrator.md` (or the loop skill) states the loop never
  runs the design skill or chooses a design; the orchestrator size check
  (`.harness-dev/test-orchestrator-inventory.py`) still passes.
- AC6: the plugin lists the new skill (plugin listing evidence), and the README's
  skill list mentions it.
- AC7: every `.harness-dev/test-*.py` file passes.

## Constraints

- Stack-agnostic: no project-specific tool is required; screenshot tools are named
  only as examples.
- No new runtime infrastructure: one skill file (plus references if needed), edits
  to roast-requirements, orchestrator/loop text and README. No new state files
  beyond the existing `.harness/design/` convention.
- Keep agent instruction files within their existing size checks.
- Built in the `~/Tools/harness-in-dev` worktree on branch `design-options-skill`,
  branched from `step-speed-and-fewer-stops` (not yet merged). The stable harness in
  `~/Tools/AgenticCodingHarness` is unaffected until the owner merges.

## Non-Goals

- Changing how the reviewer compares a built screen with the reference image (it
  already does).
- Redesigning existing projects or migrating FootballGame's design records.
- Logos and product names, unless the owner asks for them in the design request.
- Drawing both phone and desktop sizes by default.

## Edge Cases

- Online canvas unavailable (tool missing, publish fails): local side-by-side page;
  the step never stops for this alone.
- No headless browser available to capture the reference image: the skill asks the
  owner to save a screenshot of the chosen option at the stated width to the stated
  path, and does not record the pick as complete until the file exists.
- `.harness/design/README.md` missing: the skill creates it with a `## Theme`
  section (FR4/FR5).
- A design that supersedes an earlier pick for the same screen: the README entry and
  requirement say which pick it replaces; the earlier one stays for reference.
- The owner rejects all options repeatedly: the skill keeps offering new options; no
  limit is imposed.
- The design is requested while the loop is running: the skill still works
  (it only writes design files and, via roasting, requirements), and the existing
  rules on changing requirements mid-batch apply.

## Decisions / Clarifications

Owner, 6 Dec 2026:

- Entry: both a standalone `/harness:design` command and an offer from
  roast-requirements when a requirement changes how a screen looks.
- Presentation: online design canvas as in FootballGame, with a local copy always
  kept and a local side-by-side page when the canvas cannot be made.
- No recorded theme: derive it from existing UI and confirm with the owner; with no
  UI at all, the three options are three themes.
- Size: the project's main width (phone 390 px unless the theme says otherwise),
  one drawing per option.
- Housekeeping: build on a new branch from `step-speed-and-fewer-stops`; the finished
  step-speed batch's state is archived under `.harness/archive/step-speed/`.

Decided by Claude (minor, owner not asked):

- Skill name `design`; option labels A/B/C; the owner may revise or mix freely.
- The pick reaches `requirements.md` only through the roast-requirements process, so
  one place writes requirements and the gate is unchanged.
- The skill is interactive-only because choosing a design is the owner's decision.

## Open Questions

None
