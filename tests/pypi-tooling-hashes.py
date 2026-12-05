# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The PyPI job installs its default tooling by hash, for every Python it may run.

`publish-package.yml`'s PyPI job holds `id-token: write`, and it ran
`pip install --upgrade pip build twine`: whatever PyPI served at that
moment, dependencies and all, unpinned and unchecked, in the one job that
can mint a publishing credential. Everywhere else this repository installs
Python with `--require-hashes`.

So the default tooling installs from `config/pypi-tooling.txt`, every
package and dependency pinned with its hashes and marked with the Pythons
it serves, because the job runs whichever Python the caller names. A list
of the caller's own still installs as named. These hold the file's shape,
that it serves each Python the job may run, and the step that installs it.
"""

from __future__ import annotations

import os
import re

import pytest
from conftest import ROOT, load_yaml, workflow_inputs, workflow_step_shell
from packaging.requirements import Requirement

WORKFLOW = ".github/workflows/publish-package.yml"
TOOLING = "config/pypi-tooling.txt"
STEP = "🏗️ Build Distributions"
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}")


def requirements() -> list[tuple[Requirement, list[str]]]:
    """Each requirement in the file, with the hashes that follow it."""
    text = (ROOT / TOOLING).read_text(encoding="utf-8")
    body = "\n".join(
        line.split(" #", 1)[0] for line in text.splitlines() if not line.lstrip().startswith("#")
    )
    entries = []
    for logical in body.replace("\\\n", " ").splitlines():
        if not logical.strip():
            continue
        spec, *hashes = re.split(r"\s+(?=--hash=)", logical.strip())
        entries.append((Requirement(spec), hashes))
    return entries


def environment(version: str) -> dict:
    """The CPython on the job's ubuntu-latest runner, at `version`."""
    return {
        "implementation_name": "cpython",
        "implementation_version": version,
        "os_name": "posix",
        "platform_machine": "x86_64",
        "platform_python_implementation": "CPython",
        "platform_system": "Linux",
        "python_full_version": version,
        "python_version": ".".join(version.split(".")[:2]),
        "sys_platform": "linux",
    }


def selected(version: str) -> dict[str, list[str]]:
    chosen: dict[str, list[str]] = {}
    for requirement, _ in requirements():
        if requirement.marker is None or requirement.marker.evaluate(environment(version)):
            chosen.setdefault(requirement.name, []).append(str(requirement.specifier))
    return chosen


# Every Python from 3.8, the oldest the file is resolved for, through the
# newest released, at the patch releases its markers divide on.
VERSIONS = [f"3.{minor}.{patch}" for minor in range(8, 16) for patch in (0, 1, 2, 9)]


class TestTheFile:
    def test_it_holds_requirements(self):
        """A guarded premise: an empty file passes every check below."""
        assert len(requirements()) > 10

    def test_every_package_is_pinned_exactly_with_its_hashes(self):
        for requirement, hashes in requirements():
            assert re.fullmatch(r"==[\w.]+", str(requirement.specifier)), requirement
            assert hashes and all(HASH.fullmatch(h) for h in hashes), requirement
            assert requirement.url is None and not requirement.extras, requirement

    def test_it_names_no_other_index_or_file(self):
        """An index, a find-links or an include would let pip fetch past the hashes."""
        options = [
            line
            for line in (ROOT / TOOLING).read_text(encoding="utf-8").splitlines()
            if line.startswith("-")
        ]
        assert options == []

    @pytest.mark.parametrize("version", VERSIONS)
    def test_each_python_gets_one_build_twine_and_pip(self, version):
        chosen = selected(version)
        for name in ("build", "twine", "pip"):
            assert len(chosen.get(name, [])) == 1, (name, chosen.get(name))
        doubled = {name: pins for name, pins in chosen.items() if len(pins) > 1}
        assert doubled == {}, doubled

    def test_the_header_says_how_to_regenerate_it(self):
        header = (ROOT / TOOLING).read_text(encoding="utf-8").split("# ---\n\n", 1)[0]
        assert "printf 'build\\ntwine\\npip\\n' | uv pip compile - --universal" in header
        assert "--python-version 3.8 --generate-hashes" in header


class TestTheJob:
    def steps(self) -> list[dict]:
        return load_yaml(WORKFLOW)["jobs"]["pypi"]["steps"]

    def test_the_file_is_fetched_for_the_default_tooling_alone(self):
        default = workflow_inputs(WORKFLOW)["pypi-tooling"]["default"]
        assert default == "build twine"
        fetch = next(s for s in self.steps() if s.get("id") == "tooling")
        assert fetch["if"] == f"${{{{ inputs.pypi-tooling == '{default}' }}}}"
        assert fetch["uses"] == "tannergolden/standards/.github/actions/config@v1"
        assert fetch["with"] == {"name": os.path.basename(TOOLING)}

    def test_it_is_fetched_before_the_build(self):
        names = [s.get("id") for s in self.steps()]
        assert names.index("tooling") < names.index("build")

    def test_the_build_step_reads_the_files_path(self):
        build = next(s for s in self.steps() if s.get("id") == "build")
        assert build["env"]["HASHED"] == "${{ steps.tooling.outputs.path }}"


def fake_python(tmp_path) -> tuple[dict, object]:
    bindir = tmp_path / "_bin"
    bindir.mkdir()
    log = tmp_path / "python.log"
    shim = bindir / "python"
    shim.write_text(f'#!/bin/sh\necho "$*" >> "{log}"\n', encoding="utf-8")
    shim.chmod(0o755)
    return {"PATH": f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}"}, log


def build(run_shell, tmp_path, **env):
    package = tmp_path / "pkg"
    (package / "dist").mkdir(parents=True)
    (package / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    (package / "dist" / "x-1.0.tar.gz").write_text("", encoding="utf-8")
    path, log = fake_python(tmp_path)
    settings = {**path, "COMMAND": "", "TOOLING": "build twine", "HASHED": ""}
    settings.update(env)
    result = run_shell(workflow_step_shell(WORKFLOW, "pypi", STEP), cwd=package, env=settings)
    return result, log.read_text(encoding="utf-8").splitlines()


class TestTheInstall:
    def test_the_default_installs_by_hash(self, run_shell, tmp_path):
        result, calls = build(run_shell, tmp_path, HASHED="/runner/shared-pypi-tooling.txt")
        assert result.returncode == 0, result
        assert (
            calls[0]
            == "-m pip install --quiet --require-hashes --requirement /runner/shared-pypi-tooling.txt"
        )
        assert "Unhashed tooling" not in result.output

    def test_a_list_of_the_callers_own_installs_as_named_and_says_so(self, run_shell, tmp_path):
        result, calls = build(run_shell, tmp_path, TOOLING="build==1.2.3 twine")
        assert result.returncode == 0, result
        assert calls[0] == "-m pip install --quiet --upgrade pip build==1.2.3 twine"
        assert "Unhashed tooling" in result.output

    def test_the_build_and_check_still_follow(self, run_shell, tmp_path):
        _, calls = build(run_shell, tmp_path, HASHED="/runner/shared-pypi-tooling.txt")
        assert calls[1:] == ["-m twine check dist/x-1.0.tar.gz"]
