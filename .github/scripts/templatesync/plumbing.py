# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""What every other part of Template Sync stands on: its errors, the files
it keeps, git, and safe paths.

Nothing here knows what a list, a lock or a merge is. The engine's own files
are named once, with the paths no list may ever sync; git's plumbing runs
through `git`, which turns a failure into a sentence; and `unsafe` says why
a path must never be written, whoever named it.
"""

from __future__ import annotations

import dataclasses
import os
import pathlib
import re
import subprocess
from collections.abc import Iterable

LIST_PATH = ".github/template-sync"
LOCK_PATH = ".github/template-sync.lock"
SENTINEL = ".github/TEMPLATE_INIT"
WORKFLOW_DIR = ".github/workflows/"

# Never synced, whatever any list says. The sentinel because re-creating it
# re-runs initialisation over a repository that already has history; the
# list and the lock because they describe THIS repository's relationship
# and are kept by rules of their own.
NEVER = frozenset({SENTINEL, LIST_PATH, LOCK_PATH})


class SyncError(Exception):
    """A problem the run must stop on, with a sentence naming it."""


class Skip(Exception):
    """Nothing to do yet, and nothing wrong: said once, as a notice."""


# =============================================================================
# Saying things: workflow commands and the report
# =============================================================================
#
# ⚠️ A FILE NAME IS DATA, AND MAY HOLD ANYTHING. A name with a line break in
# it, printed raw in a workflow command, starts a command of its own on the
# next line, and a backtick in it ends the code span a report wraps it in.
# Every name and message this script prints goes through one of these two.


def command(kind: str, message: str, **properties: str) -> str:
    """A workflow command line, `::kind prop=value,...::message`, escaped as GitHub reads it."""
    def data(text: str) -> str:
        return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")

    props = ",".join(f"{key}={data(str(value)).replace(':', '%3A').replace(',', '%2C')}"
                     for key, value in properties.items())
    return f"::{kind}{' ' + props if props else ''}::{data(str(message))}"


def code(text: str) -> str:
    """`text` as a Markdown code span: control characters shown as `?`, and fenced past any backtick run inside."""
    text = re.sub(r"[\x00-\x1f\x7f]", "?", text)
    fence = "`" * (1 + max((len(run) for run in re.findall(r"`+", text)), default=0))
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{pad}{text}{pad}{fence}"


# =============================================================================
# Git
# =============================================================================


def git(repo: pathlib.Path | str, *args: str, data: bytes | None = None, ok: tuple[int, ...] = (0,),
        env: dict | None = None) -> bytes:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        input=data,
        capture_output=True,
        check=False,
        env={**os.environ, **env} if env else None,
    )
    if proc.returncode not in ok:
        detail = proc.stderr.decode("utf-8", "replace").strip().splitlines()
        raise SyncError(
            f"`git {' '.join(args[:2])}` failed in {repo}: {detail[-1] if detail else 'no output'}"
        )
    return proc.stdout


def encode(path: str) -> bytes:
    return path.encode("utf-8", "surrogateescape")


def decode(raw: bytes) -> str:
    return raw.decode("utf-8", "surrogateescape")


@dataclasses.dataclass(frozen=True)
class Entry:
    """One path in a git tree."""

    mode: str
    kind: str
    sha: str


def tree(repo: pathlib.Path, rev: str) -> dict[str, Entry]:
    """Every path in `rev`'s tree, recursively, keyed by its POSIX path."""
    out: dict[str, Entry] = {}
    for record in git(repo, "ls-tree", "-r", "-z", "--full-tree", rev).split(b"\0"):
        if not record:
            continue
        meta, _, path = record.partition(b"\t")
        mode, kind, sha = meta.decode().split()
        out[decode(path)] = Entry(mode, kind, sha)
    return out


def read_blobs(repo: pathlib.Path, shas: Iterable[str]) -> dict[str, bytes]:
    """Blob contents by SHA, in one `cat-file --batch`. Missing ones are left out."""
    wanted = sorted(set(shas))
    if not wanted:
        return {}
    raw = git(repo, "cat-file", "--batch", data=("\n".join(wanted) + "\n").encode())
    out: dict[str, bytes] = {}
    pos = 0
    for sha in wanted:
        end = raw.index(b"\n", pos)
        header = raw[pos:end].decode().split()
        pos = end + 1
        if len(header) == 2 and header[1] == "missing":
            continue
        _, kind, size = header
        size = int(size)
        if kind == "blob":
            out[sha] = raw[pos:pos + size]
        pos += size + 1
    return out


def resolve(repo: pathlib.Path, ref: str) -> str | None:
    """The commit a tag, branch or SHA names in the template, or None."""
    for candidate in (f"refs/tags/{ref}", f"refs/heads/{ref}", f"refs/remotes/origin/{ref}", ref):
        out = git(repo, "rev-parse", "--verify", "-q", f"{candidate}^{{commit}}", ok=(0, 1, 128)).strip()
        if out:
            return out.decode()
    return None


def version_label(repo: pathlib.Path, commit: str, ref: str) -> str:
    """The exact `vX.Y.Z` on a commit when there is one, else the ref and a short SHA."""
    tags = git(repo, "tag", "--points-at", commit).decode().split()
    versions = [t for t in tags if re.fullmatch(r"v\d+\.\d+\.\d+", t)]
    if versions:
        return max(versions, key=lambda t: tuple(int(n) for n in t[1:].split(".")))
    if re.fullmatch(r"[0-9a-f]{7,64}", ref) and commit.startswith(ref):
        return commit[:7]  # a commit named by its own SHA needs no second copy of it
    return f"{ref}@{commit[:7]}"


def newer_objects(repo: pathlib.Path, commit: str) -> set[str]:
    """Everything only the template's NEWER history holds: reachable from a ref that contains `commit`, not from it.

    Divergent history - an old tag left behind by a rewrite - is not newer,
    so a baseline found only there is not mistaken for one from the future.
    """
    refs = [r for r in git(repo, "for-each-ref", "--contains", commit, "--format=%(objectname)").decode().split()
            if r != commit]
    if not refs:
        return set()
    return set(git(repo, "rev-list", "--objects", "--no-object-names", *refs, "--not", commit).decode().split())


def root_commit(repo: pathlib.Path) -> str:
    roots = git(repo, "rev-list", "--max-parents=0", "HEAD").decode().split()
    if not roots:
        raise SyncError("This repository has no commits.")
    return roots[-1]


# =============================================================================
# Paths
# =============================================================================


def unsafe(path: str) -> str | None:
    """Why a path must never be written, or None when it is safe.

    A git tree cannot hold most of these, but a lock file is plain text that
    anyone with write access can edit, and the cost of checking is nothing.
    """
    if not path or path.startswith("/") or "\\" in path or "\0" in path:
        return "it is not a relative POSIX path"
    if re.search(r"[\x00-\x1f\x7f]", path):
        return "its name holds a control character, such as a line break"
    try:
        path.encode("utf-8")
    except UnicodeEncodeError:
        return "its name is not valid UTF-8"
    parts = path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return "it climbs out of the repository or has an empty segment"
    if any(part.lower() == ".git" for part in parts):
        return "it names git's own directory"
    return None


def escape(path: str) -> str:
    """The anchored .gitignore pattern that matches exactly `path` and nothing else."""
    out = re.sub(r"([\\*?\[])", r"\\\1", path)
    if out.endswith(" "):
        out = out[:-1] + "\\ "
    return "/" + out


def unescape(key: str) -> str:
    """The path an anchored, literal entry names: the inverse of `escape`."""
    return re.sub(r"\\(.)", r"\1", key[1:] if key.startswith("/") else key)


def literal(key: str) -> bool:
    """True when an entry names one path rather than a pattern of them."""
    unescaped = re.sub(r"\\.", "", key)
    return not any(ch in unescaped for ch in "*?[") and not key.endswith("/")


def folder_line(key: str) -> bool:
    """True when an entry names every file in one folder below the top level: `/folder/subfolder/**`.

    The one pattern TEMPLATE_ONLY takes. A folder whose files come and go -
    the drawings of the template's own README, which a tool redraws - cannot
    be named a file to a line, since each new file would need a line of its
    own before the template's check passed. A folder at the top level is
    refused: `/.github/**` or `/src/**` holds a project's own work, and this
    list among it, so a line that took one would take far more than it says.
    """
    if not (key.startswith("/") and key.endswith("/**")):
        return False
    folder = key[1:-3]
    return "/" in folder and "" not in folder.split("/") and literal("/" + folder)
