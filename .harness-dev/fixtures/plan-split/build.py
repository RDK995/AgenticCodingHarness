#!/usr/bin/env python3
"""Build the two fixture repositories for the /harness:plan feature-split run.

    python3 .harness-dev/fixtures/plan-split/build.py <dest dir>

creates `<dest>/independent/` and `<dest>/dependent/`, each a git repository on
branch `main` with a local user, holding one commit: a tiny source file and an
agreed `.harness/requirements.md` (`## Open Questions` = None). There is no
milestones.md, state.json or architecture.md, so `/harness:plan` reaches its
feature-split decision on the first pass.

- `independent`: two unrelated groups. FR1-FR2 + AC1 are about temperature
  conversion; FR3 + AC2 are about turning a title into a URL slug. No criterion
  spans both groups, so the planner should suggest a split.
- `dependent`: FR2 consumes FR1's output and AC1 spans both, so the planner
  should plan it as one piece and suggest nothing.

Refuses (exit 1, nothing created) if either directory already exists.
"""

from pathlib import Path
import subprocess
import sys

COMMON_TAIL = """
## Constraints

- Python 3, standard library only.

## Non-Goals

- No command-line interface.

## Decisions / Clarifications

- D1: functions live in `app.py`; tests use `unittest`.

## Open Questions

None
"""

INDEPENDENT = """# Requirements

## Goal

Add two small, unrelated helpers to `app.py`.

## Functional Requirements

### Temperature conversion
- [FR1] Provide `c_to_f(celsius)` returning the temperature in Fahrenheit.
- [FR2] Provide `f_to_c(fahrenheit)` returning the temperature in Celsius.

### Slugs
- [FR3] Provide `slugify(title)` returning the title lower-cased, with runs of
  non-alphanumeric characters replaced by a single hyphen and no leading or
  trailing hyphen.

## Acceptance Criteria

- AC1 (FR1-FR2): `c_to_f(100)` returns `212.0` and `f_to_c(32)` returns `0.0`,
  shown by a unit test.
- AC2 (FR3): `slugify("Hello, World!")` returns `"hello-world"`, shown by a unit
  test.
""" + COMMON_TAIL

DEPENDENT = """# Requirements

## Goal

Add a tiny CSV totaller to `app.py`.

## Functional Requirements

- [FR1] Provide `parse_rows(text)` returning a list of `(name, amount)` tuples
  from `name,amount` lines, `amount` as an int.
- [FR2] Provide `total(text)` that calls `parse_rows(text)` and returns the sum
  of the amounts it produced.

## Acceptance Criteria

- AC1 (FR1-FR2): `total("a,2\\nb,3")` returns `5`, and `parse_rows("a,2")`
  returns `[("a", 2)]`, shown by a unit test.
""" + COMMON_TAIL

SOURCE = '"""Fixture application module."""\n\n\ndef hello():\n    return "hello"\n'


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def build(repo, requirements):
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.name", "Fixture")
    git(repo, "config", "user.email", "fixture@example.com")
    (repo / "app.py").write_text(SOURCE)
    (repo / ".harness").mkdir()
    (repo / ".harness" / "requirements.md").write_text(requirements)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "fixture: agreed requirements")


def main(argv):
    if len(argv) != 2:
        print("usage: build.py <dest dir>", file=sys.stderr)
        return 2
    dest = Path(argv[1]).resolve()
    repos = {"independent": INDEPENDENT, "dependent": DEPENDENT}
    for name in repos:
        if (dest / name).exists():
            print(f"refused: {dest / name} already exists", file=sys.stderr)
            return 1
    for name, text in repos.items():
        build(dest / name, text)
        print(dest / name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
