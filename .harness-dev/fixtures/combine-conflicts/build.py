#!/usr/bin/env python3
"""Build the fixture for a combine that stops on a list and on a function.

    python3 .harness-dev/fixtures/combine-conflicts/build.py <dest dir>

creates `<dest>/proj` (a git repository on branch `main` with a local user) and
the feature worktrees `<dest>/proj.features/a` and `<dest>/proj.features/b`, split
by the repository's own `scripts/start-features.py`. Features `a` and `b` each add
a different payment method to the same list (`shop/methods.py`, a mechanical
conflict) and change the same function's return value differently (`shop/fees.py`,
a real conflict). `scripts/combine-features.py --root <dest>/proj a b` therefore
stops with exit 4 on exactly those two files.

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

The shop takes cards and vouchers, and each charges its own fee.

## Functional Requirements

### Feature a
- [FR1] Feature a: the shop accepts cards and charges a 2% card fee.

### Feature b
- [FR2] Feature b: the shop accepts vouchers and charges a 5% voucher fee.

## Acceptance Criteria

- AC1 (FR1): `fee(100)` returns 2 and `"card"` is an accepted payment method.
- AC2 (FR2): `fee(100)` returns 5 and `"voucher"` is an accepted payment method.

## Constraints

- Python 3, standard library only.

## Non-Goals

- No command-line interface.

## Decisions / Clarifications

- D1: payment methods live in `shop/methods.py`, fees in `shop/fees.py`; tests use `unittest`.

## Open Questions

None
"""

GUARD_TESTS = """# Guard tests

## Tests

- None yet.
"""

PAGE_TESTS = """# Page tests

## Pages

- None yet.
"""

METHODS_BASE = 'METHODS = [\n    "cash",\n]\n'
FEE_BASE = "def fee(amount):\n    return 0\n"

SPLIT = {"features": [
    {"name": "a", "requirements": ["FR1"], "criteria": ["AC1"], "why": "card payments"},
    {"name": "b", "requirements": ["FR2"], "criteria": ["AC2"], "why": "voucher payments"},
]}

STATE = '{"milestones": {"M1": {"status": "DONE"}}}\n'


def methods_with(method):
    return f'METHODS = [\n    "cash",\n    "{method}",\n]\n'


def fee_with(percent):
    return f"def fee(amount):\n    return amount * {percent} // 100\n"


def feature_test(name, method, percent):
    return (
        "import unittest\n"
        "\n"
        "from shop.fees import fee\n"
        "from shop.methods import METHODS\n"
        "\n"
        f"\nclass Test{name.upper()}(unittest.TestCase):\n"
        f"    def test_fee(self):\n"
        f"        self.assertEqual(fee(100), {percent})\n"
        "\n"
        f"    def test_method(self):\n"
        f'        self.assertIn("{method}", METHODS)\n'
    )


FEATURE_EDITS = {
    "a": {"method": "card", "percent": 2},
    "b": {"method": "voucher", "percent": 5},
}


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def commit_all(cwd, message):
    git(cwd, "add", "-A")
    git(cwd, "commit", "-q", "-m", message)


def main(argv):
    if len(argv) != 2:
        print("usage: build.py <dest dir>", file=sys.stderr)
        return 1
    dest = Path(argv[1]).absolute()
    if dest.exists():
        print(f"refusing: {dest} already exists", file=sys.stderr)
        return 1

    proj = dest / "proj"
    write(proj / ".harness" / "requirements.md", REQUIREMENTS)
    write(proj / ".harness" / "guard-tests.md", GUARD_TESTS)
    write(proj / ".harness" / "page-tests.md", PAGE_TESTS)
    write(proj / "shop" / "methods.py", METHODS_BASE)
    write(proj / "shop" / "fees.py", FEE_BASE)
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

    for name, edit in FEATURE_EDITS.items():
        wt = dest / "proj.features" / name
        write(wt / "shop" / "methods.py", methods_with(edit["method"]))
        write(wt / "shop" / "fees.py", fee_with(edit["percent"]))
        write(wt / "tests" / f"test_{name}.py", feature_test(name, edit["method"], edit["percent"]))
        write(wt / ".harness" / "state.json", STATE)
        commit_all(wt, f"{name} work")

    print(proj)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
