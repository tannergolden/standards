# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A generated repository's README describes the new project, not the template it came from.

GitHub copies a template's files verbatim, README.md among them, so a
repository generated from one opened on a page about the template. A
template that names `/README.md` under `# --- Only ever in the template` in
`.github/template-sync` has it deleted by initialisation like every such
file, and initialisation writes the new repository's own in its place: from
the seed the template ships, `docs/templates/Project-README.md`, titled with
the repository's name and described by its description on GitHub, or, with
no seed, a minimal one holding the frontmatter, the name and the
description. The seed's credits name the owner like every other file's; the
owner's description is written as GitHub holds it.

The README is the owner's from then on. Its line stays switched off and the
lock records no baseline for it, so no sync offers the template's back or
reads the new one as a conflict. A template that leaves README.md to its
owners hands its own over as it always did, identity rewritten.

These play that out on real repositories, with init's real `main()` and
only the API and the final push faked, and the syncs that come after.
"""

from __future__ import annotations

import json
import os
import subprocess

import pytest
import yaml
from conftest import TEMPLATE_LIST, load_script

init = load_script(".github/scripts/init-template.py")
frontmatter = load_script(".github/scripts/check-frontmatter.py")

SEED_PATH = "docs/templates/Project-README.md"
LINE = "[One line: what this project does, and for whom.]"
SEED_DESCRIPTION = ("description: 'The front page of a project generated from this template. Copy it over "
                    "the README at the repository root once the project has a purpose.'")
# The golden path template's seed, cut to its masthead and footer: a bold
# line in each, so only the masthead's may take the description, and a
# credit naming the template's author, which initialisation rewrites.
SEED = f"""\
<!--
title: '📘 PROJECT README'
{SEED_DESCRIPTION}
type: template
-->

<div align="center">

# 📘 PROJECT README

<a name="top"></a>

**{LINE}**

_[A second line, if it earns its place.]_

</div>

---

## 💡 What It Is

`[Two or three sentences: the problem it solves, and who it is for.]`

---

<div align="center">

**[A closing line in the project's own voice.]**

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
"""
# The template's own README, which describes the template.
TEMPLATE_README = "# 📐 PATH\n\nThe golden path template, by [@tannergolden](https://github.com/tannergolden).\n"

# The fixture template's list with the seed kept current, and README.md
# either kept for the template alone or, as before, left to each owner.
KEPT = TEMPLATE_LIST.replace("/docs/guide.md\n", f"/docs/guide.md\n/{SEED_PATH}\n")
LIST = (KEPT.replace("#/README.md\n#/LICENSE\n", "#/LICENSE\n")
        .replace("#/.github/TEMPLATE_INIT\n", "#/.github/TEMPLATE_INIT\n#/README.md\n"))
FILES = {".github/template-sync": LIST, "README.md": TEMPLATE_README, SEED_PATH: SEED}


def from_seed(heading: str, description: str, bold: str) -> str:
    """The README init writes from SEED in janedoe's repository, its credit already rewritten."""
    return (SEED
            .replace("title: '📘 PROJECT README'", f"title: '📘 {heading}'")
            .replace(SEED_DESCRIPTION, f"description: {description}")
            .replace("type: template", "type: index")
            .replace("# 📘 PROJECT README", f"# 📘 {heading}")
            .replace(f"**{LINE}**", bold)
            .replace("[@tannergolden](https://github.com/tannergolden)", "[@janedoe](https://github.com/janedoe)"))


@pytest.fixture
def world(sync_world):
    """The fixture template at v1.0.1, keeping its README for itself and shipping the seed."""
    sync_world.release("v1.0.1", FILES)
    return sync_world


def initialise(world, monkeypatch, tmp_path, *, repo: str = "janedoe/widget", description: str | None = None,
               event: dict | None = None) -> tuple[str, str]:
    """init's real main() in the generated repository, with only the API and the final push faked.

    `description` is the repository's on GitHub, as the API gives it;
    `event` is the payload of the event that started the run, or none at
    all. Returns the commit message it wrote and the step summary it left.
    """
    def api(path, token):
        if path == f"repos/{repo}":
            return {"template_repository": {"full_name": "tannergolden/path"}, "description": description}
        return {"name": "Jane Doe", "id": 42}

    real_run = subprocess.run

    def fake_run(args, *a, **kw):
        if isinstance(args, list) and args[:2] == ["git", "push"]:
            return subprocess.CompletedProcess(args, 0, "", "")
        return real_run(args, *a, **kw)

    summary = tmp_path / "summary.md"
    monkeypatch.setattr(init, "api", api)
    monkeypatch.setattr(init.subprocess, "run", fake_run)
    monkeypatch.chdir(world.repo)
    for key, value in {"GH_TOKEN": "x", "REPO": repo, "OWNER": "janedoe", "DEFAULT_BRANCH": "main",
                       "IS_TEMPLATE": "false", "GITHUB_STEP_SUMMARY": str(summary)}.items():
        monkeypatch.setenv(key, value)
    # A run under Actions has an event of its own; the tests choose theirs.
    monkeypatch.delenv("GITHUB_EVENT_PATH", raising=False)
    if event is not None:
        payload = tmp_path / "event.json"
        payload.write_text(json.dumps(event), encoding="utf-8")
        monkeypatch.setenv("GITHUB_EVENT_PATH", str(payload))
    assert init.main() == 0
    return world.git(world.repo, "log", "-1", "--format=%B"), summary.read_text(encoding="utf-8")


def committed_readme(world) -> str:
    return world.git(world.repo, "show", "HEAD:README.md")


def fields(readme: str) -> dict:
    """The README's frontmatter, parsed as YAML."""
    return yaml.safe_load(init.FRONTMATTER.match(readme).group("body"))


class TestFromTheSeed:
    def test_it_takes_the_place_of_the_templates_own_in_the_first_commit(self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description="A widget's API")
        assert committed_readme(world) == from_seed("WIDGET", "'A widget''s API'", "**A widget's API**")
        assert world.git(world.repo, "rev-list", "--count", "HEAD").strip() == "1", "the initial commit is amended"
        assert world.clean()

    def test_the_seeds_credit_names_the_owner_like_every_other_files(self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description="A widget's API")
        readme = committed_readme(world)
        assert "[@janedoe](https://github.com/janedoe)" in readme
        assert "tannergolden" not in readme
        assert "[@janedoe](https://github.com/janedoe)" in world.text(SEED_PATH), "the seed itself is rewritten too"

    def test_the_owners_description_is_written_as_github_holds_it(self, world, monkeypatch, tmp_path):
        """The identity rewrite is for the template's words; the description is the owner's."""
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description="Notes from @tannergolden's talks")
        readme = committed_readme(world)
        assert fields(readme)["description"] == "Notes from @tannergolden's talks"
        assert "**Notes from @tannergolden's talks**" in readme

    def test_a_description_with_a_quote_is_quoted_as_the_frontmatter_quotes_it(self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description="A widget's API")
        readme = committed_readme(world)
        assert "description: 'A widget''s API'\n" in readme
        assert fields(readme) == {"title": "📘 WIDGET", "description": "A widget's API", "type": "index"}
        assert frontmatter.problems("README.md", readme) == []

    @pytest.mark.parametrize(("repo", "heading"), [("janedoe/my-widget", "MY-WIDGET"),
                                                   ("janedoe/widget.js", "WIDGET.JS"),
                                                   ("janedoe/my-widget.v2", "MY-WIDGET.V2")])
    def test_a_name_with_a_hyphen_or_a_dot_is_kept_whole_in_capitals(self, world, monkeypatch, tmp_path, repo,
                                                                     heading):
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, repo=repo, description="A widget's API")
        readme = committed_readme(world)
        assert fields(readme)["title"] == f"📘 {heading}"
        assert f"\n# 📘 {heading}\n" in readme

    def test_without_a_description_the_bold_line_keeps_its_placeholder(self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description=None)
        readme = committed_readme(world)
        assert readme == from_seed("WIDGET", f"'{LINE}'", f"**{LINE}**")
        assert frontmatter.problems("README.md", readme) == []

    def test_the_event_answers_when_the_api_cannot(self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description=None,
                   event={"repository": {"description": "From the event"}})
        assert fields(committed_readme(world))["description"] == "From the event"

    def test_the_api_answers_first(self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description="From the API",
                   event={"repository": {"description": "From the event"}})
        assert fields(committed_readme(world))["description"] == "From the API"

    def test_the_commit_the_summary_and_the_run_say_so(self, world, monkeypatch, tmp_path, capsys):
        world.generate(init=False)
        message, summary = initialise(world, monkeypatch, tmp_path, description="A widget's API")
        body = message.split("Already wired")[0]
        assert f"- README.md, from {SEED_PATH}\n" in body
        assert "its description on GitHub" in body and "its line stays switched off" in body
        assert "It also deleted" not in body, "the README was replaced, not lost, and nothing else went"
        assert f"| README written in place of the template's | From `{SEED_PATH}` |" in summary
        assert "| Deleted, only the template needs them | 0 |" in summary
        assert f"**Written:** `README.md`, from `{SEED_PATH}`, in place of the template's own" in summary
        assert (f"Wrote README.md for this repository in place of the template's own, from {SEED_PATH}, with its "
                "description on GitHub.") in capsys.readouterr().out

    def test_the_summary_names_the_hand_steps_and_the_licence(self, world, monkeypatch, tmp_path):
        """The README seed says nothing of them, so the summary is where a new owner first reads them."""
        world.generate(init=False)
        _, summary = initialise(world, monkeypatch, tmp_path, description="A widget's API")
        assert "What-You-Do-By-Hand.md" in summary and "`ADMIN_TOKEN`" in summary
        assert "`LICENSE` is the MIT License in the owner's name" in summary

    def test_without_a_licence_the_summary_says_so(self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        (world.repo / "LICENSE").unlink()
        _, summary = initialise(world, monkeypatch, tmp_path, description="A widget's API")
        assert "this repository has no `LICENSE`" in summary

    def test_without_a_description_they_say_the_line_waits(self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        message, summary = initialise(world, monkeypatch, tmp_path, description=None)
        assert "This repository has no\ndescription on GitHub" in message
        assert "This repository has no description on GitHub" in summary


class TestWithoutASeed:
    @pytest.fixture
    def unseeded(self, world):
        world.release("v1.0.2", {SEED_PATH: None, ".github/template-sync": LIST.replace(f"/{SEED_PATH}\n", "")})
        return world

    def test_a_minimal_readme_takes_the_place_of_the_templates_own(self, unseeded, monkeypatch, tmp_path):
        unseeded.generate(init=False)
        initialise(unseeded, monkeypatch, tmp_path, description="A widget's API")
        assert committed_readme(unseeded) == (
            "<!--\ntitle: 'WIDGET'\ndescription: 'A widget''s API'\ntype: index\n-->\n\n# WIDGET\n\nA widget's API\n")

    def test_with_no_description_it_carries_the_placeholder(self, unseeded, monkeypatch, tmp_path):
        unseeded.generate(init=False)
        initialise(unseeded, monkeypatch, tmp_path, description=None)
        readme = committed_readme(unseeded)
        assert readme == f"<!--\ntitle: 'WIDGET'\ndescription: '{LINE}'\ntype: index\n-->\n\n# WIDGET\n\n{LINE}\n"
        assert frontmatter.problems("README.md", readme) == []

    def test_the_commit_and_the_summary_say_there_was_no_seed(self, unseeded, monkeypatch, tmp_path):
        unseeded.generate(init=False)
        message, summary = initialise(unseeded, monkeypatch, tmp_path, description="A widget's API")
        assert f"- README.md, a title and one line, as the template ships no\n  {SEED_PATH} to write it from\n" in (
            message)
        assert "| README written in place of the template's | A title and one line: the template ships no seed |" in (
            summary)
        assert (f"**Written:** `README.md`, a title and one line, as the template ships no `{SEED_PATH}`, in place "
                "of the template's own") in summary

    def test_a_seed_linked_from_outside_the_repository_is_never_read(self, world, monkeypatch, tmp_path):
        """A link in the tree is a template's to make; what it points at outside is no seed."""
        outside = tmp_path / "outside.md"
        outside.write_text("<!--\ntitle: 'SECRET'\n-->\n\n# SECRET\n\n**Not the repository's.**\n", encoding="utf-8")
        (world.template / SEED_PATH).unlink()
        os.symlink(outside, world.template / SEED_PATH)
        world.release("v1.0.2")
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description="A widget's API")
        readme = committed_readme(world)
        assert "SECRET" not in readme
        assert readme.endswith("\n# WIDGET\n\nA widget's API\n")


class TestATemplateThatLeavesItsReadmeToItsOwners:
    """Today's behaviour, unchanged: the template's README arrives, its identity rewritten."""

    @pytest.fixture
    def yours(self, sync_world):
        sync_world.release("v1.0.1", {**FILES, ".github/template-sync": KEPT})
        return sync_world

    def test_the_templates_readme_arrives_rewritten(self, yours, monkeypatch, tmp_path):
        yours.generate(init=False)
        initialise(yours, monkeypatch, tmp_path, description="A widget's API")
        assert committed_readme(yours) == TEMPLATE_README.replace(
            "[@tannergolden](https://github.com/tannergolden)", "[@janedoe](https://github.com/janedoe)")

    def test_nothing_says_a_readme_was_written(self, yours, monkeypatch, tmp_path, capsys):
        yours.generate(init=False)
        message, summary = initialise(yours, monkeypatch, tmp_path, description="A widget's API")
        assert "own README" not in message
        assert "README written" not in summary and "**Written:**" not in summary
        assert "Wrote README.md" not in capsys.readouterr().out


class TestTheSyncsThatFollow:
    def test_the_first_sync_neither_offers_the_templates_back_nor_reads_yours_as_a_conflict(
            self, world, monkeypatch, tmp_path):
        world.generate(init=False)
        initialise(world, monkeypatch, tmp_path, description="A widget's API")
        readme = world.text("README.md")
        result = world.run_sync()
        assert not result.changed
        assert world.outcomes(result)["README.md"] == "not-synced"
        assert "conflict" not in world.outcomes(result).values()
        assert "README.md" not in result.lock.files, "the README is the owner's, with no baseline in the template"
        assert world.text("README.md") == readme
        assert world.text(".github/template-sync") == LIST, "its line stays switched off"

    def test_a_release_that_changes_the_templates_readme_and_the_seed_leaves_yours_alone(self, world):
        world.generate()
        readme = world.text("README.md")
        assert readme.startswith("<!--\ntitle: '📘 WIDGET'\n"), "the fixture writes the README as init does"
        world.release("v1.1.0", {"README.md": TEMPLATE_README + "\nRevised.\n",
                                 SEED_PATH: SEED.replace("## 💡 What It Is", "## 💡 What It Is For")})
        result = world.run_sync()
        assert world.outcomes(result)["README.md"] == "not-synced"
        assert world.outcomes(result)[SEED_PATH] == "updated"
        assert world.text("README.md") == readme
        assert "## 💡 What It Is For" in world.text(SEED_PATH)

    def test_the_templates_own_check_accepts_its_readme_under_the_heading(self, world):
        assert world.sync.check(world.template) == []


class TestTheReadmeItself:
    """`project_readme`, the pure function init writes the README with."""

    def test_the_description_is_kept_to_one_line(self):
        readme = init.project_readme(SEED, name="widget", description="  A widget's\nAPI,\r\n\tfor people  ")
        assert fields(readme)["description"] == "A widget's API, for people"
        assert "\n**A widget's API, for people**\n" in readme

    def test_a_description_that_would_close_the_comment_cannot(self):
        readme = init.project_readme(None, name="widget", description="Turns A --> B")
        assert readme.index("-->") == readme.index("\n-->\n") + 1, "the frontmatter closes early"
        assert "description: 'Turns A --&gt; B'\n" in readme
        assert frontmatter.problems("README.md", readme) == []

    @pytest.mark.parametrize(("title", "expected"), [
        ("📘 PROJECT README", "📘 WIDGET"),
        ("⚙️ PROJECT README", "⚙️ WIDGET"),
        ("👩🏽‍💻 PROJECT README", "👩🏽‍💻 WIDGET"),
        ("PROJECT README", "WIDGET"),
        ("[PROJECT] README", "WIDGET"),
    ])
    def test_the_title_keeps_the_seeds_emoji_and_only_an_emoji(self, title, expected):
        readme = init.project_readme(SEED.replace("'📘 PROJECT README'", f"'{title}'"), name="widget",
                                     description="")
        assert fields(readme)["title"] == expected
        assert f"\n# {expected}\n" in readme

    def test_other_fields_stay_and_a_missing_one_is_added(self):
        seed = SEED.replace("type: template\n", "keywords: [readme, front page]\n")
        readme = init.project_readme(seed, name="widget", description="A widget's API")
        assert fields(readme) == {"title": "📘 WIDGET", "description": "A widget's API",
                                  "keywords": ["readme", "front page"], "type": "index"}

    def test_a_seed_without_frontmatter_gets_some(self):
        body = SEED.split("-->\n\n", 1)[1]
        readme = init.project_readme(body, name="widget", description="A widget's API")
        assert readme.startswith("<!--\ntitle: 'WIDGET'\ndescription: 'A widget''s API'\ntype: index\n-->\n\n")
        assert readme.endswith(body.replace("# 📘 PROJECT README", "# WIDGET").replace(
            f"**{LINE}**", "**A widget's API**"))

    def test_a_bold_line_past_the_masthead_is_the_seeds(self):
        """Only the masthead's line says what the project is; the footer's closing line stays."""
        seed = SEED.replace(f"**{LINE}**\n\n", "")
        readme = init.project_readme(seed, name="widget", description="A widget's API")
        assert "\n**[A closing line in the project's own voice.]**\n" in readme
        assert "**A widget's API**" not in readme
        assert fields(readme)["description"] == "A widget's API"

    def test_a_heading_or_a_bold_line_in_a_code_fence_is_an_example(self):
        seed = SEED.replace("<div align=\"center\">\n\n# 📘", "```markdown\n# EXAMPLE\n**Example.**\n```\n\n"
                                                             "<div align=\"center\">\n\n# 📘", 1)
        readme = init.project_readme(seed, name="widget", description="A widget's API")
        assert "```markdown\n# EXAMPLE\n**Example.**\n```\n" in readme
        assert "\n# 📘 WIDGET\n" in readme and "\n**A widget's API**\n" in readme
