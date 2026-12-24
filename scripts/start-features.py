#!/usr/bin/env python3
"""Start an owner-approved feature split: one branch and worktree per feature.

Reads a JSON split file
`{"features": [{"name", "requirements", "criteria", "why"}, ...]}`, checks
everything first, and either refuses the whole split with one stderr line
(creating nothing) or, per feature, creates `feature/<name>` at the main
checkout's HEAD and a worktree at `<root parent>/<root name>.features/<name>`,
archives inherited earlier-batch state, writes that feature's share of
`.harness/requirements.md` and commits both on the feature branch. Once every
feature exists, the split's requirements are filed under
`.harness/archive/feature-split/` with a note mapping each id to its feature,
and only that change is committed in the main checkout. Normally that is the
whole requirements file; when `.harness/state.json` shows an existing plan, the
split covers only the new batch (ids no milestone owns) and the owned ids stay
in `.harness/requirements.md`: only the split items' lines are cut from it, and every
other line (headings, section intros, notes) stays exactly as it was. That is checked
before anything is created; a split that would change any other line, or renumber a
remaining unlabelled requirement, is refused.

With `--held` the requirements come from the holding file
`.harness/next-requirements.md` instead, one feature is enough, and every id in it
must be given to a feature; the existing plan is not consulted. Branches start at
the main branch (`origin/HEAD`, else `main`, else `master`), never at HEAD, and
worktrees sit beside the main checkout even when `--root` is a feature worktree.
Each feature branch also archives main's requirements with the earlier-batch state
and files the whole holding file and its id note under
`.harness/archive/held-<first feature>/`. The only change to `--root` is that the
holding file is deleted, after every feature is committed.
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
from requirements_doc import remove_items, removal_problems  # noqa: E402

HOLDING = "next-requirements.md"
BATCH_STATE = ["milestones.md", "state.json", "tasks", "evidence", "reviews"]
NAME_RE = re.compile(r"^[a-z0-9-]+$")
CITE_RE = re.compile(r"FR(\d+)(?:\s*[-\u2013]\s*FR(\d+))?", re.I)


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
            m = EXPLICIT.match(line)
            ident = next(g for g in m.groups() if g).upper() if m else f"FR{n}"
            cur = [sub, ident, line]
            items.append(cur)
        elif cur is not None:
            cur[2] += line
        elif sub is None:
            pre.append(line)
    return "".join(pre), items


EXPLICIT = re.compile(r"- (?:\[(FR\d+)\]|\*\*(FR\d+)\*\*|(FR\d+)\s*[:—-]|(AC\d+))", re.I)


def render(heading, pre, items, keep, label=False):
    """Keep only the items in `keep`. With label=True an unlabelled (legacy) item is
    written as `- [FR<n>] ...` so its position-based id survives the subset."""
    out = [heading, pre.rstrip("\n") + "\n" if pre.strip() else "\n"]
    last = object()
    for sub, ident, text in items:
        if ident not in keep:
            continue
        if sub is not None and sub is not last:
            out.append("\n" + (sub if sub.endswith("\n") else sub + "\n"))
        last = sub
        if label and not EXPLICIT.match(text):
            text = f"- [{ident}] " + text[2:]
        out.append(text.rstrip("\n") + "\n")
    return "".join(out) + "\n"


def feature_document(text, frs, acs):
    out = []
    for head, body in split_sections(text):
        if head is None:
            out.append(body)
        elif head.startswith("## Functional Requirements"):
            pre, items = parse_items(body)
            out.append(render(head, pre, items, frs, label=True))
        elif head.startswith("## Acceptance Criteria"):
            pre, items = parse_items(body)
            out.append(render(head, pre, items, acs))
        else:
            out.append(head + body)
    return "".join(out)


def load_split(path, held=False):
    try:
        data = json.loads(Path(path).read_text())
        features = data["features"]
        for f in features:
            f["name"], f["requirements"], f["criteria"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise Refused(f"split file {path} is unreadable or malformed ({exc.__class__.__name__})")
    if held:
        if not isinstance(features, list) or not features:
            raise Refused("a split of the holding file needs at least one feature")
    elif not isinstance(features, list) or len(features) < 2:
        raise Refused("a split needs at least two features; one feature is no split")
    return features


def nearest_existing(path):
    while not path.exists():
        path = path.parent
    return path


def owned_ids(root, text):
    """Return ({FR id: milestone}, {criterion ids}) already owned by the existing plan."""
    path = root / ".harness" / "state.json"
    if not path.exists():
        return {}, set()
    try:
        reqs = json.loads(path.read_text()).get("requirements", {})
        if not isinstance(reqs, dict):
            raise TypeError("requirements is not an object")
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        raise Refused(f"cannot read the existing plan {path} ({exc.__class__.__name__})")
    fr_ids, _ = functional_requirement_ids(text)
    owned_frs = {i: str(m) for i, m in reqs.items() if i in fr_ids}
    if not owned_frs:
        return {}, set()
    owned_nums = {int(i[2:]) for i in owned_frs}
    owned_acs = set()
    for ident, body in ((i, t) for _, i, t in parse_items(ac_section(text))[1]):
        label = EXPLICIT.match(body)
        if label and not label.group(4):
            # A criterion labelled by its requirement (`- FR3:`) belongs to that
            # requirement alone; other ids its text cites are only references.
            # An unlabelled bullet's position-based `FR<n>` is not such a label.
            if ident in owned_frs:
                owned_acs.add(ident)
            continue
        cited = [(int(a), int(b or a)) for a, b in CITE_RE.findall(body)]
        if not cited or any(lo <= n <= hi for lo, hi in cited for n in owned_nums):
            owned_acs.add(ident)
    return owned_frs, owned_acs


def ac_section(text):
    return next((b for h, b in split_sections(text) if h and h.startswith("## Acceptance Criteria")), "")


def main_checkout(root):
    """The main checkout of root's repository; feature worktrees sit beside it."""
    r = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir", check=False)
    if r.returncode != 0:
        raise Refused(f"{root} is not inside a git repository")
    common = Path(r.stdout.strip()).resolve()
    return common.parent if common.name == ".git" else root


def main_branch_commit(root):
    origin = git(root, "symbolic-ref", "--quiet", "refs/remotes/origin/HEAD", check=False).stdout.strip()
    if origin:
        refs = ["refs/heads/" + origin.removeprefix("refs/remotes/origin/"), origin]
    else:
        refs = ["refs/heads/main", "refs/heads/master"]
    for ref in refs:
        r = git(root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", check=False)
        if r.returncode == 0:
            return r.stdout.strip()
    raise Refused(f"cannot find the main branch (no {' or '.join(refs)})")


def read_holding(root):
    """Return the holding file as (bytes, text)."""
    path = root / ".harness" / HOLDING
    try:
        data = path.read_bytes()
        text = data.decode()
    except (OSError, UnicodeDecodeError) as exc:
        raise Refused(f"cannot read {path} ({exc.__class__.__name__})")
    if git(root, "ls-files", "--", f".harness/{HOLDING}").stdout.strip():
        raise Refused(f"{path} is tracked by git; removing it would change a tracked file")
    return data, text


def check(root, features, text, features_dir, held=False):
    names = [f["name"] for f in features]
    for name in names:
        if not isinstance(name, str) or not NAME_RE.match(name):
            raise Refused(f"feature name {name!r} must be only lowercase letters, digits and hyphens")
    for name in sorted({n for n in names if names.count(n) > 1}):
        raise Refused(f"feature name {name} is used twice")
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
    ac_ids = {i for _, i, _ in parse_items(ac_section(text))[1]}
    owned_frs, owned_acs = ({}, set()) if held else owned_ids(root, text)
    for kind, known, key, owned in (("requirement", fr_ids, "requirements", set(owned_frs)),
                                    ("criterion", ac_ids, "criteria", owned_acs)):
        owners = {}
        for f in features:
            for i in f[key]:
                if i in owned:
                    where = f"milestone {owned_frs[i]} of the existing plan" if kind == "requirement" \
                        else "the existing plan"
                    raise Refused(f"{kind} {i} already belongs to {where}")
                if i not in known:
                    raise Refused(f"{kind} {i} given to feature {f['name']} is not in the requirements")
                if i in owners:
                    raise Refused(f"{kind} {i} is given to two features ({owners[i]} and {f['name']})")
                owners[i] = f["name"]
        for i in sorted(known - owned - set(owners)):
            raise Refused(f"{kind} {i} is given to no feature")


def free_name(parent, stem):
    """`stem`, or `stem-2`, `stem-3`... whichever does not yet exist under parent."""
    dest, n = stem, 1
    while (parent / dest).exists():
        n += 1
        dest = f"{stem}-{n}"
    return dest


def archive_state(wt, name, batch_state=BATCH_STATE):
    h = wt / ".harness"
    present = [p for p in batch_state if git(wt, "ls-files", "--", f".harness/{p}").stdout.strip()]
    if not present:
        return
    dest = free_name(h / "archive", f"before-{name}")
    (h / "archive" / dest).mkdir(parents=True)
    for p in present:
        git(wt, "mv", f".harness/{p}", f".harness/archive/{dest}/{p}")
    git(wt, "commit", "-q", "-m", f"start {name}: archive earlier batch state")


def section_ids(text, prefix):
    body = next((b for h, b in split_sections(text) if h and h.startswith(prefix)), "")
    return [i for _, i, _ in parse_items(body)[1]]


def remaining_text(text, ids):
    """Main's document after a split of part of it: only the split items' lines are cut."""
    return remove_items(text, set(ids))


def check_remaining(root, features, text):
    """Refuse a split that would change any line of main's document other than the
    split features' own requirement and criterion lines."""
    if not owned_ids(root, text)[0]:
        return  # the whole document is filed under the archive, unchanged
    ids = {i for f in features for i in f["requirements"] + f["criteria"]}
    problems = removal_problems(text, remaining_text(text, ids), ids)
    if problems:
        raise Refused(f"the split would change main's requirements beyond the split items: {problems[0]}")


def owners(features):
    return {i: f["name"] for f in features for i in f["requirements"] + f["criteria"]}


def split_note(features, text):
    owner = owners(features)
    ids = [i for i in section_ids(text, "## Functional Requirements") + section_ids(text, "## Acceptance Criteria")
           if i in owner]
    return "# Feature split\n\n" + "".join(f"- {i} → {owner[i]}\n" for i in ids)


def file_held_batch(wt, features, data, text):
    """File the whole holding file and its note; identical on every feature branch."""
    archive = wt / ".harness" / "archive"
    dest = free_name(archive, f"held-{features[0]['name']}")
    (archive / dest).mkdir(parents=True)
    (archive / dest / "requirements.md").write_bytes(data)
    (archive / dest / "feature-split.md").write_text(split_note(features, text))
    git(wt, "add", "--", f".harness/archive/{dest}")


def archive_requirements(root, features, text):
    archive = root / ".harness" / "archive"
    dest = free_name(archive, "feature-split")
    rel = f".harness/archive/{dest}"
    (archive / dest).mkdir(parents=True)
    src = ".harness/requirements.md"
    tracked = bool(git(root, "ls-files", "--", src).stdout.strip())
    owner = owners(features)
    owned_frs, owned_acs = owned_ids(root, text)
    if owned_frs:
        (archive / dest / "requirements.md").write_text(feature_document(text, set(owner), set(owner)))
        (root / src).write_text(remaining_text(text, owner))
    elif tracked:
        git(root, "mv", src, f"{rel}/requirements.md")
    else:
        (root / src).rename(archive / dest / "requirements.md")
    (archive / dest / "feature-split.md").write_text(split_note(features, text))
    paths = [f"{rel}/requirements.md", f"{rel}/feature-split.md"]
    git(root, "add", "--", *paths)
    if tracked:
        paths.insert(0, src)
    names = ", ".join(f["name"] for f in features)
    git(root, "commit", "-q", "-m", f"split: requirements filed to features {names}", "--", *paths)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("split", help="JSON split file")
    ap.add_argument("--root", default=".",
                    help="checkout to start from (default: current directory): the main checkout, "
                         "or with --held also a feature worktree")
    ap.add_argument("--held", action="store_true",
                    help=f"start features from .harness/{HOLDING}, branched from the main branch")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    try:
        features = load_split(args.split, args.held)
        if args.held:
            main_root = main_checkout(root)
            data, text = read_holding(root)
        else:
            main_root = root
            try:
                text = (root / ".harness" / "requirements.md").read_text()
            except OSError:
                raise Refused(f"cannot read {root / '.harness' / 'requirements.md'}")
        features_dir = main_root.parent / f"{main_root.name}.features"
        check(root, features, text, features_dir, args.held)
        if args.held:
            base = main_branch_commit(root)
        else:
            check_remaining(root, features, text)
            base = git(root, "rev-parse", "HEAD").stdout.strip()
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 1
    features_dir.mkdir(exist_ok=True)
    for f in features:
        name = f["name"]
        wt = features_dir / name
        git(root, "worktree", "add", "-q", "-b", f"feature/{name}", str(wt), base)
        # in held mode main's requirements.md is an earlier batch's document too
        archive_state(wt, name, BATCH_STATE + ["requirements.md"] if args.held else BATCH_STATE)
        (wt / ".harness").mkdir(exist_ok=True)
        (wt / ".harness" / "requirements.md").write_text(
            feature_document(text, set(f["requirements"]), set(f["criteria"])))
        git(wt, "add", ".harness/requirements.md")
        if args.held:
            file_held_batch(wt, features, data, text)
        git(wt, "commit", "-q", "-m", f"start {name}: requirements for this feature")
        print(f"feature/{name} {wt}")
    if args.held:
        (root / ".harness" / HOLDING).unlink()
    else:
        archive_requirements(root, features, text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
