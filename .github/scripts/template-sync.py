#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
# =============================================================================
# Template Sync - bring a generated repository's scaffold up to date, on request
# =============================================================================
# "Use this template" hands over a copy and then forgets it. The stubs, the
# repository scripts, the seeded documents: every fix made to them in the
# template afterwards stays in the template. This carries those fixes into a
# generated repository as one evolving pull request, and never as a push.
#
# THREE FILES DESCRIBE THE RELATIONSHIP, and each has exactly one author.
#
#   .github/template-sync       The OWNER's. Every path the template ships,
#                               in .gitignore syntax: a line naming a path is
#                               kept current, `#/path` is left alone. The
#                               template writes the defaults, the owner flips
#                               them, and each sync redraws the file from the
#                               template's latest list with every flip kept.
#   .github/template-sync.lock  THIS SCRIPT's. Where each file was last
#                               merged from, per file. Never edited by hand.
#   the template's own list     The TEMPLATE AUTHOR's. Checked in the
#                               template itself: every file it ships must be
#                               named, so nothing new arrives unannounced.
#
# WHAT ONLY THE TEMPLATE NEEDS IS NEVER HERE. A template names the files it
# keeps for itself - its sentinel, a contract only it is held to - one to a
# line under `# --- Only ever in the template`, or a folder below the top
# level whose files come and go, such as the drawings of its own README, as
# `#/folder/subfolder/**`. Initialisation deletes every one of them before its
# first commit and the lock it records names none of them, so no sync offers
# one back unless the owner takes the `#` off its line.
# A workflow file is left for the owner to delete instead, since GitHub
# refuses init's token any change under .github/workflows/; no sync touches
# it either while its line is off.
#
# ⚠️ THE BASELINE IS PER FILE, AND THAT IS NOT A DETAIL. Replaying a
# template's real history showed that one baseline for the whole repository
# loses changes silently: a sync pull request with twenty clean updates and
# one conflict gets merged, the baseline moves past the conflict, and no
# later sync ever sees that change again. A file that did not merge keeps the
# baseline it had, so the change is offered again until it lands or the owner
# switches the file off.
#
# ⚠️ THE TEMPLATE IS REWRITTEN INTO THE OWNER'S IDENTITY BEFORE ANY MERGE.
# Initialisation rewrote the template author's identity in this repository.
# Merging raw template content against that leaks the author's name into
# every new file and conflicts on every line init touched; the same replay
# found the leak in more than half of all generation points. So every
# template file passes through init-template.py's own `initialised()` first,
# with the identity init recorded in the lock: one function, imported rather
# than copied, so the two can never disagree about a byte.
#
# WHAT IT NEVER DOES: write a conflict marker, re-create a file the owner
# deleted, touch a path the template does not ship, write the init sentinel,
# write through a symlink, or write outside the repository. A conflict leaves
# the owner's file exactly as it was, and says what the template changed.
#
# Requires: git
# Usage:    template-sync.py run   --template-dir DIR [--template OWNER/REPO] [--ref v1] [--map MAP]
#           template-sync.py check
#           template-sync.py track --repository OWNER/REPO [--version V] [--map MAP]
#           template-sync.py lock  --template OWNER/REPO --owner O --repository O/R
#                                  --name NAME --year YEAR [--root REV]
#           template-sync.py lock  --template OWNER/REPO --map MAP --template-dir DIR --ref REF
#
# With --map, run, track and lock serve a repository DEFINED as a delta of
# its template rather than generated from it - see templatesync/mapping.py.
#
# THIS FILE IS THE ENTRY POINT, AND THE ENGINE IS THE PACKAGE BESIDE IT. The
# composite action runs this file, and init-template.py, check-frontmatter.py
# and the tests load it by path, so it stays where they look and carries every
# name they read. The code is in templatesync/, one concern to a module, each
# importing only from the ones above it here:
#
#   plumbing.py   the errors, the engine's own files, git, and safe paths
#   lists.py      .github/template-sync: read, redrawn, and matched by git
#   lock.py       the lock, its identity, and the lock a repository is born with
#   mapping.py    a mapping, for a repository defined against its template,
#                 and the folders a generated one hid
#   merging.py    one file's three versions merged, machine-written blocks aside
#   decisions.py  one decision per path: template sections, moves, the plan
#   delivery.py   the files written, the redraws, the report, and the redraw jobs
#   syncing.py    `run` itself, from the lock and both trees to a new lock
#   cli.py        the template's own check, the waiting-files issue, and `main`
#
# ⚠️ THE PACKAGE IS NOT CALLED template_sync, AND EVERY LOAD OF THIS FILE GETS
# ITS OWN COPY. A caller that loads this file by path registers it in
# sys.modules as `template_sync`, after its file name, so a package of that
# name would collide with the very module that loads it. And each load is its
# own engine, as it was when the engine was one file: a test that swaps a
# function in the copy it loaded reaches no other. So this file drops the
# templatesync modules an earlier load left in sys.modules, loads each module
# by path from the folder beside it, as its callers load this file, whatever
# the working directory and sys.path, and copies every name of every module
# onto itself. A function finds a name in its own module, so a name is
# swapped in each module of PARTS that holds it, not on this one alone.
# =============================================================================
from __future__ import annotations

import importlib.util
import pathlib
import sys

PACKAGE = "templatesync"


def _load(name: str, path: pathlib.Path, **where):
    """One module, loaded from `path` as `name`, and registered before it runs."""
    spec = importlib.util.spec_from_file_location(name, path, **where)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _load_package(*names: str) -> tuple:
    """The named modules of the package beside this file, loaded afresh, in the order named.

    Each is loaded by path, as this file is, so no import hook a caller has
    installed rewrites it. Each is registered before it runs, as importlib's
    own recipe does: its dataclasses resolve their string annotations through
    sys.modules, and the relative imports of the modules after it find it there.
    """
    folder = pathlib.Path(__file__).absolute().with_name(PACKAGE)
    for stale in [name for name in sys.modules if name == PACKAGE or name.startswith(f"{PACKAGE}.")]:
        del sys.modules[stale]
    package = _load(PACKAGE, folder / "__init__.py", submodule_search_locations=[str(folder)])
    parts = []
    for name in names:
        parts.append(_load(f"{PACKAGE}.{name}", folder / f"{name}.py"))
        setattr(package, name, parts[-1])
    return tuple(parts)


PARTS = _load_package(
    "plumbing", "lists", "lock", "mapping", "merging", "decisions", "delivery", "syncing", "cli"
)
plumbing, lists, lock, mapping, merging, decisions, delivery, syncing, cli = PARTS
for _part in PARTS:
    globals().update((key, value) for key, value in vars(_part).items() if not key.startswith("__"))


if __name__ == "__main__":
    sys.exit(cli.main())
