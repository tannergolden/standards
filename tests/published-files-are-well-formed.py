# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Everything that ships must at least parse, and every action must be whole.

Four checks used to live nowhere but in a workflow that ran on this
repository alone, written as Python inline in its YAML: every script parses,
every `action.yml` is a complete composite action, every script an action
names is in the tree, and every YAML and JSON file loads. No `make` target
ran them and no test did, so they could not be run on a machine, and they
left with that workflow.

They are the cheapest checks here and they guard the widest break. A
composite action with a `run:` step and no `shell:` is refused when a job
loads it, and an action that names a script the tree does not hold fails
when a step reaches it: both happen in a consumer's run, after the release.
A ruleset that does not parse lands as a failed apply in somebody else's
repository.

So they are tests now, and `make test` runs them wherever it runs.
"""

from __future__ import annotations

import json
import re
import subprocess

import pytest
import yaml
from conftest import ROOT

SCRIPTS = ROOT / ".github" / "scripts"

# The actions, and the forwarders that keep their old addresses working until
# the next major version.
ACTIONS = sorted((ROOT / ".github" / "actions").glob("*/action.yml"))
FORWARDERS = sorted((ROOT / "actions").glob("*/action.yml"))

# Both spellings: the shell variable these actions use, and the expression
# form, so an action written the other way is covered rather than skipped.
ACTION_PATH = re.compile(r"(?:\$\{GITHUB_ACTION_PATH\}|\$\{\{\s*github\.action_path\s*\}\})/([\w./-]+)")

PARSED = {".yml", ".yaml", ".json"}


def rel(path) -> str:
    return path.relative_to(ROOT).as_posix()


def tree_files() -> list:
    """Every file git tracks or would add: a clean checkout, plus new work.

    Asked of git rather than walked, so a virtual environment or a cache a
    contributor keeps in the clone is not read as part of what ships.
    """
    listed = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    if listed.returncode == 0 and listed.stdout:
        paths = [ROOT / name for name in listed.stdout.split("\0") if name]
    else:  # not a git checkout: an archive of the tree
        paths = [path for path in ROOT.rglob("*") if ".git" not in path.relative_to(ROOT).parts]
    return sorted(path for path in paths if path.is_file())


PYTHON_SCRIPTS = sorted(SCRIPTS.glob("*.py"))
SHELL_SCRIPTS = sorted([*SCRIPTS.glob("*.sh"), *(ROOT / ".github" / "actions").glob("*/*.sh")])
DATA_FILES = [path for path in tree_files() if path.suffix in PARSED]


class TestThePremises:
    """A check over an empty set passes having checked nothing."""

    def test_there_are_scripts_to_parse(self):
        assert PYTHON_SCRIPTS, "no Python script found under .github/scripts/"
        assert SHELL_SCRIPTS, "no shell script found under .github/scripts/ or the actions"

    def test_there_are_actions_and_a_forwarder_for_each_old_address(self):
        assert ACTIONS, "no composite action found under .github/actions/"
        assert FORWARDERS, "no forwarder found under actions/"

    def test_the_tree_holds_every_kind_of_file_that_is_parsed(self):
        found = {path.suffix for path in DATA_FILES}
        assert {".yml", ".json"} <= found, f"the file list is missing a whole kind: {sorted(found)}"
        for expected in ("data/labels.yml", "data/repository-settings.json", ".github/workflows/ci.yml"):
            assert ROOT / expected in DATA_FILES, f"{expected} is not in the list of files to parse"


class TestEveryScriptParses:
    @pytest.mark.parametrize("script", PYTHON_SCRIPTS, ids=rel)
    def test_python(self, script):
        compile(script.read_text(encoding="utf-8"), str(script), "exec")

    @pytest.mark.parametrize("script", SHELL_SCRIPTS, ids=rel)
    def test_shell(self, script):
        result = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True, check=False)
        assert result.returncode == 0, f"{rel(script)} does not parse: {result.stderr.strip()}"


class TestEveryActionIsWhole:
    @pytest.mark.parametrize("action", [*ACTIONS, *FORWARDERS], ids=rel)
    def test_it_is_a_complete_composite_action(self, action):
        doc = yaml.safe_load(action.read_text(encoding="utf-8")) or {}
        for key in ("name", "description", "runs"):
            assert key in doc, f"{rel(action)}: missing top-level '{key}'"
        runs = doc["runs"] or {}
        assert runs.get("using") == "composite", (
            f"{rel(action)}: runs.using is {runs.get('using')!r}, expected 'composite'"
        )
        assert runs.get("steps"), f"{rel(action)}: a composite action with no steps does nothing"

    @pytest.mark.parametrize("action", [*ACTIONS, *FORWARDERS], ids=rel)
    def test_every_run_step_names_its_shell(self, action):
        """A composite action's `run:` step has no default shell: without
        `shell:` the action is refused when a job loads it."""
        steps = (yaml.safe_load(action.read_text(encoding="utf-8")) or {}).get("runs", {}).get("steps") or []
        bare = [step.get("name") or f"step {i}" for i, step in enumerate(steps) if "run" in step and "shell" not in step]
        assert not bare, f"{rel(action)}: `run:` without `shell:` in {bare}"


class TestEveryFileAnActionNamesExists:
    def test_the_pattern_still_matches_how_actions_reach_their_files(self):
        """Zero references means the pattern stopped matching, not that the
        actions stopped shipping scripts."""
        found = [ref for action in ACTIONS for ref in ACTION_PATH.findall(action.read_text(encoding="utf-8"))]
        assert found, "no action references a path under its own directory any more; re-point the pattern"

    @pytest.mark.parametrize("action", ACTIONS, ids=rel)
    def test_each_path_is_in_the_tree(self, action):
        missing = [
            ref
            for ref in ACTION_PATH.findall(action.read_text(encoding="utf-8"))
            if not (action.parent / ref).exists()
        ]
        assert not missing, f"{rel(action)} references {missing}, which the tree does not hold"


class TestEveryDataFileParses:
    @pytest.mark.parametrize("path", DATA_FILES, ids=rel)
    def test_it_loads(self, path):
        text = path.read_text(encoding="utf-8")
        try:
            if path.suffix == ".json":
                json.loads(text)
            else:
                yaml.safe_load(text)
        except (ValueError, yaml.YAMLError) as error:
            pytest.fail(f"{rel(path)} does not parse: {error}")
