# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The lock, .github/template-sync.lock: each file's baseline, the identity
init stamped, and a new repository's first lock.

The lock is read strictly, because a baseline guessed merges the owner's own
edits away. The identity it records is applied through init-template.py's
own `initialised()`, loaded from beside template-sync.py when this module is
imported. init-template.py loads template-sync.py in turn, but only once one
of its functions needs it, so loading either never loads itself again.
"""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import pathlib
import re
import sys
from collections.abc import Callable

from .lists import template_only
from .plumbing import (
    LIST_PATH,
    LOCK_PATH,
    SENTINEL,
    SyncError,
    read_blobs,
    root_commit,
    tree,
    unsafe,
)

LOCK_FORMAT = 1

SHA = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
MODES = frozenset({"100644", "100755"})
TEMPLATE_NAME = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?/[A-Za-z0-9._-]+$")


# =============================================================================
# Identity: init-template.py's own rules
# =============================================================================


def _load_init():
    path = pathlib.Path(__file__).parent.with_name("init-template.py")
    spec = importlib.util.spec_from_file_location("init_template", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


INIT = _load_init()


@dataclasses.dataclass(frozen=True)
class Identity:
    """What initialisation stamped: kept in the lock so every run rewrites alike."""

    owner: str
    repository: str
    name: str
    year: int


def rewriter(identity: Identity | None, template: str) -> Callable[[str, bytes], bytes]:
    """What init did to each file, as a function of its path and content."""
    if identity is None:
        return lambda _path, data: data
    template_owner = template.split("/", 1)[0]

    def apply(path: str, data: bytes) -> bytes:
        return INIT.initialised(
            path,
            data,
            owner=identity.owner,
            repo=identity.repository,
            display=identity.name,
            template_owner=template_owner,
            year=identity.year,
        )

    return apply


# =============================================================================
# The lock: .github/template-sync.lock
# =============================================================================


@dataclasses.dataclass(frozen=True)
class FileState:
    """Where one file was last merged from: a template blob, and its mode."""

    blob: str
    mode: str
    deleted: bool = False


@dataclasses.dataclass
class Lock:
    template: str
    version: str
    commit: str
    identity: Identity | None
    files: dict[str, FileState]
    pending: dict[str, dict]


def load_lock(text: str, name: str = LOCK_PATH) -> Lock:
    """Parse and validate a lock, naming the first thing wrong with it.

    Strict on purpose. A lock read loosely is a baseline guessed, and a wrong
    baseline merges the owner's own edits away as if the template made them.
    """
    try:
        doc = json.loads(text)
    except ValueError as exc:
        raise SyncError(f"{name} is not valid JSON ({exc}). Restore it from history.") from None
    if not isinstance(doc, dict):
        raise SyncError(f"{name} must be a JSON object.")
    if doc.get("format") != LOCK_FORMAT:
        raise SyncError(f"{name} is format {doc.get('format')!r}; this script reads format {LOCK_FORMAT}.")
    unknown = set(doc) - {"//", "format", "template", "version", "commit", "identity", "files", "pending"}
    if unknown:
        raise SyncError(f"{name} has keys this script does not know: {sorted(unknown)}.")
    # Typed before defaulted: `value or ""` would read an empty list, a zero
    # or a false as "absent" and carry on, which is the loose read this
    # function exists to refuse.
    template = doc.get("template", "")
    if not isinstance(template, str) or (template and not TEMPLATE_NAME.match(template)):
        raise SyncError(f"{name} names {template!r} as its template, which is not OWNER/REPO.")
    commit = doc.get("commit", "")
    if not isinstance(commit, str) or (commit and not SHA.match(commit)):
        raise SyncError(f"{name} records {commit!r} as its commit, which is not a SHA.")
    version = doc.get("version", "")
    if not isinstance(version, str):
        raise SyncError(f"{name}: `version` must be a string.")
    identity = None
    raw_identity = doc.get("identity")
    if raw_identity is not None:
        if not isinstance(raw_identity, dict) or set(raw_identity) != {"owner", "repository", "name", "year"}:
            raise SyncError(f"{name}: `identity` needs exactly owner, repository, name and year.")
        if not all(isinstance(raw_identity[k], str) and raw_identity[k] for k in ("owner", "repository", "name")):
            raise SyncError(f"{name}: `identity` owner, repository and name must be non-empty strings.")
        if (not isinstance(raw_identity["year"], int) or isinstance(raw_identity["year"], bool)
                or not 1970 <= raw_identity["year"] <= 9999):
            raise SyncError(f"{name}: `identity.year` must be a four-digit year.")
        identity = Identity(**raw_identity)
    raw_files = doc.get("files")
    if not isinstance(raw_files, dict):
        raise SyncError(f"{name}: `files` must be an object mapping paths to their baselines.")
    files: dict[str, FileState] = {}
    for path, state in raw_files.items():
        reason = unsafe(path)
        if reason:
            raise SyncError(f"{name} names {path!r}, which is unsafe because {reason}.")
        if not isinstance(state, dict) or not {"blob", "mode"} <= set(state) <= {"blob", "mode", "deleted"}:
            raise SyncError(f"{name}: {path} needs `blob` and `mode`, and nothing but `deleted` besides.")
        if not isinstance(state["blob"], str) or not SHA.match(state["blob"]):
            raise SyncError(f"{name}: {path} has blob {state['blob']!r}, which is not a SHA.")
        if state["mode"] not in MODES:
            raise SyncError(f"{name}: {path} has mode {state['mode']!r}; only 100644 and 100755 are synced.")
        deleted = state.get("deleted", False)
        if not isinstance(deleted, bool):
            raise SyncError(f"{name}: {path} has a `deleted` that is not true or false.")
        files[path] = FileState(state["blob"], state["mode"], deleted)
    pending = doc.get("pending", {})
    if not isinstance(pending, dict) or not all(isinstance(v, dict) for v in pending.values()):
        raise SyncError(f"{name}: `pending` must map paths to objects.")
    return Lock(template, version, commit, identity, files, pending)


def dump_lock(lock: Lock, writer: str = "🔄 Template Sync") -> str:
    doc: dict = {
        # Read by nothing here: it is what a person - and a folder index -
        # sees first when they open the file.
        "//": f"Where each file here was last synced from. Written by {writer} alone; never edit it by hand.",
        "format": LOCK_FORMAT,
        "template": lock.template,
        "version": lock.version,
        "commit": lock.commit,
        "identity": dataclasses.asdict(lock.identity) if lock.identity else None,
        "files": {
            path: {"blob": s.blob, "mode": s.mode, **({"deleted": True} if s.deleted else {})}
            for path, s in sorted(lock.files.items())
        },
        "pending": {path: lock.pending[path] for path in sorted(lock.pending)},
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def generation_lock(
    repo: pathlib.Path,
    *,
    template: str,
    identity: Identity,
    root: str | None = None,
) -> Lock:
    """The lock a repository is born with: every file exactly as generated.

    Taken from the ROOT commit, which is the template's own tree byte for byte
    when GitHub generates a repository, so each blob is the template's and the
    template's history can always produce it. The list is recorded too: it is
    the base every later redraw of the owner's copy is measured against.

    ⚠️ WHAT THE LIST KEEPS FOR THE TEMPLATE ALONE IS LEFT OUT. Initialisation
    deletes it before its first commit, so this repository never holds it -
    or, a workflow file init may not change, leaves it for the owner to
    delete. A baseline for it would read that absence as the owner's own
    deletion: the day they took the `#` off its line to have it, the sync
    would switch it straight back off and say they had deleted it.
    """
    entries = tree(repo, root or root_commit(repo))
    listed = entries.get(LIST_PATH)
    raw = read_blobs(repo, [listed.sha]).get(listed.sha) if listed is not None and listed.kind == "blob" else None
    only = template_only(raw.decode("utf-8", "replace") if raw is not None else None, entries)
    files = {
        path: FileState(entry.sha, entry.mode)
        for path, entry in entries.items()
        if entry.kind == "blob" and entry.mode in MODES and path not in (SENTINEL, LOCK_PATH)
        and path not in only and not unsafe(path)
    }
    return Lock(template, "", "", identity, files, {})
