#!/usr/bin/env python3
"""Tests for the guide pages under docs/guides/ (M47-AC1, M47-AC3, FR106).
Run: python3 .harness-dev/test-guides.py
"""

import re
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "docs/guides/workflow.md": (
        "## Workflow",
        "## What it does to your repository",
        "## State",
    ),
    "docs/guides/features.md": (
        "## Planning: /harness:plan",
        "## Features",
        "## New work while earlier work is unfinished",
        "## Running loops in parallel",
        "## Combining features: /harness:combine-features",
        "## Tidying spare copies: /harness:tidy",
    ),
    "docs/guides/testing.md": (
        "## Slow tests",
        "## Running the full browser suite",
    ),
    "docs/guides/telemetry.md": (
        "## Telemetry and reviewing runs",
        "## Measuring a run",
    ),
}
LINK = re.compile(r"\]\(([^)\s]+)\)")
EXTERNAL = ("http://", "https://", "mailto:")


def unfenced(text):
    """The lines of a page that are not inside a code fence."""
    fence = None
    lines = []
    for line in text.splitlines():
        marker = line.lstrip()[:3]
        if fence is None and marker in ("```", "~~~"):
            fence = marker
        elif fence is not None:
            if marker == fence:
                fence = None
        else:
            lines.append(line)
    return lines


def slugs(text):
    """The GitHub anchors of a page's headings."""
    seen = {}
    found = set()
    for line in unfenced(text):
        heading = re.match(r"#{1,6} +(.*?)\s*$", line)
        if not heading:
            continue
        slug = re.sub(r"[^\w\- ]", "", heading.group(1).lower()).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        found.add(f"{slug}-{count}" if count else slug)
    return found


def guides(root):
    return sorted((root / "docs" / "guides").glob("*.md"))


def broken_links(root):
    """Every local link in the README and the guides that leads to no file or heading."""
    broken = []
    for page in [root / "README.md"] + guides(root):
        for target in LINK.findall("\n".join(unfenced(page.read_text()))):
            if target.startswith(EXTERNAL):
                continue
            path, _, fragment = target.partition("#")
            linked = page.parent / path if path else page
            if not linked.is_file():
                broken.append(f"{page.name}: {target} (no such file)")
            elif fragment and fragment not in slugs(linked.read_text()):
                broken.append(f"{page.name}: {target} (no such heading)")
    return broken


class GuidePages(unittest.TestCase):
    """M47-AC1."""

    def test_each_section_heading_is_in_its_page(self):
        for page, headings in PAGES.items():
            path = ROOT / page
            lines = unfenced(path.read_text()) if path.is_file() else []
            for heading in headings:
                with self.subTest(page=page, heading=heading):
                    self.assertIn(heading, lines)

    def test_every_guide_page_is_linked_from_the_readme(self):
        linked = {t.split("#")[0] for t in LINK.findall("\n".join(unfenced((ROOT / "README.md").read_text())))}
        self.assertTrue(guides(ROOT))
        for page in guides(ROOT):
            with self.subTest(page=page.name):
                self.assertIn(page.relative_to(ROOT).as_posix(), linked)

    def test_every_local_link_leads_to_a_real_file_or_heading(self):
        self.assertEqual([], broken_links(ROOT))


class NotificationRetries(unittest.TestCase):
    """M47-AC3."""

    @classmethod
    def setUpClass(cls):
        cls.text = " ".join(" ".join(page.read_text().split()) for page in guides(ROOT))

    def test_tries_up_to_three_times_when_the_connection_fails(self):
        self.assertIn("If the connection to ntfy fails, the loop tries the notification up to three times in all.", self.text)

    def test_one_that_still_fails_is_logged(self):
        self.assertIn("One that still fails is written to `.harness/loop/loop.log` as `notification not sent`", self.text)

    def test_the_loop_carries_on(self):
        self.assertIn("as `notification not sent`, and the loop carries on.", self.text)


class LinkChecker(unittest.TestCase):
    """The link check catches what it should, on a temporary copy."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("README.md", "LICENSE"):
            shutil.copy(ROOT / name, self.root / name)
        shutil.copytree(ROOT / "docs" / "guides", self.root / "docs" / "guides")

    def add(self, page, text):
        with (self.root / page).open("a") as handle:
            handle.write("\n" + text + "\n")

    def test_untouched_copy_passes(self):
        self.assertEqual([], broken_links(self.root))

    def test_missing_file_is_caught(self):
        self.add("README.md", "[x](docs/guides/absent.md)")
        self.assertEqual(["README.md: docs/guides/absent.md (no such file)"], broken_links(self.root))

    def test_missing_heading_is_caught_across_pages_and_on_the_same_page(self):
        self.add("README.md", "[x](docs/guides/install.md#absent)")
        self.add("docs/guides/install.md", "[y](#absent-too)")
        self.assertEqual(
            [
                "README.md: docs/guides/install.md#absent (no such heading)",
                "install.md: #absent-too (no such heading)",
            ],
            broken_links(self.root),
        )

    def test_links_resolve_from_the_page_that_holds_them(self):
        self.add("docs/guides/install.md", "[x](docs/guides/install.md)")
        self.assertEqual(["install.md: docs/guides/install.md (no such file)"], broken_links(self.root))

    def test_slugs_follow_github(self):
        page = "## Planning: /harness:plan\n## A_b - c\n## Same\n## Same\n```\n## Fenced\n```\n"
        self.assertEqual({"planning-harnessplan", "a_b---c", "same", "same-1"}, slugs(page))


if __name__ == "__main__":
    unittest.main()
