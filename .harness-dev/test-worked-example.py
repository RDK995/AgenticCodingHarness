#!/usr/bin/env python3
"""Tests for the worked-example guide page (M50-AC2 to AC4, FR107, AC47).
No model call and no network. Run: python3 .harness-dev/test-worked-example.py

Output blocks on the page are fenced with exactly ```text. The non-blank line
directly above one links the saved file it was taken from. A line that is exactly
`[...]` inside a block stands for one or more lines left out.
"""

import getpass
import importlib.util
import re
import shutil
import socket
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("test_guides", Path(__file__).with_name("test-guides.py"))
guides = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guides)

PAGE = "docs/guides/worked-example.md"
FIXTURE = ".harness-dev/fixtures/worked-example"
CUT = "[...]"
PLACEHOLDERS = ("<PROJECT>", "<HARNESS>", "<HOME>", "<TMP>", "<USER>", "<HOST>",
                "<EMAIL>", "<SESSION-ID>", "<TOKEN>")
PREPARED = "answers were written beforehand"
STEPS = ("sessions/01-", "sessions/02-", "sessions/0[345]-")
PRIVATE = {
    "a home-folder path": re.compile(r"/Users/|/home/"),
    "a temporary path": re.compile(r"/tmp/|/private/|/var/folders"),
    "an email address": re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    "a UUID-shaped id": re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"),
    "an access token": re.compile(r"sk-ant-|sk-lf-|pk-lf-|Bearer "),
}


def read(root, relative):
    return (root / relative).read_text(errors="replace")


# ---- the page's blocks -------------------------------------------------------

def blocks(text):
    """Each fenced block: its opening fence, the index of its first line, its lines,
    and the index of the line that names its file (the nearest non-blank line
    above the fence, or None)."""
    lines = text.splitlines()
    found = []
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("```"):
            opening = lines[i].strip()
            j = i + 1
            while j < len(lines) and lines[j].strip() != "```":
                j += 1
            above = i - 1
            while above >= 0 and not lines[above].strip():
                above -= 1
            found.append({"fence": opening, "start": i + 1, "lines": lines[i + 1:j],
                          "above": above if above >= 0 else None})
            i = j
        i += 1
    return found


def output_blocks(text):
    return [b for b in blocks(text) if b["fence"] == "```text"]


def segments(shown):
    """The runs of lines between cut marks."""
    runs = [[]]
    for line in shown:
        if line.strip() == CUT:
            runs.append([])
        else:
            runs[-1].append(line.rstrip())
    return runs


def file_link(text, index):
    """The link target on line `index`, written inline or as a reference to a
    definition line `[label]: target`; None when the line has no link. Reference
    links keep the page's own links free of paths that a copy of the guides alone
    (as other tests make) does not hold."""
    lines = text.splitlines()
    inline = guides.LINK.search(lines[index])
    if inline:
        return inline.group(1)
    reference = re.search(r"\]\[([^\]]+)\]", lines[index])
    if reference:
        for line in lines:
            defined = re.match(r"\[" + re.escape(reference.group(1)) + r"\]:\s*(\S+)", line)
            if defined:
                return defined.group(1)
    return None


def find_run(saved, run, start):
    for at in range(start, len(saved) - len(run) + 1):
        if saved[at:at + len(run)] == run:
            return at
    return None


# ---- checks: each takes text (and the root where needed), returns problems -----

def check_blocks(text, root):
    problems = []
    lines = text.splitlines()
    fixture = (root / FIXTURE).resolve()
    shown_blocks = output_blocks(text)
    if not shown_blocks:
        return ["the page has no output block"]
    for n, block in enumerate(shown_blocks, 1):
        name = f"output block {n} (line {block['start']})"
        if block["above"] is None:
            problems.append(f"{name}: no file line above it")
            continue
        link = file_link(text, block["above"])
        if not link:
            problems.append(f"{name}: the line above names no file")
            continue
        target = (root / "docs" / "guides" / link.split("#")[0]).resolve()
        if fixture not in target.parents:
            problems.append(f"{name}: {link} is not inside the saved run")
            continue
        if not target.is_file():
            problems.append(f"{name}: {link} does not exist")
            continue
        saved = [line.rstrip() for line in target.read_text().splitlines()]
        cursor = 0
        for k, run in enumerate(segments(block["lines"])):
            if not run:
                problems.append(f"{name}: a cut mark with nothing shown beside it")
                continue
            at = find_run(saved, run, cursor + 1 if k else 0)
            if at is None:
                if find_run(saved, run, 0) is None:
                    why = "is not in the saved file"
                elif k and find_run(saved, run, cursor) == cursor:
                    why = "leaves nothing out after the cut mark"
                else:
                    why = "is out of order"
                problems.append(f"{name}: lines starting {run[0]!r} {why}")
                break
            cursor = at + len(run)
    return problems


def check_readme_link(readme):
    body = guides.unfenced(readme)
    if "## Guides" not in body:
        return ["README has no Guides section"]
    section = []
    for line in body[body.index("## Guides") + 1:]:
        if line.startswith("## "):
            break
        section.append(line)
    if "](docs/guides/worked-example.md)" not in "\n".join(section):
        return ["README's Guides section does not link the worked example"]
    return []


def quick_start(readme):
    index = readme.splitlines().index("## Quick start")
    return [b["lines"] for b in blocks(readme) if b["start"] > index][0]


def check_commands(text, readme, idea):
    plain = [b for b in blocks(text) if b["fence"] == "```"]
    if len(plain) != 1:
        return [f"the page has {len(plain)} command blocks, not 1"]
    shown = [line.replace(idea, "<your rough idea>") for line in plain[0]["lines"]]
    if "/harness:implement" in shown:
        first = shown.index("/harness:implement")
        shown = shown[:first + 1] + [l for l in shown[first + 1:] if l not in ("/clear", "/harness:implement")]
    if shown != quick_start(readme):
        return ["the page's commands differ from the README quick start"]
    return []


def check_prepared(text):
    flat = " ".join(text.split())
    problems = []
    if PREPARED not in flat:
        problems.append("the page does not say the answers were written beforehand")
    if "prepared-answers.md" not in flat:
        problems.append("the page does not point to prepared-answers.md")
    return problems


def check_steps(text):
    files = []
    for block in output_blocks(text):
        if block["above"] is not None:
            files.append(file_link(text, block["above"]) or "")
    return [f"no output block from {step}" for step in STEPS
            if not any(re.search(step, f) for f in files)]


def check_placeholders(fixture_readme):
    return [f"the saved run's README does not name {p}" for p in PLACEHOLDERS if p not in fixture_readme]


def private_patterns():
    found = dict(PRIVATE)
    host = socket.gethostname()
    for label, name in (("the user name", getpass.getuser()), ("the host name", host),
                        ("the short host name", host.split(".")[0])):
        if len(name) >= 3:
            found[label] = re.compile(r"(?<!\w)" + re.escape(name) + r"(?!\w)", re.I)
    return found


def check_private(name, text):
    return [f"{name}: holds {label}" for label, pattern in private_patterns().items() if pattern.search(text)]


def check_all_private(root):
    problems = check_private(PAGE, read(root, PAGE))
    for path in sorted((root / FIXTURE).rglob("*")):
        if path.is_file():
            problems += check_private(path.relative_to(root).as_posix(), path.read_text(errors="replace"))
    return problems


def rough_idea(root):
    lines = read(root, FIXTURE + "/prepared-answers.md").splitlines()
    at = next(i for i, line in enumerate(lines) if line.startswith("## Rough idea"))
    return next(line for line in lines[at + 1:] if line.strip()).strip()


def check_page(root):
    text, readme = read(root, PAGE), read(root, "README.md")
    return (check_blocks(text, root) + check_readme_link(readme)
            + check_commands(text, readme, rough_idea(root)) + check_prepared(text)
            + check_steps(text) + check_placeholders(read(root, FIXTURE + "/README.md"))
            + check_all_private(root))


# ---- the real page and the real saved run ------------------------------------

class RealPage(unittest.TestCase):
    """M50-AC2, AC3, AC4."""

    def test_the_page_exists(self):
        self.assertTrue((ROOT / PAGE).is_file())

    def test_every_output_block_matches_its_saved_file(self):
        self.assertEqual([], check_blocks(read(ROOT, PAGE), ROOT))

    def test_the_page_is_linked_from_the_readme(self):
        self.assertEqual([], check_readme_link(read(ROOT, "README.md")))

    def test_the_commands_are_the_quick_start(self):
        self.assertEqual([], check_commands(read(ROOT, PAGE), read(ROOT, "README.md"), rough_idea(ROOT)))

    def test_the_answers_are_said_to_be_prepared(self):
        self.assertEqual([], check_prepared(read(ROOT, PAGE)))

    def test_every_step_has_an_output_block(self):
        self.assertEqual([], check_steps(read(ROOT, PAGE)))

    def test_the_saved_run_names_each_placeholder(self):
        self.assertEqual([], check_placeholders(read(ROOT, FIXTURE + "/README.md")))

    def test_no_private_detail_in_the_page_or_the_saved_run(self):
        self.assertEqual([], check_all_private(ROOT))


# ---- each check can fail, on altered copies ------------------------------------

class Mutations(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in (PAGE, "README.md"):
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, self.root / name)
        shutil.copytree(ROOT / FIXTURE, self.root / FIXTURE)
        self.assertEqual([], check_page(self.root))

    def edit(self, name, change):
        path = self.root / name
        path.write_text(change(path.read_text()))

    def edit_page_lines(self, change):
        def apply(text):
            lines = text.splitlines()
            change(lines)
            return "\n".join(lines) + "\n"
        self.edit(PAGE, apply)

    def first_block(self, wanted):
        for block in output_blocks(read(self.root, PAGE)):
            if wanted(block):
                return block
        self.fail("no suitable output block on the page")

    def assert_problem(self, problems, fragment=""):
        self.assertTrue(problems, "the check found nothing")
        self.assertTrue(any(fragment in p for p in problems), problems)

    def blocks_problems(self):
        return check_blocks(read(self.root, PAGE), self.root)

    def relink(self, target):
        block = self.first_block(lambda b: True)
        self.edit_page_lines(lambda lines: lines.__setitem__(
            block["above"], f"From [file]({target}):"))

    def test_a_changed_line_fails(self):
        block = self.first_block(lambda b: any(l.strip() and l != CUT for l in b["lines"]))
        at = block["start"] + next(i for i, l in enumerate(block["lines"]) if l.strip() and l != CUT)
        self.edit_page_lines(lambda lines: lines.__setitem__(at, lines[at] + " changed"))
        self.assert_problem(self.blocks_problems(), "not in the saved file")

    def test_a_removed_cut_mark_fails(self):
        block = self.first_block(lambda b: CUT in b["lines"])
        at = block["start"] + block["lines"].index(CUT)
        self.edit_page_lines(lambda lines: lines.pop(at))
        self.assert_problem(self.blocks_problems())

    def test_a_cut_mark_where_nothing_was_left_out_fails(self):
        block = self.first_block(lambda b: any(len(r) >= 2 for r in segments(b["lines"])))
        offset = 0
        for run in segments(block["lines"]):
            if len(run) >= 2:
                break
            offset += len(run) + 1
        at = block["start"] + offset + 1
        self.edit_page_lines(lambda lines: lines.insert(at, CUT))
        self.assert_problem(self.blocks_problems(), "leaves nothing out")

    def test_swapped_segments_fail(self):
        block = self.first_block(lambda b: len(segments(b["lines"])) >= 2)
        runs = segments(block["lines"])
        runs[0], runs[1] = runs[1], runs[0]
        swapped = []
        for run in runs:
            swapped += run + [CUT]
        first, last = block["start"], block["start"] + len(block["lines"])
        self.edit_page_lines(lambda lines: lines.__setitem__(slice(first, last), swapped[:-1]))
        self.assert_problem(self.blocks_problems())

    def test_a_missing_file_fails(self):
        self.relink("../../.harness-dev/fixtures/worked-example/sessions/99-none.txt")
        self.assert_problem(self.blocks_problems(), "does not exist")

    def test_a_file_outside_the_saved_run_fails(self):
        self.relink("../../README.md")
        self.assert_problem(self.blocks_problems(), "not inside the saved run")

    def test_a_block_with_no_file_line_fails(self):
        block = self.first_block(lambda b: True)
        self.edit_page_lines(lambda lines: lines.__setitem__(block["above"], "Some words."))
        self.assert_problem(self.blocks_problems(), "names no file")

    def test_a_removed_readme_link_fails(self):
        self.edit("README.md", lambda t: "\n".join(l for l in t.splitlines() if "worked-example.md" not in l) + "\n")
        self.assert_problem(check_readme_link(read(self.root, "README.md")))

    def test_a_changed_command_fails(self):
        self.edit(PAGE, lambda t: t.replace("\n/harness:plan\n", "\n/harness:plann\n", 1))
        self.assert_problem(check_commands(read(self.root, PAGE), read(self.root, "README.md"), rough_idea(self.root)))

    def test_a_missing_prepared_sentence_fails(self):
        self.edit(PAGE, lambda t: t.replace(PREPARED, "answers were given"))
        self.assert_problem(check_prepared(read(self.root, PAGE)))

    def test_a_step_without_an_output_block_fails(self):
        self.edit(PAGE, lambda t: t.replace("sessions/02-plan.txt", "sessions/03-implement.txt"))
        self.assert_problem(check_steps(read(self.root, PAGE)), "sessions/02-")

    def test_a_missing_placeholder_fails(self):
        self.edit(FIXTURE + "/README.md", lambda t: t.replace("<HOST>", "HOST"))
        self.assert_problem(check_placeholders(read(self.root, FIXTURE + "/README.md")), "<HOST>")

    def test_each_private_detail_fails_in_the_page_and_in_a_saved_file(self):
        host = socket.gethostname()
        samples = {
            "a home-folder path": ["/Users/someone/work", "/home/someone/work"],
            "a temporary path": ["/tmp/x", "/private/x", "/var/folders/x"],
            "the user name": [f"by {getpass.getuser()} today"],
            "the host name": [f"on {host} today"],
            "the short host name": [f"on {host.split('.')[0]} today"],
            "an email address": ["someone@example.com"],
            "a UUID-shaped id": ["123e4567-e89b-12d3-a456-426614174000"],
            "an access token": ["sk-ant-abc", "sk-lf-abc", "pk-lf-abc", "Bearer abc"],
        }
        for label, found in samples.items():
            for sample in found:
                for name in (PAGE, FIXTURE + "/sessions/02-plan.txt"):
                    with self.subTest(label=label, sample=sample, name=name):
                        path = self.root / name
                        original = path.read_text()
                        path.write_text(original + "\n" + sample + "\n")
                        self.assertTrue(any(label in p for p in check_all_private(self.root)))
                        path.write_text(original)

    def test_a_decorator_is_not_an_email_address(self):
        self.assertEqual([], [p for p in check_private("x", "    @unittest.skipIf(True, 'r')") if "email" in p])


if __name__ == "__main__":
    unittest.main()
