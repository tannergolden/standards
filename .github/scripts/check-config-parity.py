#!/usr/bin/env python3
"""Assert the root editor and markdownlint configs match the golden path template's.

`.editorconfig` and `.markdownlint.json` have to sit at a repository's root:
editors search upward for the first, and markdownlint discovers the second
there. So these standards keep a copy, and so does tannergolden/path, which
every repository generated from it takes through 🔄 Template Sync. No sync
carries a file from here into the template, so the two copies were kept by
hand, and the editor configs had already drifted apart.

This compares each pair byte for byte. The template's copies are read over
HTTPS from its default branch; CONFIG_PARITY_PATH_DIR names a local checkout
of it instead, offline or in the tests. A copy that cannot be read fails the
check, as a missing file here does. Change the template's first, then this
one, since this is what reads it.

Run it with `make check-config`, or as part of `make lint-docs`, which
`make check` runs and Cut Release with it.

Exit 0 when every pair matches, 1 naming each that does not.
"""

from __future__ import annotations

import os
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = "https://raw.githubusercontent.com/tannergolden/path/HEAD/"
OVERRIDE = "CONFIG_PARITY_PATH_DIR"
FILES = (".editorconfig", ".markdownlint.json")


def template_copy(rel: str) -> bytes:
    """The golden path template's copy of `rel`, or the local checkout's."""
    local = os.environ.get(OVERRIDE)
    if local:
        return (Path(local) / rel).read_bytes()
    with urllib.request.urlopen(TEMPLATE + rel, timeout=30) as response:  # noqa: S310 - a fixed https URL
        return response.read()


def main() -> int:
    failed = 0
    for rel in FILES:
        here = ROOT / rel
        if not here.is_file():
            print(f"::error::{rel} is missing here; it cannot be compared.")
            failed += 1
            continue
        try:
            theirs = template_copy(rel)
        except (OSError, ValueError) as exc:
            print(f"::error::tannergolden/path's {rel} could not be read ({exc}).")
            print(f"         Offline, set {OVERRIDE} to a local checkout of it.")
            failed += 1
            continue
        if here.read_bytes() != theirs:
            print(f"::error::{rel} differs from tannergolden/path's. Change the template's, then copy it here.")
            failed += 1
    if failed:
        return 1
    print(f"OK: {', '.join(FILES)} match tannergolden/path's.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
