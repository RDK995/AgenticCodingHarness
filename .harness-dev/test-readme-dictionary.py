#!/usr/bin/env python3
"""Tests for the README's command and agent dictionaries (M48-AC1 to AC3, FR102,
FR103, FR111). Run: python3 .harness-dev/test-readme-dictionary.py
"""

import importlib.util
import re
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("test_guides", Path(__file__).with_name("test-guides.py"))
guides = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guides)

NO_DIRECT_CALLS = "You do not call agents directly"
MAX_LINES = 200


def section(lines, heading):
    """The lines under a `## ` heading, or None when there is no such heading."""
    if heading not in lines:
        return None
    body = []
    for line in lines[lines.index(heading) + 1:]:
        if line.startswith("## "):
            break
        body.append(line)
    return body


def rows(body):
    """(group, cells) for each table row, leaving out each table's two header lines."""
    group = None
    position = 0
    for line in body:
        if line.startswith("|"):
            position += 1
            if position > 2:
                yield group, [cell.strip() for cell in line.strip().strip("|").split("|")]
        else:
            position = 0
            if line.startswith("### "):
                group = line[4:]


def dictionary_problems(lines, heading, kind, first_cell, width, on_disk):
    body = section(lines, heading)
    if body is None:
        return [f"no {heading} section"]
    found = []
    listed = []
    for group, cells in rows(body):
        name = re.fullmatch(first_cell, cells[0])
        if not name:
            found.append(f"{kind} row with a bad name: {cells[0]}")
            continue
        name = name.group(1)
        if name in listed:
            found.append(f"{kind} listed twice: {name}")
        listed.append(name)
        filled = len(cells) == width and all(cells)
        if not filled:
            found.append(f"{kind} row with an empty or missing cell: {name}")
        if kind == "command":
            if group is None:
                found.append(f"command row outside a group: {name}")
            if filled and not re.match(r"(Yes|No)\b", cells[-1]):
                found.append(f"command row not answering Yes or No: {name}")
    found += [f"{kind} missing from the README: {name}" for name in sorted(set(on_disk) - set(listed))]
    found += [f"{kind} listed but not there: {name}" for name in sorted(set(listed) - set(on_disk))]
    return found


def problems(root):
    """Everything wrong with the project's README dictionaries, links and length."""
    text = (root / "README.md").read_text()
    lines = guides.unfenced(text)
    skills = [path.parent.name for path in (root / "skills").glob("*/SKILL.md")]
    agents = [path.stem for path in (root / "agents").glob("*.md")]
    found = dictionary_problems(lines, "## Commands", "command", r"`/harness:([\w-]+)`", 5, skills)
    found += dictionary_problems(lines, "## Agents", "agent", r"`([\w-]+)`", 4, agents)
    body = section(lines, "## Agents")
    if body is not None and NO_DIRECT_CALLS not in " ".join(" ".join(body).split()):
        found.append("the Agents section does not say you do not call agents directly")
    found += guides.broken_links(root)
    length = len(text.splitlines())
    if length > MAX_LINES:
        found.append(f"README is {length} lines, over {MAX_LINES}")
    return found


class RealProject(unittest.TestCase):
    def test_readme_has_no_problems(self):
        self.assertEqual([], problems(ROOT))


class Mistakes(unittest.TestCase):
    """M48-AC3: each mistake, made on a temporary copy, is the one problem reported."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("README.md", "LICENSE"):
            shutil.copy(ROOT / name, self.root / name)
        for name in ("docs/guides", "skills", "agents"):
            shutil.copytree(ROOT / name, self.root / name)
        self.readme = self.root / "README.md"
        self.original = self.readme.read_text()

    def row(self, first_cell):
        return next(line for line in self.original.splitlines() if line.startswith(f"| {first_cell} |"))

    def replace(self, old, new):
        self.assertIn(old, self.original)
        self.readme.write_text(self.original.replace(old, new, 1))

    def append(self, page, text):
        with (self.root / page).open("a") as handle:
            handle.write("\n" + text + "\n")

    def assert_problem(self, expected):
        self.assertEqual([expected], problems(self.root))

    def test_untouched_copy_passes(self):
        self.assertEqual([], problems(self.root))

    def test_skill_missing_from_the_list(self):
        (self.root / "skills" / "extra").mkdir()
        (self.root / "skills" / "extra" / "SKILL.md").write_text("x\n")
        self.assert_problem("command missing from the README: extra")

    def test_agent_missing_from_the_list(self):
        (self.root / "agents" / "extra.md").write_text("x\n")
        self.assert_problem("agent missing from the README: extra")

    def test_listed_skill_that_does_not_exist(self):
        row = self.row("`/harness:plan`")
        self.replace(row, row + "\n" + row.replace("harness:plan", "harness:absent", 1))
        self.assert_problem("command listed but not there: absent")

    def test_listed_agent_that_does_not_exist(self):
        row = self.row("`worker`")
        self.replace(row, row + "\n" + row.replace("worker", "absent", 1))
        self.assert_problem("agent listed but not there: absent")

    def test_broken_link_in_the_readme(self):
        self.append("README.md", "[x](docs/guides/absent.md)")
        self.assert_problem("README.md: docs/guides/absent.md (no such file)")

    def test_broken_link_in_a_guide(self):
        self.append("docs/guides/install.md", "[x](absent.md)")
        self.assert_problem("install.md: absent.md (no such file)")

    def pad(self, length):
        self.readme.write_text(self.original + "x\n" * (length - len(self.original.splitlines())))

    def test_201_lines_fails(self):
        self.pad(201)
        self.assert_problem("README is 201 lines, over 200")

    def test_200_lines_passes(self):
        self.pad(200)
        self.assertEqual([], problems(self.root))

    def test_command_listed_twice(self):
        row = self.row("`/harness:plan`")
        self.replace(row, row + "\n" + row)
        self.assert_problem("command listed twice: plan")

    def test_agent_listed_twice(self):
        row = self.row("`worker`")
        self.replace(row, row + "\n" + row)
        self.assert_problem("agent listed twice: worker")

    def blank_each_fact(self, first_cell, facts, expected):
        row = self.row(first_cell)
        cells = row.strip("|").split("|")
        self.assertEqual(facts + 1, len(cells))
        for index in range(1, len(cells)):
            with self.subTest(cell=index):
                blanked = cells[:index] + [" "] + cells[index + 1:]
                self.replace(row, "|" + "|".join(blanked) + "|")
                self.assert_problem(expected)

    def test_each_command_fact_must_be_filled(self):
        self.blank_each_fact("`/harness:plan`", 4, "command row with an empty or missing cell: plan")

    def test_each_agent_fact_must_be_filled(self):
        self.blank_each_fact("`worker`", 3, "agent row with an empty or missing cell: worker")

    def test_last_cell_must_start_yes_or_no(self):
        row = self.row("`/harness:plan`")
        self.replace(row, row.rsplit("|", 2)[0] + "| Maybe |")
        self.assert_problem("command row not answering Yes or No: plan")

    def test_command_row_outside_a_group(self):
        row = self.row("`/harness:plan`")
        table = f"## Commands\n\n| a | b | c | d | e |\n|---|---|---|---|---|\n{row}\n"
        self.assertIn(row + "\n", self.original)
        self.original = self.original.replace(row + "\n", "")
        self.replace("## Commands\n", table)
        self.assert_problem("command row outside a group: plan")

    def test_sentence_on_not_calling_agents_is_missing(self):
        self.replace(NO_DIRECT_CALLS, "Agents exist")
        self.assert_problem("the Agents section does not say you do not call agents directly")

    def test_missing_sections_are_problems_not_crashes(self):
        self.readme.write_text("# harness\n")
        self.assertEqual(["no ## Commands section", "no ## Agents section"], problems(self.root))


if __name__ == "__main__":
    unittest.main()
