#!/usr/bin/env python3
"""Text tests for the install guide, the README install section, the licence and the marketplace and plugin manifests (M45-AC3, M45-AC4, FR108, FR110).
Run: python3 .harness-dev/test-install.py

Each clause of M45-AC3 and M45-AC4 has its own assertion. `guide_commands(heading)` returns the command lines under a
guide heading; the install test (M45-AC1, AC2) reuses it. `claude plugin validate .` runs only when `claude` is on the
PATH; otherwise that one check is skipped with a message, and the skip is not evidence for M45-AC3.
"""

import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
GUIDE = "docs/guides/install.md"
GUIDE_HEADINGS = ("## Install", "## Update", "## Uninstall", "## Develop the harness from a folder")
FENCE = "```"
INSTALL_COMMANDS = [
    "claude plugin marketplace add RDK995/AgenticCodingHarness",
    "claude plugin install harness@agentic-harness",
]
UPDATE_COMMANDS = [
    "claude plugin marketplace update agentic-harness",
    "claude plugin update harness@agentic-harness",
]
UNINSTALL_COMMANDS = [
    "claude plugin uninstall harness@agentic-harness",
]
FOLDER_COMMANDS = [
    "claude --plugin-dir /path/to/this/repo",
    "/reload-plugins",
]
NO_RUNTIME_SENTENCE = (
    "No database, MCP server, or other external runtime is required for the workflow; "
    "the optional telemetry (see below) uses Docker."
)
MIT_TEXT = """
MIT License

Copyright (c) 2027 Ryan Kenny

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
LINK = re.compile(r"\]\(([^)\s]+)\)")


def read(name):
    return (ROOT / name).read_text()


def flat(text):
    return " ".join(text.split())


def section_lines(text, heading):
    """The lines under one `## ` heading, up to the next `## ` heading or the end of the file."""
    lines = text.splitlines()
    if lines.count(heading) != 1:
        raise AssertionError(f"expected exactly one '{heading}' heading")
    start = lines.index(heading) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines[start:end]


def fenced_blocks(lines):
    """Each fenced code block as a list of stripped, non-empty lines."""
    blocks, current, inside = [], [], False
    for line in lines:
        if line.strip().startswith(FENCE):
            if inside:
                blocks.append([item for item in current if item])
                current = []
            inside = not inside
        elif inside:
            current.append(line.strip())
    return blocks


def guide_commands(heading):
    """Every command line in the fenced blocks under a guide heading, in order."""
    blocks = fenced_blocks(section_lines(read(GUIDE), heading))
    return [line for block in blocks for line in block]


def guide_blocks(heading):
    return fenced_blocks(section_lines(read(GUIDE), heading))


def readme_install_lines():
    return section_lines(read("README.md"), "## Install")


def readme_licence_lines():
    return section_lines(read("README.md"), "## Licence")


class InstallGuide(unittest.TestCase):
    """M45-AC4: the guide gives the commands, the folder method and the rules it must state."""

    def test_guide_has_the_four_headings(self):
        lines = read(GUIDE).splitlines()
        for heading in GUIDE_HEADINGS:
            with self.subTest(heading=heading):
                self.assertEqual(1, lines.count(heading))

    def test_install_block_holds_the_two_install_commands_only(self):
        self.assertEqual(INSTALL_COMMANDS, guide_commands("## Install"))
        self.assertEqual(1, len(guide_blocks("## Install")))

    def test_update_block_holds_the_two_update_commands_only(self):
        self.assertEqual(UPDATE_COMMANDS, guide_commands("## Update"))
        self.assertEqual(1, len(guide_blocks("## Update")))

    def test_uninstall_block_holds_the_uninstall_command_only(self):
        self.assertEqual(UNINSTALL_COMMANDS, guide_commands("## Uninstall"))
        self.assertEqual(1, len(guide_blocks("## Uninstall")))

    def test_folder_method_has_the_plugin_dir_and_reload_blocks(self):
        blocks = guide_blocks("## Develop the harness from a folder")
        self.assertEqual([[FOLDER_COMMANDS[0]], [FOLDER_COMMANDS[1]]], blocks)

    def test_commands_run_in_a_terminal_once_and_the_harness_is_then_in_every_session(self):
        text = flat(read(GUIDE))
        self.assertIn("Run the commands below in a terminal, once.", text)
        self.assertIn("After that, the harness is there in every Claude Code session.", text)

    def test_restart_after_install_or_update(self):
        self.assertIn("Restart Claude Code after an install or an update.", flat(read(GUIDE)))

    def test_folder_copy_wins_silently_over_an_installed_one(self):
        self.assertIn("A folder copy wins over an installed one silently, with no message.", flat(read(GUIDE)))

    def test_running_loop_keeps_old_copy_until_restarted(self):
        self.assertIn(
            "A running background loop keeps its old copy until it is stopped and started again.",
            flat(read(GUIDE)),
        )

    def test_marketplace_remove_is_in_prose_and_removes_the_marketplace(self):
        self.assertIn("`claude plugin marketplace remove agentic-harness` also removes the marketplace.",
                      flat(read(GUIDE)))
        self.assertNotIn("claude plugin marketplace remove agentic-harness", guide_commands("## Uninstall"))

    def test_guide_promises_no_automatic_updates(self):
        self.assertNotIn("automatic", read(GUIDE).lower())


class ReadmeInstall(unittest.TestCase):
    """M45-AC4: the README install section gives the same two commands, the required sentence and a link to the guide."""

    def test_install_block_equals_the_guide_install_block(self):
        blocks = fenced_blocks(readme_install_lines())
        self.assertEqual(1, len(blocks))
        self.assertEqual(guide_commands("## Install"), blocks[0])

    def test_install_block_holds_the_two_install_commands(self):
        self.assertEqual(INSTALL_COMMANDS, fenced_blocks(readme_install_lines())[0])

    def test_no_runtime_sentence_is_word_for_word(self):
        self.assertIn(NO_RUNTIME_SENTENCE, flat("\n".join(readme_install_lines())))

    def test_install_section_links_to_the_guide(self):
        self.assertIn(f"]({GUIDE})", "\n".join(readme_install_lines()))

    def test_folder_method_has_moved_out_of_the_readme(self):
        text = "\n".join(readme_install_lines())
        self.assertNotIn("--plugin-dir", text)
        self.assertNotIn("/reload-plugins", text)


class Licence(unittest.TestCase):
    """M45-AC3: LICENSE holds the whole MIT text with the copyright line; the README names it and links to it."""

    def test_licence_file_holds_the_whole_mit_text(self):
        self.assertEqual(flat(MIT_TEXT), flat(read("LICENSE")))

    def test_licence_first_line_is_mit_license(self):
        self.assertEqual("MIT License", read("LICENSE").splitlines()[0].strip())

    def test_readme_licence_section_is_last_and_names_mit(self):
        headings = [line for line in read("README.md").splitlines() if line.startswith("## ")]
        self.assertEqual("## Licence", headings[-1])
        self.assertIn("MIT", flat("\n".join(readme_licence_lines())))

    def test_readme_licence_section_links_to_licence_file(self):
        self.assertIn("](LICENSE)", "\n".join(readme_licence_lines()))

    def test_plugin_manifest_says_mit(self):
        self.assertEqual("MIT", json.loads(read(".claude-plugin/plugin.json"))["license"])

    def test_plugin_manifest_keeps_its_fixed_version(self):
        self.assertEqual("0.2.0", json.loads(read(".claude-plugin/plugin.json"))["version"])

    def test_claude_plugin_validate_exits_zero(self):
        if shutil.which("claude") is None:
            self.skipTest("claude is not on the PATH: `claude plugin validate .` did not run. "
                          "This skip is not evidence for M45-AC3.")
        result = subprocess.run(["claude", "plugin", "validate", "."], cwd=ROOT,
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)


class Marketplace(unittest.TestCase):
    """M45-AC3: the marketplace names one plugin, `harness`, from this checkout and carries no version."""

    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(read(".claude-plugin/marketplace.json"))

    def test_marketplace_name(self):
        self.assertEqual("agentic-harness", self.data["name"])

    def test_owner_is_ryan_kenny_with_no_email(self):
        self.assertEqual({"name": "Ryan Kenny"}, self.data["owner"])

    def test_one_plugin_named_harness_from_this_checkout(self):
        self.assertEqual(1, len(self.data["plugins"]))
        plugin = self.data["plugins"][0]
        self.assertEqual("harness", plugin["name"])
        self.assertEqual("./", plugin["source"])

    def test_plugin_entry_has_no_version(self):
        self.assertNotIn("version", self.data["plugins"][0])


class ReadmeLinks(unittest.TestCase):
    """Every relative link in the README points at a file that exists."""

    def test_readme_links_resolve_to_files(self):
        targets = [t.split("#")[0] for t in LINK.findall(read("README.md"))]
        targets = [t for t in targets if t and not t.startswith(("http://", "https://", "mailto:"))]
        self.assertGreaterEqual(len(targets), 2)
        for target in targets:
            with self.subTest(target=target):
                self.assertTrue((ROOT / target).is_file(), f"{target} is not a file")


if __name__ == "__main__":
    unittest.main()
