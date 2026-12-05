# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Auto-merge is queued only once the base branch requires a check.

`gh pr merge --auto` waits for required checks, and with none required it
merges at once. That is every generated repository until its rulesets are
applied, and every private one on a plan without rulesets, so a Dependabot
update merged seconds after it opened, before or despite its checks. The
step now asks whether a ruleset or branch protection requires a check on
the base branch, and holds the merge with a warning when none does.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from conftest import ROOT, workflow_step_shell

AUTOMERGE = ".github/workflows/dependabot-automerge.yml"
OPEN_PR = ROOT / ".github/scripts/open-pr.sh"


def enable(run_shell, fake_gh, rules: str, branch: str):
    fake_gh.route("repos/owner/repo/rules/branches/main", rules)
    fake_gh.route("repos/owner/repo/branches/main", branch)
    fake_gh.route("pr merge", "")
    return run_shell(
        workflow_step_shell(AUTOMERGE, "dependabot", "🚀 Enable Auto-Merge"),
        env=fake_gh.env(GH_TOKEN="token", REPO="owner/repo", BASE="main",
                        PR_URL="https://github.com/owner/repo/pull/7"),
    )


UNPROTECTED = json.dumps({"name": "main", "protected": False})
REQUIRED_RULE = json.dumps([{"type": "required_status_checks", "parameters": {}}])
PROTECTED = json.dumps({"name": "main", "protection": {"required_status_checks": {"contexts": ["ci"]}}})


class TestTheDependabotMergeWaitsForARequiredCheck:
    def test_nothing_required_holds_the_merge(self, run_shell, fake_gh):
        result = enable(run_shell, fake_gh, "[]", UNPROTECTED)
        assert result.returncode == 0
        assert not any("pr merge" in call for call in fake_gh.calls)
        assert "Auto-merge held" in result.stdout

    def test_a_ruleset_that_requires_a_check_queues_it(self, run_shell, fake_gh):
        result = enable(run_shell, fake_gh, REQUIRED_RULE, UNPROTECTED)
        assert result.returncode == 0
        assert any("pr merge --auto --squash" in call for call in fake_gh.calls)

    def test_branch_protection_that_requires_a_check_queues_it(self, run_shell, fake_gh):
        result = enable(run_shell, fake_gh, "[]", PROTECTED)
        assert result.returncode == 0
        assert any("pr merge --auto --squash" in call for call in fake_gh.calls)

    def test_an_answer_it_cannot_read_holds_the_merge(self, run_shell, fake_gh):
        fake_gh.route("repos/owner/repo/rules/branches/main", "", 1)
        fake_gh.route("repos/owner/repo/branches/main", "", 1)
        fake_gh.route("pr merge", "")
        result = run_shell(
            workflow_step_shell(AUTOMERGE, "dependabot", "🚀 Enable Auto-Merge"),
            env=fake_gh.env(GH_TOKEN="token", REPO="owner/repo", BASE="main",
                            PR_URL="https://github.com/owner/repo/pull/7"))
        assert result.returncode == 0
        assert not any("pr merge" in call for call in fake_gh.calls)


@pytest.mark.parametrize("answer, merges", [(("[]", UNPROTECTED), False), ((REQUIRED_RULE, UNPROTECTED), True),
                                            (("[]", PROTECTED), True)])
def test_open_pr_asks_the_same_question(run_shell, fake_gh, answer, merges, tmp_path: Path):
    """The pull requests the standards' own workflows open with AUTOMERGE=true are held the same way."""
    text = OPEN_PR.read_text(encoding="utf-8")
    start = text.index("requires_a_check() {")
    end = text.index("\n}\n", start) + 3
    fake_gh.route("repos/owner/repo/rules/branches/main", answer[0])
    fake_gh.route("repos/owner/repo/branches/main", answer[1])
    result = run_shell(text[start:end] + "requires_a_check && echo REQUIRED || echo NONE\n",
                       env=fake_gh.env(GITHUB_REPOSITORY="owner/repo", BASE="main"))
    assert ("REQUIRED" if merges else "NONE") in result.stdout
