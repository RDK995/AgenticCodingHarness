#!/usr/bin/env python3
"""Support for holding new requirements while earlier work is unfinished.

`held-requirements.py [--project PATH] status|next-ids|keep-out`

status    prints `finished`, or `unfinished: <reasons>` when a milestone in
          `.harness/milestones.md` is not DONE or an implement loop is running.
          Read-only: a stale `driver.pid` is left in place.
next-ids  prints `FR<n> AC<m>`, the next ids after the highest in
          `.harness/requirements.md` and `.harness/next-requirements.md`.
keep-out  adds `/.harness/next-requirements.md` to the repository's shared
          `info/exclude` so no checkout's `git add` stages the holding file.
"""
import argparse
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from requirements_ids import functional_requirement_ids  # noqa: E402

HOLDING = "next-requirements.md"
EXCLUDE_LINE = f"/.harness/{HOLDING}"


def load_loop():
    spec = importlib.util.spec_from_file_location(
        "implement_loop", Path(__file__).resolve().parent / "implement-loop.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read(path):
    try:
        return path.read_text()
    except OSError:
        return ""


def unfinished_milestones(project):
    reasons = []
    current = None
    for line in read(project / ".harness" / "milestones.md").splitlines():
        if line.startswith("## "):
            heading = re.match(r"## (M\d+)\b", line)
            current = heading.group(1) if heading else None
        elif current:
            status = re.match(r"\s*Status:\s*(\S+)", line)
            if status:
                if status.group(1) != "DONE":
                    reasons.append(f"{current} is {status.group(1)}")
                current = None
    return reasons


def status(project):
    reasons = unfinished_milestones(project)
    loop = load_loop()
    pid = loop.read_pid(project)
    if pid is not None and loop.is_driver(pid):
        reasons.append(f"an implement loop is running (pid {pid})")
    return "unfinished: " + "; ".join(reasons) if reasons else "finished"


def highest(numbers):
    return max(numbers, default=0)


def next_ids(project):
    files = [project / ".harness" / name for name in ("requirements.md", HOLDING)]
    fr, ac = [], []
    for path in files:
        text = read(path)
        ids, _ = functional_requirement_ids(text)
        fr += [int(i[2:]) for i in ids]
        ac += [int(n) for n in re.findall(r"(?m)^\s*-\s+(?:\*\*)?AC(\d+)\b", text)]
    return f"FR{highest(fr) + 1} AC{highest(ac) + 1}"


def keep_out(project):
    result = subprocess.run(
        ["git", "-C", str(project), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return f"{project} is not inside a git repository; nothing to exclude"
    exclude = Path(result.stdout.strip()) / "info" / "exclude"
    text = read(exclude)
    if EXCLUDE_LINE in text.splitlines():
        return f"{EXCLUDE_LINE} is already present in {exclude}"
    exclude.parent.mkdir(parents=True, exist_ok=True)
    prefix = "" if not text or text.endswith("\n") else "\n"
    with exclude.open("a") as handle:
        handle.write(f"{prefix}{EXCLUDE_LINE}\n")
    return f"added {EXCLUDE_LINE} to {exclude}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", default=".", help="checkout to inspect (default: current directory)")
    parser.add_argument("command", choices=["status", "next-ids", "keep-out"])
    args = parser.parse_args()
    project = Path(args.project).resolve()
    print({"status": status, "next-ids": next_ids, "keep-out": keep_out}[args.command](project))


if __name__ == "__main__":
    main()
