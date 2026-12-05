# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Auto-format formats with the repository's own Prettier configuration when it has one.

It always ran Prettier with the shared configuration and ignore list, so a
project with a `.prettierrc` of its own got a pull request restyling its code
against its own `prettier --check`, and files its `.prettierignore` leaves out
rewritten too.
"""

from __future__ import annotations

import json
import shutil

import pytest
from conftest import ROOT, workflow_step_shell

WORKFLOW = ".github/workflows/auto-format.yml"

pytestmark = pytest.mark.skipif(shutil.which("npx") is None, reason="npx not installed")


def project(tmp_path, own_config=None, override=""):
    (tmp_path / "package.json").write_text(json.dumps({"name": "app"}), encoding="utf-8")
    if own_config is not None:
        (tmp_path / ".prettierrc.json").write_text(json.dumps(own_config), encoding="utf-8")
    (tmp_path / "a.js").write_text("const a = 'x';\n", encoding="utf-8")
    return {
        "CONFIG": str(ROOT / "config/prettierrc.json"),
        "IGNORE": str(ROOT / "config/prettierignore"),
        "OVERRIDE": override,
    }


def run(run_shell, tmp_path, env):
    import os

    env = {**env, "PATH": os.environ.get("PATH", "")}
    result = run_shell(workflow_step_shell(WORKFLOW, "format", "prettier"), cwd=tmp_path, env=env)
    if "Cannot find module" in result.stderr or "could not determine executable" in result.stderr:
        pytest.skip("prettier is not installed where npx can find it")
    return result


def test_a_project_config_of_its_own_is_used(run_shell, tmp_path):
    result = run(run_shell, tmp_path, project(tmp_path, own_config={"singleQuote": False}))
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "a.js").read_text(encoding="utf-8") == 'const a = "x";\n'
    assert "own Prettier configuration" in result.stdout


def test_without_one_the_shared_config_is_used(run_shell, tmp_path):
    result = run(run_shell, tmp_path, project(tmp_path))
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "a.js").read_text(encoding="utf-8") == "const a = 'x';\n"


def test_prettier_config_still_picks_the_configuration(run_shell, tmp_path):
    env = project(tmp_path, own_config={"singleQuote": False}, override=".prettierrc.json")
    result = run(run_shell, tmp_path, env)
    assert result.returncode == 0, result.stderr
    assert "own Prettier configuration" not in result.stdout
