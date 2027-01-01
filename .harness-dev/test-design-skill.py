#!/usr/bin/env python3
"""Tests for skills/design/SKILL.md (text rules for the design-options skill)."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "design" / "SKILL.md"
ROAST = ROOT / "skills" / "roast-requirements" / "SKILL.md"
LOOP = ROOT / "skills" / "implement-loop" / "SKILL.md"
ORCH = ROOT / "agents" / "orchestrator.md"
README = ROOT / "docs/guides/workflow.md"


def skill_text():
    return SKILL.read_text()


class SkillText(unittest.TestCase):
    def test_frontmatter_and_entry_point(self):
        text = skill_text()
        self.assertTrue(text.startswith("---\nname: design\n"))
        self.assertRegex(text, r"(?m)^description: .+")
        description = next(l for l in text.splitlines() if l.startswith("description: "))
        self.assertIn("three options", description)
        self.assertIn("current theme", description)
        self.assertIn("/harness:design", text)

    def test_input_theme_and_three_options(self):
        text = skill_text()
        self.assertIn("argument", text)
        self.assertIn("If none was given, ask the owner for it", text)
        self.assertIn(".harness/design/README.md", text)
        self.assertIn("## Theme", text)
        self.assertIn("exactly three options", text)
        self.assertIn("A, B and C", text)
        self.assertIn("materially different", text)
        self.assertIn("named and described in one line", text)
        self.assertIn("Use realistic sample content, and mark it as sample on the drawing", text)
        self.assertIn("honours the theme's shared rules", text)
        self.assertIn("main width", text)
        self.assertIn("390 px", text)
        self.assertIn("one drawing per option", text)

    def test_no_recorded_theme(self):
        text = skill_text()
        self.assertIn("derive the theme from the project's existing styles", text)
        self.assertIn("creating the file if it is missing", text)
        self.assertIn("ask the owner to confirm it before drawing any option", text)
        self.assertIn("before drawing any option", text)
        self.assertIn("no UI", text)
        self.assertIn("three distinct overall themes", text)
        self.assertIn("write the chosen one to `## Theme`", text)

    def test_existing_screen_is_the_starting_point(self):
        text = " ".join(skill_text().split())
        self.assertIn("Check whether the screen already exists in the project.", text)
        self.assertIn("capture it as it is now, at the main width, to `.harness/design/<short-name>/current.png`", text)
        self.assertIn("ask the owner for a screenshot of it, and draw nothing until you have one", text)
        self.assertIn("Start every option from a faithful copy of the existing screen", text)
        self.assertIn("its real layout, components, styles and content, at the same fidelity as the live screen", text)
        self.assertIn("Change only what the enhancement asks for; everything else stays as it is.", text)
        self.assertIn("Never redraw an existing screen as a wireframe or low-fidelity sketch.", text)
        self.assertIn("Show the current screen, labelled Current, next to the three options", text)
        self.assertIn("says what it changes from the current screen", text)
        # The existing-screen check comes before the options are drawn.
        raw = skill_text()
        self.assertLess(raw.index("Check whether the screen already exists"), raw.index("Design exactly three options"))

    def test_presentation(self):
        text = skill_text()
        self.assertIn("side by side", text)
        self.assertIn("Publish that page as one private claude.ai artifact (a plain HTML page, not the Design canvas, whose artboards are not clickable)", text)
        self.assertIn("Always save the page and its source files under `.harness/design/<short-name>/`, whether or not publishing worked.", text)
        self.assertIn("Build a single HTML page that shows Current (when there is one) and A, B and C next to each other", text)
        self.assertIn("Re-publish the same artifact after each revision, so the link stays the same.", text)
        self.assertIn("give the owner the local page's full path instead", text)
        self.assertIn("do not stop for this alone", text)

    def test_choose_question_carries_the_link(self):
        text = " ".join(skill_text().split())
        self.assertIn("End your turn with a short plain message: the artifact link (or the local page's full path) on its own line", text)
        self.assertIn("Include the link in every such message, including after each revision.", text)
        self.assertIn("Do not use a pop-up question or multiple-choice prompt (such as AskUserQuestion) for this step", text)

    def test_options_are_clickable(self):
        text = " ".join(skill_text().split())
        self.assertIn("Make each option clickable, not a still picture", text)
        self.assertIn("respond when the owner clicks or types, showing what happens next", text)
        self.assertIn("Fake the data with the sample content; build no real back end.", text)
        self.assertIn("reachable by clicking", text)
        self.assertIn("list in one or two lines what can be clicked and what it does", text)

    def test_revise_loop(self):
        text = skill_text()
        self.assertIn("pick one option", text)
        self.assertIn("change one", text)
        self.assertIn("mix parts of two or more", text)
        self.assertIn("three new options", text)
        self.assertIn("no limit", text)
        self.assertIn("until the owner picks", text)

    def test_stack_agnostic_and_scope(self):
        text = skill_text()
        self.assertIn("are examples only", text)
        self.assertIn("Do not assume a stack", text)

    def test_reference_image(self):
        text = skill_text()
        self.assertIn("save a reference image of the chosen option at its designed width to `.harness/design/<requirement id>-<short-name>.png`", text)
        self.assertIn("ask the owner to save a screenshot of the chosen option at the stated width to the stated path", text)
        self.assertIn("do not record the pick as complete until the file exists", text)

    def test_readme_entry(self):
        text = skill_text()
        self.assertIn("Add an entry to `.harness/design/README.md`, or update the existing entry for the same screen (never duplicate it)", text)
        self.assertIn("status CHOSEN", text)
        self.assertIn("the owner and the date", text)
        self.assertIn("the artifact link (or the local page path when there was none)", text)
        self.assertIn("the chosen file", text)
        self.assertIn('the other options marked "kept for reference only"', text)
        self.assertIn("which earlier pick it replaces, if it supersedes one for the same screen (the earlier one stays for reference)", text)

    def test_requirement_text(self):
        text = skill_text()
        self.assertIn("Prepare requirement text in this form:", text)
        # Each part is asserted as its whole bullet line (marker and terminator
        # included), so it can only match step 12 and removing it fails.
        for line in (
            "    - which option the owner picked;\n",
            "    - the date of the pick;\n",
            "    - the artifact link and which option on it;\n",
            "    - the local copy;\n",
            "    - the reference image and its width;\n",
            "    - which earlier pick it replaces, if any;\n",
            "    - an acceptance criterion that compares a screenshot of the built screen at that width with the reference image, with every visible difference fixed or approved by the owner.\n",
        ):
            self.assertIn(line, text)

    def test_into_requirements_through_roasting(self):
        text = skill_text()
        self.assertIn("Never write `.harness/requirements.md` yourself", text)
        self.assertIn("the pick reaches the requirements only through roast-requirements", text)
        self.assertIn("started from roast-requirements: hand the record back to that roast, which writes it", text)
        self.assertIn("started by the owner directly: pass the record through the roast-requirements process (`/harness:roast-requirements`), so the owner agrees the requirement wording and the requirements gate applies as usual", text)


class RoastOffersDesign(unittest.TestCase):
    def test_offers_design_skill(self):
        text = " ".join(ROAST.read_text().split())
        self.assertIn(
            "If a requirement changes how a screen looks and no agreed design covers it, offer the owner the design skill (`/harness:design`) before writing that requirement.",
            text,
        )
        self.assertIn("If the owner declines, continue roasting unchanged.", text)
        self.assertIn(
            "When `/harness:design` hands back its record, write its requirement text and design-match acceptance criterion into the requirements as given, after the owner agrees the wording.",
            text,
        )
        raw = ROAST.read_text()
        self.assertLess(
            raw.index("### When a requirement changes how a screen looks"),
            raw.index("## Step 6 — Write the file"),
        )


class LoopNeverRunsDesign(unittest.TestCase):
    def test_skill_is_interactive_only(self):
        text = " ".join(SKILL.read_text().split())
        self.assertIn("This skill runs only with the owner present to choose.", text)
        self.assertIn(
            "The unattended loop (`/harness:implement-loop`, `scripts/implement-loop.py`) and the agents it runs never invoke it and never choose a design on the owner's behalf.",
            text,
        )

    def test_loop_skill_never_runs_design(self):
        text = " ".join(LOOP.read_text().split())
        self.assertIn(
            "The loop never runs the design skill (`/harness:design`) and never chooses a design on the owner's behalf",
            text,
        )

    def test_orchestrator_never_runs_design(self):
        text = " ".join(ORCH.read_text().split())
        self.assertIn(
            "Never invoke `/harness:design` or choose a design on the owner's behalf; it runs only with the owner present.",
            text,
        )

    def test_readme_lists_design(self):
        text = " ".join(README.read_text().split())
        self.assertIn("`/harness:design`", text)
        self.assertIn("the unattended loop never runs it", text)
        raw = README.read_text()
        self.assertGreater(raw.index("`/harness:design`"), raw.index("## Workflow"))
        self.assertLess(raw.index("`/harness:design`"), raw.index("## What it does to your repository"))


class PhoneJumpBar(unittest.TestCase):
    def test_step6_narrow_screen_bar(self):
        text = " ".join(skill_text().split())
        # FR44: the narrow-screen rule and the bar it shows.
        self.assertIn("On a narrow screen (a phone), the options stack or scroll sideways; each stays at its designed width and stays clickable.", text)
        self.assertIn("Narrow means 600 px wide or less.", text)
        self.assertIn("the page shows a bar pinned to the top of the screen", text)
        self.assertIn("It stays visible however far the page or an option has been scrolled.", text)
        self.assertIn("The bar holds these buttons: `Top`, `Current` (only when the page shows a Current screen), `A`, `B` and `C`.", text)
        self.assertIn("`Top` scrolls the page to its very top.", text)
        self.assertIn("Each other button brings its option into view, scrolling a sideways row too if the page uses one", text)
        self.assertIn("with the option's letter, name and one-line description just below the bar, not under it", text)
        # FR45: an option box that scrolls on its own stays shorter than the screen.
        self.assertIn("Any option box that scrolls on its own is shorter than the visible screen height minus the bar", text)
        self.assertIn("so part of the page outside the box stays on screen to scroll the page itself", text)
        self.assertIn("The box still scrolls inside at its designed width and stays clickable.", text)
        # FR46: wide screens have no bar.
        self.assertIn("On a wide screen (over 600 px) there is no bar and the layout is as before.", text)

    def test_step7_phone_size_check(self):
        text = " ".join(skill_text().split())
        # FR47: the check runs before every handover.
        self.assertIn("Before every handover (including after each revision in step 8), open the page at phone size (390 x 844) and check, for each option:", text)
        self.assertIn("that the bar is still visible after scrolling to the bottom of the option's box;", text)
        self.assertIn("that `Top` returns the page to its top;", text)
        self.assertIn("that the option's button lands on its letter, name and description.", text)
        self.assertIn("Any failure is fixed before handover.", text)
        self.assertIn("If the check cannot be run, the handover message says in one plain line that the page was not checked at phone size.", text)

    def test_check_comes_before_handover_message(self):
        raw = skill_text()
        self.assertLess(
            raw.index("open the page at phone size (390 x 844)"),
            raw.index("End your turn with a short plain message"),
        )

    def test_readme_names_the_jump_bar(self):
        text = " ".join(README.read_text().split())
        self.assertIn("jump bar", text)
        self.assertIn("phone", text)
        # The sentence sits inside the /harness:design mention, not elsewhere in the README.
        self.assertGreater(text.index("jump bar"), text.index("`/harness:design`"))
        self.assertLess(text.index("jump bar"), text.index("3. For a **new** project"))


if __name__ == "__main__":
    unittest.main()
