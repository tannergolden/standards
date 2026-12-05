# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A mapping, for a repository defined as a delta of its template, and the
folders a generated one hid.

Both say where a template path lives here. A mapping is read as strictly as
a lock, since a wrong one syncs the wrong files; a hidden folder, docs/ kept
as .docs/, is found from the repository's own tree.
"""

from __future__ import annotations

import dataclasses
import json
from collections.abc import Iterable

from .plumbing import NEVER, SyncError, unsafe

# =============================================================================
# A mapping: for a repository defined as a delta of its template
# =============================================================================
#
# Some repositories follow a template without being redrawn from it,
# because they are DEFINED against it: a template derived from another is
# the one it came from with the differences that make it its own, written
# down as data in its own contract. A mapping is that contract in the form
# this script reads - which template paths never come here, which folders
# sit somewhere else, and which text differs inside them - and with one,
# the same per-file merge keeps such a repository current with its template
# while every difference it is defined by survives.
#
# ⚠️ IT IS NOT A LIST, AND THERE IS NO OWNER TO ASK. The contract already
# says what may differ, so everything it does not leave out is synced. A
# file missing here is drift rather than a choice, so it is reported and
# never switched off - and never re-created either.

MAP_FORMAT = 1


def covers(prefixes: Iterable[str], path: str) -> bool:
    """True when `path` is one of `prefixes`, or sits underneath one."""
    return any(path == prefix or path.startswith(prefix + "/") for prefix in prefixes)


@dataclasses.dataclass(frozen=True)
class Mapping:
    name: str  # what the sync is called here, as its report and its issue say
    source: str  # the file the mapping was written from, which a fix belongs in
    lock: str  # this sync's own lock
    list: str  # this repository's own list, amended as files arrive and leave; "" for none
    exclude: tuple[str, ...]  # template paths, or folders, that never come here
    relocate: tuple[tuple[str, str], ...]  # (template folder, the folder it lives in here)
    replace: tuple[tuple[str, str, str], ...]  # (template folder, its text, this repository's)

    def here(self, path: str) -> str | None:
        """Where a template path lives in this repository, or None when it never comes here."""
        if covers(self.exclude, path):
            return None
        for source, dest in self.relocate:
            if covers([source], path):
                return dest + path[len(source):]
        return path

    def there(self, path: str) -> str | None:
        """The template path a path here comes from, or None when no template path could."""
        for source, dest in self.relocate:
            if covers([dest], path):
                origin = source + path[len(dest):]
                return origin if self.here(origin) == path else None
        return path if self.here(path) == path else None

    def content(self, path: str, data: bytes) -> bytes:
        """A template file's bytes as this repository holds them. Text only: a binary file passes as is."""
        if b"\0" in data:
            return data
        for source, old, new in self.replace:
            if covers([source], path):
                data = data.replace(old.encode("utf-8"), new.encode("utf-8"))
        return data


# ⚠️ A GENERATED REPOSITORY MAY KEEP THE TEMPLATE'S FOLDERS OUT OF SIGHT. A
# notes vault, say, keeps its own folders at the root and moves the template's
# docs/ and assets/ to .docs/ and .assets/, where an editor that hides
# dot-folders leaves them out of the way. Read naively, every file in a moved
# folder is one the owner deleted, and every file the template adds there
# re-creates the folder they moved. So a generated repository that keeps the
# template's files under .docs/ rather than docs/ has the template's docs/
# synced into .docs/, and the same for assets/. The list and the lock keep
# naming the template's own paths, so a lock recorded before the move still
# holds; only the files are read and written where they live here. A mapped
# repository says where each folder lives in its mapping instead.
#
# These two are the only moves followed. A folder moved anywhere else reads
# as deleted: its files stop syncing, and a file the template adds to it
# later is held off rather than re-creating it.
HIDEABLE = ("docs", "assets")


@dataclasses.dataclass(frozen=True)
class Relocation:
    """Where a generated repository keeps template folders it hid: (template folder, the folder here)."""

    pairs: tuple[tuple[str, str], ...] = ()

    def here(self, path: str) -> str:
        """Where a template path lives in this repository."""
        for source, dest in self.pairs:
            if covers([source], path):
                return dest + path[len(source):]
        return path

    def there(self, path: str) -> str | None:
        """The template path a path here stands for, or None for one under a folder this repository hid."""
        for source, dest in self.pairs:
            if covers([dest], path):
                return source + path[len(dest):]
            if covers([source], path):
                return None
        return path

    def said(self) -> str:
        """The relocation in words, for the pull request."""
        moved = " and ".join(f"`{source}/` in `{dest}/`" for source, dest in self.pairs)
        return (f"This repository keeps the template's {moved}, so each of those files is synced there; "
                ".github/template-sync still names them by the template's paths.")


def hidden_folders(paths: Iterable[str], shipped: Iterable[str]) -> Relocation:
    """The folders a generated repository hid: the template's `docs/` files kept under `.docs/`, and so on.

    The template's own files decide, never the owner's: more of them under
    `.docs/` than under `docs/` means the folder was hidden, so a `docs/` the
    owner keeps for something else, such as a site GitHub Pages publishes,
    leaves the hidden folder hidden. With none of the template's files on
    either side, files under `.docs/` and none under `docs/` still mean
    hidden. A folder the template itself ships under the hidden name is never
    relocated onto, since its files and the relocated ones would collide.
    """
    here, ships = set(paths), set(shipped)
    pairs = []
    for name in HIDEABLE:
        hidden = "." + name
        if any(covers([hidden], p) for p in ships):
            continue
        theirs = [p for p in ships if covers([name], p)]
        shown = sum(p in here for p in theirs)
        tucked = sum(hidden + p[len(name):] in here for p in theirs)
        if tucked > shown or (not any(covers([name], p) for p in here) and any(covers([hidden], p) for p in here)):
            pairs.append((name, hidden))
    return Relocation(tuple(pairs))


def load_mapping(text: str, name: str = "the mapping") -> Mapping:
    """Parse and validate a mapping, as strictly as a lock: a wrong one syncs the wrong files."""
    try:
        doc = json.loads(text)
    except ValueError as exc:
        raise SyncError(f"{name} is not valid JSON ({exc}).") from None
    if not isinstance(doc, dict) or doc.get("format") != MAP_FORMAT:
        raise SyncError(f"{name} must be a JSON object of format {MAP_FORMAT}.")
    unknown = set(doc) - {"format", "name", "source", "lock", "list", "exclude", "relocate", "replace"}
    if unknown:
        raise SyncError(f"{name} has keys this script does not know: {sorted(unknown)}.")

    def text_field(key: str, *, path: bool, required: bool) -> str:
        value = doc.get(key, "")
        if not isinstance(value, str) or (required and not value):
            raise SyncError(f"{name}: `{key}` must be a{' non-empty' if required else ''} string.")
        if path and value and unsafe(value):
            raise SyncError(f"{name}: `{key}` names {value!r}, which is unsafe because {unsafe(value)}.")
        return value

    def paths(values: object, key: str) -> list[str]:
        if not isinstance(values, list) or not all(isinstance(v, str) and v for v in values):
            raise SyncError(f"{name}: `{key}` must be a list of paths.")
        for value in values:
            if unsafe(value):
                raise SyncError(f"{name}: `{key}` names {value!r}, which is unsafe because {unsafe(value)}.")
        return values

    label = text_field("name", path=False, required=True)
    source = text_field("source", path=True, required=False)
    lock = text_field("lock", path=True, required=True)
    own_list = text_field("list", path=True, required=False)
    if lock in NEVER or lock == own_list:
        raise SyncError(f"{name}: `lock` must be a file of its own, not {lock}.")
    exclude = paths(doc.get("exclude", []), "exclude")
    relocate = doc.get("relocate", {})
    if not isinstance(relocate, dict):
        raise SyncError(f"{name}: `relocate` must map template folders to folders here.")
    pairs = list(zip(paths(list(relocate), "relocate"), paths(list(relocate.values()), "relocate")))
    # Every folder named, on either side, is disjoint from every other: then
    # each path has one place here and one origin there, and nothing chains.
    folders = [folder for pair in pairs for folder in pair]
    for i, a in enumerate(folders):
        for b in folders[i + 1:]:
            if covers([a], b) or covers([b], a):
                raise SyncError(f"{name}: `relocate` folders must not overlap, and {a} and {b} do.")
    replace = doc.get("replace", [])
    if not isinstance(replace, list):
        raise SyncError(f"{name}: `replace` must be a list.")
    replacements = []
    for item in replace:
        if (not isinstance(item, dict) or set(item) != {"under", "from", "to"}
                or not all(isinstance(item[k], str) for k in item) or not item["from"] or not item["under"]):
            raise SyncError(f"{name}: each `replace` entry needs `under`, a non-empty `from`, and `to`.")
        paths([item["under"]], "replace")
        replacements.append((item["under"], item["from"], item["to"]))
    return Mapping(label, source, lock, own_list, tuple(exclude), tuple(pairs), tuple(replacements))
