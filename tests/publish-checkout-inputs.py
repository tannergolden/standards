# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The publishing workflows fetch what CI fetches: Git LFS objects and submodules.

ci.yml takes `lfs` and `submodules`, so a project whose build needs either
passed CI and then built its release from a checkout without them: LFS
pointers in place of assets, empty submodule folders. Each checkout that
builds what is published now takes the same two inputs, off by default.
"""

from __future__ import annotations

import pytest
from conftest import load_yaml

WORKFLOWS = (".github/workflows/release-publish.yml", ".github/workflows/publish-package.yml")


@pytest.mark.parametrize("workflow", WORKFLOWS)
def test_every_checkout_passes_both_inputs(workflow):
    doc = load_yaml(workflow)
    inputs = doc[True]["workflow_call"]["inputs"] if True in doc else doc["on"]["workflow_call"]["inputs"]
    assert inputs["lfs"]["default"] is False and inputs["submodules"]["default"] == "false"
    checkouts = [step for job in doc["jobs"].values() for step in job.get("steps", [])
                 if str(step.get("uses", "")).startswith("actions/checkout@")]
    assert checkouts
    for step in checkouts:
        assert step["with"]["lfs"] == "${{ inputs.lfs }}", step.get("name")
        assert step["with"]["submodules"] == "${{ inputs.submodules }}", step.get("name")
