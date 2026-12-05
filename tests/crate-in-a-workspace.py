# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The crates.io job reads the crate it was pointed at, not the workspace's first.

`publish-package.yml` read the crate's name and version from
`cargo metadata`, as `.packages[0]`. In a workspace, cargo lists every
member there, in an order it does not promise, so a `crates-directory`
naming one member checked crates.io for another, and could report that
member "already published" and skip the crate it was asked for.

The job now takes the package whose manifest is that directory's
Cargo.toml. These run the step that ships with a stand-in `cargo` and
`curl`, then with the real `cargo` where one is installed.
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

from conftest import requires, workflow_step_shell

WORKFLOW = ".github/workflows/publish-package.yml"
STEP = "🔎 Inspect Crate"


def tools(tmp_path, metadata: dict | None = None) -> dict:
    """`curl` answering 404, so nothing is published yet, and `cargo`, real or canned."""
    bindir = tmp_path / "_bin"
    bindir.mkdir()
    (bindir / "curl").write_text("#!/bin/sh\nprintf 404\n", encoding="utf-8")
    if metadata is not None:
        (tmp_path / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")
        (bindir / "cargo").write_text(
            f'#!/bin/sh\ncase "$1" in metadata) cat "{tmp_path / "metadata.json"}" ;; *) echo "cargo 1.0.0" ;; esac\n',
            encoding="utf-8",
        )
    for shim in bindir.iterdir():
        shim.chmod(0o755)
    return {"PATH": f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}"}


def workspace(root: Path) -> Path:
    """A workspace whose members cargo lists before the one asked for."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "Cargo.toml").write_text(
        '[workspace]\nmembers = ["crates/beta", "crates/alpha"]\nresolver = "2"\n', encoding="utf-8"
    )
    for name, version in (("alpha", "1.2.0"), ("beta", "9.9.9")):
        crate = root / "crates" / name
        (crate / "src").mkdir(parents=True)
        (crate / "src" / "lib.rs").write_text("", encoding="utf-8")
        (crate / "Cargo.toml").write_text(
            f'[package]\nname = "{name}"\nversion = "{version}"\nedition = "2021"\n',
            encoding="utf-8",
        )
    return root / "crates" / "alpha"


def package(root: Path, name: str, version: str) -> dict:
    return {
        "name": name,
        "version": version,
        "manifest_path": os.path.join(os.path.realpath(root), "Cargo.toml"),
    }


class TestWithAStandIn:
    def test_the_member_asked_for_is_the_one_read(self, run_shell, tmp_path):
        alpha = workspace(tmp_path / "repo")
        beta = tmp_path / "repo" / "crates" / "beta"
        listed = {"packages": [package(beta, "beta", "9.9.9"), package(alpha, "alpha", "1.2.0")]}
        result = run_shell(
            workflow_step_shell(WORKFLOW, "crates", STEP), cwd=alpha, env=tools(tmp_path, listed)
        )
        assert result.returncode == 0, result
        assert result.outputs["name"] == "alpha"
        assert result.outputs["version"] == "1.2.0"
        assert result.outputs["published"] == "false"

    def test_a_single_crate_still_reads_as_before(self, run_shell, tmp_path):
        crate = tmp_path / "repo"
        crate.mkdir()
        (crate / "Cargo.toml").write_text("", encoding="utf-8")
        listed = {"packages": [package(crate, "solo", "0.1.0")]}
        result = run_shell(
            workflow_step_shell(WORKFLOW, "crates", STEP), cwd=crate, env=tools(tmp_path, listed)
        )
        assert result.returncode == 0, result
        assert result.outputs["name"] == "solo"

    def test_a_workspace_root_with_no_package_fails_and_says_where_to_point(
        self, run_shell, tmp_path
    ):
        """It used to publish whichever member cargo listed first."""
        alpha = workspace(tmp_path / "repo")
        root = tmp_path / "repo"
        listed = {"packages": [package(alpha, "alpha", "1.2.0")]}
        result = run_shell(
            workflow_step_shell(WORKFLOW, "crates", STEP), cwd=root, env=tools(tmp_path, listed)
        )
        assert result.returncode == 1, result
        assert "Unreadable manifest" in result.output
        assert "crates-directory" in result.output
        assert "name" not in result.outputs


@requires("cargo")
class TestWithCargo:
    def test_the_member_asked_for_is_the_one_read(self, run_shell, tmp_path):
        alpha = workspace(tmp_path / "repo")
        env = tools(tmp_path)
        env["CARGO_NET_OFFLINE"] = "true"
        # The harness points HOME at the test's directory; rustup's proxy
        # still needs the toolchains it installed under the real one.
        for name, default in (("RUSTUP_HOME", "~/.rustup"), ("CARGO_HOME", "~/.cargo")):
            where = os.environ.get(name, os.path.expanduser(default))
            if os.path.isdir(where):
                env[name] = where
        cargo = os.path.dirname(shutil.which("cargo") or "")
        env["PATH"] = f"{env['PATH']}{os.pathsep}{cargo}"
        result = run_shell(workflow_step_shell(WORKFLOW, "crates", STEP), cwd=alpha, env=env)
        assert result.returncode == 0, result
        assert (result.outputs["name"], result.outputs["version"]) == ("alpha", "1.2.0")
