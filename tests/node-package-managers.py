# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The package manager package.json names is the one that runs, with its cache.

The setup action set Node.js up and cached npm's downloads where
package-lock.json exists, and did nothing else for a JavaScript project. A
repository that names its package manager in package.json, such as
`"packageManager": "pnpm@9.15.0"`, got whatever pnpm or Yarn the runner
image carried, or none, and a pnpm or Yarn lockfile got no cache at all.

So a `packageManager` field gets `corepack enable`, and a pnpm or Yarn
lockfile gets setup-node's cache through a second call, made once that
package manager is on PATH, because setup-node finds the cache folder by
running it. npm and pip are cached exactly as before. These run the step
with the real `node` against a stand-in `corepack`, and hold the order and
the expressions, read from the action that ships.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest
from conftest import load_yaml, requires, workflow_step_shell

ACTION = ".github/actions/setup/action.yml"
STEP = "📌 Enable Corepack"
RESTORE = "🟢 Restore pnpm or Yarn Cache"

# The directory bash and the coreutils live in, which a runner and the
# development container both keep apart from Node.js and its shims.
SYSTEM = os.path.dirname(shutil.which("bash") or "/usr/bin/bash")


def steps() -> list[dict]:
    return load_yaml(ACTION)["runs"]["steps"]


def named(name: str) -> dict:
    return next(step for step in steps() if step.get("name") == name)


class Bin:
    """A PATH holding the real `node` and only the stand-ins a test puts there."""

    def __init__(self, root: Path):
        self.dir = root / "_bin"
        self.dir.mkdir()
        self.log = root / "corepack.log"
        node = shutil.which("node")
        if node:
            (self.dir / "node").symlink_to(os.path.realpath(node))

    def tool(self, name: str, body: str = "exit 0\n") -> None:
        shim = self.dir / name
        shim.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        shim.chmod(0o755)

    def corepack(self, code: int = 0, provides: str = "") -> None:
        """A corepack that records its arguments and, on enable, puts `provides` on PATH."""
        shim = (
            f'printf "%s\\n" "pnpm" > "{self.dir}/pnpm"; chmod +x "{self.dir}/pnpm"\n'
            if provides == "pnpm"
            else ""
        )
        self.tool("corepack", f'echo "$*" >> "{self.log}"\n{shim}exit {code}\n')

    @property
    def calls(self) -> list[str]:
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []

    def env(self, cache: str = "true") -> dict:
        return {"PATH": f"{self.dir}{os.pathsep}{SYSTEM}", "CACHE": cache}


@pytest.fixture
def tools(tmp_path):
    for name in ("corepack", "pnpm", "yarn"):
        if os.path.exists(os.path.join(SYSTEM, name)):
            pytest.skip(f"{SYSTEM} holds {name}, so it cannot be kept off PATH")
    return Bin(tmp_path)


def repo(tmp_path, files: dict) -> Path:
    where = tmp_path / "repo"
    where.mkdir()
    for name, text in files.items():
        (where / name).write_text(text, encoding="utf-8")
    return where


def run(run_shell, tmp_path, tools, files: dict, cache: str = "true"):
    where = repo(tmp_path, files)
    return run_shell(workflow_step_shell(ACTION, None, STEP), cwd=where, env=tools.env(cache))


PINNED = '{"name": "x", "packageManager": "pnpm@9.15.0"}'
PLAIN = '{"name": "x"}'


@requires("node")
class TestCorepack:
    def test_a_named_package_manager_enables_corepack(self, run_shell, tmp_path, tools):
        tools.corepack()
        result = run(run_shell, tmp_path, tools, {"package.json": PINNED})
        assert result.returncode == 0, result
        assert tools.calls == ["enable"]

    @pytest.mark.parametrize(
        "manifest",
        [PLAIN, '{"packageManager": ""}', '{"packageManager": 9}', "not json"],
        ids=["absent", "empty", "not-a-string", "unreadable"],
    )
    def test_anything_else_leaves_corepack_alone(self, run_shell, tmp_path, tools, manifest):
        tools.corepack()
        result = run(run_shell, tmp_path, tools, {"package.json": manifest})
        assert result.returncode == 0, result
        assert tools.calls == []
        assert "::warning" not in result.output

    def test_no_corepack_warns_and_goes_on(self, run_shell, tmp_path, tools):
        """Node.js 25 and later ship none; the install goes on as it did before."""
        result = run(run_shell, tmp_path, tools, {"package.json": PINNED})
        assert result.returncode == 0, result
        assert "Corepack missing" in result.output

    def test_a_failed_enable_warns_and_goes_on(self, run_shell, tmp_path, tools):
        """Such as a self-hosted runner whose Node.js lives where the job cannot write."""
        tools.corepack(code=1)
        result = run(run_shell, tmp_path, tools, {"package.json": PINNED})
        assert result.returncode == 0, result
        assert "Corepack not enabled" in result.output


@requires("node")
class TestTheCacheItChooses:
    def test_a_pnpm_lockfile_caches_pnpm(self, run_shell, tmp_path, tools):
        tools.tool("pnpm")
        result = run(run_shell, tmp_path, tools, {"package.json": PLAIN, "pnpm-lock.yaml": ""})
        assert result.outputs["cache"] == "pnpm", result

    def test_a_yarn_lockfile_caches_yarn(self, run_shell, tmp_path, tools):
        tools.tool("yarn")
        result = run(run_shell, tmp_path, tools, {"package.json": PLAIN, "yarn.lock": ""})
        assert result.outputs["cache"] == "yarn", result

    def test_corepack_puts_pnpm_on_path_before_the_cache_is_chosen(
        self, run_shell, tmp_path, tools
    ):
        tools.corepack(provides="pnpm")
        result = run(run_shell, tmp_path, tools, {"package.json": PINNED, "pnpm-lock.yaml": ""})
        assert result.returncode == 0, result
        assert result.outputs["cache"] == "pnpm", result

    def test_a_manager_that_is_not_on_path_skips_its_cache_with_a_notice(
        self, run_shell, tmp_path, tools
    ):
        """setup-node fails the step when it cannot run the manager it was asked to cache."""
        result = run(run_shell, tmp_path, tools, {"package.json": PLAIN, "pnpm-lock.yaml": ""})
        assert result.returncode == 0, result
        assert result.outputs["cache"] == ""
        assert "No pnpm cache" in result.output

    def test_npm_keeps_its_own_cache_where_package_lock_json_exists(
        self, run_shell, tmp_path, tools
    ):
        tools.tool("pnpm")
        files = {"package.json": PLAIN, "package-lock.json": "{}", "pnpm-lock.yaml": ""}
        result = run(run_shell, tmp_path, tools, files)
        assert result.outputs["cache"] == "", result

    def test_cache_off_caches_nothing(self, run_shell, tmp_path, tools):
        """A job that publishes turns caching off, so no poisoned cache can reach a release."""
        tools.tool("pnpm")
        files = {"package.json": PLAIN, "pnpm-lock.yaml": ""}
        result = run(run_shell, tmp_path, tools, files, cache="false")
        assert result.outputs["cache"] == "", result

    def test_no_lockfile_caches_nothing(self, run_shell, tmp_path, tools):
        tools.tool("pnpm")
        tools.tool("yarn")
        result = run(run_shell, tmp_path, tools, {"package.json": PLAIN})
        assert result.outputs["cache"] == "", result


class TestTheWiring:
    def test_corepack_runs_after_node_and_before_the_install(self):
        order = [step.get("name") for step in steps()]
        assert (
            order.index("🟢 Setup Node.js")
            < order.index(STEP)
            < order.index(RESTORE)
            < order.index("📦 Install Dependencies")
        )

    def test_it_runs_where_the_root_package_json_is_and_node_is_set_up_there(self):
        # Corepack reads the root package.json, so it runs only where there
        # is one. Node.js is also set up for a package one folder down when a
        # version was asked for; Corepack and the caches stay root-only.
        assert named(STEP)["if"] == "hashFiles('package.json') != ''"
        node = " ".join(named("🟢 Setup Node.js")["if"].split())
        assert node.startswith("hashFiles('package.json') != '' ||"), node
        assert named(STEP)["env"]["CACHE"] == "${{ inputs.cache }}"

    def test_the_second_call_is_the_same_pinned_setup_node(self):
        first, second = named("🟢 Setup Node.js"), named(RESTORE)
        assert second["uses"] == first["uses"]
        assert second["with"]["node-version"] == first["with"]["node-version"]
        assert second["with"]["cache"] == "${{ steps.corepack.outputs.cache }}"
        assert second["if"] == "steps.corepack.outputs.cache != ''"

    def test_npm_and_pip_are_cached_exactly_as_before(self):
        assert (
            named("🟢 Setup Node.js")["with"]["cache"]
            == "${{ (inputs.cache == 'true' && hashFiles('package-lock.json') != '') && 'npm' || '' }}"
        )
        assert (
            named("🐍 Setup Python")["with"]["cache"]
            == "${{ (inputs.cache == 'true' && hashFiles('requirements.txt') != '') && 'pip' || '' }}"
        )
