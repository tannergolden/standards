# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The drift check reads every repository, names no private one, writes nothing.

`standards-drift.yml` mints a read-only App token, lists every repository the
App is installed on, and runs the settings and rulesets dry runs against
each, keeping one issue in this public repository. Three promises rest on
it: a private repository is counted and never named, in the log, the run
summary or the issue; the check never writes to a repository it reads; and
without the App it skips, green.

These run `standards-drift.py` against a scripted `gh` and scripted dry runs
standing in for `apply-settings.py` and `apply-rulesets.sh` (each tested on
its own), then read the workflow that runs it.
"""

from __future__ import annotations

import json
import os
import re
import stat
import textwrap

import pytest
from conftest import ROOT, load_yaml, workflow_on, workflow_step_shell

SCRIPT = ".github/scripts/standards-drift.py"
WORKFLOW = ".github/workflows/standards-drift.yml"
TITLE = "🧭 Standards drift"
# What the scripted App token is, and how the workflow reads each token.
MINTED = "ghs_readonly"
FROM_THE_APP = "${{ steps.token.outputs.token }}"
BUILT_IN = "${{ github.token }}"

PUBLIC_DRIFT = "o/web"
PRIVATE_DRIFT = "o/secret-ledger"
PUBLIC_CLEAN = "o/docs"
PRIVATE_CLEAN = "o/hidden-notes"

SETTINGS_DRIFT = (
    "Target:     {repo} (public)\n\n"
    "  CHANGE  allow_auto_merge                         false -> true\n"
    "  CHANGE  security.secret_scanning                 'disabled' -> 'enabled'\n\n"
    "Plan: 2 change(s), 30 already correct, 1 skipped.\n"
)
RULESETS_DRIFT = (
    "Target:   {repo} (default branch: main)\n"
    "[dry run] would UPDATE 'Protect release tags (v*.*.*)' (id 11): differs in enforcement.\n"
    "[dry run] 'Protect major tags' (id 12) is up to date.\n"
    "[dry run] would CREATE 'Protect the promotion branches'\n"
)


def repository(name, private=False, archived=False, template=False):
    return {"full_name": name, "private": private, "archived": archived, "is_template": template,
            "owner": {"login": "o"}, "id": 1}


def clean(kind: str) -> dict:
    if kind == "settings":
        return {"out": "Target:     {repo}\nPlan: 0 change(s), 33 already correct, 0 skipped.\nNothing to do.\n",
                "outputs": {"drift": "false", "changes": "0"}}
    return {"out": "[dry run] 'Protect major tags' (id 12) is up to date.\n",
            "outputs": {"drift": "false", "drifting": "[]", "unreadable": "0"}}


def drifting(kind: str) -> dict:
    if kind == "settings":
        return {"out": SETTINGS_DRIFT, "outputs": {"drift": "true", "changes": "2"}}
    return {"out": RULESETS_DRIFT, "outputs": {
        "drift": "true", "unreadable": "0",
        "drifting": json.dumps(["Protect release tags (v*.*.*)", "Protect the promotion branches"])}}


FAKE_DRY_RUN = textwrap.dedent("""\
    import json, os, sys
    kind = sys.argv[1]
    repo = os.environ["TARGET_REPO"]
    with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"kind": kind, "repo": repo, "env": {k: os.environ.get(k) for k in (
            "DRY_RUN", "REQUIRE_CHECKS", "FAIL_ON_DRIFT", "SETTINGS_FILE", "RULESETS_DIR",
            "GH_TOKEN", "GITHUB_STEP_SUMMARY")}}) + "\\n")
    plan = json.load(open(os.environ["FAKE_PLAN"], encoding="utf-8"))[repo][kind]
    sys.stdout.write(plan["out"].replace("{repo}", repo))
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
        for key, value in plan.get("outputs", {}).items():
            fh.write(f"{key}={value}\\n")
    sys.exit(plan.get("code", 0))
""")


@pytest.fixture
def published(tmp_path):
    data = tmp_path / "published" / "data"
    (data / "rulesets").mkdir(parents=True)
    (data / "repository-settings.json").write_text("{}", encoding="utf-8")
    return data


@pytest.fixture
def check(run_shell, fake_gh, tmp_path, published):
    """Run `check` over the given repositories, each with its dry runs' plan."""
    fakes = tmp_path / "_fakes"
    fakes.mkdir()
    (fakes / "dry_run.py").write_text(FAKE_DRY_RUN, encoding="utf-8")
    (fakes / "settings.py").write_text(
        f"import runpy, sys\nsys.argv = ['x', 'settings']\nrunpy.run_path({str(fakes / 'dry_run.py')!r}, run_name='__main__')\n",
        encoding="utf-8")
    (fakes / "rulesets.sh").write_text(f'exec python3 "{fakes / "dry_run.py"}" rulesets\n', encoding="utf-8")
    log = tmp_path / "_dry_runs.jsonl"
    log.write_text("", encoding="utf-8")
    report = tmp_path / "_report.md"

    def _check(repos: list[dict], plans: dict, *, listing_code=0, extra_env=None):
        (tmp_path / "_plan.json").write_text(json.dumps(plans), encoding="utf-8")
        fake_gh.route("installation/repositories", json.dumps({"total_count": len(repos), "repositories": repos}),
                      code=listing_code)
        env = fake_gh.env(**{
            "GH_TOKEN": MINTED, "PUBLISHED_DIR": str(published), "SELF": "o/standards",
            "REPORT": str(report), "STANDARD_REF": "v1", "SETTINGS_SCRIPT": str(fakes / "settings.py"),
            "RULESETS_SCRIPT": str(fakes / "rulesets.sh"), "FAKE_PLAN": str(tmp_path / "_plan.json"),
            "FAKE_LOG": str(log), **(extra_env or {})})
        result = run_shell(f'exec python3 "{ROOT / SCRIPT}" check', env=env)
        result.report = report.read_text(encoding="utf-8") if report.exists() else ""
        result.dry_runs = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        return result

    return _check


FOUR = [repository(PUBLIC_DRIFT), repository(PRIVATE_DRIFT, private=True),
        repository(PUBLIC_CLEAN), repository(PRIVATE_CLEAN, private=True)]
FOUR_PLANS = {
    PUBLIC_DRIFT: {"settings": drifting("settings"), "rulesets": drifting("rulesets")},
    PRIVATE_DRIFT: {"settings": drifting("settings"), "rulesets": drifting("rulesets")},
    PUBLIC_CLEAN: {"settings": clean("settings"), "rulesets": clean("rulesets")},
    PRIVATE_CLEAN: {"settings": clean("settings"), "rulesets": clean("rulesets")},
}


class TestEveryRepositoryIsPlanned:
    def test_it_lists_what_the_app_is_installed_on(self, check, fake_gh):
        result = check(FOUR, FOUR_PLANS)
        assert result.returncode == 0, result
        assert any(c.startswith("api installation/repositories") and "--paginate" in c for c in fake_gh.calls)
        assert sorted({d["repo"] for d in result.dry_runs}) == sorted(r["full_name"] for r in FOUR)
        assert result.outputs["checked"] == "4"

    def test_each_dry_run_is_a_dry_run_of_the_published_standard(self, check, published):
        result = check(FOUR, FOUR_PLANS)
        for run in result.dry_runs:
            env = run["env"]
            assert env["DRY_RUN"] == "true", run
            assert env["GH_TOKEN"] == MINTED, run
            assert env["GITHUB_STEP_SUMMARY"] is None, "a dry run could write to the public run summary"
            if run["kind"] == "settings":
                assert env["SETTINGS_FILE"] == str(published / "repository-settings.json")
                assert env["FAIL_ON_DRIFT"] == "false"
            else:
                assert env["RULESETS_DIR"] == str(published / "rulesets")
                assert env["REQUIRE_CHECKS"] == "false"

    def test_archived_repositories_templates_and_this_one_are_skipped(self, check):
        repos = [repository(PUBLIC_CLEAN), repository("o/old", archived=True),
                 repository("o/template", template=True), repository("O/Standards")]
        result = check(repos, {PUBLIC_CLEAN: FOUR_PLANS[PUBLIC_CLEAN]})
        assert result.returncode == 0, result
        assert {d["repo"] for d in result.dry_runs} == {PUBLIC_CLEAN}
        assert "**3** skipped" in result.report

    def test_nothing_is_written_to_any_repository(self, check, fake_gh):
        check(FOUR, FOUR_PLANS)
        assert not [c for c in fake_gh.calls if re.search(r"-X (POST|PATCH|PUT|DELETE)", c)], fake_gh.calls


class TestWhatDriftsIsReported:
    def test_a_public_repository_is_named_with_what_differs(self, check):
        result = check(FOUR, FOUR_PLANS)
        assert result.outputs["drifting"] == "2"
        row = next(ln for ln in result.report.splitlines() if ln.startswith(f"| [{PUBLIC_DRIFT}]"))
        assert "`allow_auto_merge`" in row and "`security.secret_scanning`" in row, row
        assert "`Protect release tags (v*.*.*)` differs in enforcement" in row, row
        assert "`Protect the promotion branches` is missing" in row, row
        assert PUBLIC_CLEAN not in result.report

    def test_the_values_of_a_setting_are_not_published(self, check):
        result = check(FOUR, FOUR_PLANS)
        assert "'disabled'" not in result.report and "-> true" not in result.report

    def test_the_report_reaches_the_run_summary(self, check):
        result = check(FOUR, FOUR_PLANS)
        assert result.summary == result.report
        assert PUBLIC_DRIFT in result.summary

    def test_nothing_drifting_says_so(self, check):
        repos = [repository(PUBLIC_CLEAN), repository(PRIVATE_CLEAN, private=True)]
        result = check(repos, {r["full_name"]: FOUR_PLANS[r["full_name"]] for r in repos})
        assert result.returncode == 0, result
        assert result.outputs["drifting"] == "0" and result.outputs["unchecked"] == "0"
        assert "Nothing drifts" in result.report


class TestAPrivateRepositoryIsNeverNamed:
    @pytest.fixture
    def result(self, check):
        plans = json.loads(json.dumps(FOUR_PLANS))
        # A dry run that fails loudly, naming its repository, must not
        # carry the name into the log either.
        plans[PRIVATE_CLEAN]["rulesets"] = {
            "out": f"::error title=Rulesets::Could not read '{PRIVATE_CLEAN}'.\n", "code": 1, "outputs": {}}
        return check(FOUR, plans)

    @pytest.mark.parametrize("name", [PRIVATE_DRIFT, PRIVATE_CLEAN])
    def test_not_in_the_log(self, result, name):
        assert name not in result.output
        assert name.split("/")[1] not in result.output

    @pytest.mark.parametrize("name", [PRIVATE_DRIFT, PRIVATE_CLEAN])
    def test_not_in_the_report_or_the_summary(self, result, name):
        assert name.split("/")[1] not in result.report
        assert name.split("/")[1] not in result.summary

    def test_not_in_the_step_outputs(self, result):
        assert not [v for v in result.outputs.values() if "secret-ledger" in v or "hidden-notes" in v]

    def test_it_is_counted(self, result):
        assert "**1** private repositories drift too" in result.report
        assert "- 1 private repositories, not named here" in result.report
        assert result.outputs["unchecked"] == "1"

    def test_a_public_repository_still_shows_its_dry_runs_in_the_log(self, result):
        assert "::group::o/web" in result.output
        assert "would UPDATE 'Protect release tags (v*.*.*)'" in result.output


class TestWhatCannotBeCheckedIsCounted:
    def test_a_failed_dry_run_leaves_a_repository_unchecked_and_named_when_public(self, check):
        plans = {PUBLIC_CLEAN: {"settings": {"out": "boom\n", "code": 1, "outputs": {}},
                                "rulesets": clean("rulesets")}}
        result = check([repository(PUBLIC_CLEAN)], plans)
        assert result.returncode == 0, result
        assert result.outputs["unchecked"] == "1"
        assert f"- {PUBLIC_CLEAN}: its settings could not be planned" in result.report

    def test_an_unreadable_ruleset_is_a_gap_too(self, check):
        rulesets = clean("rulesets")
        rulesets["outputs"]["unreadable"] = "2"
        result = check([repository(PUBLIC_CLEAN)], {PUBLIC_CLEAN: {"settings": clean("settings"),
                                                                   "rulesets": rulesets}})
        assert result.outputs["unchecked"] == "1"
        assert "2 of its rulesets could not be read" in result.report

    def test_a_listing_that_fails_fails_the_check(self, check):
        result = check([], {}, listing_code=1)
        assert result.returncode == 1, result
        assert "::error title=Standards drift::Could not list" in result.output

    def test_a_missing_published_standard_fails_the_check(self, check, tmp_path):
        result = check(FOUR, FOUR_PLANS, extra_env={"PUBLISHED_DIR": str(tmp_path / "nowhere")})
        assert result.returncode == 1, result
        assert "is not a data directory" in result.output


# --- The one issue ----------------------------------------------------------

RECORDING_GH = textwrap.dedent("""\
    #!/usr/bin/env python3
    import json, os, subprocess, sys
    argv = sys.argv[1:]
    record = {"args": argv, "stdin": sys.stdin.read() if "--input" in argv else None}
    with open(os.environ["GH_LOG"], "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\\n")
    if "-X" not in argv:
        out = os.environ["OPEN_ISSUES"]
        jq = argv[argv.index("--jq") + 1]
        done = subprocess.run(["jq", "-r", jq], input=out, capture_output=True, text=True)
        sys.stdout.write(done.stdout)
        sys.exit(done.returncode)
    sys.stdout.write("{}")
""")


@pytest.fixture
def keep_issue(run_shell, tmp_path):
    bindir = tmp_path / "_gh"
    bindir.mkdir()
    gh = bindir / "gh"
    gh.write_text(RECORDING_GH, encoding="utf-8")
    gh.chmod(gh.stat().st_mode | stat.S_IEXEC)
    log = tmp_path / "_gh_log.jsonl"
    report = tmp_path / "_report.md"
    report.write_text("## 🧭 Standards Drift\n\nthe report\n", encoding="utf-8")

    def _issue(open_issues: list[dict], drifting: int, unchecked: int = 0):
        log.write_text("", encoding="utf-8")
        env = {"PATH": f"{bindir}{os.pathsep}{os.environ['PATH']}", "GH_TOKEN": "built-in",
               "GH_LOG": str(log), "OPEN_ISSUES": json.dumps(open_issues), "REPOSITORY": "o/standards",
               "REPORT": str(report), "DRIFTING": str(drifting), "UNCHECKED": str(unchecked),
               "RUN_URL": "https://github.com/o/standards/actions/runs/7"}
        result = run_shell(f'exec python3 "{ROOT / SCRIPT}" issue', env=env)
        result.writes = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()
                         if "-X" in json.loads(line)["args"]]
        return result

    return _issue


OURS = {"number": 4, "title": TITLE}
OTHERS = [{"number": 2, "title": "🧭 Standards drift, but another"},
          {"number": 3, "title": TITLE, "pull_request": {"url": "x"}}]


class TestTheOneIssue:
    def test_drift_opens_it_with_the_report(self, keep_issue):
        result = keep_issue(OTHERS, drifting=1)
        assert result.returncode == 0, result
        [write] = result.writes
        assert write["args"][:4] == ["api", "-X", "POST", "repos/o/standards/issues"]
        body = json.loads(write["stdin"])
        assert body["title"] == TITLE
        assert body["body"].startswith("## 🧭 Standards Drift\n\nthe report\n")
        assert "actions/runs/7" in body["body"]

    def test_drift_updates_the_open_one_rather_than_opening_another(self, keep_issue):
        result = keep_issue([*OTHERS, OURS], drifting=2)
        [write] = result.writes
        assert write["args"][:4] == ["api", "-X", "PATCH", "repos/o/standards/issues/4"]
        assert set(json.loads(write["stdin"])) == {"body"}

    def test_nothing_drifting_closes_it_with_a_comment(self, keep_issue):
        result = keep_issue([OURS], drifting=0)
        assert result.returncode == 0, result
        comment, close = result.writes
        assert comment["args"][:4] == ["api", "-X", "POST", "repos/o/standards/issues/4/comments"]
        assert close["args"][:4] == ["api", "-X", "PATCH", "repos/o/standards/issues/4"]
        assert json.loads(close["stdin"])["state"] == "closed"

    def test_nothing_drifting_and_no_issue_writes_nothing(self, keep_issue):
        result = keep_issue(OTHERS, drifting=0)
        assert result.returncode == 0, result
        assert result.writes == []

    def test_an_incomplete_check_does_not_close_it(self, keep_issue):
        result = keep_issue([OURS], drifting=0, unchecked=1)
        [write] = result.writes
        assert write["args"][:4] == ["api", "-X", "PATCH", "repos/o/standards/issues/4"]
        assert "state" not in json.loads(write["stdin"])


# --- The workflow -------------------------------------------------------------


def steps() -> list[dict]:
    return load_yaml(WORKFLOW)["jobs"]["drift"]["steps"]


def step(name_or_id: str) -> dict:
    return next(s for s in steps() if name_or_id in (s.get("id"), s.get("name")))


class TestTheWorkflowRunsHereAndOnlyReads:
    def test_it_is_scheduled_and_dispatchable_and_not_published(self):
        on = workflow_on(load_yaml(WORKFLOW))
        assert set(on) == {"schedule", "workflow_dispatch"}
        assert [s["cron"] for s in on["schedule"]] == ["0 1 * * 1"]

    def test_its_built_in_token_writes_only_issues(self):
        doc = load_yaml(WORKFLOW)
        assert doc["permissions"] == {}
        assert doc["jobs"]["drift"]["permissions"] == {"contents": "read", "issues": "write"}

    def test_the_app_token_is_read_only_and_reaches_every_repository(self):
        token = step("token")
        assert token["uses"] == "./.github/actions/app-token"
        assert token["with"]["app-id"] == "${{ vars.BOT_APP_ID }}"
        assert token["with"]["private-key"] == "${{ secrets.BOT_APP_PRIVATE_KEY }}"
        assert token["with"]["repositories"] == "*"
        assert set(token["with"]["permissions"].split()) == {"administration:read", "metadata:read"}
        assert "token" not in token["with"], "no personal token to fall back to"

    def test_only_the_check_reads_the_app_token(self):
        readers = [s.get("id") or s.get("name") for s in steps()
                   if "steps.token.outputs.token" in json.dumps(s.get("env") or {})]
        assert readers == ["check"]
        assert step("check")["env"]["GH_TOKEN"] == FROM_THE_APP
        assert step("📝 Keep The Drift Issue")["env"]["GH_TOKEN"] == BUILT_IN

    def test_the_standard_compared_is_the_one_consumers_apply(self):
        published = step("📥 The Published Standard")
        assert published["with"]["ref"] == "v1"
        assert step("check")["env"]["PUBLISHED_DIR"] == f"{published['with']['path']}/data"

    def test_no_run_block_holds_an_expression(self):
        for s in steps():
            assert "${{" not in s.get("run", ""), s.get("name")


class TestWithoutTheAppItSkipsGreen:
    def test_every_step_after_the_token_waits_for_one(self):
        after = steps()[[s.get("id") for s in steps()].index("token") + 1:]
        skip, rest = after[0], after[1:]
        assert skip["if"] == "steps.token.outputs.token == ''"
        for s in rest:
            assert "steps.token.outputs.token != ''" in s["if"] or "steps.check.outcome == 'success'" in s["if"], s

    def test_the_skip_posts_a_notice_and_succeeds(self, run_shell):
        result = run_shell(workflow_step_shell(WORKFLOW, "drift", "⏭️ Skip Without The App"))
        assert result.returncode == 0, result
        assert "::notice title=Standards drift::No GitHub App is configured here" in result.output
        assert "Skipped" in result.summary


class TestTheVerdict:
    def test_an_incomplete_check_fails_the_run(self, run_shell):
        result = run_shell(workflow_step_shell(WORKFLOW, "drift", "⚖️ Verdict"), env={"UNCHECKED": "2"})
        assert result.returncode == 1
        assert "::error title=Standards drift::2 repositories could not be checked" in result.output

    def test_it_runs_only_when_something_was_left_unchecked(self):
        assert step("⚖️ Verdict")["if"] == "steps.check.outcome == 'success' && steps.check.outputs.unchecked != '0'"
