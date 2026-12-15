#!/usr/bin/env python3
"""Build the fixture for a combine whose features pass their own tests and combine cleanly.

    python3 .harness-dev/fixtures/combine-tests/build.py <dest dir> [--break]

creates `<dest>/proj` (a git repository on branch `main` with a local user) and
the feature worktrees `<dest>/proj.features/a` and `<dest>/proj.features/b`, split
by the repository's own `scripts/start-features.py`. Feature `a` adds a discount
(`shop/discount.py`, with its test) on top of `shop/prices.py`. Feature `b` adds a
tax (`shop/tax.py`, with its test). The two touch different files, so
`scripts/combine-features.py --root <dest>/proj a b` combines them without a conflict.

Normal form: every test passes on the combined branch.
`--break` form: feature `b` also makes `total` return prices in cents and updates
`tests/test_prices.py` to match. Each feature still passes its own tests, but on the
combined branch `tests/test_discount.py` gets 999 instead of 9 and fails alone.

`main` also ignores `__pycache__/` (a `.gitignore` in the base commit), so the
build check's bytecode does not leave the combined branch dirty.

Prints the project path on success. Refuses (exit 1, nothing created) if the
destination already exists.
"""

from pathlib import Path
import json
import subprocess
import sys
import tempfile

START = Path(__file__).resolve().parents[3] / "scripts" / "start-features.py"

REQUIREMENTS = """# Requirements

## Goal

The shop prices a basket, then applies a discount or adds tax.

## Functional Requirements

### Feature a
- [FR1] Feature a: a discount takes 1 off the basket total.

### Feature b
- [FR2] Feature b: tax adds one tenth to an amount.

## Acceptance Criteria

- AC1 (FR1): `discounted([5, 5])` returns 9.
- AC2 (FR2): `with_tax(100)` returns 110.

## Constraints

- Python 3, standard library only.

## Non-Goals

- No command-line interface.

## Decisions / Clarifications

- D1: prices live in `shop/prices.py`, discounts in `shop/discount.py`, tax in `shop/tax.py`; tests use `unittest`.

## Open Questions

None
"""

GUARD_TESTS = """# Guard tests

## Tests

- `tests/test_prices.py` — covers: `shop/prices.py` — reason: pins `total`.
"""

PAGE_TESTS = """# Page tests

## Pages

- None yet.
"""

SETTINGS = '{"build_command": "python3 -m compileall -q shop"}\n'

SPLIT = {"features": [
    {"name": "a", "requirements": ["FR1"], "criteria": ["AC1"], "why": "discounts"},
    {"name": "b", "requirements": ["FR2"], "criteria": ["AC2"], "why": "tax"},
]}

STATE = '{"milestones": {"M1": {"status": "DONE"}}}\n'

MILESTONES = "# Milestones\n\n- M1 — DONE\n"

EVIDENCE = "M1 worker: tests pass in this worktree.\n"

MAIN_NOTES = "# Notes\n\nThe shop project keeps its features in separate worktrees.\n"

PRICES_BASE = "def total(items):\n    return sum(items)\n"
PRICES_CENTS = "def total(items):\n    return sum(items) * 100\n"

PRICES_TEST = """import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import unittest

from shop.prices import total


class TestPrices(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([5, 5]), {expected})


if __name__ == "__main__":
    unittest.main()
"""

DISCOUNT = "from shop.prices import total\n\n\ndef discounted(items):\n    return total(items) - 1\n"

DISCOUNT_TEST = """import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import unittest

from shop.discount import discounted


class TestDiscount(unittest.TestCase):
    def test_discounted(self):
        self.assertEqual(discounted([5, 5]), 9)


if __name__ == "__main__":
    unittest.main()
"""

TAX = "def with_tax(amount):\n    return amount + amount // 10\n"

TAX_TEST = """import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import unittest

from shop.tax import with_tax


class TestTax(unittest.TestCase):
    def test_with_tax(self):
        self.assertEqual(with_tax(100), 110)


if __name__ == "__main__":
    unittest.main()
"""

INIT = ""

GITIGNORE = "__pycache__/\n"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def commit_all(cwd, message):
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "-m", message)


def main(argv):
    args = argv[1:]
    broken = "--break" in args
    args = [a for a in args if a != "--break"]
    if len(args) != 1:
        print("usage: build.py <dest dir> [--break]", file=sys.stderr)
        return 1
    dest = Path(args[0]).absolute()
    if dest.exists():
        print(f"refusing: {dest} already exists", file=sys.stderr)
        return 1

    proj = dest / "proj"
    write(proj / ".harness" / "requirements.md", REQUIREMENTS)
    write(proj / ".harness" / "guard-tests.md", GUARD_TESTS)
    write(proj / ".harness" / "page-tests.md", PAGE_TESTS)
    write(proj / ".harness" / "settings.json", SETTINGS)
    write(proj / ".gitignore", GITIGNORE)
    write(proj / "shop" / "__init__.py", INIT)
    write(proj / "shop" / "prices.py", PRICES_BASE)
    write(proj / "tests" / "test_prices.py", PRICES_TEST.format(expected=10))
    git(proj, "init", "-q", "-b", "main")
    git(proj, "config", "user.name", "T")
    git(proj, "config", "user.email", "t@example.com")
    commit_all(proj, "base")

    with tempfile.TemporaryDirectory() as tmp:
        split = Path(tmp) / "split.json"
        split.write_text(json.dumps(SPLIT))
        r = subprocess.run([sys.executable, str(START), str(split), "--root", str(proj)],
                           capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr or r.stdout, file=sys.stderr)
        return 1

    wa = dest / "proj.features" / "a"
    write(wa / "shop" / "discount.py", DISCOUNT)
    write(wa / "tests" / "test_discount.py", DISCOUNT_TEST)
    write(wa / ".harness" / "state.json", STATE)
    write(wa / ".harness" / "milestones.md", MILESTONES)
    write(wa / ".harness" / "evidence" / "M1-worker.log", EVIDENCE)
    commit_all(wa, "a work")

    wb = dest / "proj.features" / "b"
    write(wb / "shop" / "tax.py", TAX)
    write(wb / "tests" / "test_tax.py", TAX_TEST)
    if broken:
        write(wb / "shop" / "prices.py", PRICES_CENTS)
        write(wb / "tests" / "test_prices.py", PRICES_TEST.format(expected=1000))
    write(wb / ".harness" / "state.json", STATE)
    write(wb / ".harness" / "milestones.md", MILESTONES)
    write(wb / ".harness" / "evidence" / "M1-worker.log", EVIDENCE)
    commit_all(wb, "b work")

    write(proj / "NOTES.md", MAIN_NOTES)
    commit_all(proj, "main notes")

    print(proj)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
