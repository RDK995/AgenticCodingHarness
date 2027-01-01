#!/usr/bin/env python3
"""Tests for the README as a front page (M49-AC1, M49-AC2, FR100, FR101, FR104,
FR105). Rendering the diagrams is not checked here.
Run: python3 .harness-dev/test-readme-front-page.py
"""

import importlib.util
import re
import unittest
from pathlib import Path


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dictionary = load("test-readme-dictionary")
guides, section = dictionary.guides, dictionary.section
README = (Path(__file__).resolve().parents[1] / "README.md").read_text()

MAX_LINES = 200
HEADINGS = [
    "# harness", "## What you need", "## Install", "## Quick start", "## The whole journey",
    "## Commands", "## Inside one build step", "## Agents", "## When it stops",
    "## What it does to your repository", "## Guides", "## Licence",
]
QUICK_START = ["/harness:roast-requirements", "/clear", "/harness:plan", "/clear", "/harness:implement"]
# For each harness word, what an explanation of it looks like.
EXPLANATIONS = {
    "roast": r"roasts?\b[^.]{0,60}\bquestions",
    "milestone": r"milestones\b[^.]{0,40}\btestable chunks",
    "loop": r"loop\b[^.]{0,60}\bmilestone after milestone",
    "worktree": r"(cop(y|ies)|folders?)\b[^.]{0,60}\bworktrees?\b",
}
BOTH_KINDS = r"either a new or an existing project"
OPTIONAL_STEPS = {
    "design": [BOTH_KINDS],
    "architect": [r"for a new project", r"[Ss]kip it on existing code"],
    "scope-mvp": [BOTH_KINDS],
}


def raw_section(text, heading):
    """The text under a `## ` heading, fenced blocks included."""
    match = re.search(rf"^{re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else ""


def fenced(text, language):
    return re.findall(rf"^```{language}\n(.*?)^```$", text, re.M | re.S)


def flat(text, heading):
    return " ".join(" ".join(section(guides.unfenced(text), heading) or []).split())


def layout_problems(text):
    headings = [line for line in guides.unfenced(text) if re.match(r"##? ", line)]
    found = [] if headings == HEADINGS else [f"headings are {headings}"]
    length = len(text.splitlines())
    if length > MAX_LINES:
        found.append(f"README is {length} lines, over {MAX_LINES}")
    return found


def word_problems(text):
    """Each word must be explained by the end of the sentence that first uses it."""
    flattened = " ".join(text.split())
    found = []
    for word, explanation in EXPLANATIONS.items():
        first = re.search(rf"\b{word}(s|ing)?\b", flattened, re.I)
        if not first:
            continue
        end = re.compile(r"\.(\s|$)|\|").search(flattened, first.end())
        if not re.search(explanation, flattened[:end.end() if end else None], re.I):
            found.append(f"{word} is not explained where first used")
    return found


def quick_start_problems(text):
    body = raw_section(text, "## Quick start")
    blocks = fenced(body, "")
    if len(blocks) != 1:
        return [f"quick start has {len(blocks)} blocks to copy, not 1"]
    typed = [line.split()[0] for line in blocks[0].splitlines() if line.strip()]
    found = []
    if typed != QUICK_START:
        found.append(f"quick start steps are {typed}")
    items = [" ".join(item.split()) for item in re.findall(r"^- .*(?:\n  .*)*", body, re.M)]
    for step, notes in OPTIONAL_STEPS.items():
        item = next((i for i in items if f"`/harness:{step}`" in i.split(",")[0]), None)
        if item is None:
            found.append(f"optional step not listed: {step}")
            continue
        if not item.startswith("- Optional:"):
            found.append(f"step not marked optional: {step}")
        found += [f"{step} lacks the project note: {note}" for note in notes if not re.search(note, item)]
    return found


def states(body, fact):
    """True when a sentence states the fact and does not deny it."""
    return any(
        re.search(fact, sentence) and not re.search(r"\b(not|no|never|little)\b", re.sub(fact, "", sentence))
        for sentence in re.split(r"(?<=\.)\s", body)
    )


def warning_problems(text):
    quick = flat(text, "## Quick start")
    repository = flat(text, "## What it does to your repository")
    found = []
    if not states(quick, r"background loop works without asking permission"):
        found.append("no warning that the loop works without asking permission")
    if not states(quick, r"meaningful amount of Claude usage"):
        found.append("no warning about Claude usage")
    if not re.search(r"\bnever pushes and never merges into main\b", repository):
        found.append("does not say it never pushes and never merges into main")
    return found


def diagram_problems(text):
    journey = fenced(raw_section(text, "## The whole journey"), "mermaid")
    build = fenced(raw_section(text, "## Inside one build step"), "mermaid")
    total = len(fenced(text, "mermaid"))
    if (total, len(journey), len(build)) != (2, 1, 1):
        return [f"{total} mermaid blocks, {len(journey)} in the journey, {len(build)} in the build step"]
    found = []
    for step in OPTIONAL_STEPS:
        labels = [label for label in re.findall(r'"([^"]*)"', journey[0]) if step in label]
        if not any("optional" in label for label in labels):
            found.append(f"journey does not mark {step} optional")
    if not re.search(r"\bYou\b", journey[0]):
        found.append("journey does not show the owner")
    found += [
        f"build diagram does not name {name}"
        for name in ("orchestrator", "worker", "verifier", "reviewer", "fix cycle", "BLOCKED")
        if name not in build[0]
    ]
    return found


def problems(text):
    return (layout_problems(text) + word_problems(text) + quick_start_problems(text)
            + warning_problems(text) + diagram_problems(text))


class RealPage(unittest.TestCase):
    def test_readme_has_no_problems(self):
        self.assertEqual([], problems(README))


class Mistakes(unittest.TestCase):
    """Each check fails on an altered copy of the page."""

    def altered(self, old, new, count=1):
        self.assertIn(old, README)
        return README.replace(old, new, count)

    def assert_problem(self, check, expected, old, new):
        found = check(self.altered(old, new))
        self.assertTrue(any(expected in problem for problem in found), found)

    def test_two_headings_swapped(self):
        text = self.altered("## Commands\n", "## HOLD\n")
        text = text.replace("## Agents\n", "## Commands\n").replace("## HOLD\n", "## Agents\n")
        self.assertTrue(layout_problems(text))

    def test_heading_missing(self):
        self.assert_problem(layout_problems, "headings are", "## When it stops\n", "\n")

    def test_201_lines(self):
        pad = 201 - len(README.splitlines())
        self.assertEqual(["README is 201 lines, over 200"], layout_problems(README + "x\n" * pad))
        self.assertEqual([], layout_problems(README + "x\n" * (pad - 1)))

    def test_each_word_unexplained_at_first_use(self):
        removed = {
            "roast": ("it asks you questions until", "it works until"),
            "milestone": ("which are testable chunks, ", ""),
            "loop": ("can build milestone after milestone", "can build"),
            "worktree": ("spare copies of the project (git worktrees)", "git worktrees"),
        }
        for word, (old, new) in removed.items():
            with self.subTest(word=word):
                self.assertEqual([f"{word} is not explained where first used"], word_problems(self.altered(old, new)))

    def test_clear_missing_between_steps(self):
        for step in ("/harness:plan", "/harness:implement"):
            with self.subTest(before=step):
                self.assert_problem(quick_start_problems, "quick start steps", f"/clear\n{step}\n", f"{step}\n")

    def test_steps_out_of_order(self):
        self.assert_problem(
            quick_start_problems, "quick start steps",
            "/harness:plan\n/clear\n/harness:implement\n", "/harness:implement\n/clear\n/harness:plan\n")

    def test_each_step_not_marked_optional(self):
        for step in OPTIONAL_STEPS:
            with self.subTest(step=step):
                self.assert_problem(
                    quick_start_problems, f"step not marked optional: {step}",
                    f"- Optional: `/harness:{step}`", f"- `/harness:{step}`")

    def test_each_project_note_missing(self):
        for step, notes in OPTIONAL_STEPS.items():
            line = next(l for l in README.splitlines() if l.startswith(f"- Optional: `/harness:{step}`"))
            for note in notes:
                with self.subTest(step=step, note=note):
                    self.assert_problem(
                        quick_start_problems, f"{step} lacks the project note",
                        line, re.sub(note, "sometimes", line))

    def test_each_warning_missing_or_reversed(self):
        cases = [
            ("without asking permission", "The background loop works without asking permission.", ""),
            ("without asking permission", "works without asking permission", "never works without asking permission"),
            ("without asking permission", "works without asking permission", "asks permission"),
            ("Claude usage", "Runs use a meaningful amount of Claude usage.", ""),
            ("Claude usage", "Runs use a meaningful", "Runs do not use a meaningful"),
            ("never pushes", "It never pushes and never merges into main.", ""),
            ("never pushes", "never pushes and never merges into main", "pushes and merges into main"),
        ]
        for expected, old, new in cases:
            with self.subTest(old=old, new=new):
                self.assert_problem(warning_problems, expected, old, new)

    def test_diagram_mistakes(self):
        cases = [
            ("mermaid blocks", "```mermaid", "```text"),
            ("journey does not mark design optional", '"optional: design', '"design'),
            ("journey does not mark architect optional", '"optional: architect', '"architect'),
            ("journey does not mark scope-mvp optional", '"optional: scope-mvp', '"scope-mvp'),
        ]
        for expected, old, new in cases:
            with self.subTest(expected=expected):
                self.assert_problem(diagram_problems, expected, old, new)
        journey = fenced(raw_section(README, "## The whole journey"), "mermaid")[0]
        self.assert_problem(diagram_problems, "owner", journey, journey.replace("You", "They"))
        build = fenced(raw_section(README, "## Inside one build step"), "mermaid")[0]
        for name in ("orchestrator", "worker", "verifier", "reviewer", "fix cycle", "BLOCKED"):
            with self.subTest(name=name):
                self.assert_problem(
                    diagram_problems, f"does not name {name}", build, build.replace(name, "x"))


if __name__ == "__main__":
    unittest.main()
