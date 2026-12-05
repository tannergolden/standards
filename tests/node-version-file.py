# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A `.nvmrc` can name CI's Node.js version.

setup-node prefers `node-version` whenever both are given, so the file wins
only if `node-version` is emptied when a file is named. CI's input reaches
both setup-node calls, and the forwarder under actions/ carries it too.
"""

from __future__ import annotations

from conftest import load_yaml, workflow_on

SETUP = ".github/actions/setup/action.yml"


def node_steps():
    steps = load_yaml(SETUP)["runs"]["steps"]
    return [s for s in steps if str(s.get("uses", "")).startswith("actions/setup-node@")]


def test_every_setup_node_call_lets_the_file_decide():
    steps = node_steps()
    assert len(steps) == 2
    for step in steps:
        assert step["with"]["node-version-file"] == "${{ inputs.node-version-file }}"
        assert step["with"]["node-version"] == "${{ inputs.node-version-file == '' && inputs.node-version || '' }}"


def test_ci_and_the_forwarder_pass_it_on():
    ci = load_yaml(".github/workflows/ci.yml")
    assert workflow_on(ci)["workflow_call"]["inputs"]["node-version-file"]["default"] == ""
    setup = next(s for job in ci["jobs"].values() for s in job.get("steps", []) if s.get("id") == "setup")
    assert setup["with"]["node-version-file"] == "${{ inputs.node-version-file }}"
    forwarder = load_yaml("actions/setup/action.yml")
    assert "node-version-file" in forwarder["inputs"]
    assert forwarder["runs"]["steps"][0]["with"]["node-version-file"] == "${{ inputs.node-version-file }}"


def test_a_package_one_folder_down_gets_the_version_it_asked_for():
    first = node_steps()[0]
    condition = " ".join(first["if"].split())
    assert "hashFiles('*/package.json') != ''" in condition
    assert "inputs.node-version != '22.x' || inputs.node-version-file != ''" in condition
    default = load_yaml(SETUP)["inputs"]["node-version"]["default"]
    assert f"'{default}'" in condition, "the condition names the input's default"
