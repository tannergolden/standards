# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""CodeQL analyzes the languages a repository has, the way each one can be analyzed.

`codeql.yml` builds its matrix by walking the tree, and the walk missed
languages CodeQL supports: Kotlin, which CodeQL analyzes as `java`; the
`.mjs`, `.cjs`, `.mts` and `.cts` forms of JavaScript and TypeScript; and
Rust. It also matched C and C++ on a header alone, so a repository that
vendors a header, with nothing to compile, got an analysis that failed for
want of a build. Swift ran on Ubuntu, where CodeQL cannot extract it.

`languages` replaces the walk where it misreads a tree, and `build-mode`
chooses how each compiled language is extracted, applied only where CodeQL
offers that mode. These run the detection step that ships against trees
written for each case, and hold the expressions that route Swift to macOS
and hand each language its mode.
"""

from __future__ import annotations

import json

import pytest
from conftest import load_yaml, workflow_inputs, workflow_step_shell

CODEQL = ".github/workflows/codeql.yml"


def detect(run_shell, tmp_path, files=(), languages: str = "", build_mode: str = ""):
    tree = tmp_path / "repo"
    tree.mkdir(exist_ok=True)
    for name in files:
        path = tree / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
    shell = workflow_step_shell(CODEQL, "detect-languages", "detect")
    return run_shell(shell, cwd=tree, env={"LANGUAGES": languages, "BUILD_MODE": build_mode})


def found(result) -> list[str]:
    assert result.returncode == 0, result
    return json.loads(result.outputs["languages"])


def modes(result) -> dict:
    """Each language's mode, from the matrix entries the step hands the analyze job."""
    assert result.returncode == 0, result
    entries = json.loads(result.outputs["build_modes"])
    languages = json.loads(result.outputs["languages"])
    for entry in entries:
        assert set(entry) == {"language", "build-mode"}, entry
        # An entry naming a language outside the matrix would start a job of its own.
        assert entry["language"] in languages, entry
    return {entry["language"]: entry["build-mode"] for entry in entries}


class TestDetection:
    @pytest.mark.parametrize(
        ("name", "language"),
        [
            ("App.kt", "java"),
            ("build.gradle.kts", "java"),
            ("Main.java", "java"),
            ("index.mjs", "javascript-typescript"),
            ("index.cjs", "javascript-typescript"),
            ("index.mts", "javascript-typescript"),
            ("index.cts", "javascript-typescript"),
            ("index.ts", "javascript-typescript"),
            ("src/lib.rs", "rust"),
            ("main.c", "cpp"),
            ("main.cc", "cpp"),
            ("main.cpp", "cpp"),
            ("main.cxx", "cpp"),
            ("App.swift", "swift"),
            ("tool.py", "python"),
            ("main.go", "go"),
        ],
    )
    def test_each_extension_names_its_language(self, run_shell, tmp_path, name, language):
        assert found(detect(run_shell, tmp_path, [name])) == [language]

    def test_headers_alone_are_not_c_or_cpp(self, run_shell, tmp_path):
        """Nothing to compile, so autobuild had nothing to build and the analysis failed."""
        assert found(detect(run_shell, tmp_path, ["include/api.h", "include/detail.hpp"])) == []

    def test_headers_beside_a_source_file_are(self, run_shell, tmp_path):
        assert found(detect(run_shell, tmp_path, ["include/api.h", "src/api.c"])) == ["cpp"]

    def test_vendored_code_is_still_skipped(self, run_shell, tmp_path):
        assert found(detect(run_shell, tmp_path, ["node_modules/x/index.mjs", "target/a.rs"])) == []

    def test_workflows_are_still_actions(self, run_shell, tmp_path):
        assert found(detect(run_shell, tmp_path, [".github/workflows/ci.yml"])) == ["actions"]

    def test_nothing_found_is_an_empty_matrix(self, run_shell, tmp_path):
        result = detect(run_shell, tmp_path, ["README.md"])
        assert found(result) == []
        assert modes(result) == {}


class TestNamedLanguages:
    def test_they_replace_the_walk(self, run_shell, tmp_path):
        """A Flutter app's Kotlin shim builds only with the whole Android project."""
        result = detect(run_shell, tmp_path, ["android/MainActivity.kt", "lib/main.py"], "python")
        assert found(result) == ["python"]

    def test_codeql_aliases_land_under_the_detected_names(self, run_shell, tmp_path):
        """So results reach the same category, and the check the same name, as a detected language."""
        result = detect(run_shell, tmp_path, languages="java-kotlin, c-cpp,TypeScript\nkotlin")
        assert found(result) == ["cpp", "java", "javascript-typescript"]

    def test_an_unknown_language_fails_and_says_which(self, run_shell, tmp_path):
        result = detect(run_shell, tmp_path, ["a.py"], "python,cobol")
        assert result.returncode == 1, result
        assert "'cobol' is not a language CodeQL analyzes" in result.output

    def test_empty_still_walks_the_tree(self, run_shell, tmp_path):
        assert found(detect(run_shell, tmp_path, ["a.rb"], " , ")) == ["ruby"]


class TestBuildModes:
    def test_empty_leaves_every_language_at_codeqls_default(self, run_shell, tmp_path):
        """As every analysis ran before the input existed."""
        assert modes(detect(run_shell, tmp_path, ["A.java", "main.go", "a.c"])) == {}

    def test_none_reaches_the_compiled_languages_that_offer_it(self, run_shell, tmp_path):
        files = ["A.java", "a.c", "P.cs", "lib.rs", "main.go", "App.swift", "a.py"]
        result = detect(run_shell, tmp_path, files, build_mode="none")
        assert modes(result) == {"cpp": "none", "csharp": "none", "java": "none", "rust": "none"}
        assert "no build mode none for go" in result.output
        assert "no build mode none for swift" in result.output
        assert "for python" not in result.output, "an interpreted language has no build to choose"

    def test_autobuild_reaches_the_compiled_languages_that_offer_it(self, run_shell, tmp_path):
        files = ["A.java", "a.c", "P.cs", "lib.rs", "main.go", "App.swift"]
        result = detect(run_shell, tmp_path, files, build_mode="autobuild")
        assert modes(result) == {
            "cpp": "autobuild",
            "csharp": "autobuild",
            "go": "autobuild",
            "java": "autobuild",
            "swift": "autobuild",
        }
        assert "no build mode autobuild for rust" in result.output

    def test_manual_fails_because_nothing_here_would_build(self, run_shell, tmp_path):
        result = detect(run_shell, tmp_path, ["A.java"], build_mode="manual")
        assert result.returncode == 1, result
        assert "CodeQL build-mode" in result.output

    def test_anything_else_fails(self, run_shell, tmp_path):
        result = detect(run_shell, tmp_path, ["A.java"], build_mode="fast")
        assert result.returncode == 1, result
        assert "'fast' is not a build mode" in result.output


class TestTheWiring:
    def workflow(self) -> dict:
        return load_yaml(CODEQL)

    def analyze_step(self, name: str) -> dict:
        return next(s for s in self.workflow()["jobs"]["analyze"]["steps"] if s.get("name") == name)

    @pytest.mark.parametrize("name", ["languages", "build-mode"])
    def test_the_inputs_are_optional_and_empty(self, name):
        spec = workflow_inputs(CODEQL)[name]
        assert spec["required"] is False
        assert spec["type"] == "string"
        assert spec["default"] == ""

    def test_the_step_reads_them_from_the_environment(self):
        """Never spliced into the script, where a value would become code."""
        step = next(
            s
            for s in self.workflow()["jobs"]["detect-languages"]["steps"]
            if s.get("id") == "detect"
        )
        assert step["env"] == {
            "LANGUAGES": "${{ inputs.languages }}",
            "BUILD_MODE": "${{ inputs.build-mode }}",
        }
        assert "inputs." not in step["run"]

    def test_the_job_hands_on_each_languages_mode(self):
        outputs = self.workflow()["jobs"]["detect-languages"]["outputs"]
        assert outputs["build_modes"] == "${{ steps.detect.outputs.build_modes }}"
        matrix = self.workflow()["jobs"]["analyze"]["strategy"]["matrix"]
        assert matrix["language"] == "${{ fromJson(needs.detect-languages.outputs.languages) }}"
        assert matrix["include"] == "${{ fromJson(needs.detect-languages.outputs.build_modes) }}"
        init = self.analyze_step("🟢 Initialize CodeQL")["with"]
        assert init["build-mode"] == "${{ matrix.build-mode }}"
        assert self.analyze_step("🏗️ Autobuild")["if"] == "${{ matrix.build-mode != 'none' }}"

    def test_swift_runs_on_macos_and_everything_else_on_ubuntu(self):
        analyze = self.workflow()["jobs"]["analyze"]
        assert (
            analyze["runs-on"]
            == "${{ matrix.language == 'swift' && 'macos-latest' || 'ubuntu-latest' }}"
        )
        assert self.analyze_step("🛡️ Harden Runner")["if"] == "${{ runner.os == 'Linux' }}"

    def test_the_check_name_is_unchanged(self):
        assert self.workflow()["jobs"]["analyze"]["name"] == "🔍 Analyze (${{ matrix.language }})"
