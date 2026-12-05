# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A dry run of the rulesets says what differs, not only that a ruleset exists.

`apply-rulesets.sh` used to print "would UPDATE" for every ruleset whose name
already existed, without reading it, so a preview could not tell a
repository on the standard from one that had drifted, and a drift check
built on it would have reported every repository as drifting forever.

A dry run now reads each live ruleset and compares what the published file
states: the target, the enforcement, the conditions, the bypass actors and
the rules, each rule matched by its type, arrays in any order. A field
GitHub adds with its default is not drift; a rule the live ruleset adds is.
These run the script against a scripted `gh` holding a live ruleset, and
check what it prints, what it hands a drift check through GITHUB_OUTPUT,
and that a real run is untouched by any of it.
"""

from __future__ import annotations

import copy
import json

import pytest
from conftest import ROOT, requires

SCRIPT = ".github/scripts/apply-rulesets.sh"
PUBLISHED = ROOT / "data/rulesets"
INTEGRATION = "protect-integration-branches.json"
PROMOTION = "protect-promotion-branches.json"


def published(name: str) -> dict:
    return json.loads((PUBLISHED / name).read_text(encoding="utf-8"))


def as_live(ruleset: dict, ruleset_id: int = 11) -> dict:
    """The ruleset as GitHub answers for it: its own fields added, arrays
    reordered, and defaults the file never names filled in."""
    live = copy.deepcopy(ruleset)
    live.update({
        "id": ruleset_id,
        "source_type": "Repository",
        "source": "o/r",
        "node_id": "RRS_x",
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z",
        "current_user_can_bypass": "never",
        "_links": {"self": {"href": "https://api.github.com/repos/o/r/rulesets/11"}},
    })
    live.setdefault("bypass_actors", [])
    live["conditions"]["ref_name"]["include"] = list(reversed(live["conditions"]["ref_name"]["include"]))
    live["rules"] = list(reversed(live["rules"]))
    for rule in live["rules"]:
        if rule["type"] == "pull_request":
            rule["parameters"]["automatic_copilot_code_review_enabled"] = False
            rule["parameters"]["required_reviewers"] = []
        if rule["type"] == "required_status_checks":
            rule["parameters"]["required_status_checks"].reverse()
    return live


def rule(live: dict, kind: str) -> dict:
    return next(r for r in live["rules"] if r["type"] == kind)


@requires("jq")
class Harness:
    @pytest.fixture
    def run(self, run_script, fake_gh, tmp_path):
        def _run(files: dict[str, dict], live: dict[str, dict] | None, *, dry_run="true",
                 listing_fails=False, unreadable=()):
            rulesets = tmp_path / "rulesets"
            rulesets.mkdir(exist_ok=True)
            for name, body in files.items():
                (rulesets / name).write_text(json.dumps(body), encoding="utf-8")
            listing = []
            # Most specific first: the fake answers the first route whose
            # text appears in the call, and every path contains "rulesets".
            for i, (name, body) in enumerate((live or {}).items()):
                ruleset_id = 11 + i
                listing.append({"id": ruleset_id, "name": name})
                if name in unreadable:
                    fake_gh.route(f"api repos/o/r/rulesets/{ruleset_id}", "", code=1)
                else:
                    fake_gh.route(f"api repos/o/r/rulesets/{ruleset_id}", json.dumps(body))
            fake_gh.route("-X PUT", "{}")
            fake_gh.route("-X POST", "{}")
            if listing_fails:
                fake_gh.route("repos/o/r/rulesets", "", code=1)
            else:
                fake_gh.route("repos/o/r/rulesets", json.dumps(listing))
            fake_gh.route("repos/o/r", json.dumps({"default_branch": "main"}))
            return run_script(SCRIPT, cwd=tmp_path, env=fake_gh.env(
                GH_TOKEN="t", TARGET_REPO="o/r", DRY_RUN=dry_run, REQUIRE_CHECKS="false",
                RULESETS_DIR=str(rulesets)))
        return _run


class TestARulesetOnTheStandardIsUpToDate(Harness):
    def test_it_says_so_and_reports_no_drift(self, run):
        want = published(INTEGRATION)
        result = run({INTEGRATION: want}, {want["name"]: as_live(want)})
        assert result.returncode == 0, result
        assert f"[dry run] '{want['name']}' (id 11) is up to date." in result.stdout, result.stdout
        assert "would UPDATE" not in result.stdout
        assert result.outputs["drift"] == "false"
        assert json.loads(result.outputs["drifting"]) == []
        assert result.outputs["unreadable"] == "0"

    def test_every_published_ruleset_compares_equal_to_itself(self, run):
        files = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(PUBLISHED.glob("*.json"))}
        live = {body["name"]: as_live(body, 11 + i) for i, body in enumerate(files.values())}
        result = run(files, live)
        assert result.returncode == 0, result
        assert result.stdout.count("is up to date.") == len(files), result.stdout
        assert result.outputs["drift"] == "false"

    def test_a_dry_run_writes_nothing(self, run, fake_gh):
        want = published(INTEGRATION)
        live = as_live(want)
        live["enforcement"] = "disabled"
        run({INTEGRATION: want}, {want["name"]: live})
        assert not [c for c in fake_gh.calls if "-X PUT" in c or "-X POST" in c], fake_gh.calls


class TestEachPartThatDiffersIsNamed(Harness):
    def drift(self, run, live, want=None, name=INTEGRATION):
        want = want or published(name)
        result = run({name: want}, {want["name"]: live})
        assert result.returncode == 0, result
        assert result.outputs["drift"] == "true", result
        assert json.loads(result.outputs["drifting"]) == [want["name"]]
        line = next(ln for ln in result.stdout.splitlines() if "would UPDATE" in ln)
        assert line.startswith(f"[dry run] would UPDATE '{want['name']}' (id 11): differs in "), line
        return line.split(": differs in ", 1)[1].rstrip(".")

    def test_the_enforcement(self, run):
        live = as_live(published(INTEGRATION))
        live["enforcement"] = "evaluate"
        assert self.drift(run, live) == "enforcement"

    def test_the_conditions(self, run):
        live = as_live(published(INTEGRATION))
        live["conditions"]["ref_name"]["include"] = ["~DEFAULT_BRANCH"]
        assert self.drift(run, live) == "conditions"

    def test_the_bypass_actors(self, run):
        live = as_live(published(INTEGRATION))
        live["bypass_actors"][0]["bypass_mode"] = "pull_request"
        assert self.drift(run, live) == "bypass actors"

    def test_a_file_without_bypass_actors_means_none(self, run):
        live = as_live(published(PROMOTION))
        live["bypass_actors"] = [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]
        assert self.drift(run, live, name=PROMOTION) == "bypass actors"

    def test_a_rule_whose_parameters_changed(self, run):
        live = as_live(published(INTEGRATION))
        rule(live, "pull_request")["parameters"]["required_approving_review_count"] = 1
        assert self.drift(run, live) == "rules (pull_request changed)"

    def test_a_required_check_that_was_dropped(self, run):
        live = as_live(published(INTEGRATION))
        rule(live, "required_status_checks")["parameters"]["required_status_checks"].pop()
        assert self.drift(run, live) == "rules (required_status_checks changed)"

    def test_a_rule_missing_and_a_rule_added(self, run):
        live = as_live(published(INTEGRATION))
        live["rules"] = [r for r in live["rules"] if r["type"] != "deletion"] + [{"type": "creation"}]
        assert self.drift(run, live) == "rules (deletion missing, creation not in the published set)"

    def test_several_parts_at_once(self, run):
        live = as_live(published(INTEGRATION))
        live["enforcement"] = "disabled"
        live["bypass_actors"] = []
        rule(live, "pull_request")["parameters"]["allowed_merge_methods"] = ["squash", "merge"]
        assert self.drift(run, live) == "enforcement, bypass actors, rules (pull_request changed)"

    def test_the_summary_names_it_too(self, run):
        want = published(INTEGRATION)
        live = as_live(want)
        live["enforcement"] = "evaluate"
        result = run({INTEGRATION: want}, {want["name"]: live})
        assert "**0** up to date, **1** differ, **0** missing" in result.summary, result.summary
        assert f"- `{want['name']}`: differs in enforcement" in result.summary


class TestWhatCannotBeComparedIsNotCalledDrift(Harness):
    def test_bypass_actors_the_token_cannot_see_are_not_compared(self, run):
        want = published(INTEGRATION)
        live = as_live(want)
        del live["bypass_actors"]
        result = run({INTEGRATION: want}, {want["name"]: live})
        assert "is up to date." in result.stdout, result.stdout
        assert "not visible to this token" in result.stdout
        assert result.outputs["drift"] == "false"

    def test_a_ruleset_that_cannot_be_read_is_counted_as_unreadable(self, run):
        want = published(INTEGRATION)
        result = run({INTEGRATION: want}, {want["name"]: as_live(want)}, unreadable=(want["name"],))
        assert result.returncode == 0, result
        assert "could not be read, so what differs is unknown" in result.stdout, result.stdout
        assert result.outputs["unreadable"] == "1"
        assert result.outputs["drift"] == "false"

    def test_a_listing_that_fails_is_not_reported_as_every_ruleset_missing(self, run):
        want = published(INTEGRATION)
        result = run({INTEGRATION: want}, None, listing_fails=True)
        assert result.returncode == 0, result
        assert "would CREATE" not in result.stdout, result.stdout
        assert "could not be listed" in result.stdout
        assert result.outputs["unreadable"] == "1"
        assert result.outputs["drift"] == "false"


class TestAMissingRulesetIsDrift(Harness):
    def test_it_would_be_created(self, run):
        want = published(INTEGRATION)
        result = run({INTEGRATION: want}, {})
        assert f"[dry run] would CREATE '{want['name']}'" in result.stdout, result.stdout
        assert result.outputs["drift"] == "true"
        assert json.loads(result.outputs["drifting"]) == [want["name"]]


class TestARealRunIsUnchanged(Harness):
    def test_it_updates_by_id_without_reading_the_ruleset_first(self, run, fake_gh):
        want = published(INTEGRATION)
        result = run({INTEGRATION: want}, {want["name"]: as_live(want)}, dry_run="false")
        assert result.returncode == 0, result
        assert any("-X PUT repos/o/r/rulesets/11" in c for c in fake_gh.calls), fake_gh.calls
        assert not [c for c in fake_gh.calls if c.startswith("api repos/o/r/rulesets/11")], fake_gh.calls
        assert "drift" not in result.outputs

    def test_a_listing_it_cannot_read_still_creates_as_before(self, run, fake_gh):
        want = published(INTEGRATION)
        result = run({INTEGRATION: want}, None, dry_run="false", listing_fails=True)
        assert result.returncode == 0, result
        assert any("-X POST repos/o/r/rulesets" in c for c in fake_gh.calls), fake_gh.calls
