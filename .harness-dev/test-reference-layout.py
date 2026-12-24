#!/usr/bin/env python3
"""Static tests for the orchestrator references living under skills/implement/references/."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
OLD = "agents" + "/references/"
REFS = ROOT / "skills" / "implement" / "references"


def text(path):
    return (ROOT / path).read_text()


class AgentsDirHoldsOnlyAgents(unittest.TestCase):
    """M23-AC1."""

    def test_no_references_directory(self):
        self.assertFalse((ROOT / "agents" / "references").exists())

    def test_every_agents_file_has_frontmatter(self):
        files = [p for p in (ROOT / "agents").rglob("*") if p.is_file()]
        self.assertTrue(files)
        for p in files:
            with self.subTest(p.name):
                lines = p.read_text().split("\n")
                self.assertEqual(lines[0], "---")
                end = lines.index("---", 1)
                head = lines[1:end]
                self.assertTrue(any(l.startswith("name:") for l in head))
                self.assertTrue(any(l.startswith("description:") for l in head))


class NoStalePaths(unittest.TestCase):
    """M23-AC2."""

    def test_no_old_path_anywhere(self):
        paths = [ROOT / "README.md"]
        for d in ("agents", "skills", "scripts", "docs", "fixtures"):
            paths += [p for p in (ROOT / d).rglob("*") if p.is_file()]
        paths += list((ROOT / ".harness-dev").glob("test-*.py"))
        for p in paths:
            try:
                body = p.read_text()
            except UnicodeDecodeError:
                continue
            with self.subTest(str(p.relative_to(ROOT))):
                self.assertNotIn(OLD, body)

    def test_named_reference_paths_resolve(self):
        for name in ("agents/orchestrator.md", "skills/plan/SKILL.md"):
            body = text(name)
            found = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+\.md)", body)
            found_local = re.findall(r"(?<![\w/])references/([\w-]+\.md)", body)
            for rel in found:
                with self.subTest(name + " " + rel):
                    self.assertTrue((ROOT / rel).is_file())
            for base in found_local:
                with self.subTest(name + " references/" + base):
                    self.assertTrue((REFS / base).is_file())


class SplitPlanning(unittest.TestCase):
    """M23-AC3."""

    HEADINGS = (
        "Generating milestones",
        "Adding a batch",
        "Every criterion checked before the plan is written",
        "Full browser suite: ask once per batch",
    )

    def test_headings_moved(self):
        planning = text("skills/implement/references/planning.md")
        gen = text("skills/implement/references/milestone-generation.md")
        for h in self.HEADINGS:
            with self.subTest(h):
                self.assertIsNone(re.search(r"^#+ " + re.escape(h) + r"\s*$", planning, re.M))
                self.assertIsNotNone(re.search(r"^#+ " + re.escape(h) + r"\s*$", gen, re.M))

    def test_orchestrator_dispatch_table(self):
        orch = text("agents/orchestrator.md")
        start = orch.index("## Which invocation this is")
        table = orch[start:orch.index("```", orch.index("```", start) + 3)]
        rows = {}
        for key in ("generate milestones", "add a batch", "implementation phase"):
            line = next(l for l in table.split("\n") if key in l)
            rows[key] = line
        self.assertIn("milestone-generation.md", rows["generate milestones"])
        self.assertIn("milestone-generation.md", rows["add a batch"])
        self.assertIn("planning.md", rows["implementation phase"])
        self.assertNotIn("milestone-generation", rows["implementation phase"])
        self.assertNotIn("planning.md", rows["generate milestones"])
        self.assertNotIn("planning.md", rows["add a batch"])

    def test_plan_skill_pointer(self):
        body = " ".join(text("skills/plan/SKILL.md").split())
        self.assertIn('`references/milestone-generation.md` "Adding a batch"', body)


if __name__ == "__main__":
    unittest.main()
