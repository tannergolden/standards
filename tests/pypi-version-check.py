# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The PyPI job says when nothing new will reach the index.

`twine upload --skip-existing` passes over a file the index already holds,
so a release cut without bumping pyproject.toml's version ended green with
nothing uploaded, and the owner learned it from PyPI. The npm and crates
jobs already warned of a version nobody bumped and said when a version was
already published; the PyPI job now does both, from the distributions it
built.
"""

from __future__ import annotations

import os

import pytest
from conftest import workflow_step_shell

STEP = workflow_step_shell(".github/workflows/publish-package.yml", "pypi", "check")
UPLOAD = "https://upload.pypi.org/legacy/"


def run(run_shell, tmp_path, files, *, on_index=False, tag="", url=UPLOAD):
    dist = tmp_path / "pkg" / "dist"
    dist.mkdir(parents=True)
    for name in files:
        (dist / name).write_text("x", encoding="utf-8")
    bindir = tmp_path / "_fakebin"
    bindir.mkdir()
    curl = bindir / "curl"
    curl.write_text(f"#!/bin/bash\necho \"$@\" >> {tmp_path}/curl.log\nexit {0 if on_index else 22}\n",
                    encoding="utf-8")
    curl.chmod(0o755)
    return run_shell(STEP, cwd=tmp_path / "pkg", env={
        "PATH": f"{bindir}{os.pathsep}{os.environ['PATH']}", "EXPECTED": "", "RELEASE_TAG": tag,
        "TWINE_REPOSITORY_URL": url})


def test_a_version_already_on_pypi_is_said_plainly(run_shell, tmp_path):
    result = run(run_shell, tmp_path, ["gadget-0.1.0-py3-none-any.whl", "gadget-0.1.0.tar.gz"], on_index=True)
    assert result.returncode == 0, result
    assert result.outputs["published"] == "true"
    assert "Already on PyPI" in result.output
    assert "https://pypi.org/pypi/gadget/0.1.0/json" in (tmp_path / "curl.log").read_text()


def test_a_new_version_goes_on_to_the_upload(run_shell, tmp_path):
    result = run(run_shell, tmp_path, ["gadget-0.2.0-py3-none-any.whl"])
    assert result.outputs == {**result.outputs, "name": "gadget", "version": "0.2.0", "published": "false"}
    assert "Already on PyPI" not in result.output


def test_a_source_archive_alone_is_read_too(run_shell, tmp_path):
    result = run(run_shell, tmp_path, ["my_gadget-1.0.0rc1.tar.gz"])
    assert (result.outputs["name"], result.outputs["version"]) == ("my_gadget", "1.0.0rc1")


@pytest.mark.parametrize("tag, warned", [
    ("v0.1.0-release.2612051530.g0d65af4", False),
    ("v0.1.0", False),
    ("v0.2.0-release.2612051530.g0d65af4", True),
])
def test_a_version_nobody_bumped_is_warned_of(run_shell, tmp_path, tag, warned):
    result = run(run_shell, tmp_path, ["gadget-0.1.0-py3-none-any.whl"], tag=tag)
    assert result.returncode == 0, result
    assert ("Version mismatch" in result.output) is warned, result.output


def test_another_index_is_left_to_the_upload(run_shell, tmp_path):
    result = run(run_shell, tmp_path, ["gadget-0.1.0-py3-none-any.whl"], on_index=True,
                 url="https://pypi.example.org/legacy/")
    assert result.outputs["published"] == "false"
    assert not (tmp_path / "curl.log").exists()
