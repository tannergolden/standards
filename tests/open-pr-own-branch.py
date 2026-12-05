# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""open-pr.sh adopts only a pull request from this repository's own branch.

`gh pr list --head` matches a branch by name alone, so a fork's pull request
from a branch named `chore/template-sync` matched as well. The run then
rewrote that pull request's title and body, commented on it, and with
AUTOMERGE queued it to merge with the owner's token.
"""

from __future__ import annotations

import json

from conftest import ROOT

OPEN_PR = ROOT / ".github/scripts/open-pr.sh"


def lookup(run_shell, fake_gh, prs):
    text = OPEN_PR.read_text(encoding="utf-8")
    start = text.index('EXISTING=$(gh pr list')
    end = text.index("\n", text.index("--jq", start)) + 1
    fake_gh.route("pr list", json.dumps(prs))
    return run_shell(text[start:end] + 'echo "EXISTING=[$EXISTING]"\n',
                     env=fake_gh.env(BRANCH="chore/template-sync"))


def test_a_forks_pull_request_is_not_adopted(run_shell, fake_gh):
    result = lookup(run_shell, fake_gh, [{"number": 7, "isCrossRepository": True}])
    assert "EXISTING=[]" in result.stdout


def test_a_pull_request_from_this_repository_is_adopted(run_shell, fake_gh):
    result = lookup(run_shell, fake_gh, [{"number": 7, "isCrossRepository": True},
                                         {"number": 9, "isCrossRepository": False}])
    assert "EXISTING=[9]" in result.stdout


def test_no_pull_request_leaves_it_empty(run_shell, fake_gh):
    result = lookup(run_shell, fake_gh, [])
    assert "EXISTING=[]" in result.stdout
