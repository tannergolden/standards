# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A promotion is not a misnamed branch, and a fork's branch is not ours to name.

Validate Branch Name failed every pull request whose head had no
`<type>/` prefix. A promotion, Development into Preview or Preview into
Release, opens from a long-lived branch whose name carries no type, so the
check went red on the one pull request the branching strategy requires.
And a fork's `patch-1`, which GitHub's web editor makes, failed with advice
to rename a branch an open pull request cannot rename.

The step now passes the five long-lived names exactly, and the job skips a
pull request from a fork; every other name is checked as before.
"""

from __future__ import annotations

import pytest
from conftest import load_yaml, workflow_inputs, workflow_step_shell

WORKFLOW = ".github/workflows/semantic-pr.yml"
STEP = workflow_step_shell(WORKFLOW, "branch-name", "🌿 Check topic branch prefix")
INPUTS = workflow_inputs(WORKFLOW)


def check(run_shell, head: str):
    return run_shell(STEP, env={"HEAD_REF": head, "PREFIXES": INPUTS["branch-prefixes"]["default"],
                                "AGENT_PREFIXES": INPUTS["agent-prefixes"]["default"]})


@pytest.mark.parametrize("head", ["Development", "Preview", "Release", "Experimental", "Archived"])
def test_a_promotion_from_a_long_lived_branch_passes(run_shell, head):
    result = check(run_shell, head)
    assert result.returncode == 0, result


@pytest.mark.parametrize("head", ["patch-1", "main", "preview", "Development-2", "feature"])
def test_any_other_name_without_a_type_still_fails(run_shell, head):
    result = check(run_shell, head)
    assert result.returncode != 0, result


def test_a_topic_branch_passes(run_shell):
    assert check(run_shell, "feat/sign-in-page").returncode == 0


def test_a_fork_is_not_checked():
    condition = load_yaml(WORKFLOW)["jobs"]["branch-name"]["if"]
    assert "github.event.pull_request.head.repo.full_name == github.repository" in condition
