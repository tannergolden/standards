# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A package with a `workspace:` range is refused before anything is published.

npm publishes a pnpm, Yarn or Bun workspace's `workspace:^` unchanged, and
installing the result fails with EUNSUPPORTEDPROTOCOL. A published version
cannot be replaced, so the inspect step, which a dry run reaches too, stops it.
"""

from __future__ import annotations

import json
import os

from conftest import workflow_step_shell

WORKFLOW = ".github/workflows/publish-package.yml"


def inspect(run_shell, tmp_path, manifest):
    (tmp_path / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    npm = bin_dir / "npm"
    npm.write_text("#!/usr/bin/env bash\nexit 1\n", encoding="utf-8")  # `npm view`: not published
    npm.chmod(0o755)
    env = {"PATH": f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}", "EXPECTED": "", "RELEASE_TAG": "",
           "IS_PRIVATE": "true", "REGISTRY": "https://registry.npmjs.org", "GITHUB_REPOSITORY": "o/r"}
    return run_shell(workflow_step_shell(WORKFLOW, "npm", "inspect"), cwd=tmp_path, env=env)


def test_a_workspace_range_is_refused(run_shell, tmp_path):
    result = inspect(run_shell, tmp_path, {"name": "@demo/b", "version": "1.0.0",
                                           "dependencies": {"@demo/a": "workspace:^", "left-pad": "^1.3.0"},
                                           "peerDependencies": {"@demo/c": "workspace:*"}})
    assert result.returncode == 1
    assert "@demo/a, @demo/c" in result.stdout
    assert "workspace: range" in result.stdout


def test_ordinary_ranges_pass(run_shell, tmp_path):
    result = inspect(run_shell, tmp_path, {"name": "@demo/b", "version": "1.0.0",
                                           "dependencies": {"left-pad": "^1.3.0"},
                                           "devDependencies": {"@demo/a": "workspace:^"}})
    assert result.returncode == 0, result.stdout + result.stderr
    assert "published=false" in (tmp_path / "_github_output").read_text(encoding="utf-8")
