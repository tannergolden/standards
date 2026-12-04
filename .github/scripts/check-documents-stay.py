#!/usr/bin/env python3
"""Refuse a release that drops a document the last release of its major had.

Every repository links to these standards at `blob/v1/...`, so a document
and the gate it describes move together, on a release. That only holds
while each path a release published keeps resolving: Cut Release moves `v1`,
and a document renamed or deleted since the last release would turn every
link to it into a 404 the moment it does. The link checker skips `blob`
links, so nothing else would notice.

So a Markdown file the last release of this major held must still be here.
A document that moves keeps a short page at its old path that links to the
new one, the way `actions/` keeps each action's old address working, until
the next major, which may drop them.

    python3 .github/scripts/check-documents-stay.py v1.20.0

The version is the one about to be cut. The last release is the newest
`vX.Y.Z` tag of the same major, older than it; the tags have to be here
(`git fetch --tags`). A new major, or a major with no release yet, has
nothing to keep and passes.

Exit 0 when every document stays, 1 naming each one that does not, 2 on a
bad version or no readable tags.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout


def last_release(version: str) -> str | None:
    """The newest release tag of `version`'s major that is older than it."""
    wanted = tuple(int(part) for part in VERSION.match(version).groups())
    older = []
    for tag in git("tag", "--list", "v*.*.*").split():
        match = VERSION.match(tag)
        if not match:
            continue
        parts = tuple(int(part) for part in match.groups())
        if parts[0] == wanted[0] and parts < wanted:
            older.append((parts, tag))
    return max(older)[1] if older else None


def documents(ref: str) -> set[str]:
    """Every Markdown file `ref` holds."""
    return {
        path
        for path in git("ls-tree", "-r", "--name-only", ref).splitlines()
        if path.endswith(".md")
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not VERSION.match(argv[1]):
        print("usage: check-documents-stay.py vX.Y.Z", file=sys.stderr)
        return 2
    version = argv[1]
    try:
        previous = last_release(version)
    except subprocess.CalledProcessError as exc:
        print(f"check-documents-stay: could not read the tags: {exc.stderr.strip()}", file=sys.stderr)
        return 2
    if previous is None:
        print(f"No earlier release of {version}'s major, so no document has to stay.")
        return 0
    gone = sorted(documents(previous) - documents("HEAD"))
    if not gone:
        print(f"Every document {previous} published is still here.")
        return 0
    for path in gone:
        print(
            f"::error title=Release::{path} was in {previous} and is gone. Links to it at "
            f"blob/v{version[1:].split('.')[0]}/ break when the major tag moves. Keep a short page "
            "at the old path that links to the new one, until the next major."
        )
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
