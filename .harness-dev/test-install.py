#!/usr/bin/env python3
"""Tests for installing the harness: the guide, README, licence and manifests, and a real install and update
(M45-AC1 to AC4, M46-AC1, the installed-copy half of M46-AC2; FR108, FR109, FR110).
Run: python3 .harness-dev/test-install.py

Each clause of M45-AC1 to AC4 and of M46-AC1 has its own assertion. `RealInstall` runs the guide's install, update and
uninstall commands with the real `claude` program in a throwaway configuration, against a local git copy of this
checkout, with no model call. Every `claude` run goes through `run_claude`, which refuses a configuration outside the
test's temporary directory. Between the commands it runs the telemetry hook registered by the installed copy, as a plain
subprocess with `HOME` in the temporary directory, into a fake local Langfuse. The `claude` checks are skipped with a
message when it is not on the PATH, and a skip is not evidence for M45-AC1 to AC3, M46-AC1 or M46-AC2.
"""

import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
# The hook-firing helpers of the telemetry tests. Only the module is bound here, so its tests are not run again.
_spec = importlib.util.spec_from_file_location("telemetry_send_test", str(ROOT / ".harness-dev/test-telemetry-send.py"))
send = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(send)
fx = send.fx
MARKER_FILE, MARKER = "scripts/check-state.py", "# M46 update marker"
SESSIONS = {name: f"46464646-aaaa-4bbb-8ccc-00000000000{n}" for n, name in enumerate(("first", "new", "old"), 1)}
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
PLUGIN_ID = "harness@agentic-harness"
GITHUB_PREFIXES = ("https://github.com/", "git@github.com:", "ssh://git@github.com/")
REPOSITORY = "RDK995/AgenticCodingHarness"
# The owner's settings, installed-plugin list and marketplace list: the files an install writes (probed, claude 2.1.358).
OWNER_FILES = ("settings.json", "plugins/installed_plugins.json", "plugins/known_marketplaces.json")
TIMEOUT = 300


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


def isolated_env(temp):
    """The only environment used for `claude` and for git in the copy. Its configuration is `<temp>/config`."""
    temp = Path(temp).resolve()
    config = (temp / "config").resolve()
    if temp not in config.parents:
        raise AssertionError(f"refusing a configuration outside the test's temporary directory: {config}")
    # Dropping every CLAUDE* and GIT_* name stops an inherited one pointing either program somewhere else.
    env = {name: value for name, value in os.environ.items() if not name.startswith(("CLAUDE", "GIT_"))}
    env.update(
        CLAUDE_CONFIG_DIR=str(config),
        DISABLE_AUTOUPDATER="1",
        GIT_CONFIG_GLOBAL=str(temp / "gitconfig"),
        GIT_CONFIG_NOSYSTEM="1",
        GIT_TERMINAL_PROMPT="0",
    )
    return env


def run(argv, **kwargs):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=TIMEOUT, stdin=subprocess.DEVNULL, **kwargs)
    if result.returncode != 0:
        raise AssertionError(f"{shlex.join(argv)} exited {result.returncode}:\n{result.stdout}{result.stderr}")
    return result.stdout


def run_claude(temp, argv, cwd):
    return run(argv, cwd=cwd, env=isolated_env(temp))


def plugin_argv(line):
    if not line.startswith("claude plugin "):
        raise AssertionError(f"refusing a guide line that is not a `claude plugin` command: {line}")
    return shlex.split(line)


def copy_checkout(destination):
    """This checkout as it is on disk: tracked and unignored untracked files, without `.harness-dev/notes/`."""
    listing = run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                  env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
    for name in filter(None, listing.split("\0")):
        source = ROOT / name
        if name.startswith(".harness-dev/notes/") or not (source.is_symlink() or source.is_file()):
            continue
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target, follow_symlinks=False)


def commit_copy(temp, copy):
    """Commit the copy with a throwaway identity and return the commit."""
    env = isolated_env(temp)
    run(["git", "init", "--quiet", "--initial-branch=main"], cwd=copy, env=env)
    run(["git", "add", "--all", "--force"], cwd=copy, env=env)
    run(["git", "-c", "user.name=Install Test", "-c", "user.email=test@example.invalid", "commit", "--quiet",
         "--no-gpg-sign", "-m", "local copy"], cwd=copy, env=env)
    return run(["git", "rev-parse", "HEAD"], cwd=copy, env=env).strip()


def write_git_redirect(temp, copy):
    """Send every spelling of the repository's GitHub address to the local copy."""
    lines = [f'[url "{copy}"]']
    lines += [f"\tinsteadOf = {prefix}{REPOSITORY}{suffix}" for prefix in GITHUB_PREFIXES for suffix in ("", ".git")]
    (temp / "gitconfig").write_text("\n".join(lines) + "\n")


def fingerprint(directory):
    """A hash of each watched file, or None when it is missing. Contents are never kept or printed."""
    paths = {name: directory / name for name in OWNER_FILES}
    return {name: hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
            for name, path in paths.items()}


def changed_files(before, after):
    return [name for name in OWNER_FILES if before[name] != after[name]]


def listed_components(details, kind):
    """The names on the `Skills (n)` or `Agents (n)` line of `claude plugin details`."""
    match = re.search(rf"^\s*{kind} \((\d+)\)[ \t]+(.+)$", details, re.MULTILINE)
    if match is None:
        raise AssertionError(f"no '{kind} (n)' line in the details output:\n{details}")
    names = [name.strip() for name in match.group(2).split(",") if name.strip()]
    if len(names) != int(match.group(1)):
        raise AssertionError(f"'{kind}' says {match.group(1)} but names {len(names)}: {names}")
    return set(names)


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

    def test_update_says_every_change_is_available_and_reviews_need_a_checkout_for_history(self):
        text = flat("\n".join(section_lines(read(GUIDE), "## Update")))
        self.assertIn("Every change merged to main is available as an update", text)
        self.assertIn("no version number to wait for", text)
        self.assertIn("An installed copy has no git history", text)
        self.assertIn("run `/harness:review-runs` from a git checkout of the harness", text)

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

    def test_plugin_manifest_has_no_version(self):
        self.assertNotIn("version", json.loads(read(".claude-plugin/plugin.json")))

    def test_claude_plugin_validate_exits_zero(self):
        if shutil.which("claude") is None:
            self.skipTest("claude is not on the PATH: `claude plugin validate .` did not run. "
                          "This skip is not evidence for M45-AC3.")
        with tempfile.TemporaryDirectory() as temp:
            run_claude(temp, ["claude", "plugin", "validate", "."], ROOT)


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


class InstallGuards(unittest.TestCase):
    """The two refusals that keep the real install away from anything but `claude plugin` in a throwaway place."""

    def test_a_line_that_is_not_a_plugin_command_is_refused(self):
        for line in ("claude --plugin-dir x", "rm -rf x", "claude -p hello"):
            with self.subTest(line=line), self.assertRaises(AssertionError):
                plugin_argv(line)

    def test_a_configuration_that_leads_outside_the_temporary_directory_is_refused(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as elsewhere:
            (Path(temp) / "config").symlink_to(elsewhere)
            with self.assertRaises(AssertionError):
                isolated_env(temp)


class InstalledHook(send.Base):
    """Fires the hook an installed copy registers, into a fake Langfuse. Not a test: the helpers of `send.Base`."""

    def prepare(self, temp):
        self.temp = temp
        self.tmp = temp / "hook"
        self.home, self.project, self.transcripts = self.tmp / "home", self.tmp / "project", self.tmp / "transcripts"
        self.dir = self.home / ".config" / "harness" / "telemetry"
        self.home.mkdir(parents=True)
        (self.project / ".harness").mkdir(parents=True)
        self.langfuse = self.server()
        self.addCleanup(self.stop_processes)  # cleanups run last first: before the fake server stops

    def env(self, project_dir=None):
        env = isolated_env(self.temp)
        env.update(HOME=str(self.home), CLAUDE_PLUGIN_ROOT=str(self.plugin), CLAUDE_PROJECT_DIR=str(project_dir),
                   PYTHONDONTWRITEBYTECODE="1")
        return env

    def running(self):
        """Process ids of the hook children and senders started with this test's HOME."""
        out = subprocess.run(["ps", "eww", "-ax", "-o", "pid=,command="], capture_output=True, text=True).stdout
        return [int(line.split()[0]) for line in out.splitlines()
                if "/scripts/telemetry-" in line and f"HOME={self.home} " in line + " "]

    def stop_processes(self):
        if not send.wait_for(lambda: not self.running(), timeout=10):
            for pid in self.running():
                try:
                    os.kill(pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            send.wait_for(lambda: not self.running(), timeout=10)

    def label(self, plugin, session):
        """The `harness_version` Langfuse receives for a session of the copy in `plugin`."""
        self.plugin = plugin
        manifest = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
        hooks = json.loads((plugin / manifest["hooks"]).read_text())["hooks"]
        self.commands = {event: entries[0]["hooks"][0]["command"].replace("${CLAUDE_PLUGIN_ROOT}", str(plugin))
                         for event, entries in hooks.items()}
        main = self.transcripts / f"{session}.jsonl"
        fx.append(main, fx.user(1.0, "MARK-PROMPT") + fx.assistant(2.0, "msg_1", fx.text("MARK-ANSWER"), "m1"))
        for event in ("Stop", "SessionEnd"):
            self.fire(event, main)

        def trace():
            with self.langfuse.lock:
                events = list(self.langfuse.events)
            return send.merged(events, "trace-create").get(session)

        if not send.wait_for(trace):
            raise AssertionError(f"no trace reached the fake Langfuse from {plugin}")
        self.settle()
        return trace()["metadata"].get("harness_version")


class RealInstall(unittest.TestCase):
    """M45-AC1, M45-AC2, M46-AC1 and M46-AC2: one real install, update and uninstall, shared by the assertions below."""

    @classmethod
    def setUpClass(cls):
        if shutil.which("claude") is None:
            raise unittest.SkipTest("claude is not on the PATH: the install and update were NOT proven. "
                                    "This skip is not evidence for M45-AC1, M45-AC2, M46-AC1 or M46-AC2.")
        holder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(holder.cleanup)
        temp = Path(holder.name).resolve()
        cls.config, work, copy = temp / "config", temp / "work", temp / "copy"
        for directory in (cls.config, work, copy):
            directory.mkdir()
        owner = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude").expanduser()

        install = [plugin_argv(line) for line in guide_commands("## Install")]
        update = [plugin_argv(line) for line in guide_commands("## Update")]
        uninstall = [plugin_argv(line) for line in guide_commands("## Uninstall")]
        copy_checkout(copy)
        cls.copy_commit = commit_copy(temp, copy)
        write_git_redirect(temp, copy)
        hook = InstalledHook()
        cls.addClassCleanup(hook.doCleanups)  # runs before the temporary directory is removed
        hook.prepare(temp)

        cls.owner_before = fingerprint(owner)
        cls.config_before = fingerprint(cls.config)
        try:
            cls.install_update_and_uninstall(temp, work, copy, hook, install, update, uninstall)
        finally:
            cls.owner_after = fingerprint(owner)
            changed = changed_files(cls.owner_before, cls.owner_after)
            if changed and sys.exc_info()[0] is not None:
                print(f"The owner's files changed during a failed run: {changed}", file=sys.stderr)

    @classmethod
    def install_update_and_uninstall(cls, temp, work, copy, hook, install, update, uninstall):
        def claude(*argv):
            return run_claude(temp, list(argv), work)

        def installed():
            return [entry for entry in json.loads(claude("claude", "plugin", "list", "--json"))
                    if entry["id"] == PLUGIN_ID]

        for argv in install:
            claude(*argv)
        cls.listed_after_install = installed()
        cls.config_installed = fingerprint(cls.config)
        marketplaces = json.loads((cls.config / "plugins/known_marketplaces.json").read_text())
        cls.clone = Path(marketplaces["agentic-harness"]["installLocation"]).resolve()
        cls.clone_commit = run(["git", "rev-parse", "HEAD"], cwd=cls.clone, env=isolated_env(temp)).strip()
        cls.install_path = Path(cls.listed_after_install[0]["installPath"]).resolve()
        cls.details = claude("claude", "plugin", "details", PLUGIN_ID)
        cls.check_state = subprocess.run(
            [sys.executable, str(cls.install_path / "scripts/check-state.py"), "--help"], cwd=work,
            env={**isolated_env(temp), "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True,
            timeout=TIMEOUT)
        cls.marker_before = MARKER in (cls.install_path / MARKER_FILE).read_text()
        cls.first_label = hook.label(cls.install_path, SESSIONS["first"])

        with open(copy / MARKER_FILE, "a") as plugin_file:
            plugin_file.write(f"\n{MARKER}\n")
        cls.new_commit = commit_copy(temp, copy)
        cls.manifests = {
            (commit, name): json.loads(run(["git", "show", f"{commit}:.claude-plugin/{name}"], cwd=copy,
                                           env=isolated_env(temp)))
            for commit in (cls.copy_commit, cls.new_commit) for name in ("plugin.json", "marketplace.json")}
        for argv in update:
            claude(*argv)
        cls.listed_after_update = installed()
        cls.new_path = Path(cls.listed_after_update[0]["installPath"]).resolve()
        cls.marker_after = MARKER in (cls.new_path / MARKER_FILE).read_text()
        cls.new_label = hook.label(cls.new_path, SESSIONS["new"])
        cls.old_label = hook.label(cls.install_path, SESSIONS["old"])
        for argv in uninstall:
            claude(*argv)
        cls.listed_after_uninstall = installed()

    def test_the_guide_commands_install_the_harness(self):
        self.assertEqual([PLUGIN_ID], [entry["id"] for entry in self.listed_after_install])

    def test_the_install_came_from_the_local_copy(self):
        self.assertIn(self.config, self.clone.parents)
        self.assertEqual(self.copy_commit, self.clone_commit)

    def test_install_path_is_inside_the_temporary_configuration(self):
        self.assertIn(self.config, self.install_path.parents)

    def test_details_lists_exactly_the_skills(self):
        expected = {path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")}
        self.assertEqual(expected, listed_components(self.details, "Skills"))

    def test_details_lists_exactly_the_agents(self):
        expected = {path.stem for path in (ROOT / "agents").glob("*.md")}
        self.assertEqual(expected, listed_components(self.details, "Agents"))

    def test_check_state_help_exits_zero_from_the_install_path(self):
        self.assertEqual(0, self.check_state.returncode, self.check_state.stdout + self.check_state.stderr)

    def test_neither_manifest_has_a_version_at_either_commit(self):
        self.assertNotEqual(self.copy_commit, self.new_commit)
        for commit in (self.copy_commit, self.new_commit):
            with self.subTest(commit=commit):
                self.assertNotIn("version", self.manifests[commit, "plugin.json"])
                entries = self.manifests[commit, "marketplace.json"]["plugins"]
                self.assertEqual(["harness"], [entry["name"] for entry in entries])
                self.assertNotIn("version", entries[0])

    def test_the_new_commit_is_absent_before_the_update(self):
        self.assertFalse(self.marker_before)

    def test_the_guide_update_commands_bring_the_new_commit(self):
        self.assertEqual([PLUGIN_ID], [entry["id"] for entry in self.listed_after_update])
        self.assertTrue(self.marker_after, f"the new commit did not reach the installed copy at {self.new_path}")

    def test_the_update_changes_the_install_path(self):
        self.assertNotEqual(self.install_path, self.new_path)
        self.assertIn(self.config, self.new_path.parents)

    def test_a_first_install_is_labelled_with_its_full_commit(self):
        self.assertRegex(self.copy_commit, r"\A[0-9a-f]{40}\Z")
        self.assertEqual(self.copy_commit, self.first_label)

    def test_the_updated_copy_is_labelled_with_the_full_new_commit(self):
        self.assertEqual(self.new_commit, self.new_label)

    def test_the_old_copy_keeps_the_old_commit_after_the_update(self):
        self.assertEqual(self.copy_commit[:12], self.old_label)
        self.assertFalse(self.new_commit.startswith(self.old_label))

    def test_the_uninstall_command_removes_it(self):
        self.assertEqual([], self.listed_after_uninstall)

    def test_the_watched_files_are_the_ones_an_install_writes(self):
        self.assertEqual(dict.fromkeys(OWNER_FILES), self.config_before)
        self.assertEqual([], [name for name, digest in self.config_installed.items() if digest is None])

    def test_the_owners_configuration_is_untouched(self):
        changed = changed_files(self.owner_before, self.owner_after)
        self.assertEqual([], changed, f"the owner's files changed during the run: {', '.join(changed)}")


if __name__ == "__main__":
    unittest.main()
