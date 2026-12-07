#!/usr/bin/env python3
"""Start an owner-approved feature split: one branch and worktree per feature.

Reads a JSON split file
`{"features": [{"name", "requirements", "criteria", "why"}, ...]}`, checks
everything first, and either refuses the whole split with one stderr line
(creating nothing) or, per feature, creates `feature/<name>` at the main
checkout's HEAD and a worktree at `<root parent>/<root name>.features/<name>`,
archives inherited earlier-batch state, writes that feature's share of
`.harness/requirements.md` and commits both on the feature branch. Once every
feature exists, the main checkout's full requirements are filed under
`.harness/archive/feature-split/` with a note mapping each id to its feature,
and only that move is committed there.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from requirements_ids import functional_requirement_ids  # noqa: E402

BATCH_STATE = ["milestones.md", "state.json", "tasks", "evidence", "reviews"]
NAME_RE = re.compile(r"^[a-z0-9-]+$")


class Refused(Exception):
    pass


def git(cwd, *args, check=True):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=check)


def split_sections(text):
    """Return [(heading line or None, body text)] splitting on '## ' headings."""
    parts, head, body = [], None, []
    for line in text.splitlines(keepends=True):
        if line.startswith("## "):
            parts.append((head, "".join(body)))
            head, body = line, []
        else:
            body.append(line)
    parts.append((head, "".join(body)))
    return parts


def parse_items(body):
    """Return (preamble, [[subheading or None, id, text]]) for bullets at column 0."""
    items = []
    sub, cur, n = None, None, 0
    pre = []
    for line in body.splitlines(keepends=True):
        if line.startswith("### "):
            sub, cur = line, None
        elif line.startswith("- "):
            n += 1
            m = re.match(r"- (?:\[(FR\d+)\]|\*\*(FR\d+)\*\*|(FR\d+)\s*[:—-]|(AC\d+))", line, re.I)
            ident = next(g for g in m.groups() if g).upper() if m else f"FR{n}"
            cur = [sub, ident, line]
            items.append(cur)
        elif cur is not None:
            cur[2] += line
        elif sub is None:
            pre.append(line)
    return "".join(pre), items


def render(heading, pre, items, keep):
    out = [heading, pre.rstrip("\n") + "\n" if pre.strip() else "\n"]
    last = object()
    for sub, ident, text in items:
        if ident not in keep:
            continue
        if sub is not None and sub is not last:
            out.append("\n" + (sub if sub.endswith("\n") else sub + "\n"))
        last = sub
        out.append(text.rstrip("\n") + "\n")
    return "".join(out) + "\n"


def feature_document(text, frs, acs):
    out = []
    for head, body in split_sections(text):
        if head is None:
            out.append(body)
        elif head.startswith("## Functional Requirements"):
            pre, items = parse_items(body)
            out.append(render(head, pre, items, frs))
        elif head.startswith("## Acceptance Criteria"):
            pre, items = parse_items(body)
            out.append(render(head, pre, items, acs))
        else:
            out.append(head + body)
    return "".join(out)


def load_split(path):
    try:
        data = json.loads(Path(path).read_text())
        features = data["features"]
        for f in features:
            f["name"], f["requirements"], f["criteria"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise Refused(f"split file {path} is unreadable or malformed ({exc.__class__.__name__})")
    if not isinstance(features, list) or len(features) < 2:
        raise Refused("a split needs at least two features; one feature is no split")
    return features


def nearest_existing(path):
    while not path.exists():
        path = path.parent
    return path


def check(root, features, text):
    names = [f["name"] for f in features]
    for name in names:
        if not isinstance(name, str) or not NAME_RE.match(name):
            raise Refused(f"feature name {name!r} must be only lowercase letters, digits and hyphens")
    for name in sorted({n for n in names if names.count(n) > 1}):
        raise Refused(f"feature name {name} is used twice")
    features_dir = root.parent / f"{root.name}.features"
    for name in names:
        ref = f"refs/heads/feature/{name}"
        if git(root, "show-ref", "--verify", "--quiet", ref, check=False).returncode == 0:
            raise Refused(f"branch feature/{name} already exists")
    for name in names:
        if (features_dir / name).exists() or (features_dir / name).is_symlink():
            raise Refused(f"worktree path {features_dir / name} already exists")
    for name in names:
        anc = nearest_existing(features_dir / name)
        if not (anc.is_dir() and os.access(anc, os.W_OK | os.X_OK)):
            raise Refused(f"cannot create worktree under {anc}: not writable")
    fr_ids, _ = functional_requirement_ids(text)
    ac_body = next((b for h, b in split_sections(text) if h and h.startswith("## Acceptance Criteria")), "")
    ac_ids = {i for _, i, _ in parse_items(ac_body)[1]}
    for kind, known, key in (("requirement", fr_ids, "requirements"), ("criterion", ac_ids, "criteria")):
        owners = {}
        for f in features:
            for i in f[key]:
                if i not in known:
                    raise Refused(f"{kind} {i} given to feature {f['name']} is not in the requirements")
                if i in owners:
                    raise Refused(f"{kind} {i} is given to two features ({owners[i]} and {f['name']})")
                owners[i] = f["name"]
        for i in sorted(known - set(owners)):
            raise Refused(f"{kind} {i} is given to no feature")
    return features_dir


def archive_state(wt, name):
    h = wt / ".harness"
    present = [p for p in BATCH_STATE if git(wt, "ls-files", "--", f".harness/{p}").stdout.strip()]
    if not present:
        return
    dest, n = f"before-{name}", 1
    while (h / "archive" / dest).exists():
        n += 1
        dest = f"before-{name}-{n}"
    (h / "archive" / dest).mkdir(parents=True)
    for p in present:
        git(wt, "mv", f".harness/{p}", f".harness/archive/{dest}/{p}")
    git(wt, "commit", "-q", "-m", f"start {name}: archive earlier batch state")


def section_ids(text, prefix):
    body = next((b for h, b in split_sections(text) if h and h.startswith(prefix)), "")
    return [i for _, i, _ in parse_items(body)[1]]


def archive_requirements(root, features, text):
    archive = root / ".harness" / "archive"
    dest, n = "feature-split", 1
    while (archive / dest).exists():
        n += 1
        dest = f"feature-split-{n}"
    rel = f".harness/archive/{dest}"
    (archive / dest).mkdir(parents=True)
    src = ".harness/requirements.md"
    tracked = bool(git(root, "ls-files", "--", src).stdout.strip())
    if tracked:
        git(root, "mv", src, f"{rel}/requirements.md")
    else:
        (root / src).rename(archive / dest / "requirements.md")
    owner = {i: f["name"] for f in features for i in f["requirements"] + f["criteria"]}
    ids = section_ids(text, "## Functional Requirements") + section_ids(text, "## Acceptance Criteria")
    note = "# Feature split\n\n" + "".join(f"- {i} → {owner[i]}\n" for i in ids)
    (archive / dest / "feature-split.md").write_text(note)
    paths = [f"{rel}/requirements.md", f"{rel}/feature-split.md"]
    git(root, "add", "--", *paths)
    if tracked:
        paths.insert(0, src)
    names = ", ".join(f["name"] for f in features)
    git(root, "commit", "-q", "-m", f"split: requirements filed to features {names}", "--", *paths)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("split", help="JSON split file")
    ap.add_argument("--root", default=".", help="main checkout (default: current directory)")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    try:
        features = load_split(args.split)
        try:
            text = (root / ".harness" / "requirements.md").read_text()
        except OSError:
            raise Refused(f"cannot read {root / '.harness' / 'requirements.md'}")
        features_dir = check(root, features, text)
        base = git(root, "rev-parse", "HEAD").stdout.strip()
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    features_dir.mkdir(exist_ok=True)
    for f in features:
        name = f["name"]
        wt = features_dir / name
        git(root, "worktree", "add", "-q", "-b", f"feature/{name}", str(wt), base)
        archive_state(wt, name)
        (wt / ".harness").mkdir(exist_ok=True)
        (wt / ".harness" / "requirements.md").write_text(
            feature_document(text, set(f["requirements"]), set(f["criteria"])))
        git(wt, "add", ".harness/requirements.md")
        git(wt, "commit", "-q", "-m", f"start {name}: requirements for this feature")
        print(f"feature/{name} {wt}")
    archive_requirements(root, features, text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
