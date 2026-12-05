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

from conftest import ROOT, load_yaml, workflow_on, workflow_step_shell

RELEASE = ".github/workflows/release.yml"
# The job that proves the candidate, and the step in it a caller's
# required-files and check-command reach.
VERIFY = "verify"
STEP = "🧪 Verify The Release Candidate"
# The job that proves these standards themselves, and runs nowhere else.
STANDARDS = "standards"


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
            workflow_step_shell(RELEASE, VERIFY, STEP),
            cwd=tmp_path,
            env={"REQUIRED_FILES": "action.yml src/kit.py", "CHECK_COMMAND": ""},
        )
        assert result.returncode != 0
        assert "src/kit.py does not exist at this commit" in result.output

    def test_the_check_command_runs_and_its_failure_is_the_releases(self, run_shell, tmp_path):
        ok = run_shell(
            workflow_step_shell(RELEASE, VERIFY, STEP),
            cwd=tmp_path,
            env={"REQUIRED_FILES": "", "CHECK_COMMAND": "echo proven && test 1 = 1"},
        )
        assert ok.returncode == 0 and "proven" in ok.output
        bad = run_shell(
            workflow_step_shell(RELEASE, VERIFY, STEP),
            cwd=tmp_path,
            env={"REQUIRED_FILES": "", "CHECK_COMMAND": "false"},
        )
        assert bad.returncode != 0

    def test_nothing_to_prove_passes_and_says_so(self, run_shell, tmp_path):
        result = run_shell(
            workflow_step_shell(RELEASE, VERIFY, STEP),
            cwd=tmp_path,
            env={"REQUIRED_FILES": "", "CHECK_COMMAND": ""},
        )
        assert result.returncode == 0
        assert "No check-command given" in result.output


class TestTheCandidateIsProvenWhereNothingCanPublishIt:
    """What a release runs that it did not write stays away from the token that tags.

    The candidate step, a caller's script requirements and its
    check-command once ran in the job that holds `contents: write`. Any of
    them, or a tool one of them installed, could have read that job's token
    off the runner and moved the major every consumer follows.
    """

    @staticmethod
    def jobs() -> dict:
        return load_yaml(RELEASE)["jobs"]

    def test_the_proof_runs_on_a_token_that_cannot_write(self):
        for job in (VERIFY, STANDARDS):
            assert self.jobs()[job]["permissions"] == {"contents": "read"}, job

    def test_the_release_waits_for_the_proof(self):
        """A failed proof must leave nothing tagged."""
        assert self.jobs()["release"]["needs"] == [VERIFY, STANDARDS]

    def test_the_callers_proof_always_runs(self):
        """It says so when it had nothing to prove, rather than being skipped."""
        assert "if" not in self.jobs()[VERIFY]

    def test_the_release_runs_only_on_a_proven_candidate(self):
        """The standards' own proof is skipped in every calling repository,
        and a skip carries down to every job that needs it unless that job's
        `if:` names a status function. So the release names one, and lets
        through exactly two outcomes: both proofs passed, or the caller's
        passed and the standards' own never ran. A failed or cancelled
        proof, of either kind, tags nothing."""
        condition = self.jobs()["release"]["if"].replace(" ", "")
        assert condition == (
            "${{!cancelled()&&needs.verify.result=='success'"
            "&&(needs.standards.result=='success'||needs.standards.result=='skipped')}}"
        ), condition

    def test_the_prune_follows_only_a_release_that_published(self):
        condition = self.jobs()["prune"]["if"].replace(" ", "")
        assert "needs.release.result=='success'" in condition, condition
        assert condition.startswith("${{!cancelled()&&"), (
            "without a status function the skipped standards job would skip the prune in every caller"
        )

    def test_the_release_job_runs_nothing_it_was_handed(self):
        steps = self.jobs()["release"]["steps"]
        uses = sorted(str(step["uses"]).split("@", 1)[0] for step in steps if "uses" in step)
        assert uses == ["actions/checkout", "step-security/harden-runner"], (
            f"the job that tags calls more than the checkout and the hardening: {uses}"
        )
        text = "\n".join(str(step.get("run", "")) + str(step.get("env", "")) for step in steps)
        for handed in ("CHECK_COMMAND", "check-command", "pip install", "make "):
            assert handed not in text, f"the job that tags still runs {handed!r}"

    def test_every_job_takes_the_commit_the_run_started_on(self):
        """No checkout names a ref, so what is proven is what is tagged.
        Each fetches the whole history, so a check-command still finds the
        tags and commits it found when it ran in the release job."""
        for job in (VERIFY, STANDARDS, "release"):
            checkout = next(s for s in self.jobs()[job]["steps"] if str(s.get("uses", "")).startswith("actions/checkout@"))
            assert "ref" not in checkout["with"], f"the {job} job checks out a ref of its own"
            assert checkout["with"]["fetch-depth"] == 0, f"the {job} job checks out a shallow history"
            assert checkout["with"]["persist-credentials"] is False


class TestTheseStandardsAreProvenByTheirOwnRelease:
    """No workflow runs on this repository's pushes or pull requests, so a
    release is where its own checks run, before anything is tagged."""

    @staticmethod
    def steps() -> list[dict]:
        return load_yaml(RELEASE)["jobs"][STANDARDS]["steps"]

    def by_name(self, name: str) -> dict:
        return next(step for step in self.steps() if step.get("name") == name)

    def test_the_proof_is_the_command_a_contributor_runs(self):
        """`make check`, with the one difference a release can afford:
        zizmor's audits that read GitHub, on a token that can."""
        step = self.by_name("🧪 Prove These Standards")
        assert step["run"].strip() == "make check ZIZMOR_FLAGS="
        assert step["env"] == {"GH_TOKEN": "${{ github.token }}"}

    def test_a_contributor_runs_the_audits_that_need_no_network(self):
        """A sandbox's token cannot read the pinned actions' repositories,
        and zizmor fails outright on it rather than skip the audits that
        would, so the default is offline and the release lifts it."""
        makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
        assert "\nZIZMOR_FLAGS ?= --offline\n" in makefile
        assert "\tzizmor $(ZIZMOR_FLAGS) " in makefile

    def test_it_runs_here_and_only_here(self):
        """A calling repository proves itself through check-command, and is
        never held to these standards' own suite."""
        job = load_yaml(RELEASE)["jobs"][STANDARDS]
        assert job["if"] == "${{ github.repository == 'tannergolden/standards' }}"

    def test_a_callers_release_fetches_no_action_it_did_not_before(self):
        """A runner fetches every action a job names before its first step,
        whatever the step's `if:`, and fails the job on one it cannot fetch
        or may not use. So the toolchain stays out of every job that runs in
        a calling repository, and those jobs name only actions pinned by
        commit."""
        jobs = load_yaml(RELEASE)["jobs"]
        for job in (VERIFY, "release"):
            for step in jobs[job]["steps"]:
                if "uses" not in step:
                    continue
                action, _, ref = str(step["uses"]).partition("@")
                assert action in {"actions/checkout", "actions/setup-python", "step-security/harden-runner"}, (job, action)
                assert len(ref) == 40 and all(c in "0123456789abcdef" for c in ref), (job, step["uses"])

    def test_every_tool_is_installed_before_it(self):
        names = [step.get("name") for step in self.steps()]
        toolchain = self.by_name("🧰 Toolchain")
        assert toolchain["uses"] == "tannergolden/environment/.github/actions/toolchain@v1"
        assert toolchain["with"]["tools"] == "all"
        assert names.index("🧰 Toolchain") < names.index("🧪 Prove These Standards")

    def test_make_check_runs_every_check(self):
        makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
        rule = next(line for line in makefile.splitlines() if line.startswith("check:"))
        prerequisites = rule.split(":", 1)[1].split("##", 1)[0].split()
        assert prerequisites == ["lint", "lint-docs", "lint-format", "lint-workflows", "test"]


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
