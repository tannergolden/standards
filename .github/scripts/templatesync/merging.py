# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""One file's three versions merged: the template's when it last synced, the
template's now, and the owner's.

The merge is git merge-file's, so it means what a merge means anywhere in
git, and a file that is a set of lines, such as .gitignore, keeps what both
sides added. A block a machine writes (a folder log, a sealed block, a block
a repository draws itself) is taken out of every side first and filled again
after, since a line-by-line merge of derived rows conflicts over nothing.
The types every decision is made of are here too: `Side`, one version of one
file, and `Decision`, what happens to one path.
"""

from __future__ import annotations

import dataclasses
import difflib
import pathlib
import re
import subprocess
import tempfile

from .lock import FileState
from .plumbing import SyncError

DIFF_LINES = 80


# =============================================================================
# Planning: one decision per path, and no side effects
# =============================================================================


@dataclasses.dataclass(frozen=True)
class Side:
    """One version of one file. `sha` is the template blob it came from, if any."""

    mode: str
    data: bytes
    sha: str = ""


MISSING = Side("", b"", "missing")  # a baseline the lock names and the template no longer has
REMOVE = "remove"


@dataclasses.dataclass
class Decision:
    path: str
    outcome: str
    write: Side | None = None
    delete: bool = False
    # None leaves the lock entry alone; REMOVE drops it; a FileState replaces it.
    state: FileState | str | None = None
    detail: str = ""
    diff: str = ""
    pair: str = ""  # the other half of a move


# Files that are SETS of lines, where git reads the last matching line as the
# one that decides: an ignore list, and .gitattributes.
LINE_SETS = re.compile(r"(?:^|/)(?:\.[A-Za-z0-9_-]*ignore|\.gitattributes)$")
MARKER = 40  # conflict markers no line of a real file is going to look like


def merge3(ours: bytes, base: bytes, theirs: bytes, *, line_set: bool = False) -> tuple[bytes, bool]:
    """git merge-file, so a merge here means exactly what it means anywhere in git.

    ⚠️ IN A LINE SET, TWO ADDITIONS IN ONE PLACE ARE NOT A CONFLICT. An owner
    and a template both appending to the end of .gitignore is the commonest
    change either makes to it, and git calls it a conflict only because both
    landed after the same line. Where a conflicting hunk ADDS lines on both
    sides and touches no line either side started from, both additions are
    kept: the template's first, so the owner's still come last and win, as
    git reads these files. A hunk that changes or deletes an existing line is
    still a conflict - a pattern the owner deleted never comes back this way.

    Not clean, it returns git's diff3 view of the merge, which `resolved` can
    still settle for an owner's `# keep mine`.
    """
    with tempfile.TemporaryDirectory(prefix="template-sync-merge-") as tmp:
        root = pathlib.Path(tmp)
        for name, data in (("ours", ours), ("base", base), ("theirs", theirs)):
            (root / name).write_bytes(data)
        proc = subprocess.run(
            ["git", "merge-file", "-p", "--diff3", f"--marker-size={MARKER}",
             "-L", "yours", "-L", "base", "-L", "template",
             str(root / "ours"), str(root / "base"), str(root / "theirs")],
            capture_output=True,
            check=False,
        )
    if proc.returncode < 0 or proc.returncode > 127:
        raise SyncError(f"git merge-file failed: {proc.stderr.decode('utf-8', 'replace').strip()}")
    if proc.returncode == 0:
        return proc.stdout, True
    if not line_set:
        return proc.stdout, False
    return resolved(proc.stdout, ours, theirs, line_set=True)


def resolved(marked: bytes, ours: bytes, theirs: bytes, *, line_set: bool,
             side: str | None = None) -> tuple[bytes, bool]:
    """A diff3 view from `merge3`, every hunk settled; or, where one cannot be, the view and not clean.

    In a line set, a hunk that only adds, on both sides, keeps both. Any other
    hunk goes to `side`: "yours" for an owner's `# keep mine`, or "template"
    to show what that kept their lines over. With no side, it stays a conflict.
    """
    opening, middle = b"<" * MARKER + b" yours", b"|" * MARKER + b" base"
    divider, closing = b"=" * MARKER, b">" * MARKER + b" template"
    out: list[bytes] = []
    ending = None  # the side whose lines end the file, when a hunk does
    lines = marked.splitlines(keepends=True)
    i = 0
    while i < len(lines):
        if lines[i].rstrip(b"\r\n") != opening:
            out.append(lines[i])
            i += 1
            continue
        try:
            at_base = next(j for j in range(i + 1, len(lines)) if lines[j].rstrip(b"\r\n") == middle)
            at_divider = next(j for j in range(at_base + 1, len(lines)) if lines[j].rstrip(b"\r\n") == divider)
            at_close = next(j for j in range(at_divider + 1, len(lines)) if lines[j].rstrip(b"\r\n") == closing)
        except StopIteration:
            return marked, False
        ours_part, theirs_part = lines[i + 1:at_base], lines[at_divider + 1:at_close]
        if line_set and at_divider == at_base + 1:
            # An entry both sides added is kept once, where the owner put it;
            # blank lines and comments are each side's own layout, and stay with it.
            entries = {line.strip() for line in ours_part if line.strip() and not line.lstrip().startswith(b"#")}
            theirs_part = [line for line in theirs_part
                           if not line.strip() or line.lstrip().startswith(b"#") or line.strip() not in entries]
            if theirs_part and not theirs_part[-1].endswith(b"\n"):
                theirs_part = [*theirs_part[:-1], theirs_part[-1] + b"\n"]
            out += theirs_part + ours_part
            last = ours if ours_part else theirs if theirs_part else None
        elif side == "yours":
            out += ours_part
            last = ours if ours_part else None
        elif side == "template":
            out += theirs_part
            last = theirs if theirs_part else None
        else:
            return marked, False
        ending = last if at_close == len(lines) - 1 else None
        i = at_close + 1
    merged = b"".join(out)
    # git ends a side's last line before the marker after it; where that side
    # ends the file without one, so does the merge, as git merge-file --ours has it.
    if ending is not None and not ending.endswith(b"\n"):
        tail = ending.rsplit(b"\n", 1)[-1]
        for added in (b"\r\n", b"\n"):
            if merged.endswith(tail + added):
                merged = merged[:-len(added)]
                break
    return merged, True


def binary(*datas: bytes) -> bool:
    return any(b"\0" in data for data in datas)


def merge_mode(ours: str, base: str, theirs: str) -> str:
    """The executable bit merges like a line: whoever changed it wins, the owner on a tie."""
    return theirs if ours == base else ours


def udiff(path: str, before: bytes, after: bytes) -> str:
    """The template's change, as a unified diff bounded for a pull request body."""
    if binary(before, after):
        return "(binary file)"
    lines = list(difflib.unified_diff(
        before.decode("utf-8", "replace").splitlines(),
        after.decode("utf-8", "replace").splitlines(),
        f"a/{path}", f"b/{path}", lineterm="",
    ))
    if len(lines) > DIFF_LINES:
        lines = [*lines[:DIFF_LINES], f"... {len(lines) - DIFF_LINES} more line(s)"]
    return "\n".join(lines)


def state_of(side: Side) -> FileState:
    return FileState(side.sha, side.mode)


# =============================================================================
# Machined indexes: derived from the tree, so never merged
# =============================================================================
#
# ⚠️ A FOLDER'S LOG IS DERIVED DATA, AND A LINE-BY-LINE MERGE OF IT CONFLICTS
# OVER NOTHING. A README's `<!-- AUTO-INDEX:BEGIN ... -->` block is redrawn by
# 🗂️ Machined Indexes from the files beside it, and a redraw re-pads every
# row of a table when one longer entry arrives - so an owner who adds a single
# file to a folder has changed every row of its log. Played against the first
# real repository generated from the golden path template, the template's
# next new stub conflicted in the workflows README for no other reason.
#
# So a block's rows are taken out of all three sides before they are compared
# or merged, the file is merged as the prose and markers it is, and each block
# is filled again with the owner's own rows. Once a sync has written, the
# standards' own indexer redraws every block it keeps current from the tree
# as it now stands: what Machined Indexes would propose next, already done.

INDEX_BEGIN = re.compile(rb"<!--\s*AUTO-INDEX:BEGIN\s+(.*?)\s*-->")
INDEX_END = b"<!-- AUTO-INDEX:END -->"
INDEX_FENCE = re.compile(rb"^(?:```|~~~)")

# ⚠️ A SEALED BLOCK BELONGS TO THE MACHINE THAT SEALED IT, NOT TO THIS SYNC. A
# block marked `<!-- NAME:BEGIN sha256:<hash> -->`, such as the INTELLIGENCE
# block tannergolden/intelligence delivers into AGENTS.md, is rewritten by its
# own sync on every release, and its marker line changes with it. A template
# that ships the file and a repository that took its own sync since would
# conflict over that line and that text on every release. So a sealed block is
# masked whole, marker line included, and always filled again from the
# repository's own copy: the machine that sealed it keeps it current.
SEALED_BEGIN = re.compile(rb"<!--\s*(?P<name>[A-Z][A-Z0-9_-]*(?::[A-Z][A-Z0-9_-]*)*):BEGIN"
                          rb"(?P<seal>\s+sha256:[0-9a-f]{64})?\s*-->")

# A block a repository draws from its own files, in a namespace its template
# names with `# drawn blocks:` - from `<!-- brain:NAME (a note) -->` to
# `<!-- /brain:NAME -->`, each marker a line of its own. Masked like a
# machined index: the markers stay, and the rows are the repository's.
DRAWN_BEGIN = re.compile(rb"^<!--\s*(?P<ns>[a-z][a-z0-9-]*):(?P<name>[A-Za-z0-9_-]+)(?:\s[^>]*)?-->$")


def template_owned(name: bytes) -> bool:
    """True for a block name that marks the template's own section of a file."""
    return name == b"TEMPLATE-SYNC" or name.startswith(b"TEMPLATE-SYNC:")


def machined_blocks(lines: list[bytes], *, sealed_only_with_hash: bool = True,
                    drawn: frozenset[bytes] = frozenset()) -> list[tuple[int, int, bytes, bool]]:
    """Each live block as (its BEGIN line, its END line, its key, whether it is sealed).

    A marker inside a fenced code block is an example, not a block, and a
    BEGIN that never closes is no block either. A masked file carries a
    sealed block's marker without its hash, so refilling one finds it by
    name alone. A block in one of the `drawn` namespaces counts only with
    both markers on lines of their own, so one named in a sentence is text.
    """
    blocks: list[tuple[int, int, bytes, bool]] = []
    fenced, i = False, 0
    while i < len(lines):
        if INDEX_FENCE.match(lines[i].strip()):
            fenced = not fenced
            i += 1
            continue
        if not fenced and INDEX_BEGIN.search(lines[i]):
            end = next((j for j in range(i + 1, len(lines)) if INDEX_END in lines[j]), None)
            if end is None:
                break
            blocks.append((i, end, b"index " + _marker(lines[i]), False))
            i = end + 1
            continue
        opened = DRAWN_BEGIN.match(lines[i].strip()) if drawn and not fenced else None
        if opened and opened.group("ns") in drawn:
            key = opened.group("ns") + b":" + opened.group("name")
            closing = re.compile(rb"^<!--\s*/" + re.escape(key) + rb"\s*-->$")
            end = next((j for j in range(i + 1, len(lines)) if closing.match(lines[j].strip())), None)
            if end is not None:
                blocks.append((i, end, b"drawn " + key, False))
                i = end + 1
                continue
        sealed = None if fenced else SEALED_BEGIN.search(lines[i])
        if sealed and template_owned(sealed.group("name")):
            sealed = None  # the template's own section: decided by `decide_shared`, never masked
        if sealed and sealed.group("name") != b"AUTO-INDEX" and (sealed.group("seal") or not sealed_only_with_hash):
            closing = re.compile(rb"<!--\s*" + re.escape(sealed.group("name")) + rb":END\s*-->")
            end = next((j for j in range(i + 1, len(lines)) if closing.search(lines[j])), None)
            if end is not None:
                blocks.append((i, end, b"sealed " + sealed.group("name"), True))
                i = end + 1
                continue
        i += 1
    return blocks


def _marker(line: bytes) -> bytes:
    found = INDEX_BEGIN.search(line)
    return b" ".join(found.group(1).split()) if found else b""


def _unsealed(line: bytes) -> bytes:
    """A sealed block's marker line without its hash, the same on every side of a merge."""
    found = SEALED_BEGIN.search(line)
    return b"<!-- " + found.group("name") + b":BEGIN -->" if found else line


def masked(path: str, data: bytes,
           drawn: frozenset[bytes] = frozenset()) -> tuple[bytes, list[tuple[bytes, list[bytes]]]]:
    """A Markdown file with each block's rows taken out, and the rows each block held.

    A machined index keeps its marker line, which only says what to draw, and
    so does a block in one of the `drawn` namespaces. A sealed block gives up
    its marker line too, hash and all, so it travels with the rows and comes
    back with them.
    """
    if not path.endswith(".md") or (b"AUTO-INDEX:BEGIN" not in data and b":BEGIN sha256:" not in data
                                    and not any(b"/" + ns + b":" in data for ns in drawn)):
        return data, []
    lines = data.split(b"\n")
    blocks = machined_blocks(lines, drawn=drawn)
    if not blocks:
        return data, []
    out: list[bytes] = []
    rows: list[tuple[bytes, list[bytes]]] = []
    at = 0
    for begin, end, key, sealed in blocks:
        if sealed:
            out += [*lines[at:begin], _unsealed(lines[begin])]
            rows.append((key, lines[begin:end]))
        else:
            out += lines[at:begin + 1]
            rows.append((key, lines[begin + 1:end]))
        at = end
    out += lines[at:]
    return b"\n".join(out), rows


def refilled(data: bytes, *sources: list[tuple[bytes, list[bytes]]],
             drawn: frozenset[bytes] = frozenset()) -> bytes:
    """Masked `data` with each block filled from the first source that has a block of the same marker."""
    lines = data.split(b"\n")
    blocks = machined_blocks(lines, sealed_only_with_hash=False, drawn=drawn)
    if not blocks:
        return data
    pools = [list(source) for source in sources]
    out: list[bytes] = []
    at = 0
    for begin, end, marker, sealed in blocks:
        found = None
        for pool in pools:  # each source gives up its block, so a repeated marker stays in step
            hit = next((k for k, (key, _) in enumerate(pool) if key == marker), None)
            if hit is not None:
                rows = pool.pop(hit)[1]
                found = rows if found is None else found
        if sealed:
            # No side held it masked: it was written that way, so it stays as it is.
            out += lines[at:begin] + (found if found is not None else lines[begin:end])
        else:
            out += lines[at:begin + 1] + (found or [])
        at = end
    out += lines[at:]
    return b"\n".join(out)
