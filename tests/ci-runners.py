# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Lint, Test & Build runs where the project builds, and checks out what it needs.

`ci.yml` ran its required job on ubuntu-latest alone, so a project that
only builds on macOS or Windows could not use it, and its checkout fetched
neither Git LFS objects nor submodules, so a repository that keeps either
built from placeholders. `runs-on`, `lfs` and `submodules` fix that, and
`java-version` reaches the setup action, which already took it.

Every one is optional, and its default is what the job did before, so a
stub that passes none of them runs exactly as it always has. A Windows
runner hands a `run:` block to PowerShell unless told otherwise, so the job
names bash for all of them, and harden-runner, which watches a Linux runner
alone, is skipped anywhere else. These hold the wiring, read from the file
that ships.
"""

from __future__ import annotations

import pytest
from conftest import load_yaml, workflow_inputs

CI = ".github/workflows/ci.yml"


def jobs() -> dict:
    return load_yaml(CI)["jobs"]


def validate_step(name: str) -> dict:
    return next(step for step in jobs()["validate"]["steps"] if step.get("name") == name)


class TestTheInputs:
    @pytest.mark.parametrize(
        ("name", "kind", "default"),
        [
            ("runs-on", "string", "ubuntu-latest"),
            ("lfs", "boolean", False),
            ("submodules", "string", "false"),
            ("java-version", "string", "21"),
        ],
    )
    def test_each_is_optional_and_defaults_to_what_the_job_did_before(self, name, kind, default):
        spec = workflow_inputs(CI)[name]
        assert spec["required"] is False
        assert spec["type"] == kind
        assert spec["default"] == default


class TestTheRunner:
    def test_the_required_job_runs_where_the_caller_says(self):
        assert jobs()["validate"]["runs-on"] == "${{ inputs.runs-on }}"

    def test_every_other_job_stays_on_ubuntu(self):
        """They read the tree, which is the same on every runner."""
        others = {job_id: job["runs-on"] for job_id, job in jobs().items() if job_id != "validate"}
        assert others, "ci.yml has no job beside validate to hold"
        assert set(others.values()) == {"ubuntu-latest"}, others

    def test_every_run_block_is_bash(self):
        """Windows would run a `run:` block with no shell under PowerShell."""
        validate = jobs()["validate"]
        assert validate["defaults"]["run"]["shell"] == "bash"
        shells = {step.get("shell") for step in validate["steps"] if "run" in step}
        assert shells <= {None, "bash"}, shells

    def test_harden_runner_is_skipped_off_linux(self):
        hardening = [
            step
            for step in jobs()["validate"]["steps"]
            if "actions/harden@" in step.get("uses", "")
        ]
        assert hardening, "the job no longer hardens its runner"
        for step in hardening:
            assert step["if"] == "${{ runner.os == 'Linux' }}"


class TestTheCheckout:
    def test_lfs_and_submodules_reach_the_checkout(self):
        checkout = validate_step("📂 Checkout Calling Repository")["with"]
        assert checkout["lfs"] == "${{ inputs.lfs }}"
        assert checkout["submodules"] == "${{ inputs.submodules }}"

    def test_the_checkout_still_keeps_no_credential(self):
        assert (
            validate_step("📂 Checkout Calling Repository")["with"]["persist-credentials"] is False
        )


class TestTheToolchain:
    def test_java_version_reaches_the_setup_action(self):
        assert (
            validate_step("🧰 Setup Toolchain")["with"]["java-version"]
            == "${{ inputs.java-version }}"
        )

    def test_the_default_matches_the_setup_actions_own(self):
        action = load_yaml(".github/actions/setup/action.yml")["inputs"]["java-version"]["default"]
        assert workflow_inputs(CI)["java-version"]["default"] == action


class TestThePythonItRuns:
    """A Windows runner names its interpreter `python`, so the actions the job calls fall back to it."""

    ACTIONS = (".github/actions/check-frontmatter/action.yml", ".github/actions/machined-blocks/action.yml")

    def interpreters(self, tmp_path, python3_works: bool):
        bin_dir = tmp_path / "bin"
        bin_dir.mkdir()
        for name, works in (("python3", python3_works), ("python", True)):
            tool = bin_dir / name
            tool.write_text(
                "#!/bin/sh\n"
                + ("" if works else "exit 9009\n")
                + f'[ "$1" = -c ] || echo "{name} $1" >> "{tmp_path}/ran"\n',
                encoding="utf-8",
            )
            tool.chmod(0o755)
        return bin_dir

    @pytest.mark.parametrize("rel", ACTIONS)
    @pytest.mark.parametrize("python3_works, ran", [(True, "python3"), (False, "python")])
    def test_python3_where_it_runs_else_python(self, rel, python3_works, ran, tmp_path, run_shell):
        bin_dir = self.interpreters(tmp_path, python3_works)
        script = load_yaml(rel)["runs"]["steps"][0]["run"]
        result = run_shell(script, cwd=tmp_path, env={
            "PATH": f"{bin_dir}:/usr/bin:/bin",
            "GITHUB_ACTION_PATH": "/action",
            "MODE": "warn",
        })
        assert result.returncode == 0, result.output
        lines = (tmp_path / "ran").read_text(encoding="utf-8").split()
        assert lines[0] == ran and lines[1].startswith("/action/../../scripts/"), lines
