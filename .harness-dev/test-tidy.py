#!/usr/bin/env python3
"""Tests for scripts/tidy.py (M13): the listing mode. Run: python3 .harness-dev/test-tidy.py"""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "tidy.py"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


class Fixture:
    """A main checkout `proj` with one commit; `add` creates linked worktrees beside it."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.parent = Path(self.tmp.name).resolve()
        self.proj = self.parent / "proj"
        self.proj.mkdir()
        git(self.proj, "init", "-q", "-b", "main")
        git(self.proj, "config", "user.name", "T")
        git(self.proj, "config", "user.email", "t@example.com")
        write(self.proj / "app.py", "print('hi')\n")
        write(self.proj / ".gitignore", "node_modules/\n")
        git(self.proj, "add", "-A")
        git(self.proj, "commit", "-q", "-m", "first")
        self.worktrees = {}

    def add(self, name, branch=None):
        """A linked worktree at the main checkout's HEAD: on `branch`, or detached when None."""
        path = self.parent / name
        if branch:
            git(self.proj, "worktree", "add", "-q", "-b", branch, str(path))
        else:
            git(self.proj, "worktree", "add", "-q", "--detach", str(path))
        self.worktrees[name] = path
        return path

    def fake_loop(self, test, path):
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)",
                                  "implement-loop", "_driver"])
        test.addCleanup(lambda: (child.kill(), child.wait()))
        write(path / ".harness" / "loop" / "driver.pid", f"{child.pid}\n")

    def snapshot(self):
        """Everything a listing must leave alone."""
        status = {str(p): git(p, "status", "--porcelain", "-uall")
                  for p in [self.proj, *self.worktrees.values()] if p.exists()}
        return (git(self.proj, "worktree", "list", "--porcelain"),
                git(self.proj, "for-each-ref", "refs/heads"), status)

    def run(self, root=None, *extra):
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root or self.proj), *extra],
                              capture_output=True, text=True)

    def remove(self, *paths, root=None):
        return self.run(root, "--remove", *map(str, paths))

    def registered(self, path):
        return f"worktree {path}\n" in git(self.proj, "worktree", "list", "--porcelain")

    def lines_for(self, out):
        """{worktree name: its output line}; fails when a worktree is not named exactly once."""
        found = {}
        for name, path in self.worktrees.items():
            hits = [line for line in out.splitlines() if str(path) in line]
            assert len(hits) == 1, f"{name} named {len(hits)} times in:\n{out}"
            found[name] = hits[0]
        return found


class ListingTests(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def build_ac1(self):
        fx = self.fx
        fx.add("feat", "feature/a")
        fx.add("detached")
        write(fx.add("changed") / "app.py", "print('changed')\n")
        write(fx.add("untracked") / "new.txt", "x\n")
        write(fx.add("looponly") / ".harness" / "loop" / "log.txt", "x\n")
        fx.fake_loop(self, fx.add("running"))
        git(fx.proj, "worktree", "lock", str(fx.add("locked")))
        ahead = fx.add("ahead", "feature/ahead")
        write(ahead / "more.py", "1\n")
        git(ahead, "add", "-A")
        git(ahead, "commit", "-q", "-m", "ahead")

    def test_ac1_listing(self):
        self.build_ac1()
        result = self.fx.run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(str(self.fx.proj) + " ", result.stdout + " ")
        self.assertEqual(len(result.stdout.strip().splitlines()), len(self.fx.worktrees))
        lines = self.fx.lines_for(result.stdout)
        self.assertIn("feature/a", lines["feat"])
        self.assertIn("no branch", lines["detached"])
        self.assertIn("feature/ahead", lines["ahead"])
        removable = {n for n, line in lines.items() if "removable" in line and "kept" not in line}
        self.assertEqual(removable, {"feat", "detached", "looponly"})
        for name in set(lines) - removable:
            self.assertIn("kept: ", lines[name], name)
        self.assertIn("not in main", lines["ahead"])
        self.assertIn("uncommitted", lines["changed"])
        self.assertIn("untracked", lines["untracked"])
        self.assertIn("loop is running", lines["running"])
        self.assertIn("locked", lines["locked"])

    def test_ac2_changes_nothing(self):
        self.build_ac1()
        before = self.fx.snapshot()
        self.assertEqual(self.fx.run().returncode, 0)
        self.assertEqual(self.fx.snapshot(), before)

    def test_ac2_missing_folder_listed_and_not_pruned(self):
        gone = self.fx.add("gone", "feature/gone")
        self.fx.add("kept")
        shutil.rmtree(gone)
        result = self.fx.run()
        self.assertEqual(result.returncode, 0, result.stderr)
        line = self.fx.lines_for(result.stdout)["gone"]
        self.assertIn("missing", line)
        self.assertNotIn("removable", line.replace("not removable", ""))
        self.assertIn(str(gone), git(self.fx.proj, "worktree", "list", "--porcelain"))

    def test_ac2_run_from_linked_worktree_keeps_it(self):
        here = self.fx.add("here", "feature/here")
        self.fx.add("other")
        result = self.fx.run(root=here)
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = self.fx.lines_for(result.stdout)
        self.assertIn("kept: ", lines["here"])
        self.assertIn("removable", lines["other"])
        self.assertNotIn("kept", lines["other"])

    def test_ac2_no_linked_worktrees(self):
        result = self.fx.run()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no spare copies", result.stdout)


class RemovalTests(unittest.TestCase):
    def setUp(self):
        self.fx = Fixture()
        self.addCleanup(self.fx.tmp.cleanup)

    def assertStays(self, path):
        self.assertTrue(path.exists(), path)
        self.assertTrue(self.fx.registered(path), path)

    def test_ac3_removes_branched_worktree_with_ignored_files(self):
        fx = self.fx
        path = fx.add("feat", "feature/a")
        write(path / "node_modules" / "x", "dep\n")
        sha = git(fx.proj, "rev-parse", "refs/heads/feature/a")
        result = fx.remove(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(path.exists())
        self.assertFalse(fx.registered(path))
        self.assertEqual(git(fx.proj, "rev-parse", "refs/heads/feature/a"), sha)

    def test_ac3_removes_detached_copy(self):
        path = self.fx.add("detached")
        result = self.fx.remove(path)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(path.exists())
        self.assertFalse(self.fx.registered(path))

    def test_ac3_refuses_held_back_main_and_current(self):
        fx = self.fx
        held = fx.add("held", "feature/held")
        write(held / "app.py", "print('changed')\n")
        here = fx.add("here", "feature/here")
        result = fx.remove(held, fx.proj, here, root=here)
        self.assertNotEqual(result.returncode, 0)
        for path in (held, fx.proj, here):
            self.assertStays(path)
            self.assertEqual(len([l for l in result.stdout.splitlines() if str(path) in l]), 1, result.stdout)
        self.assertEqual(result.stdout.count("refused:"), 3, result.stdout)
        self.assertEqual((held / "app.py").read_text(), "print('changed')\n")

    def test_ac3_refuses_path_that_is_not_a_worktree(self):
        stray = self.fx.parent / "stray"
        stray.mkdir()
        result = self.fx.remove(stray)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("refused:", result.stdout)
        self.assertTrue(stray.exists())

    def test_ac3_git_failure_reported_and_rest_removed(self):
        fx = self.fx
        stuck = fx.add("stuck", "feature/stuck")
        write(stuck / ".harness" / "loop" / "note.txt", "x\n")
        fine = fx.add("fine", "feature/fine")
        result = fx.remove(stuck, fine)
        self.assertNotEqual(result.returncode, 0)
        self.assertStays(stuck)
        self.assertFalse(fine.exists())
        self.assertFalse(fx.registered(fine))
        hits = [l for l in result.stdout.splitlines() if str(stuck) in l]
        self.assertEqual(len(hits), 1, result.stdout)
        self.assertIn("untracked", hits[0])
        self.assertNotIn("removed:", hits[0])
        self.assertIn("feature/stuck", git(fx.proj, "for-each-ref", "refs/heads"))

    def test_ac3_no_paths_removes_nothing(self):
        fx = self.fx
        fx.add("a", "feature/a")
        fx.add("b")
        before = fx.snapshot()
        result = fx.run(None, "--remove")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("nothing", result.stdout)
        self.assertEqual(fx.snapshot(), before)

    def test_ac3_source_never_forces_or_touches_branches(self):
        import ast
        tree = ast.parse(SCRIPT.read_text())
        strings = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.Module)) and ast.get_docstring(node, clean=False):
                node.body = node.body[1:]
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                strings.add(node.value)
        for banned in ("--force", "-f", "-d", "-D", "merge", "push", "gh", "prune"):
            self.assertNotIn(banned, strings)
        for text in strings:
            self.assertNotRegex(text, r"--force|branch -[dD]|git merge|git push|\bgh\b")


class TestSkillText(unittest.TestCase):
    """M13-AC4, FR29, FR32, FR34: the skill lists, asks per copy, removes only explicit yeses."""

    def test_skill_lists_asks_per_copy_and_removes_only_yeses(self):
        text = (SCRIPT.parent.parent / "skills" / "tidy" / "SKILL.md").read_text()
        self.assertTrue(text.startswith("---\n"))
        front, sep, body = text[len("---\n"):].partition("\n---\n")
        self.assertTrue(sep, "frontmatter has no closing ---")
        self.assertIn("name: tidy", front)
        description = [l for l in front.splitlines() if l.startswith("description:")]
        self.assertTrue(description and description[0][len("description:"):].strip())
        self.assertIn("harness:tidy", body)
        self.assertIn('scripts/tidy.py"', body)
        self.assertIn("main checkout", body)
        self.assertIn("--remove", body)
        self.assertIn("separately", body)
        self.assertIn("explicit yes", body)
        self.assertIn("no answer removes nothing", body)
        flat = " ".join(body.split())
        self.assertIn(
            "Never delete a branch, merge, push, open a pull request, use `--force`, "
            "or remove a worktree that is not removable.", flat)


ROOT = SCRIPT.parent.parent


def flat(text):
    return " ".join(text.split())


class TestNeverRunByLoopOrOrchestrator(unittest.TestCase):
    """M14-AC1, FR29, AC13: the loop, its skill and the orchestrator never run /harness:tidy."""

    def test_step_session_prompt_says_tidy_is_never_run(self):
        spec = importlib.util.spec_from_file_location(
            "implement_loop", ROOT / "scripts" / "implement-loop.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        argv, _ = module.session_command("claude", "x")
        prompt = flat(argv[argv.index("--append-system-prompt") + 1])
        self.assertIn("never run /harness:tidy", prompt)

    def test_implement_loop_skill_says_loop_never_runs_tidy(self):
        text = flat((ROOT / "skills" / "implement-loop" / "SKILL.md").read_text())
        self.assertIn("The loop never runs `/harness:tidy`", text)

    def test_orchestrator_never_invokes_tidy_and_stays_within_720_lines(self):
        raw = (ROOT / "agents" / "orchestrator.md").read_text()
        self.assertLessEqual(len(raw.splitlines()), 720)
        self.assertIn("Never invoke `/harness:combine-features` either.", flat(raw))
        self.assertIn("Never invoke `/harness:tidy` either.", flat(raw))

    def test_tidy_skill_is_owner_only(self):
        text = (ROOT / "skills" / "tidy" / "SKILL.md").read_text()
        front, sep, body = text[len("---\n"):].partition("\n---\n")
        self.assertTrue(sep, "frontmatter has no closing ---")
        description = [l for l in front.splitlines() if l.startswith("description:")]
        self.assertTrue(description)
        self.assertIn("only when the owner invokes /harness:tidy", flat(description[0]))
        self.assertIn("only when the owner invokes `/harness:tidy`", flat(body))


class TestReadme(unittest.TestCase):
    """M14-AC2, FR35, AC13: README documents /harness:tidy and names it owner-only."""

    def _section(self, text, heading):
        start = text.index(heading)
        end = text.find("\n## ", start + len(heading))
        return text[start:] if end == -1 else text[start:end]

    def test_readme_has_tidy_section_with_required_statements(self):
        raw = (ROOT / "docs/guides/features.md").read_text()
        self.assertIn("\n## Tidying spare copies: /harness:tidy\n", raw)
        section = flat(self._section(raw, "## Tidying spare copies: /harness:tidy"))
        for phrase in (
            "owner-only",
            "main checkout",
            "no branch",
            "already in main",
            "uncommitted",
            "untracked",
            "loop is running",
            "locked",
            "explicit yes",
            "no answer removes nothing",
            "branches are kept",
        ):
            self.assertIn(phrase, section)

    def test_workflow_list_names_tidy_as_owner_only(self):
        raw = (ROOT / "docs/guides/workflow.md").read_text()
        workflow = flat(self._section(raw, "## Workflow"))
        idx = workflow.find("10. ")
        self.assertNotEqual(idx, -1, "Workflow list has no item 10")
        item = workflow[idx:]
        self.assertIn("`/harness:tidy`", item)
        self.assertIn("owner-only", item)


if __name__ == "__main__":
    unittest.main()
