"""Line-preserving edits to a requirements document.

An item is a requirement or criterion bullet at column 0 in `## Functional
Requirements` or `## Acceptance Criteria`, with the indented lines that continue it
(blank lines included only when an indented line follows). Everything else (headings,
section intros, "Source: ..." paragraphs, notes) is text that belongs to no item.

`remove_items` cuts items out and touches no other line; `removal_problems` checks
that. `merge_feature` applies one feature's changes to its own share of the document
(base -> theirs) to another copy (ours), putting back items the split took out where
they stood in the document before the split.
"""

from __future__ import annotations

import difflib
import re

ITEM = re.compile(r"- (?:\[(FR\d+)\]|\*\*(FR\d+)\*\*|(FR\d+)\s*[:—-]|(AC\d+)\b)", re.I)
ITEM_SECTIONS = ("## Functional Requirements", "## Acceptance Criteria")
LABEL = re.compile(r"^- \[(FR\d+)\] ", re.I)


def lines_of(text):
    return (text or "").splitlines(keepends=True)


def items(lines):
    """[{id, start, end, section, sub}] for every item, in document order."""
    found, section, sub, n = [], None, None, 0
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            section, sub, n = line.strip(), None, 0
        elif line.startswith("### "):
            sub = line.strip()
        elif line.startswith("- ") and section and section.startswith(ITEM_SECTIONS):
            n += 1
            m = ITEM.match(line)
            ident = next(g for g in m.groups() if g).upper() if m else None
            if ident is None and section.startswith(ITEM_SECTIONS[0]):
                ident = f"FR{n}"
            end = i + 1
            while end < len(lines):
                if lines[end][:1] in (" ", "\t") and lines[end].strip():
                    end += 1
                    continue
                if not lines[end].strip():
                    k = end
                    while k < len(lines) and not lines[k].strip():
                        k += 1
                    if k < len(lines) and lines[k][:1] in (" ", "\t"):
                        end = k
                        continue
                break
            if ident:
                found.append({"id": ident, "start": i, "end": end, "section": section, "sub": sub})
            i = end
            continue
        i += 1
    return found


def item_key(it):
    return next(s for s in ITEM_SECTIONS if it["section"].startswith(s)), it["id"]


def by_id(lines):
    """{(section, id): item}. The section is part of the key because a requirement and
    its criteria may carry the same label (`- [FR3] ...` and `- FR3: ...`)."""
    return {item_key(it): it for it in items(lines)}


def remove_items(text, ids):
    """The text with every item whose id is in `ids` cut out; no other line changes."""
    lines = lines_of(text)
    drop = set()
    for it in items(lines):
        if it["id"] in ids:
            drop.update(range(it["start"], it["end"]))
    return "".join(l for i, l in enumerate(lines) if i not in drop)


def removal_problems(old, new, ids):
    """Every way `new` differs from `old` other than by cutting out the items in `ids`."""
    a, b = lines_of(old), lines_of(new)
    allowed = set()
    for it in items(a):
        if it["id"] in ids:
            allowed.update(range(it["start"], it["end"]))
    problems = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        if op != "delete":
            problems.append(f"line {i1 + 1} changed or added: {(b[j1] if j1 < j2 else a[i1]).strip()!r}")
            continue
        for i in range(i1, i2):
            if i not in allowed:
                problems.append(f"line {i + 1} removed but belongs to no split item: {a[i].strip()!r}")
    kept = {it["id"] for it in items(a)} - set(ids)
    if {it["id"] for it in items(b)} != kept:
        problems.append("the remaining requirements no longer keep their ids "
                        "(label every requirement as [FR<n>] before splitting)")
    return problems


def norm(block):
    return LABEL.sub("- ", "".join(l.rstrip() + "\n" for l in block).strip() + "\n")


def block(lines, it):
    out = lines[it["start"]:it["end"]]
    if out and not out[-1].endswith("\n"):
        out[-1] += "\n"
    return out


def section_bodies(lines):
    """{heading or '': (start, end)} of the text each heading owns: for an item section,
    only its intro before the first `###` or item; otherwise its whole body."""
    heads = [i for i, l in enumerate(lines) if l.startswith("## ")]
    out = {"": (0, heads[0] if heads else len(lines))}
    starts = {it["start"] for it in items(lines)}
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        if lines[h].strip().startswith(ITEM_SECTIONS):
            stop = next((i for i in range(h + 1, end) if lines[i].startswith("### ") or i in starts), end)
            end = stop
        out[lines[h].strip()] = (h + 1, end)
    return out


def conflict(ours, theirs, label):
    return (["<<<<<<< combined branch\n"] + ours + ["=======\n"] + theirs
            + [f">>>>>>> {label}\n"])


def map_position(source, target, pos):
    """Where line `pos` of `source` would sit in `target`, by aligning the two."""
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, source, target, autojunk=False).get_opcodes():
        if i1 <= pos < i2 or (pos == i2 == len(source)):
            return j1 + (pos - i1 if op == "equal" else 0)
    return len(target)


def put_back(reference, lines, it):
    """Where an item of the pre-split document goes in `lines`: right after the nearest
    earlier item under the same headings that `lines` still has, else right before the
    nearest later one, else where the surrounding text lines up."""
    ref = [r for r in items(reference) if r["section"] == it["section"] and r["sub"] == it["sub"]]
    here = by_id(lines)
    at = next(n for n, r in enumerate(ref) if r["id"] == it["id"])
    for r in reversed(ref[:at]):
        if item_key(r) in here:
            return here[item_key(r)]["end"]
    for r in ref[at + 1:]:
        if item_key(r) in here:
            return here[item_key(r)]["start"]
    return map_position(reference, lines, it["start"])


def insert_at(lines, it_theirs, new):
    """Where to put an item the reference document does not place: next to its
    numeric neighbours under the same section and `###` heading, else at that
    section's end, else at the document's end."""
    num = int(it_theirs["id"][2:])
    kind = it_theirs["id"][:2]
    same = [it for it in items(lines) if it["section"] == it_theirs["section"]
            and it["sub"] == it_theirs["sub"] and it["id"][:2] == kind]
    after = [it for it in same if int(it["id"][2:]) < num]
    if after:
        return max(after, key=lambda it: int(it["id"][2:]))["end"], new
    before = [it for it in same if int(it["id"][2:]) > num]
    if before:
        return min(before, key=lambda it: int(it["id"][2:]))["start"], new
    heads = [i for i, l in enumerate(lines) if l.startswith("## ")]
    sec = next((h for h in heads if lines[h].strip() == it_theirs["section"]), None)
    if sec is None:
        return len(lines), ["\n", it_theirs["section"] + "\n", "\n"] + (
            [it_theirs["sub"] + "\n", "\n"] if it_theirs["sub"] else []) + new
    end = next((h for h in heads if h > sec), len(lines))
    if it_theirs["sub"]:
        sub = next((i for i in range(sec + 1, end) if lines[i].strip() == it_theirs["sub"]), None)
        if sub is None:
            while end > sec + 1 and not lines[end - 1].strip():
                end -= 1
            return end, ["\n", it_theirs["sub"] + "\n"] + new
        end = next((i for i in range(sub + 1, end) if lines[i].startswith("### ")), end)
    while end > sec + 1 and not lines[end - 1].strip():
        end -= 1
    return end, new


def text_blocks(lines):
    """The top-level bullets (with their indented lines), headings and paragraphs of a section."""
    out = []
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        after_blank = i == 0 or not lines[i - 1].strip()
        if (not out or line.startswith(("- ", "#")) or out[-1][-1].startswith("#")
                or (after_blank and line[:1] not in (" ", "\t"))):
            out.append([])
        out[-1].append(line if line.endswith("\n") else line + "\n")
    return out


def add_sections(o, t, label):
    """Add to `o` what a feature's own document says outside its items (constraints, edge
    cases, decisions, ...) and `o` does not say yet, under `### From <label>`. The goal is
    skipped: the combined document keeps its own."""
    for head, (ts, te) in section_bodies(t).items():
        if not head or head == "## Goal":
            continue
        o_sec = section_bodies(o)
        have = {norm(b) for b in text_blocks(o[slice(*o_sec[head])])} if head in o_sec else set()
        new = [b for b in text_blocks(t[ts:te])
               if norm(b) not in have and norm(b).strip().rstrip(".") not in ("None", "- None")]
        new = [b for i, b in enumerate(new)  # no heading left without its text
               if not b[0].startswith("#") or (i + 1 < len(new) and not new[i + 1][0].startswith("#"))]
        if not new:
            continue
        added = [l for b in new for l in (b if b[0].startswith("- ") else b + ["\n"])]
        if not head.startswith(ITEM_SECTIONS):
            added = [f"### From {label}\n", "\n"] + added
        if head not in o_sec:
            o += ["\n", head + "\n", "\n"] + added
            continue
        start, end = o_sec[head]
        at = end
        while at > start and not o[at - 1].strip():
            at -= 1
        if not o[at - 1].endswith("\n"):
            o[at - 1] += "\n"
        while not added[-1].strip():
            added.pop()
        o[at:end] = ["\n"] + added + (["\n"] if end < len(o) else [])


def merge_feature(ours, base, theirs, reference, label, own_sections=False):
    """Apply a feature's requirement changes (base -> theirs) to `ours`.

    `base` is the feature's share when it last met `ours` (None: unknown, so only
    items `ours` lacks are added). `reference` is the whole document before the
    split, used to put items back where they stood. `own_sections` says the feature's
    whole document was never part of `ours` (it came from the holding file), so its other
    sections are added instead of compared with `base`. Returns (text, conflicted).
    """
    o, b, t, p = lines_of(ours), lines_of(base), lines_of(theirs), lines_of(reference)
    conflicted = False
    t_items, b_items, p_items = by_id(t), by_id(b), by_id(p)

    for ident, it in t_items.items():
        new = block(t, it)
        o_items = by_id(o)
        old = b_items.get(ident)
        if ident not in o_items:
            if ident in p_items:
                pos = put_back(p, o, p_items[ident])
            else:
                pos, new = insert_at(o, it, new)
            o[pos:pos] = new
            continue
        cur = o_items[ident]
        mine = block(o, cur)
        if norm(mine) == norm(new) or (old is not None and norm(new) == norm(block(b, old))):
            continue  # nothing to bring in: the feature did not change it, or ours already has it
        if old is not None and norm(mine) == norm(block(b, old)):
            o[cur["start"]:cur["end"]] = new  # only the feature changed it
        elif base is not None:
            o[cur["start"]:cur["end"]] = conflict(mine, new, label)  # both changed it
            conflicted = True

    for ident, it in b_items.items():
        if ident in t_items:
            continue
        o_items = by_id(o)
        if ident not in o_items:
            continue
        cur = o_items[ident]
        mine = block(o, cur)
        if norm(mine) == norm(block(b, it)):
            del o[cur["start"]:cur["end"]]
        else:
            o[cur["start"]:cur["end"]] = conflict(mine, [], label)
            conflicted = True

    if own_sections:
        add_sections(o, t, label)
    elif base is not None:
        b_sec, t_sec = section_bodies(b), section_bodies(t)
        for head, (ts, te) in t_sec.items():
            new = t[ts:te]
            if head in b_sec:
                bs, be = b_sec[head]
                if norm(b[bs:be]) == norm(new):
                    continue
            o_sec = section_bodies(o)
            if head not in o_sec:
                if head and head not in b_sec:
                    o += ["\n"] + [head + "\n"] + new
                continue
            os_, oe = o_sec[head]
            mine = o[os_:oe]
            if norm(mine) == norm(new):
                continue
            if head in b_sec and norm(mine) == norm(b[b_sec[head][0]:b_sec[head][1]]):
                o[os_:oe] = new
            else:
                o[os_:oe] = conflict(mine, new, label)
                conflicted = True
    return "".join(o), conflicted
