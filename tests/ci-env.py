# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""CI_ENV reaches the project's own commands, masked, and nothing else.

A repository that installs from a private registry needs a token in
`make setup`, and `ci.yml` had no way to hand it one: GITHUB_TOKEN carries
no `packages: read` there, and asking for it would stop every stub that
does not grant it. So `ci.yml` takes one optional secret, CI_ENV, of
KEY=value lines, and the setup action takes the same lines as
`install-env`.

A secret that reaches the wrong step leaks, and one that overrides the
runner's own variables changes what the job does. These run the check and
the steps that export the pairs, read from the files that ship, and hold
which steps may see the secret at all: the project's setup, lint, test and
build, never a third-party action and never another job.
"""

from __future__ import annotations

import json

import pytest
from conftest import load_yaml, workflow_inputs, workflow_on, workflow_step_shell

CI = ".github/workflows/ci.yml"
ACTION = ".github/actions/setup/action.yml"
FORWARDER = "actions/setup/action.yml"

# (file, job, check step, whether COMMAND is refused there)
CHECKS = [
    (CI, "validate", "🔐 Check CI_ENV", True),
    (ACTION, None, "🔐 Check install-env", False),
]

# The steps that export the pairs, and what each needs to run a command.
LOADERS = [
    (CI, "validate", "📦 Run Setup Command"),
    (CI, "validate", "lint"),
    (CI, "validate", "test"),
    (CI, "validate", "build"),
]

# Invalid by construction, as every credential in this folder is.
FIRST = "npm-secret-1"
URL = "https://u:p@host/simple?x=1"
PAIRS = f"NODE_AUTH_TOKEN={FIRST}\n# a comment\n\nPIP_INDEX_URL={URL}\r\nEMPTY=\n"


def steps(rel: str, job: str | None) -> list[dict]:
    doc = load_yaml(rel)
    return doc["runs"]["steps"] if job is None else doc["jobs"][job]["steps"]


def step(rel: str, job: str | None, name: str) -> dict:
    return next(s for s in steps(rel, job) if name in (s.get("id"), s.get("name")))


def static_env(rel: str, job: str | None, name: str) -> dict:
    """The values the step sets for itself, such as LC_ALL, which no caller supplies."""
    return {
        k: str(v) for k, v in (step(rel, job, name).get("env") or {}).items() if "${{" not in str(v)
    }


def check(run_shell, tmp_path, rel, job, name, pairs: str):
    env = {**static_env(rel, job, name), "CI_ENV": pairs}
    return run_shell(workflow_step_shell(rel, job, name), cwd=tmp_path / "repo", env=env)


@pytest.mark.parametrize(("rel", "job", "name", "command_refused"), CHECKS)
class TestTheCheck:
    def test_every_value_is_masked(self, run_shell, tmp_path, rel, job, name, command_refused):
        result = check(run_shell, tmp_path, rel, job, name, PAIRS)
        assert result.returncode == 0, result
        masks = [line for line in result.stdout.splitlines() if line.startswith("::add-mask::")]
        assert masks == [f"::add-mask::{FIRST}", f"::add-mask::{URL}"], result

    def test_no_value_is_printed_except_to_mask_it(
        self, run_shell, tmp_path, rel, job, name, command_refused
    ):
        result = check(run_shell, tmp_path, rel, job, name, PAIRS + "BAD NAME=npm-secret-2\n")
        others = [
            line for line in result.output.splitlines() if not line.startswith("::add-mask::")
        ]
        assert others, "the bad line should have been reported"
        assert not any("npm-secret" in line or "u:p@host" in line for line in others), result

    def test_a_percent_is_escaped_so_the_runner_masks_the_value_itself(
        self, run_shell, tmp_path, rel, job, name, command_refused
    ):
        """The runner unescapes %25, %0A and %0D in a command's value, so `a%0Ab` unescaped masks the wrong text."""
        result = check(run_shell, tmp_path, rel, job, name, "TOKEN=a%0Ab%\n")
        assert result.returncode == 0, result
        assert "::add-mask::a%250Ab%25" in result.stdout.splitlines(), result

    def test_a_value_keeps_every_equals_sign_after_the_first(
        self, run_shell, tmp_path, rel, job, name, command_refused
    ):
        result = check(run_shell, tmp_path, rel, job, name, "URL=https://h/?a=b=c\n")
        assert "::add-mask::https://h/?a=b=c" in result.stdout.splitlines(), result

    def test_nothing_given_passes_quietly(
        self, run_shell, tmp_path, rel, job, name, command_refused
    ):
        result = check(run_shell, tmp_path, rel, job, name, "")
        assert result.returncode == 0, result
        assert "::" not in result.output, result

    @pytest.mark.parametrize("line", ["NOT_A_PAIR", "1TOKEN=x", "A-B=x", "A B=x", "=x", "TOKENé=x"])
    def test_a_line_that_is_not_a_name_and_a_value_fails(
        self, run_shell, tmp_path, rel, job, name, command_refused, line
    ):
        result = check(run_shell, tmp_path, rel, job, name, f"GOOD=1\n{line}\n")
        assert result.returncode == 1, result
        assert "::error" in result.output and "Line 2" in result.output, result

    @pytest.mark.parametrize(
        "key", ["GITHUB_TOKEN", "github_token", "GITHUB_ENV", "RUNNER_TEMP", "runner_os", "CI_ENV"]
    )
    def test_a_name_the_runner_or_the_job_sets_is_refused(
        self, run_shell, tmp_path, rel, job, name, command_refused, key
    ):
        result = check(run_shell, tmp_path, rel, job, name, f"{key}=x\n")
        assert result.returncode == 1, result
        assert f"{key}, on line 1" in result.output, result

    def test_command_is_refused_where_the_job_runs_it(
        self, run_shell, tmp_path, rel, job, name, command_refused
    ):
        """ci.yml's own steps read COMMAND; a pair of that name would change which command runs."""
        result = check(run_shell, tmp_path, rel, job, name, "COMMAND=rm -rf .\n")
        assert (result.returncode == 1) is command_refused, result

    def test_every_bad_line_is_reported_not_just_the_first(
        self, run_shell, tmp_path, rel, job, name, command_refused
    ):
        result = check(run_shell, tmp_path, rel, job, name, "A-B=1\nGITHUB_SHA=2\nOK=3\nnope\n")
        assert result.returncode == 1, result
        for number in ("Line 1", "line 2", "Line 4"):
            assert number in result.output, result


def exported(tmp_path) -> dict:
    """What the command saw, from the `env` it wrote."""
    pairs = {}
    for line in (tmp_path / "repo" / "env.out").read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition("=")
        if sep:
            pairs[key] = value
    return pairs


class TestTheStepsThatUseIt:
    @pytest.mark.parametrize(("rel", "job", "name"), LOADERS)
    def test_the_pairs_reach_the_command_and_ci_env_does_not(
        self, run_shell, tmp_path, rel, job, name
    ):
        result = run_shell(
            workflow_step_shell(rel, job, name),
            cwd=tmp_path / "repo",
            env={"CI_ENV": PAIRS, "COMMAND": "env > env.out"},
        )
        assert result.returncode == 0, result
        seen = exported(tmp_path)
        assert seen["NODE_AUTH_TOKEN"] == FIRST
        assert seen["PIP_INDEX_URL"] == URL, "a CRLF line kept its carriage return"
        assert seen["EMPTY"] == ""
        assert "CI_ENV" not in seen, "the whole secret reached the command"

    @pytest.mark.parametrize("name", ["lint", "test", "build"])
    def test_a_makefile_target_sees_them_too(self, run_shell, tmp_path, name):
        (tmp_path / "repo").mkdir()
        (tmp_path / "repo" / "Makefile").write_text(f"{name}:\n\tenv > env.out\n", encoding="utf-8")
        result = run_shell(
            workflow_step_shell(CI, "validate", name),
            cwd=tmp_path / "repo",
            env={"CI_ENV": PAIRS, "COMMAND": ""},
        )
        assert result.returncode == 0, result
        assert exported(tmp_path)["NODE_AUTH_TOKEN"] == FIRST

    def test_make_setup_sees_install_env(self, run_shell, tmp_path):
        (tmp_path / "repo").mkdir()
        (tmp_path / "repo" / "Makefile").write_text("setup:\n\tenv > env.out\n", encoding="utf-8")
        result = run_shell(
            workflow_step_shell(ACTION, None, "📦 Install Dependencies"),
            cwd=tmp_path / "repo",
            env={"CI_ENV": PAIRS},
        )
        assert result.returncode == 0, result
        seen = exported(tmp_path)
        assert seen["NODE_AUTH_TOKEN"] == FIRST
        assert "CI_ENV" not in seen

    @pytest.mark.parametrize(("rel", "job", "name"), LOADERS)
    def test_without_it_nothing_changes(self, run_shell, tmp_path, rel, job, name):
        result = run_shell(
            workflow_step_shell(rel, job, name),
            cwd=tmp_path / "repo",
            env={"COMMAND": "env > env.out"},
        )
        assert result.returncode == 0, result
        assert "NODE_AUTH_TOKEN" not in exported(tmp_path)


def mentions(node, needle: str) -> bool:
    return needle in json.dumps(node, ensure_ascii=False)


class TestWhereItGoes:
    def test_ci_declares_it_optional(self):
        secrets = workflow_on(load_yaml(CI))["workflow_call"]["secrets"]
        assert secrets["CI_ENV"]["required"] is False

    def test_only_the_projects_own_steps_see_it(self):
        """Never setup-node, setup-python or any other action: they would hold every value."""
        jobs = load_yaml(CI)["jobs"]
        seen = {
            (job_id, s.get("name"))
            for job_id, job in jobs.items()
            for s in job.get("steps", [])
            if mentions(s, "secrets.CI_ENV")
        }
        assert seen == {
            ("validate", "🔐 Check CI_ENV"),
            ("validate", "🧰 Setup Toolchain"),
            ("validate", "📦 Run Setup Command"),
            ("validate", "✨ Run Linter"),
            ("validate", "🧪 Run Tests"),
            ("validate", "🏗️ Build Project"),
        }
        for job_id, job in jobs.items():
            assert not mentions({k: v for k, v in job.items() if k != "steps"}, "secrets.CI_ENV"), (
                job_id
            )

    def test_the_setup_action_receives_it_as_install_env_alone(self):
        setup = step(CI, "validate", "🧰 Setup Toolchain")
        assert setup["uses"] == "tannergolden/standards/.github/actions/setup@v1"
        assert setup["with"]["install-env"] == "${{ secrets.CI_ENV }}"
        assert "env" not in setup

    def test_inside_the_action_only_the_check_and_make_setup_see_it(self):
        seen = [s.get("name") for s in steps(ACTION, None) if mentions(s, "inputs.install-env")]
        assert seen == ["🔐 Check install-env", "📦 Install Dependencies"]
        assert not any("uses" in step(ACTION, None, name) for name in seen)

    @pytest.mark.parametrize(("rel", "job", "name", "command_refused"), CHECKS)
    def test_the_check_runs_before_anything_could_print_a_value(
        self, rel, job, name, command_refused
    ):
        names = [s.get("name") for s in steps(rel, job)]
        first_use = min(
            i
            for i, s in enumerate(steps(rel, job))
            if s.get("name") != name
            and (mentions(s, "secrets.CI_ENV") or mentions(s, "inputs.install-env"))
        )
        assert names.index(name) < first_use
        if rel == CI:
            assert names.index(name) < names.index("📂 Checkout Calling Repository")
        else:
            assert names.index(name) == 0

    def test_the_action_and_its_forwarder_offer_it_alike(self):
        action, forwarder = load_yaml(ACTION), load_yaml(FORWARDER)
        assert (
            action["inputs"]["install-env"]["default"]
            == forwarder["inputs"]["install-env"]["default"]
            == ""
        )
        assert forwarder["runs"]["steps"][0]["with"]["install-env"] == "${{ inputs.install-env }}"

    def test_it_is_a_secret_not_an_input(self):
        """An input's value is printed with the run's inputs, and is never masked."""
        assert "CI_ENV" not in workflow_inputs(CI)
