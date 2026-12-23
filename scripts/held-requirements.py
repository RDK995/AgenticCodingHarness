#!/usr/bin/env python3
"""Support for holding new requirements while earlier work is unfinished.

`held-requirements.py [--project PATH] status|next-ids|keep-out|fold`

status    prints `finished`, or `unfinished: <reasons>` when a milestone in
          `.harness/milestones.md` is not DONE or an implement loop is running.
          Read-only: a stale `driver.pid` is left in place.
next-ids  prints `FR<n> AC<m>`, the next ids after the highest in
          `.harness/requirements.md` and `.harness/next-requirements.md`.
keep-out  adds `/.harness/next-requirements.md` to the repository's shared
          `info/exclude` so no checkout's `git add` stages the holding file.
fold      moves the holding file into `.harness/requirements.md`, adding lines
          only, and removes it. Exits 1, changing nothing, when earlier work is
          unfinished, either file has open questions or the ids would clash.
          Runs no git command.
"""
import argparse
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from requirements_doc import ITEM_SECTIONS, items, lines_of  # noqa: E402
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
            heading = re.match(r"## (M\d+[a-z]?)\b", line)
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


class Refused(Exception):
    pass


def item_ids(text):
    """[(section heading, id)] for the FR and AC ids in their own sections."""
    lines = lines_of(text)
    found = [(it["section"], it["id"]) for it in items(lines)
             if it["section"].startswith(ITEM_SECTIONS[0]) and it["id"].startswith("FR")]
    section = ""
    for line in lines:
        if line.startswith("## "):
            section = line.strip()
        elif section.startswith(ITEM_SECTIONS[1]):
            ac = re.match(r"-\s+(?:\*\*|\[)?(AC\d+)\b", line)
            if ac:
                found.append((section, ac.group(1)))
    return found


def sections(lines):
    """(preamble, [(heading line, body)]), split at the `## ` headings."""
    heads = [i for i, line in enumerate(lines) if line.startswith("## ")] + [len(lines)]
    return lines[:heads[0]], [(lines[a], lines[a + 1:b]) for a, b in zip(heads, heads[1:])]


def trimmed(body):
    """The body without outer blank lines, ending in a newline; [] if empty or `None`."""
    filled = [i for i, line in enumerate(body) if line.strip()]
    if not filled:
        return []
    out = body[filled[0]:filled[-1] + 1]
    if "".join(out).strip() == "None":
        return []
    if not out[-1].endswith(("\n", "\r")):
        out[-1] += "\n"
    return out


def merged(old, holding):
    """`old` with the holding file's section bodies added; no line of `old` is changed."""
    preamble, parts = sections(lines_of(holding))
    title = next((i for i, line in enumerate(preamble) if line.startswith("# ")), None)
    if title is not None:
        del preamble[title]
    additions = {}
    for head, body in [("## Goal\n", preamble)] + parts:
        body = trimmed(body)
        if body and head.strip() != "## Open Questions":
            block = additions.setdefault(head.strip(), [])
            block += (["\n"] if block else []) + body

    lines = lines_of(old)
    if lines and not lines[-1].endswith(("\n", "\r")):
        lines[-1] += "\n"
    for head, body in additions.items():
        heads = [i for i, line in enumerate(lines) if line.startswith("## ")]
        start = next((i for i in heads if lines[i].strip() == head), None)
        if start is None:
            at = next(i for i in heads if lines[i].strip() == "## Open Questions")
            new = [head + "\n", "\n"] + body + ["\n"]
        else:
            at = next((i for i in heads if i > start), len(lines))
            # Step back over the section's trailing blank lines.
            at = max((i + 1 for i in range(start, at) if lines[i].strip()), default=at)
            new = body
        if lines[at - 1].strip():
            new = ["\n"] + new
        lines[at:at] = new
    return "".join(lines)


def check_merge(old, holding, new):
    """Refuse unless `new` keeps every old line and holds each id of both files once."""
    ids = [ident for _, ident in item_ids(holding)]
    repeated = sorted(i for i, n in Counter(ids).items() if n > 1)
    if repeated:
        raise Refused(f"ids repeated in {HOLDING}: {', '.join(repeated)}")
    old_fr = functional_requirement_ids(old)[0]
    present = sorted(set(ids) & (old_fr | {ident for _, ident in item_ids(old)}))
    if present:
        raise Refused(f"ids already in requirements.md: {', '.join(present)}")
    rest = iter(new.splitlines())
    if not all(line in rest for line in old.splitlines()):
        raise Refused("the merged text would change existing lines of requirements.md")
    if (Counter(item_ids(new)) != Counter(item_ids(old)) + Counter(item_ids(holding))
            or functional_requirement_ids(new)[0] != old_fr | functional_requirement_ids(holding)[0]):
        raise Refused("merging would change FR or AC ids (label every requirement as [FR<n>])")


def write_atomically(path, data, mode):
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        os.chmod(temporary, mode)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def fold_in(project):
    holding_path = project / ".harness" / HOLDING
    path = project / ".harness" / "requirements.md"
    if not holding_path.exists():
        raise Refused(f"there is no holding file (.harness/{HOLDING})")
    state = status(project)
    if state != "finished":
        raise Refused(f"earlier work is {state}")
    # Bytes, not read_text, so existing line endings are written back as they were.
    holding = holding_path.read_bytes().decode()
    exists = path.exists()
    old = path.read_bytes().decode() if exists else ""
    questions = ["".join(body).strip() for head, body in sections(lines_of(holding))[1]
                 if head.strip() == "## Open Questions"]
    if not questions or any(q != "None" for q in questions):
        raise Refused(f"Open Questions in {HOLDING} is not None")
    if exists and load_loop().section_body(old, "Open Questions") != "None":
        raise Refused("Open Questions in requirements.md is not None")
    new = merged(old, holding) if exists else holding
    check_merge(old, holding, new)
    write_atomically(path, new.encode(), (path if exists else holding_path).stat().st_mode & 0o777)
    holding_path.unlink()
    ids = [ident for _, ident in item_ids(holding)]
    return f"folded .harness/{HOLDING} into .harness/requirements.md: {', '.join(ids) or 'no new ids'}"


def fold(project):
    """(exit status, the one line to print)."""
    try:
        return 0, fold_in(project)
    except Refused as error:
        return 1, f"not folded: {error}"
    except (OSError, UnicodeError) as error:
        return 1, f"cannot fold: {error}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", default=".", help="checkout to inspect (default: current directory)")
    parser.add_argument("command", choices=["status", "next-ids", "keep-out", "fold"])
    args = parser.parse_args()
    project = Path(args.project).resolve()
    if args.command == "fold":
        code, message = fold(project)
        print(message)
        return code
    print({"status": status, "next-ids": next_ids, "keep-out": keep_out}[args.command](project))
    return 0


if __name__ == "__main__":
    sys.exit(main())
