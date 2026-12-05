# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""One decision per path: the template's own sections in a file the owner
writes, a moved file, and the plan.

`decide` settles one path from its three versions, and `plan` decides every
path the template ships or shipped, carrying a move out only when both of
its paths are synced. A Markdown file holding a TEMPLATE-SYNC section is
synced a section at a time, never as a whole. Nothing here writes to the
repository: what to write is part of each decision.
"""

from __future__ import annotations

import dataclasses
import difflib
import pathlib
import re
import tempfile
from collections.abc import Callable

from .lock import FileState
from .mapping import Mapping
from .merging import (
    INDEX_FENCE,
    LINE_SETS,
    MISSING,
    REMOVE,
    Decision,
    Side,
    binary,
    machined_blocks,
    masked,
    merge3,
    merge_mode,
    refilled,
    resolved,
    state_of,
    udiff,
)
from .plumbing import NEVER, decode, encode, escape, git, read_blobs, tree, unsafe

# =============================================================================
# The template's own section in a file the owner writes
# =============================================================================
#
# ⚠️ SOME FILES ARE SHARED, NOT SHIPPED. An AGENTS.md is the owner's: their
# commands, their conventions, and the block tannergolden/intelligence seals
# into it. A template can still have lines that every repository built from it
# should carry there, such as where its research reports go, and a repository
# generated before the template had them already holds an AGENTS.md of its
# own, written by its own sync. A whole-file merge has no baseline to compare
# that file with, so it could only ever conflict. So the template marks its
# part of the file:
#
#     <!-- TEMPLATE-SYNC:BEGIN -->
#     ...the template's lines...
#     <!-- TEMPLATE-SYNC:END -->
#
# and a Markdown file whose template version holds such a block is synced one
# block at a time, never as a whole. Each block is kept current: put in where
# the file lacks it, at the end of the section under the heading it follows in
# the template; brought up to date while the owner has left it as the template
# had it; taken out when the template drops it, unless the owner changed it.
# Every other line of the file stays as the owner wrote it, and so does a
# block they changed or took out: a change is a conflict like any other, and
# a block they took out stays out. A second block in one file takes a name of
# its own, such as <!-- TEMPLATE-SYNC:RESEARCH:BEGIN -->.

TEMPLATE_BLOCK = re.compile(rb"^<!--\s*(?P<name>TEMPLATE-SYNC(?::[A-Z][A-Z0-9_-]*)*):BEGIN\s*-->$")
TEMPLATE_END = re.compile(rb"^<!--\s*(?P<name>TEMPLATE-SYNC(?::[A-Z][A-Z0-9_-]*)*):END\s*-->$")
HEADING = re.compile(rb"^ {0,3}(?P<level>#{1,6})(?:[ \t]|$)")


def template_blocks(data: bytes) -> list[tuple[bytes, int, int]]:
    """Each section the template keeps, as (its name, its BEGIN line, its END line).

    A marker inside a fenced code block is an example, not a block, and a
    BEGIN that never closes is no block either: `check` names it in the
    template, so it never reaches a repository.
    """
    lines = data.split(b"\n")
    found: list[tuple[bytes, int, int]] = []
    fenced, i = False, 0
    while i < len(lines):
        line = lines[i].strip()
        if INDEX_FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            opened = TEMPLATE_BLOCK.match(line)
            if opened:
                name = opened.group("name")
                end = next((j for j in range(i + 1, len(lines))
                            if (closed := TEMPLATE_END.match(lines[j].strip())) and closed.group("name") == name),
                           None)
                if end is None:
                    break
                found.append((name, i, end))
                i = end + 1
                continue
        i += 1
    return found


def is_shared(path: str, *versions: Side | None) -> bool:
    """True when the template keeps sections of this file rather than the whole of it."""
    return path.endswith(".md") and any(
        side is not None and side is not MISSING and b"TEMPLATE-SYNC" in side.data and template_blocks(side.data)
        for side in versions)


def sections(data: bytes) -> dict[bytes, list[bytes]]:
    """The lines between each block's markers, by its name; the first block of a name counts."""
    lines = data.split(b"\n")
    rows: dict[bytes, list[bytes]] = {}
    for name, begin, end in template_blocks(data):
        rows.setdefault(name, lines[begin + 1:end])
    return rows


def _plain_lines(data: bytes) -> tuple[list[bytes], list[int]]:
    """The file's lines, and the numbers of those outside every fence and every block.

    A block another machine writes, such as the INTELLIGENCE block or a
    folder log, is never an anchor, and nothing is ever put inside one.
    """
    lines = data.split(b"\n")
    inside = {i for _name, begin, end in template_blocks(data) for i in range(begin, end + 1)}
    inside |= {i for begin, end, _key, _sealed in machined_blocks(lines, sealed_only_with_hash=False)
               for i in range(begin, end + 1)}
    plain, fenced = [], False
    for i, line in enumerate(lines):
        if i in inside:
            continue
        if INDEX_FENCE.match(line.strip()):
            fenced = not fenced
            continue
        if not fenced:
            plain.append(i)
    return lines, plain


def anchor_of(data: bytes, name: bytes) -> bytes | None:
    """The heading a block sits under in the template: the last one above it, outside every block and fence."""
    lines, plain = _plain_lines(data)
    start = next((begin for found, begin, _end in template_blocks(data) if found == name), None)
    if start is None:
        return None
    above = [lines[i].rstrip() for i in plain if i < start and HEADING.match(lines[i])]
    return above[-1] if above else None


def insertion_point(data: bytes, anchor: bytes | None) -> tuple[int, bool]:
    """Where a block goes in a file that lacks it, and whether that is under its heading.

    Under the heading it follows in the template, at the end of that
    section: before the next heading as high or higher, or the next `---`.
    With no such heading here, above a Document Styling footer - the last
    `---` with only the centred footer after it - or else at the end.
    """
    lines, plain = _plain_lines(data)
    if anchor is not None:
        level = len(HEADING.match(anchor).group("level"))
        start = next((i for i in plain if lines[i].rstrip() == anchor), None)
        if start is not None:
            for i in plain:
                if i <= start:
                    continue
                heading = HEADING.match(lines[i])
                if (heading and len(heading.group("level")) <= level) or lines[i].strip() == b"---":
                    return i, True
            return len(lines), True
    for i in reversed(plain):
        if lines[i].strip() != b"---":
            continue
        after = [line.strip() for line in lines[i + 1:] if line.strip()]
        if after and after[0].lower().startswith(b'<div align="center">') and b"Back to Top" in b"\n".join(after):
            return i, False
        break
    return len(lines), False


def _joined(before: list[bytes], middle: list[bytes], after: list[bytes]) -> bytes:
    """Three runs of lines with one blank line between each pair, and a final newline."""
    while before and not before[-1].strip():
        before = before[:-1]
    while after and not after[0].strip():
        after = after[1:]
    out = list(before)
    for part in (middle, after):
        if part:
            out += [b"", *part] if out else list(part)
    if not out or out[-1] != b"":
        out.append(b"")
    return b"\n".join(out)


def block_lines(data: bytes, name: bytes) -> list[bytes]:
    """A block whole, its markers included."""
    lines = data.split(b"\n")
    return next((lines[begin:end + 1] for found, begin, end in template_blocks(data) if found == name), [])


def with_block(data: bytes, block: list[bytes], anchor: bytes | None) -> tuple[bytes, bool]:
    """`data` with a template block put in where it belongs, and whether that was under its heading."""
    at, under = insertion_point(data, anchor)
    lines = data.split(b"\n")
    return _joined(lines[:at], block, lines[at:]), under


def with_rows(data: bytes, name: bytes, rows: list[bytes]) -> bytes:
    """`data` with the lines inside one block replaced, its markers kept."""
    lines = data.split(b"\n")
    for found, begin, end in template_blocks(data):
        if found == name:
            return b"\n".join(lines[:begin + 1] + rows + lines[end:])
    return data


def without_block(data: bytes, name: bytes) -> bytes:
    """`data` with one block taken out, markers and all."""
    lines = data.split(b"\n")
    for found, begin, end in template_blocks(data):
        if found == name:
            return _joined(lines[:begin], [], lines[end + 1:])
    return data


def _label(name: bytes) -> str:
    return "the template's section" if name == b"TEMPLATE-SYNC" else f"the template's `{name.decode()}` section"


def decide_shared(path: str, base: Side | None, target: Side | None, ours: Side, *, keep: bool) -> Decision:
    """A file the owner writes, holding sections the template keeps: only those sections are synced."""
    had = sections(base.data) if base is not None and base is not MISSING else None
    wants = sections(target.data) if target is not None else {}
    holds = sections(ours.data)
    data, done, edited = ours.data, [], []
    for name, rows in wants.items():
        if name in holds:
            if holds[name] == rows or (had is not None and had.get(name) == rows):
                continue  # current, or the template left it alone and the owner's change stands
            if had is not None and had.get(name) == holds[name]:
                data = with_rows(data, name, rows)
                done.append(f"brought {_label(name)} up to date")
            else:
                edited.append(name)
        elif had is None or name not in had:
            anchor = anchor_of(target.data, name)
            data, under = with_block(data, block_lines(target.data, name), anchor)
            done.append(f"took in {_label(name)}" + (f", under `{anchor.decode('utf-8', 'replace')}`"
                                                     if under and anchor else ""))
        # Otherwise the owner took the template's block out, and it stays out.
    for name, rows in holds.items():
        if name not in wants and had is not None and had.get(name) == rows:
            data = without_block(data, name)
            done.append(f"took out {_label(name)}, which the template dropped")
    rest = "The rest of the file is yours, as you wrote it."
    if edited:
        name = edited[0]
        diff = udiff(path, b"\n".join(holds[name]), b"\n".join(wants[name]))
        if not keep:
            return Decision(path, "conflict", diff=diff, detail=SECTION_EDITED.format(name.decode()))
        write = Side(ours.mode, data) if data != ours.data else None
        return kept_yours(path, target, write, "The template's other sections arrived.", diff)
    if target is None:
        return Decision(path, "kept", write=Side(ours.mode, data) if data != ours.data else None, state=REMOVE,
                        detail="The template stopped shipping this file, which was yours to write all along, "
                               "so it stays" + (" without the template's section." if done else "."))
    if data == ours.data:
        return Decision(path, "unchanged" if had == wants else "current", state=state_of(target))
    said = "; ".join(done)
    return Decision(path, "shared", write=Side(ours.mode, data), state=state_of(target),
                    detail=f"{said[:1].upper()}{said[1:]}. {rest}")


def block_problems(data: bytes) -> list[str]:
    """What is wrong with a file's template blocks, for `check` to name in the template."""
    problems: list[str] = []
    fenced, open_name, seen = False, None, set()
    for number, raw in enumerate(data.split(b"\n"), start=1):
        line = raw.strip()
        if INDEX_FENCE.match(line) and open_name is None:
            fenced = not fenced
            continue
        if fenced:
            continue
        opened, closed = TEMPLATE_BLOCK.match(line), TEMPLATE_END.match(line)
        if opened:
            name = opened.group("name").decode()
            if open_name is not None:
                problems.append(f"line {number} opens `{name}` inside `{open_name}`, which has not closed")
            elif name in seen:
                problems.append(f"line {number} opens a second `{name}`; give each block a name of its own")
            open_name = name
            seen.add(name)
        elif closed:
            name = closed.group("name").decode()
            if name != open_name:
                problems.append(f"line {number} closes `{name}`, which is not open")
            else:
                open_name = None
    if open_name is not None:
        problems.append(f"`{open_name}` opens and never closes")
    return problems


# What a line-by-line conflict, and an edit inside a template's section, say;
# how the owner may settle either follows, by the kind of sync (see `settle`).
SAME_LINES = ("You and the template changed the same lines. Your file is untouched; the template's change "
              "is below. Make those lines match it on your default branch - not on the sync branch, which "
              "each run replaces - and the next sync stops asking.")
SECTION_EDITED = ("You changed the lines between the `{}` markers, which the template keeps. Your file is "
                  "untouched; the template's lines are below. Make yours match them on your default branch, "
                  "and the next sync stops asking.")
SECTION_EDIT = re.compile(re.escape(SECTION_EDITED).replace(re.escape("{}"), "[^`]+") + "$")


def settle(decision: Decision, mapping: Mapping | None) -> Decision:
    """A conflict over lines both sides changed, with the ways out this kind of sync offers."""
    if decision.outcome != "conflict" or not (decision.detail == SAME_LINES or SECTION_EDIT.match(decision.detail)):
        return decision
    if mapping:
        advice = (f" Or, if it is a difference this repository is meant to have, record it in "
                  f"`{mapping.source or 'the mapping'}`.")
    else:
        advice = (f" To keep your lines and still take the template's other changes to it, add "
                  f"`# keep mine: {escape(decision.path)}` under Your rules in .github/template-sync; "
                  "to keep the whole file as it is, switch it off.")
    return dataclasses.replace(decision, detail=decision.detail + advice)


def removes_only(diff: str) -> bool:
    """Whether some hunk of a unified diff only takes lines away: the template removed or moved them."""
    hunks, current = [], None
    for line in diff.splitlines():
        if line.startswith("@@"):
            current = []
            hunks.append(current)
        elif current is not None:
            current.append(line)
    return any(any(ln.startswith("-") for ln in hunk) and not any(ln.startswith("+") for ln in hunk)
               for hunk in hunks)


def kept_yours(path: str, target: Side, write: Side | None, why: str, diff: str) -> Decision:
    """The owner's `# keep mine` settled it: their lines stand, and the template's change is shown, not applied.

    The baseline moves to the template's version all the same, so its next
    change elsewhere in the file merges as any other would.
    """
    return Decision(path, "yours-kept", write=write, state=state_of(target), diff=diff, detail=(
        "You keep your lines in this file where you and the template both changed them - `# keep mine` in "
        f".github/template-sync. {why} Its change to your lines is below, not applied."))


def decide(
    path: str,
    base: Side | None,
    target: Side | None,
    ours: Side | None,
    *,
    synced: bool,
    was_deleted: bool,
    keep: bool = False,
    whole: bool = False,
    drawn: frozenset[bytes] = frozenset(),
) -> Decision:
    """The one decision for one path. Pure: every input is passed in.

    `base` is what the template held when this file last merged (None for a
    file new to this repository, MISSING when the lock names a blob the
    template no longer has), `target` what it holds now, `ours` what this
    repository holds. Template sides are already in the owner's identity.
    `keep` is the owner's `# keep mine` for this path: where this would be a
    conflict, their lines stand and the template's change is shown instead.
    `whole` is the template's `# kept whole` for it: a TEMPLATE-SYNC section
    in the file is merged with the rest, never synced on its own. `drawn`
    names the namespaces of the blocks the repository draws itself, whose
    rows are never compared or merged.
    """
    if not synced:
        # A file the template stopped shipping is the owner's from here on,
        # so its baseline goes; one still shipped keeps it, for the day the
        # owner switches it back on and it merges rather than overwrites.
        return Decision(path, "not-synced", state=REMOVE if target is None else None)

    if target is None:  # the template no longer ships it
        if ours is None:
            return Decision(path, "gone", state=REMOVE)
        if not whole and is_shared(path, base):
            return decide_shared(path, base, None, ours, keep=keep)
        if (base is not None and base is not MISSING
                and masked(path, ours.data, drawn)[0] == masked(path, base.data, drawn)[0]):
            return Decision(path, "deleted", delete=True, state=REMOVE)
        return Decision(path, "kept", state=REMOVE,
                        detail="The template removed this file and you had changed it, so it stays, as yours.")

    if ours is None:
        if base is None:
            return Decision(path, "added", write=target, state=state_of(target))
        if was_deleted:
            return Decision(path, "restored", write=target, state=state_of(target),
                            detail="You switched this file back on in .github/template-sync.")
        recorded = target if base is MISSING else base
        return Decision(path, "owner-deleted", state=FileState(recorded.sha, recorded.mode, True),
                        detail="You deleted this file, or moved it somewhere a sync does not follow, so it is "
                               "now switched off in .github/template-sync.")

    # A file the owner writes, with sections the template keeps, syncs those
    # sections alone, even where it has no baseline to merge from - unless the
    # template keeps the whole file, as its list says.
    if not whole and is_shared(path, base, target):
        return decide_shared(path, base, target, ours, keep=keep)

    # What people wrote is compared and merged; a machined index's rows are
    # derived from the tree, and a drawn block's from the repository's files,
    # so both are taken out here and filled again below.
    o, ours_rows = masked(path, ours.data, drawn)
    t, target_rows = masked(path, target.data, drawn)

    if base is MISSING:
        if o == t:
            if ours.mode == target.mode:
                return Decision(path, "current", state=state_of(target))
            return Decision(path, "updated", write=Side(target.mode, ours.data), state=state_of(target))
        if keep:
            return kept_yours(path, target, None if ours.mode == target.mode else Side(target.mode, ours.data),
                              "The version it last synced from is gone, so it syncs from this one on.",
                              udiff(path, o, t))
        return Decision(path, "conflict", detail=(
            "The template no longer has the version this file was last synced from, so your "
            "changes cannot be told apart from the template's. Make the file match the "
            "template's version to resume syncing it, or switch it off."),
            diff=udiff(path, o, t))

    if base is None:
        if o == t:
            if ours.mode == target.mode:
                return Decision(path, "current", state=state_of(target))
            return Decision(path, "updated", write=Side(target.mode, ours.data), state=state_of(target))
        if keep:
            return kept_yours(path, target, None, "The template added its own file here; yours stays.",
                              udiff(path, o, t))
        return Decision(path, "conflict", detail=(
            "The template added a file here and you already have a different one. Yours is "
            "untouched; make it match the template's, or switch the path off."),
            diff=udiff(path, o, t))

    b = masked(path, base.data, drawn)[0]
    mode = merge_mode(ours.mode, base.mode, target.mode)
    if b == t or o == t:
        # Nothing for the content to do: the template did not change it, or
        # the owner already has exactly what the template now holds.
        if mode == ours.mode:
            kind = "unchanged" if b == t else "current"
            return Decision(path, kind, state=state_of(target))
        return Decision(path, "updated", write=Side(mode, ours.data), state=state_of(target))
    if o == b:
        data = target.data if ours.data == base.data else refilled(t, ours_rows, target_rows, drawn=drawn)
        return Decision(path, "updated", write=Side(mode, data), state=state_of(target))
    if binary(ours.data, base.data, target.data):
        if keep:
            return kept_yours(path, target, None if mode == ours.mode else Side(mode, ours.data),
                              "It is a binary file, so it stays as yours.", udiff(path, base.data, target.data))
        return Decision(path, "conflict", detail=(
            "You and the template both changed this binary file. Yours is untouched."),
            diff=udiff(path, base.data, target.data))
    line_set = bool(LINE_SETS.search(path))
    merged, clean = merge3(o, b, t, line_set=line_set)
    if clean:
        return Decision(path, "merged", write=Side(mode, refilled(merged, ours_rows, target_rows, drawn=drawn)),
                        state=state_of(target))
    if keep:
        mine, settled = resolved(merged, o, t, line_set=line_set, side="yours")
        if settled:
            # Shown: only what the owner's lines stood over, never what arrived.
            shown = udiff(path, mine, resolved(merged, o, t, line_set=line_set, side="template")[0])
            mine = refilled(mine, ours_rows, target_rows, drawn=drawn)
            why = "The template's other changes to it arrived."
            if removes_only(shown):
                # A section the template moved arrives in its new place while
                # the owner's copy stays in the old one.
                why += " It removed or moved some of the lines you kept: check the file for a second copy of them."
            return kept_yours(path, target, Side(mode, mine) if mine != ours.data or mode != ours.mode else None,
                              why, shown)
    return Decision(path, "conflict", detail=SAME_LINES, diff=udiff(path, b, t))


def renames_of(base: dict[str, Side], target: dict[str, Side]) -> dict[str, str]:
    """Files the template moved: gone from one path, arrived at another, same content.

    Exact matches only, and only one-to-one. A similarity guess that paired the
    wrong two files would move the owner's edits into a file they never
    touched, while a missed rename costs only a delete and an add.

    Decided from the template's side alone, before anything is judged synced:
    a move has to carry the owner's choice with it, so a file they switched
    off or deleted does not come back under its new name.
    """
    gone = {p: s for p, s in base.items() if p not in target and s is not MISSING}
    arrived = {p: s for p, s in target.items() if p not in base}
    by_content: dict[bytes, list[str]] = {}
    for path, side in sorted(arrived.items()):
        by_content.setdefault(side.data, []).append(path)
    sources: dict[bytes, list[str]] = {}
    for path, side in sorted(gone.items()):
        sources.setdefault(side.data, []).append(path)
    return {
        olds[0]: by_content[data][0]
        for data, olds in sources.items()
        if len(olds) == 1 and len(by_content.get(data, [])) == 1
    }


def rewritten(before: bytes, after: bytes) -> bool:
    """True when a path's new content no longer resembles its old: the same name, another file."""
    if before == after:
        return False
    if binary(before, after):
        return True
    return difflib.SequenceMatcher(None, before.splitlines(), after.splitlines(), autojunk=False).ratio() < 0.5


def template_moves(template_dir: pathlib.Path, known: dict[str, FileState],
                   commit: str) -> tuple[dict[str, str], dict[str, str]]:
    """The moves git itself sees between this repository's baselines and the target.

    The baselines are laid out as a tree of their own, through a throwaway
    index, and diffed against the target with git's rename detection: the
    same `-M` a merge uses, so a file the template moved AND edited is still
    recognised as moved. Exact-content matching alone missed exactly the case
    that mattered - a file the owner switched off, which the template kept
    editing and then moved, came back under its new name, switched on.

    ⚠️ A MOVE CAN LEAVE A NEW FILE BEHIND. A template that moves a file and,
    in the same release, puts a different one at the old path gives git no
    rename to see: its source still exists. So a path whose content now no
    longer resembles its baseline is left out of the target's side before
    git looks. If the old content lives on somewhere new, git calls that a
    move; if it does not, nothing is found and nothing changes. Without this,
    a file the owner had deleted came back under its new name.

    Such a pair is returned APART from the true moves, because content alone
    cannot tell "moved, and a new file put in its place" from "rewritten, and
    a copy added": it carries an owner's "off" across and nothing else, and
    the file at the old path is never taken away from them.
    """
    entries = {p: s for p, s in known.items() if p not in NEVER and not unsafe(p)}
    if not entries:
        return {}, {}
    check = git(template_dir, "cat-file", "--batch-check",
                data=("\n".join(sorted({s.blob for s in entries.values()})) + "\n").encode()).decode()
    present = {line.split()[0] for line in check.splitlines() if not line.endswith("missing")}
    rows = b"".join(encode(f"{s.mode} {s.blob}\t{p}") + b"\0" for p, s in sorted(entries.items())
                    if s.blob in present)
    if not rows:
        return {}, {}
    target = tree(template_dir, commit)
    changed = sorted(p for p, s in entries.items() if s.blob in present and p in target
                     and target[p].kind == "blob" and target[p].sha != s.blob)
    blobs = read_blobs(template_dir, [entries[p].blob for p in changed] + [target[p].sha for p in changed])
    replaced = {p for p in changed if rewritten(blobs.get(entries[p].blob, b""), blobs.get(target[p].sha, b""))}
    with tempfile.TemporaryDirectory(prefix="template-sync-index-") as tmp:
        env = {"GIT_INDEX_FILE": str(pathlib.Path(tmp) / "index")}
        git(template_dir, "update-index", "-z", "--index-info", data=rows, env=env)
        previous = git(template_dir, "write-tree", env=env).decode().strip()
        destination = commit
        if replaced:
            kept = b"".join(encode(f"{e.mode} {e.sha}\t{p}") + b"\0" for p, e in sorted(target.items())
                            if p not in replaced)
            env = {"GIT_INDEX_FILE": str(pathlib.Path(tmp) / "target")}
            if kept:
                git(template_dir, "update-index", "-z", "--index-info", data=kept, env=env)
            destination = git(template_dir, "write-tree", env=env).decode().strip()
    fields = git(template_dir, "diff-tree", "-r", "-z", "-M", "--diff-filter=R", "--name-status",
                 previous, destination).split(b"\0")
    moves: dict[str, str] = {}
    i = 0
    while i + 2 < len(fields):
        if fields[i].startswith(b"R"):
            moves[decode(fields[i + 1])] = decode(fields[i + 2])
            i += 3
        else:
            i += 1
    found = {old: new for old, new in moves.items() if new not in NEVER and not unsafe(new)}
    return ({old: new for old, new in found.items() if old not in replaced},
            {old: new for old, new in found.items() if old in replaced})


def plan(
    base: dict[str, Side],
    target: dict[str, Side],
    ours: dict[str, Side],
    *,
    synced: set[str],
    deleted: set[str] = frozenset(),
    special: set[str] = frozenset(),
    defer: Callable[[str], bool] = lambda _p: False,
    moves: dict[str, str] | None = None,
    replaced: dict[str, str] | None = None,
    keep: set[str] = frozenset(),
    whole: set[str] = frozenset(),
    drawn: frozenset[bytes] = frozenset(),
) -> list[Decision]:
    """Every decision for every path the template ships or shipped.

    `base` holds an entry for every path the lock knows (MISSING when its blob
    is gone), so a path absent from it is new to this repository. `special`
    names paths this repository holds as a symlink or submodule, which are
    never written over. A move is carried out only when both of its paths
    are synced; otherwise each path is decided on its own. `whole` names the
    files the template keeps whole, TEMPLATE-SYNC sections and all, and
    `drawn` the namespaces of the blocks the repository draws itself.
    """
    decisions: dict[str, Decision] = {}
    if moves is None:
        moves = renames_of(base, target)
    for old, new in (replaced or {}).items():
        # The old path's content lives on at a new one, and something else
        # took its place. Only a deletion is carried across: the content the
        # owner deleted is not re-created under its new name. Everything else
        # is decided path by path below - the file at the old path is never
        # taken from an owner who edited it, since this may as well be a
        # rewrite and a copy.
        if (new in synced and new not in ours and new not in special and old not in ours
                and base.get(old) not in (None, MISSING)):
            decisions[new] = Decision(new, "owner-deleted", state=FileState(target[new].sha, target[new].mode, True),
                                      detail=f"It carries on `{old}`, which you deleted, so it is switched off "
                                             "in .github/template-sync.")
    for old, new in moves.items():
        if old not in synced or new not in synced:
            continue
        if old not in ours and new not in ours and base.get(old) not in (None, MISSING):
            # The owner deleted the file while the template was moving it.
            # It was the same file, so it stays deleted under its new name
            # too, switched off there like any other deletion.
            decisions[old] = Decision(old, "gone", state=REMOVE)
            decisions[new] = Decision(new, "owner-deleted", state=FileState(target[new].sha, target[new].mode, True),
                                      detail="You deleted this file before the template moved it here, so it "
                                             "is switched off in .github/template-sync.")
            continue
        if old in ours and new not in ours and new not in special:
            result = decide(new, base[old], target[new], ours[old], synced=True, was_deleted=False,
                            whole=new in whole, drawn=drawn)
            if result.outcome != "conflict":
                write = result.write or Side(merge_mode(ours[old].mode, base[old].mode, target[new].mode),
                                             ours[old].data)
                edited = masked(old, ours[old].data, drawn)[0] != masked(old, base[old].data, drawn)[0]
                decisions[old] = Decision(old, "moved", delete=True, state=REMOVE, pair=new, detail=(
                    f"The template moved this file to `{new}`" + (", and your changes came with it."
                                                                  if edited else ".")))
                decisions[new] = Decision(new, "moved-here", write=write, state=state_of(target[new]), pair=old)
            else:
                decisions[old] = Decision(old, "conflict", pair=new, detail=(
                    f"The template moved this file to `{new}`, and your changes to it do not merge "
                    "into the new version. Yours is untouched at the old path."),
                    diff=udiff(old, base[old].data, target[new].data))
                decisions[new] = Decision(new, "waiting", pair=old, detail=f"Waits on the conflict at `{old}`.")
    for path in sorted((set(base) | set(target)) - NEVER):
        if path in decisions:
            continue
        reason = unsafe(path)
        if reason:
            decisions[path] = Decision(path, "unsafe", detail=f"Skipped: the path is unsafe because {reason}.")
            continue
        decisions[path] = decide(
            path,
            base.get(path),
            target.get(path),
            ours.get(path),
            synced=path in synced,
            was_deleted=path in deleted,
            keep=path in keep,
            whole=path in whole,
            drawn=drawn,
        )
        if path in special and decisions[path].outcome not in ("not-synced", "gone"):
            decisions[path] = Decision(path, "conflict", detail=(
                "This repository has a symlink or submodule here, which a sync never replaces."))

    clash_check(decisions, ours, special)
    for path, decision in list(decisions.items()):
        if decision.outcome == "deferred" or not (decision.write is not None or decision.delete):
            continue
        if defer(path) or (decision.pair and defer(decision.pair)):
            for name in filter(None, (path, decision.pair)):
                decisions[name] = Decision(name, "deferred", detail=(
                    "A workflow file, and this run's token cannot write workflows. Set a "
                    "BOT_ACCESS_TOKEN that can - the `workflow` scope, or Workflows write - and the "
                    "next sync delivers it."),
                    diff=decisions[name].diff)
    return [decisions[p] for p in sorted(decisions)]


def clash_check(decisions: dict[str, Decision], ours: dict[str, Side], special: set[str]) -> None:
    """Turn a write into a conflict where a file and a directory would share a name."""
    deleting = {p for p, d in decisions.items() if d.delete}
    writing = {p for p, d in decisions.items() if d.write is not None}
    final = ((set(ours) | set(special)) - deleting) | writing
    for path in sorted(writing):
        parts = path.split("/")
        prefixes = {"/".join(parts[:i]) for i in range(1, len(parts))}
        if prefixes & final or any(other.startswith(path + "/") for other in final):
            pair = decisions[path].pair
            decisions[path] = Decision(path, "conflict", detail=(
                f"`{path}` would need a file where a directory is, or the reverse. Nothing was "
                "written; move one of them and the next sync delivers it."))
            if pair and decisions.get(pair) and decisions[pair].outcome == "moved":
                decisions[pair] = Decision(pair, "waiting", detail=f"Waits on the conflict at `{path}`.")
