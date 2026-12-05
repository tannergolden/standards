# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Every script asks GitHub for one REST API version, and this fails before GitHub stops serving it.

Six scripts send `X-GitHub-Api-Version`. Two of them, the commit check and
the DCO check, sit behind the required `pr` check and fail closed, so the
day GitHub stops serving the version they name, every pull request in every
repository on this major stops being mergeable, and nothing fails before
that day. GitHub gives each version at least 24 months of support once the
next is out, and names the end date on its API versions page:
https://docs.github.com/en/rest/about-the-rest-api/api-versions

This fails the weekly Self Checks from 180 days before the end date of the
version in use, which is time to move every script in a minor release. When
a script moves, the version and its end date below move with it.
"""

from __future__ import annotations

import datetime
import re

from conftest import ROOT

VERSION = "2022-11-28"
# The date GitHub's API versions page gives for the end of VERSION's support.
ENDS = datetime.date(2028, 3, 10)
WARNING = datetime.timedelta(days=180)
PATTERN = re.compile(r"X-GitHub-Api-Version[\"']?\s*[:,]\s*[\"']?(\d{4}-\d{2}-\d{2})")


def pinned() -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for path in (ROOT / ".github").rglob("*"):
        if path.is_file() and path.suffix in {".py", ".sh", ".yml", ".js"}:
            for version in PATTERN.findall(path.read_text(encoding="utf-8", errors="replace")):
                found.setdefault(version, set()).add(str(path.relative_to(ROOT)))
    return found


def test_every_script_asks_for_the_same_version():
    found = pinned()
    assert set(found) == {VERSION}, f"scripts ask for more than one version, or another one: {found}"
    assert len(found[VERSION]) >= 6, f"a script no longer sends the header this test watches: {found}"


def test_the_version_is_moved_before_github_stops_serving_it():
    assert datetime.datetime.now(datetime.UTC).date() < ENDS - WARNING, (
        f"GitHub stops serving REST API version {VERSION} on {ENDS:%Y-%m-%d}. Move every script in "
        f"{sorted(pinned().get(VERSION, ()))} to the current version in a minor release, then update "
        "VERSION and ENDS here."
    )
