# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A version tag is kept for good, a major moves by release alone, and four files must agree.

After a release, `release.yml` prunes the release PAGES it superseded and
keeps every tag, so `@v1.4.2` resolves to the same commit for as long as
the repository exists, and a consumer hit by a bad release rolls back to
the one before. `README.md` offers a version pin as one for good.
`data/README.md` says a version tag is never moved and never deleted.
`data/rulesets/protect-release-tags.json` enforces exactly that, with
`deletion`, `update` and `non_fast_forward` rules and no bypass, and
`protect-major-tags.json` lets GitHub Actions alone, which runs the
release, move or delete a major.

This once read the other way: the prune deleted every superseded tag, a
version pin lasted until the next release, and the ruleset could not stop
a deleted version being cut again at another commit. Whichever half of a
contract a repository honours, the other half must not be a lie, which is
why it is pinned here in all four places at once.
"""

from __future__ import annotations

import fnmatch
import json
import re

import pytest
from conftest import ROOT, load_yaml, workflow_inputs, workflow_on, workflow_step_shell

RELEASE = ".github/workflows/release.yml"
PRUNE = ".github/workflows/prune-releases.yml"
RULESET = "data/rulesets/protect-release-tags.json"
MAJORS = "data/rulesets/protect-major-tags.json"
ACTIONS_APP = 15368  # GitHub Actions, the app every GITHUB_TOKEN push is made as


class TestTheReleasePipelineKeepsVersionTags:
    def test_the_prune_job_keeps_every_tag(self):
        prune = load_yaml(RELEASE)["jobs"]["prune"]
        assert prune["with"].get("delete-tags") is False, (
            "release.yml must keep the tag of every release it supersedes; README.md and "
            "data/README.md promise a version pin lasts for good, and the tag ruleset refuses "
            "the deletion besides, so every release would end red"
        )

    def test_the_prune_job_keeps_exactly_the_latest_release(self):
        prune = load_yaml(RELEASE)["jobs"]["prune"]
        assert prune["with"]["keep"] == 1
        assert prune["with"]["dry-run"] is False

    def test_only_a_caller_that_keeps_every_page_skips_the_prune(self):
        # A hub whose consumers read a release page at a full version needs
        # every page it published; everything else prunes its pages, and a
        # dispatch, which has no such input, always does.
        doc = load_yaml(RELEASE)
        assert doc["jobs"]["prune"]["if"].replace(" ", "") == "${{!inputs.keep-versions}}"
        assert workflow_inputs(RELEASE)["keep-versions"]["default"] is False
        assert "keep-versions" not in workflow_on(doc)["workflow_dispatch"]["inputs"], (
            "keep-versions belongs to the call alone; these standards always prune their own releases"
        )


@pytest.fixture(scope="module")
def ruleset() -> dict:
    return json.loads((ROOT / RULESET).read_text(encoding="utf-8"))


class TestTheRulesetKeepsEveryVersionForGood:
    def test_version_tags_can_be_neither_moved_nor_deleted(self, ruleset):
        # Without the deletion rule a version could be deleted and cut again
        # at another commit, which is a move by another name.
        assert ruleset["enforcement"] == "active"
        assert "refs/tags/v*.*.*" in ruleset["conditions"]["ref_name"]["include"]
        types = {rule["type"] for rule in ruleset["rules"]}
        assert {"deletion", "update", "non_fast_forward"} <= types

    def test_nothing_bypasses_it(self, ruleset):
        assert not ruleset.get("bypass_actors")


@pytest.fixture(scope="module")
def majors() -> dict:
    return json.loads((ROOT / MAJORS).read_text(encoding="utf-8"))


class TestOnlyAReleaseMovesAMajor:
    """`v1` is what every consumer runs, so only the release may re-point it."""

    @pytest.mark.parametrize("tag, covered", [
        ("v1", True), ("v9", True), ("v10", True), ("v42", True),
        ("v1.4.2", False), ("v100", False), ("vendor", False), ("latest", False),
    ])
    def test_it_covers_the_bare_majors_alone(self, majors, tag, covered):
        # Every pattern here is a literal or a character set, which GitHub's
        # fnmatch and Python's agree on. A version stays the other ruleset's.
        patterns = majors["conditions"]["ref_name"]["include"]
        assert any(fnmatch.fnmatchcase(f"refs/tags/{tag}", p) for p in patterns) is covered
        assert not any("*" in p for p in patterns), "a wildcard here would reach tags that are not majors"

    def test_it_refuses_a_move_and_a_deletion(self, majors):
        assert majors["enforcement"] == "active"
        types = {rule["type"] for rule in majors["rules"]}
        assert {"deletion", "update", "non_fast_forward"} <= types
        assert "creation" not in types, "the first release of a new major creates its tag"

    def test_github_actions_alone_bypasses_it(self, majors):
        assert majors["bypass_actors"] == [
            {"actor_id": ACTIONS_APP, "actor_type": "Integration", "bypass_mode": "always"}
        ]

    def test_the_release_moves_the_major_as_github_actions(self):
        # A personal token here would be refused by the ruleset above, and
        # every release would publish its version and then fail to move.
        steps = load_yaml(RELEASE)["jobs"]["release"]["steps"]
        step = next(s for s in steps if "git push --force" in s.get("run", ""))
        assert step["env"]["GH_TOKEN"].replace(" ", "") in ("${{secrets.GITHUB_TOKEN}}", "${{github.token}}")


def _prune(run_shell, fake_gh, tmp_path, latest: str | None = None, **env):
    defaults = dict(GH_TOKEN="t", REPO="o/r", KEEP="1", DRY_RUN="false",
                    INCLUDE_PRERELEASES="false", DELETE_TAGS="true")
    defaults.update(env)
    # The latest release, asked for before the list: ahead of every other
    # route, since "releases" would match it too. None is a repository
    # GitHub names no latest release for, which answers 404.
    if latest is None:
        fake_gh.routes.insert(0, ("releases/latest", "gh: Not Found (HTTP 404)", 1))
    elif "HTTP" in latest:
        fake_gh.routes.insert(0, ("releases/latest", latest, 1))
    else:
        fake_gh.routes.insert(0, ("releases/latest", json.dumps({"tag_name": latest}), 0))
    fake_gh._write()
    return run_shell(
        workflow_step_shell(PRUNE, "prune", "🧹 Prune"),
        cwd=tmp_path,
        env=fake_gh.env(**defaults),
    )


def _release(tag: str, published: str) -> dict:
    return {"tag_name": tag, "draft": False, "prerelease": False, "published_at": published}


def _refs(*tags: str) -> str:
    return json.dumps([{"ref": f"refs/tags/{tag}"} for tag in tags])


class TestThePruneSweepsEveryTagNoKeptReleaseStandsOn:
    """With delete-tags on, only the major and the kept releases' tags remain."""

    def test_orphans_go_and_the_kept_release_and_the_major_stay(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("matching-refs", _refs(
            "v1", "v1.7.0", "v1.8.0", "v1.8.1", "v1.8.2", "v1.9.0",
            "v2.0.0-rc.1", "v0.1.0-development.2601072132.g7b3f1a",
        ))
        fake_gh.route("releases", json.dumps([
            _release("v1.9.0", "2026-09-26T00:00:00Z"),
            _release("v1.8.2", "2026-09-20T00:00:00Z"),
        ]))
        fake_gh.route("release delete", "")
        fake_gh.route("git/refs/tags", "")
        result = _prune(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result

        pages = [c for c in fake_gh.calls if "release delete" in c]
        assert len(pages) == 1 and " v1.8.2 " in f" {pages[0]} " and "--cleanup-tag" in pages[0], pages
        swept = sorted(c.rsplit("/", 1)[1] for c in fake_gh.calls if "-X DELETE" in c)
        assert swept == ["v1.7.0", "v1.8.0", "v1.8.1"], (
            "the sweep takes every plain vX.Y.Z tag with no kept release, and only those: "
            "not the major, not the kept release, not a prerelease, not a stamped tag"
        )
        assert "Deleted 1 release(s) and 3 tag(s)" in result.stdout

    def test_a_dry_run_plans_the_sweep_and_deletes_nothing(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("matching-refs", _refs("v1", "v1.8.0", "v1.9.0"))
        fake_gh.route("releases", json.dumps([_release("v1.9.0", "2026-09-26T00:00:00Z")]))
        result = _prune(run_shell, fake_gh, tmp_path, DRY_RUN="true")
        assert result.returncode == 0, result
        assert "DELETE  v1.8.0  (tag with no release page)" in result.stdout
        assert not [c for c in fake_gh.calls if "-X DELETE" in c or "release delete" in c]

    def test_orphans_are_swept_even_when_no_page_is_superseded(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("matching-refs", _refs("v1", "v1.8.0", "v1.9.0"))
        fake_gh.route("releases", json.dumps([_release("v1.9.0", "2026-09-26T00:00:00Z")]))
        fake_gh.route("git/refs/tags", "")
        result = _prune(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result
        assert [c for c in fake_gh.calls if "-X DELETE" in c and c.endswith("v1.8.0")]

    def test_with_delete_tags_off_the_tags_are_never_read(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("releases", json.dumps([
            _release("v1.9.0", "2026-09-26T00:00:00Z"),
            _release("v1.8.2", "2026-09-20T00:00:00Z"),
        ]))
        fake_gh.route("release delete", "")
        result = _prune(run_shell, fake_gh, tmp_path, DELETE_TAGS="false")
        assert result.returncode == 0, result
        assert not [c for c in fake_gh.calls if "matching-refs" in c or "-X DELETE" in c]
        assert all("--cleanup-tag" not in c for c in fake_gh.calls)

    def test_an_unreadable_tag_list_fails_the_run(self, run_shell, fake_gh, tmp_path):
        # An empty sweep must mean nothing to sweep, never an unasked question.
        fake_gh.route("matching-refs", "", code=1)
        fake_gh.route("releases", json.dumps([_release("v1.9.0", "2026-09-26T00:00:00Z")]))
        result = _prune(run_shell, fake_gh, tmp_path)
        assert result.returncode != 0, result


class TestTheLatestReleaseIsNeverPruned:
    """A fix to an earlier major is the newest page by date; the latest release must outlive it."""

    def test_a_v1_fix_after_v2_keeps_both_pages(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("matching-refs", _refs("v1", "v2", "v1.20.0", "v1.20.1", "v2.0.0"))
        fake_gh.route("releases", json.dumps([
            _release("v1.20.1", "2027-03-02T00:00:00Z"),
            _release("v2.0.0", "2027-03-01T00:00:00Z"),
            _release("v1.20.0", "2027-02-01T00:00:00Z"),
        ]))
        fake_gh.route("release delete", "")
        fake_gh.route("git/refs/tags", "")
        result = _prune(run_shell, fake_gh, tmp_path, latest="v2.0.0", DELETE_TAGS="false")
        assert result.returncode == 0, result
        deletes = [c for c in fake_gh.calls if "release delete" in c]
        assert any("v1.20.0" in c for c in deletes), deletes
        assert not any("v2.0.0" in c or "v1.20.1" in c for c in deletes), deletes

    def test_a_failure_to_read_the_latest_deletes_nothing(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("releases", json.dumps([_release("v1.9.0", "2026-09-26T00:00:00Z"),
                                              _release("v1.8.0", "2026-08-26T00:00:00Z")]))
        fake_gh.route("release delete", "")
        result = _prune(run_shell, fake_gh, tmp_path, latest="gh: Server Error (HTTP 502)", DELETE_TAGS="false")
        assert result.returncode != 0, result
        assert not [c for c in fake_gh.calls if "release delete" in c]


class TestTheGuardInThePruneStillProtectsTheMajor:
    """Whatever a caller asks for, `v1` itself is never deletable."""

    def test_a_bare_major_is_kept(self, run_shell, fake_gh, tmp_path):
        fake_gh.route("matching-refs", _refs("v2", "v1.9.9"))
        fake_gh.route("releases", json.dumps([
            _release("v2", "2024-01-01T00:00:00Z"),
            _release("v1.9.9", "2024-02-01T00:00:00Z"),
        ]))
        fake_gh.route("release delete", "")
        result = _prune(run_shell, fake_gh, tmp_path)
        assert result.returncode == 0, result
        deletes = [c for c in fake_gh.calls if "release delete" in c]
        assert deletes, "nothing was deleted; the fixture no longer exercises the guard"
        assert all("--cleanup-tag" not in c for c in deletes if " v2 " in f" {c} "), (
            "a bare major tag must never be deleted, whatever delete-tags says"
        )
        assert not [c for c in fake_gh.calls if "-X DELETE" in c], "the sweep never matches a bare major"

    def test_delete_tags_still_defaults_off(self):
        assert workflow_inputs(PRUNE)["delete-tags"]["default"] is False

    def test_dry_run_still_defaults_on(self):
        assert workflow_inputs(PRUNE)["dry-run"]["default"] is True


class TestTheDocumentationAgrees:
    """Four files make the same promise; none may quietly stop making it."""

    def test_readme_offers_a_version_pin_for_good(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        row = next((ln for ln in text.splitlines() if re.match(r"\|\s*`@v1\.\d+\.\d+`", ln)), "")
        assert re.search(r"for good|never moved or deleted", row, re.I), (
            f"README.md must offer a version pin as one that lasts: {row!r}"
        )
        assert not re.search(r"[Pp]runed", row), "README.md must not say a version tag is pruned"

    def test_data_readme_says_version_tags_are_never_moved_or_deleted(self):
        text = (ROOT / "data/README.md").read_text(encoding="utf-8")
        assert "never moved" in text.lower() and "never deleted" in text.lower()
        assert "pruned when superseded" not in text.lower()
        assert "`rulesets/protect-major-tags.json`" in text

    def test_release_workflow_documents_the_two_tags(self):
        text = (ROOT / RELEASE).read_text(encoding="utf-8")
        assert "THE PAGE GOES, THE TAG STAYS" in text
        assert "moving" in text.lower()
        assert "Published immutable tag" not in text
