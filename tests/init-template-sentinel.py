# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Initialisation looks for its sentinel before it fetches any history.

Every push to a generated repository's default branch runs the init job for
the life of the repository, and only the first push after generation finds
the sentinel. The job used to check out the whole history first and let the
script discover there was nothing to do. One API call for the one file now
answers that, so an initialised repository stops before the checkout.

The call may only ever skip on a definite "not found". Any other failure
goes on to the full run, which decides for itself as it always did, so a
lost answer can never leave a fresh repository uninitialised.
"""

from __future__ import annotations

from conftest import load_yaml, workflow_step_shell

WORKFLOW = ".github/workflows/init-template.yml"
ENV = {"GH_TOKEN": "x", "REPO": "janedoe/widget", "REF": "abc123", "SENTINEL": ".github/TEMPLATE_INIT"}


def look(run_shell, fake_gh, tmp_path, is_template="false"):
    shell = workflow_step_shell(WORKFLOW, "init", "sentinel")
    summary = tmp_path / "summary.md"
    summary.write_text("", encoding="utf-8")
    result = run_shell(shell, cwd=tmp_path,
                       env=fake_gh.env(IS_TEMPLATE=is_template, GITHUB_STEP_SUMMARY=str(summary), **ENV))
    return result, summary.read_text(encoding="utf-8")


class TestLookingForTheSentinel:
    def test_a_fresh_repository_goes_on_to_initialise(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("repos/janedoe/widget/contents/.github/TEMPLATE_INIT?ref=abc123", "")
        result, _ = look(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result.output
        assert result.outputs == {"present": "true"}

    def test_an_initialised_repository_stops_before_the_checkout(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("contents/.github/TEMPLATE_INIT", "gh: Not Found (HTTP 404)", code=1)
        result, summary = look(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result.output
        assert result.outputs == {"present": "false"}
        assert "Already initialised" in summary

    def test_any_other_failure_leaves_the_decision_to_the_full_run(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("contents/.github/TEMPLATE_INIT", "gh: Server Error (HTTP 502)", code=1)
        result, summary = look(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result.output
        assert result.outputs == {"present": "true"}
        assert summary == ""

    def test_a_template_never_asks(self, run_shell, fake_gh, tmp_path):
        result, summary = look(run_shell, fake_gh, tmp_path, is_template="true")
        assert result.returncode == 0, result.output
        assert result.outputs == {"present": "false"}
        assert fake_gh.calls == []
        assert "template itself" in summary


class TestTheRunWaitsOnTheAnswer:
    def test_the_checkout_and_the_initialiser_both_need_the_sentinel(self):
        steps = load_yaml(WORKFLOW)["jobs"]["init"]["steps"]
        ids = [s.get("id") for s in steps]
        look_at = ids.index("sentinel")
        for step in steps:
            uses = step.get("uses", "")
            if uses.startswith("actions/checkout") or "/actions/init-template@" in uses:
                assert steps.index(step) > look_at, step.get("name")
                assert step.get("if") == "${{ steps.sentinel.outputs.present == 'true' }}", step.get("name")


class TestAForkIsNotInitialisedByAPush:
    """A fork of a template still holds the sentinel, and is not a template."""

    def test_the_job_skips_a_fork_unless_someone_dispatches_it(self):
        condition = " ".join(load_yaml(WORKFLOW)["jobs"]["init"]["if"].split())
        assert "!github.event.repository.fork" in condition, condition
        assert "github.event_name == 'workflow_dispatch' ||" in condition, condition
