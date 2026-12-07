#!/usr/bin/env python3
"""Black-box tests for the combine-tests fixture builder (.harness-dev/fixtures/combine-tests/build.py)."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "combine-features.py"


class TestCombineTestsFixture(unittest.TestCase):
    """M7-AC3 / M7-AC4 fixture: two features that combine with no conflict; `--break` fails one test."""

    BUILD = ROOT / ".harness-dev" / "fixtures" / "combine-tests" / "build.py"

    def build(self, dest, *extra):
        return subprocess.run([sys.executable, str(self.BUILD), str(dest), *extra],
                              capture_output=True, text=True)

    def run_tests_in(self, cwd):
        """Run every tests/*.py under cwd with `python3 <file>`; return {file name: exit status}.

        PYTHONDONTWRITEBYTECODE keeps __pycache__ out of the worktree, so the combine
        does not see the test runs as uncommitted changes.
        """
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        results = {}
        for f in sorted((Path(cwd) / "tests").glob("test_*.py")):
            r = subprocess.run([sys.executable, f"tests/{f.name}"], cwd=cwd, env=env,
                               capture_output=True, text=True)
            results[f.name] = r.returncode
        return results

    def check_form(self, extra, broken):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dest = Path(tmp.name) / "fixture"
        r = self.build(dest, *extra)
        self.assertEqual(r.returncode, 0, r.stderr)
        proj = Path(r.stdout.strip())
        self.assertEqual(proj, dest / "proj")

        for name in ("a", "b"):
            wt = dest / "proj.features" / name
            self.assertTrue(wt.is_dir(), f"no worktree for feature {name}")
            results = self.run_tests_in(wt)
            self.assertTrue(results, f"feature {name} has no tests")
            for f, code in results.items():
                self.assertEqual(code, 0, f"feature {name}: tests/{f} fails in its own worktree")

        c = subprocess.run([sys.executable, str(SCRIPT), "--root", str(proj), "a", "b"],
                           capture_output=True, text=True)
        self.assertEqual(c.returncode, 0, c.stdout + c.stderr)

        # Bytecode is allowed here: the build check writes it, and the project must ignore it.
        t = subprocess.run([sys.executable, str(SCRIPT), "--root", str(proj), "--test"],
                           capture_output=True, text=True)
        self.assertEqual(t.returncode, 5 if broken else 0, t.stdout + t.stderr)
        porcelain = subprocess.run(["git", "status", "--porcelain"], cwd=proj,
                                   capture_output=True, text=True, check=True).stdout
        self.assertEqual(porcelain, "", f"combined branch is not clean after --test:\n{porcelain}")

        results = self.run_tests_in(proj)
        self.assertEqual(set(results), {"test_prices.py", "test_discount.py", "test_tax.py"})
        if broken:
            self.assertNotEqual(results["test_discount.py"], 0, "combined test_discount.py should fail")
            self.assertEqual(results["test_prices.py"], 0, results)
            self.assertEqual(results["test_tax.py"], 0, results)
        else:
            self.assertEqual(results, {"test_prices.py": 0, "test_discount.py": 0, "test_tax.py": 0})

    def test_normal_form_combines_and_every_test_passes(self):
        self.check_form([], broken=False)

    def test_break_form_fails_only_the_discount_test_on_the_combined_branch(self):
        self.check_form(["--break"], broken=True)

    def test_second_build_into_same_destination_refuses(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dest = Path(tmp.name) / "fixture"
        self.assertEqual(self.build(dest).returncode, 0)
        r = self.build(dest)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
