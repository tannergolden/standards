# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Cut Release is callable, and a call gets the same guards a dispatch does.

Two repositories consumed by tag had copied `release.yml` to get a moving
major, because the shared publisher never writes one. A copy stops
receiving the guards, which is the whole reason the standard says called,
never copied. So the file took a `workflow_call` trigger, and this holds
it to the promise: the call's inputs are the dispatch's inputs with the
same defaults, plus what a calling repository knows about itself, and the
candidate step refuses a missing file and runs the check it is handed.
"""

from __future__ import annotations

from conftest import load_yaml, workflow_on, workflow_step_shell

RELEASE = ".github/workflows/release.yml"
STEP = "🧪 Verify The Release Candidate"


class TestTheCallMatchesTheDispatch:
    def test_every_dispatch_input_is_a_call_input_with_the_same_default(self):
        on = workflow_on(load_yaml(RELEASE))
        dispatch = on["workflow_dispatch"]["inputs"]
        call = on["workflow_call"]["inputs"]
        for name, spec in dispatch.items():
            assert name in call, f"workflow_call lacks the dispatch input {name!r}"
            assert call[name].get("default") == spec.get("default"), name
            assert call[name].get("required", False) == spec.get("required", False), name

    def test_the_call_adds_only_what_the_caller_knows(self):
        on = workflow_on(load_yaml(RELEASE))
        call = on["workflow_call"]["inputs"]
        extra = set(call) - set(on["workflow_dispatch"]["inputs"])
        assert extra == {"required-files", "check-command", "keep-versions", "python-version"}
        for name in ("required-files", "check-command"):
            assert call[name].get("default") == "", name
        # The Python a check-command's scripts run on, at the version the
        # other shared workflows default to.
        assert call["python-version"]["default"] == "3.12"
        # Off unless asked: a caller that says nothing prunes, as these
        # standards always do.
        assert call["keep-versions"]["type"] == "boolean"
        assert call["keep-versions"]["default"] is False

    def test_the_standards_only_check_is_gated_on_this_repository(self):
        doc = load_yaml(RELEASE)
        step = next(s for s in doc["jobs"]["release"]["steps"] if s.get("name") == "🔗 Verify Internal References Resolve")
        assert "github.repository == 'tannergolden/standards'" in step["if"]

    def test_no_top_level_concurrency_so_a_call_can_start(self):
        """A called workflow with top-level `concurrency` fails at startup,
        with no job and no log: the first two consumer cuts died that way.
        The group lives on the release job instead."""
        doc = load_yaml(RELEASE)
        assert "concurrency" not in doc
        assert doc["jobs"]["release"]["concurrency"]["cancel-in-progress"] is False

    def test_the_prune_is_named_in_full_so_a_call_from_elsewhere_resolves_it(self):
        prune = load_yaml(RELEASE)["jobs"]["prune"]
        assert prune["uses"].startswith("tannergolden/standards/.github/workflows/prune-releases.yml@")


class TestTheCandidateStep:
    def test_a_missing_required_file_refuses_the_release(self, run_shell, tmp_path):
        (tmp_path / "action.yml").write_text("name: x\n", encoding="utf-8")
        result = run_shell(
            workflow_step_shell(RELEASE, "release", STEP),
            cwd=tmp_path,
            env={"REQUIRED_FILES": "action.yml src/kit.py", "CHECK_COMMAND": ""},
        )
        assert result.returncode != 0
        assert "src/kit.py does not exist at this commit" in result.output

    def test_the_check_command_runs_and_its_failure_is_the_releases(self, run_shell, tmp_path):
        ok = run_shell(
            workflow_step_shell(RELEASE, "release", STEP),
            cwd=tmp_path,
            env={"REQUIRED_FILES": "", "CHECK_COMMAND": "echo proven && test 1 = 1"},
        )
        assert ok.returncode == 0 and "proven" in ok.output
        bad = run_shell(
            workflow_step_shell(RELEASE, "release", STEP),
            cwd=tmp_path,
            env={"REQUIRED_FILES": "", "CHECK_COMMAND": "false"},
        )
        assert bad.returncode != 0

    def test_nothing_to_prove_passes_and_says_so(self, run_shell, tmp_path):
        result = run_shell(
            workflow_step_shell(RELEASE, "release", STEP),
            cwd=tmp_path,
            env={"REQUIRED_FILES": "", "CHECK_COMMAND": ""},
        )
        assert result.returncode == 0
        assert "No check-command given" in result.output


    def test_the_check_command_can_require_the_versions_changelog_entry(self, run_shell, tmp_path):
        step = next(s for s in load_yaml(RELEASE)["jobs"]["release"]["steps"] if s.get("name") == STEP)
        assert step["env"]["VERSION"] == "${{ inputs.version }}"
        (tmp_path / "CHANGELOG.md").write_text("## [1.6.0] - 2026-12-05\n", encoding="utf-8")
        command = 'grep -q "^## \\[${VERSION#v}\\]" CHANGELOG.md'
        for version, code in (("v1.6.0", 0), ("v1.7.0", 1)):
            result = run_shell(workflow_step_shell(RELEASE, "release", STEP), cwd=tmp_path,
                               env={"REQUIRED_FILES": "", "CHECK_COMMAND": command, "VERSION": version})
            assert (result.returncode != 0) == bool(code), result.output

CROSS = "🔗 Verify Cross-Repository References Resolve"


class TestTheCrossRepositoryReferences:
    """A release cannot ship a call to another repository's action that is not there yet."""

    @staticmethod
    def tree(tmp_path, *calls: str):
        workflows = tmp_path / ".github" / "workflows"
        workflows.mkdir(parents=True)
        (tmp_path / ".github" / "actions").mkdir()
        (tmp_path / "actions").mkdir()
        (workflows / "ci.yml").write_text("".join(f"      - uses: {call}\n" for call in calls), encoding="utf-8")

    def run(self, run_shell, fake_gh, tmp_path):
        return run_shell(workflow_step_shell(RELEASE, "release", CROSS), cwd=tmp_path, env=fake_gh.env())

    def test_it_runs_only_for_these_standards(self):
        step = next(s for s in load_yaml(RELEASE)["jobs"]["release"]["steps"] if s.get("name") == CROSS)
        assert "github.repository == 'tannergolden/standards'" in step["if"]

    def test_an_action_that_exists_at_its_ref_passes(self, run_shell, fake_gh, tmp_path):
        self.tree(tmp_path, "tannergolden/environment/.github/actions/toolchain@v1")
        fake_gh.route("repos/tannergolden/environment/contents/.github/actions/toolchain/action.yml?ref=v1", "{}")
        result = self.run(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result

    def test_an_action_missing_at_its_ref_refuses_the_release(self, run_shell, fake_gh, tmp_path):
        self.tree(tmp_path, "tannergolden/environment/.github/actions/toolchain@v1")
        fake_gh.route("repos/tannergolden/environment/contents/", "", code=1)
        result = self.run(run_shell, fake_gh, tmp_path)
        assert result.returncode != 0
        assert "::error" in result.output and "tannergolden/environment/.github/actions/toolchain@v1" in result.output

    def test_a_workflow_is_looked_up_as_the_file_it_names(self, run_shell, fake_gh, tmp_path):
        self.tree(tmp_path, "tannergolden/intelligence/.github/workflows/sync.yml@v0")
        fake_gh.route("repos/tannergolden/intelligence/contents/.github/workflows/sync.yml?ref=v0", "{}")
        result = self.run(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result
        assert not any("action.yml" in call for call in fake_gh.calls)

    def test_these_standards_own_references_are_left_to_the_step_before_it(self, run_shell, fake_gh, tmp_path):
        self.tree(tmp_path, "tannergolden/standards/.github/actions/harden@v1")
        result = self.run(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result
        assert fake_gh.calls == []
