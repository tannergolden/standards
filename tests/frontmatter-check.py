# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Every document says what it is before it is opened.

Document Styling & Formatting asks each Markdown document to open with a
hidden block of a few flat fields: a title, a description that says when to
read it, a type from six, and optionally keywords and a status. An agent
routes by that block, so `check-frontmatter.py` fails the one that breaks
it. The rules here and the rules in the specification are the same rules:
the last class reads the specification's own tables, so neither can change
without the other.

A repository generated from a template had two choices, and neither fit:
`enforce` failed it on documents its owner had not yet brought to the
standard, and `warn` let an edit break a document the template keeps
current there without failing anything. `synced` fails on the second and
reports the first, reading the lock and the list with template-sync.py, so
these build both as a sync writes them.
"""

from __future__ import annotations

import subprocess

from conftest import ROOT, load_script

check = load_script(".github/scripts/check-frontmatter.py")
SPEC = ROOT / "docs/technical/interface/Document-Styling-&-Formatting.md"


def doc(*fields: str, body: str = "# Title\n") -> str:
    return "<!--\n" + "\n".join(fields) + "\n-->\n\n" + body


GOOD = (
    "title: '🧭 A GUIDE'",
    "description: 'How a thing is done, and when to read this before doing it.'",
    "type: guide",
)


def messages(text: str, path: str = "docs/Guide.md") -> list[str]:
    return [message for _line, message in check.problems(path, text)]


class TestTheForm:
    def test_a_document_with_the_three_required_fields_passes(self):
        assert messages(doc(*GOOD)) == []

    def test_a_fenced_block_is_caught_because_github_shows_it(self):
        fenced = "---\n" + "\n".join(GOOD) + "\n---\n\n# Title\n"
        (found,) = messages(fenced)
        assert "fenced with ---" in found

    def test_a_document_without_frontmatter_is_caught(self):
        (found,) = messages("# Title\n\nBody.\n")
        assert found.startswith("no frontmatter")

    def test_the_opener_must_stand_alone_on_the_first_line(self):
        assert "alone on the first line" in messages("<!-- title: 'X'\n-->\n")[0]
        assert "no frontmatter" in messages("\n" + doc(*GOOD))[0]

    def test_nested_or_continued_values_are_not_fields(self):
        found = messages(doc(*GOOD, "keywords:", "  - nested"))
        assert any("is not a field" in m for m in found)

    def test_crlf_line_endings_read_as_lf(self):
        assert messages(doc(*GOOD).replace("\n", "\r\n")) == []


class TestTheFields:
    def test_each_required_field_is_named_when_missing(self):
        found = messages(doc("title: 'X'"))
        assert "missing description" in found and "missing type" in found

    def test_the_retired_fields_say_what_replaced_them(self):
        found = messages(doc(*GOOD, "tags: [a, b, c, d]", "category: docs"))
        assert any(m.startswith("tags is retired") and "keywords" in m for m in found)
        assert any(m.startswith("category is retired") for m in found)

    def test_a_field_outside_the_standard_is_caught(self):
        (found,) = messages(doc(*GOOD, "author: 'Someone'"))
        assert found.startswith("author is not a frontmatter field")
        assert "only a record or a template adds fields" in found

    def test_type_comes_from_the_six(self):
        for kind in check.TYPES:
            fields = [f for f in GOOD if not f.startswith("type")] + [f"type: {kind}"]
            assert messages(doc(*fields)) == [], kind
        (found,) = messages(doc(*GOOD[:2], "type: tutorial"))
        assert "type is 'tutorial'" in found

    def test_a_description_that_repeats_the_title_is_caught(self):
        (found,) = messages(doc("title: '🧭 A GUIDE'", "description: 'A guide.'", "type: guide"))
        assert "repeats the title" in found

    def test_status_is_left_out_while_a_document_holds(self):
        (found,) = messages(doc(*GOOD, "status: active"))
        assert "leave status out" in found
        for status in ("draft", "deprecated", "archived"):
            assert messages(doc(*GOOD, f"status: {status}")) == []

    def test_a_decision_record_keeps_its_own_statuses_and_fields(self):
        record = ("title: '📄 ADR-0001 ONE DECISION'", "description: 'Why this was chosen.'",
                  "type: record")
        assert messages(doc(*record, "status: 'Accepted'", "date: '2026-10-19'",
                            "evidence: 'N/A'")) == []
        (found,) = messages(doc(*GOOD, "status: 'Accepted'"))
        assert "status is 'Accepted'" in found

    def test_a_record_adds_the_fields_its_kind_needs_and_nothing_else_does(self):
        idea = ("title: 'A FASTER BUILD'", "description: 'One idea, scored, and where it stands.'",
                "type: record", "lifecycle: 'raw'", "elo: 1500")
        assert messages(doc(*idea)) == []
        (found,) = messages(doc(*GOOD, "verified: '2026-10-19'"))
        assert found.startswith("verified is not a frontmatter field")

    def test_a_template_keeps_its_placeholders(self):
        template = ("title: '📄 ADR TEMPLATE'", "description: 'The form for one decision.'",
                    "type: template", "status: '[Proposed | Accepted | Superseded | Deprecated]'",
                    "date: '[YYYY-MM-DD]'")
        assert messages(doc(*template)) == []

    def test_keywords_are_a_short_lowercase_list(self):
        assert messages(doc(*GOOD, "keywords: [layout, root files, ci-cd]")) == []
        assert "is a list" in messages(doc(*GOOD, "keywords: layout"))[0]
        assert "holds 9 terms" in messages(doc(*GOOD, "keywords: [a, b, c, d, e, f, g, h, i]"))[0]
        assert "not lowercase" in messages(doc(*GOOD, "keywords: [Layout]"))[0]
        assert "appears twice" in messages(doc(*GOOD, "keywords: [a, a]"))[0]
        assert "is empty" in messages(doc(*GOOD, "keywords: []"))[0]

    def test_each_problem_is_reported_on_its_line(self):
        ((line, _message),) = check.problems("x.md", doc(*GOOD, "status: active"))
        assert line == 5


class TestWhatIsExempt:
    def test_files_a_loader_or_github_reads_as_they_are(self):
        skills = {"skills/develop"}
        for path in (".github/pull_request_template.md", ".github/ISSUE_TEMPLATE/bug.md",
                     "skills/develop/SKILL.md", "skills/develop/references/notes.md",
                     ".claude/agents/reviewer.md", "x.agent.md", "a.instructions.md",
                     "tests/fixtures/sample/README.md"):
            assert check.exempt(path, skills), path
        for path in ("README.md", ".github/ISSUE_TEMPLATE/README.md", "docs/skills.md"):
            assert not check.exempt(path, skills), path

    def test_an_agent_definition_named_in_its_fence_is_its_loaders(self):
        assert check.loader_fence("---\nname: worker\ndescription: Does one change.\n---\n")
        assert not check.loader_fence("---\ntitle: 'A note'\n---\n")

    def test_an_agent_instruction_file_may_go_without(self):
        assert messages("# Notes for Claude\n", "CLAUDE.md") == []
        assert messages("<!-- markdownlint-disable MD041 -->\n# Agents\n", "AGENTS.md") == []
        assert messages(doc(*GOOD, "tags: [a]"), "AGENTS.md")


def run_in(repo, files: dict[str, str], run_shell, mode: str | None = None, untracked: dict | None = None):
    for rel, text in files.items():
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    for rel, text in (untracked or {}).items():
        (repo / rel).write_text(text, encoding="utf-8")
    flag = f" --mode {mode}" if mode else ""
    return run_shell(f'exec python3 "{ROOT}/.github/scripts/check-frontmatter.py"{flag}', cwd=repo)


class TestTheGate:
    def test_a_repository_that_follows_the_standard_passes(self, git_repo, run_shell):
        result = run_in(git_repo, {"README.md": doc(*GOOD)}, run_shell)
        assert result.returncode == 0, result.output
        assert "all 1 document(s)" in result.output

    def test_enforce_fails_with_an_annotation(self, git_repo, run_shell):
        result = run_in(git_repo, {"docs/Guide.md": "# Guide\n"}, run_shell)
        assert result.returncode == 1, result.output
        assert "::error file=docs/Guide.md,line=1,title=Frontmatter::no frontmatter" in result.output
        assert "Frontmatter Check Failed" in result.summary

    def test_warn_reports_and_passes(self, git_repo, run_shell):
        result = run_in(git_repo, {"docs/Guide.md": "# Guide\n"}, run_shell, mode="warn")
        assert result.returncode == 0, result.output
        assert "::warning file=docs/Guide.md,line=1,title=Frontmatter::" in result.output

    def test_generated_files_and_untracked_files_are_not_read(self, git_repo, run_shell):
        files = {".gitattributes": "drawn/** linguist-generated=true\n",
                 "drawn/Page.md": "# Drawn by a generator\n",
                 "README.md": doc(*GOOD)}
        result = run_in(git_repo, files, run_shell, untracked={"scratch.md": "# Not tracked\n"})
        assert result.returncode == 0, result.output

    def test_vendored_files_are_not_read(self, git_repo, run_shell):
        files = {".gitattributes": "vendor/** linguist-vendored=true\n",
                 "vendor/lib/README.md": "# Somebody else's readme\n",
                 "README.md": doc(*GOOD)}
        result = run_in(git_repo, files, run_shell)
        assert result.returncode == 0, result.output
        assert "vendor/lib/README.md" not in result.output

    def test_a_file_git_keeps_as_data_is_not_read(self, git_repo, run_shell):
        # A vault keeps a file waiting at its Inbox byte for byte, exactly as it arrived, until it is
        # sorted, and gives the Inbox's own README.md its default back: that one is read again.
        files = {".gitattributes": "inbox/** -text\ninbox/README.md text=auto\nsamples/*.md binary\n",
                 "inbox/call notes.md": "# Notes from the call\n",
                 "samples/raw.md": "# A sample kept as it is\n",
                 "inbox/README.md": doc(*GOOD),
                 "README.md": doc(*GOOD)}
        result = run_in(git_repo, files, run_shell)
        assert result.returncode == 0, result.output
        assert "all 2 document(s)" in result.output

        result = run_in(git_repo, {"inbox/README.md": "# Inbox\n"}, run_shell)
        assert result.returncode == 1, result.output
        assert "file=inbox/README.md" in result.output
        assert "call notes" not in result.output


sync = load_script(".github/scripts/template-sync.py")
LIST = "# What the template keeps current here.\n/docs/guide.md\n#/docs/off.md\n\n# --- Your rules ---\n"
BROKEN = "# No frontmatter\n"


def lock(*paths: str, deleted: tuple[str, ...] = ()) -> str:
    """A lock as a sync writes it, recording `paths` and marking `deleted` as the owner's deletions."""
    files = {path: sync.FileState("a" * 40, "100644", path in deleted) for path in paths}
    return sync.dump_lock(sync.Lock("tannergolden/path", "v1.0.0", "b" * 40, None, files, {}))


class TestTheSyncedMode:
    """`synced` holds what Template Sync keeps current here to enforce, and warns on the rest.

    The template checks itself with `enforce`, so a document it keeps current
    arrives meeting the standard: a problem in one is an edit here that broke
    it. The owner's own documents adopt the standard at their own pace. What
    counts as kept current is the sync's own reading of the lock and the
    list, so these build both the way a sync writes them.
    """

    def test_a_kept_document_fails_and_every_other_is_reported(self, git_repo, run_shell):
        files = {".github/template-sync.lock": lock("docs/guide.md", "docs/off.md"),
                 ".github/template-sync": LIST,
                 "docs/guide.md": BROKEN, "docs/off.md": BROKEN, "README.md": BROKEN}
        result = run_in(git_repo, files, run_shell, mode="synced")
        assert result.returncode == 1, result.output
        assert "::error file=docs/guide.md,line=1,title=Frontmatter::no frontmatter" in result.output
        assert "::warning file=docs/off.md,line=1" in result.output, "switched off in the list"
        assert "::warning file=README.md,line=1" in result.output, "never in the lock"
        assert "keeps 1 of 3 document(s) current" in result.output
        assert "Frontmatter Check Failed" in result.summary
        assert "so their problems fail the check: `docs/guide.md`." in result.summary
        # A page of the owner's own at a path the template keeps: the way to make it theirs is named.
        advice = "put a `#` in front of its line in .github/template-sync"
        assert "Template Sync keeps docs/guide.md current here." in result.output and advice in result.output
        assert advice in result.summary

    def test_problems_only_in_the_owners_documents_pass(self, git_repo, run_shell):
        files = {".github/template-sync.lock": lock("docs/guide.md", "docs/off.md"),
                 ".github/template-sync": LIST,
                 "docs/guide.md": doc(*GOOD), "docs/off.md": BROKEN, "README.md": BROKEN}
        result = run_in(git_repo, files, run_shell, mode="synced")
        assert result.returncode == 0, result.output
        assert "::error" not in result.output and "in front of its line" not in result.output
        assert "::warning file=README.md,line=1" in result.output
        assert "Frontmatter Check Found Problems" in result.summary

    def test_a_site_generators_pages_are_left_in_their_format(self, git_repo, run_shell):
        hugo = "---\ntitle: About\n---\n\nText.\n"
        files = {".github/template-sync.lock": lock("docs/guide.md"),
                 ".github/template-sync": LIST,
                 "docs/guide.md": doc(*GOOD), "content/about.md": hugo,
                 "content/post.md": "+++\ntitle = 'Post'\n+++\n\nText.\n"}
        result = run_in(git_repo, files, run_shell, mode="synced")
        assert result.returncode == 0, result.output
        assert "content/" not in result.output.replace("2 page(s)", "")
        assert "2 page(s) of your own open with a --- or +++ fence" in result.output
        # Held, a fenced page still fails, as enforce fails it.
        held = {**files, ".github/template-sync.lock": lock("docs/guide.md", "content/about.md"),
                ".github/template-sync": LIST.replace("/docs/guide.md\n", "/docs/guide.md\n/content/about.md\n")}
        assert run_in(git_repo, held, run_shell, mode="synced").returncode == 1

    def test_without_a_lock_every_document_is_held_as_enforce_holds_it(self, git_repo, run_shell):
        """The template itself, or a repository that does not sync."""
        files = {".github/template-sync": LIST, "docs/guide.md": doc(*GOOD), "README.md": BROKEN}
        result = run_in(git_repo, files, run_shell, mode="synced")
        assert result.returncode == 1, result.output
        assert "::error file=README.md,line=1" in result.output
        assert "there is no .github/template-sync.lock" in result.output

    def test_a_lock_without_the_list_keeps_nothing_current(self, git_repo, run_shell):
        """A sync restores a missing list and syncs nothing else, so nothing here is the template's."""
        files = {".github/template-sync.lock": lock("docs/guide.md"), "docs/guide.md": BROKEN}
        result = run_in(git_repo, files, run_shell, mode="synced")
        assert result.returncode == 0, result.output
        assert "::warning file=docs/guide.md,line=1" in result.output

    def test_a_lock_the_sync_would_refuse_holds_every_document(self, git_repo, run_shell):
        """Read as "nothing syncs", it would warn on the documents it exists to enforce."""
        files = {".github/template-sync.lock": "{not json", ".github/template-sync": LIST,
                 "README.md": BROKEN}
        result = run_in(git_repo, files, run_shell, mode="synced")
        assert result.returncode == 1, result.output
        assert "::warning title=Frontmatter::.github/template-sync.lock could not be read" in result.output
        assert "::error file=README.md,line=1" in result.output

    def test_a_deleted_file_is_kept_current_only_when_its_own_line_asks(self, git_repo, run_shell):
        """As a sync reads it: a pattern still matching a file the owner deleted is not a request."""
        files = {".github/template-sync.lock": lock("docs/guide.md", deleted=("docs/guide.md",)),
                 ".github/template-sync": "/docs/**\n\n# --- Your rules ---\n",
                 "docs/guide.md": BROKEN}
        result = run_in(git_repo, files, run_shell, mode="synced")
        assert result.returncode == 0, result.output
        assert "::warning file=docs/guide.md,line=1" in result.output

        asked = {".github/template-sync": "/docs/**\n\n# --- Your rules ---\n/docs/guide.md\n"}
        result = run_in(git_repo, asked, run_shell, mode="synced")
        assert result.returncode == 1, result.output
        assert "::error file=docs/guide.md,line=1" in result.output

    def test_a_hidden_docs_folder_is_read_where_this_repository_keeps_it(self, git_repo, run_shell):
        """A vault moves the template's docs/ to .docs/, and the sync keeps it current there."""
        files = {".github/template-sync.lock": lock("docs/guide.md"), ".github/template-sync": LIST,
                 ".docs/guide.md": BROKEN}
        result = run_in(git_repo, files, run_shell, mode="synced")
        assert result.returncode == 1, result.output
        assert "::error file=.docs/guide.md,line=1" in result.output

    def test_a_generated_repository_as_init_leaves_it(self, sync_world, run_shell):
        """Generated and initialised by the template's own steps: the list keeps docs/guide.md
        current and leaves README.md to its owner, and neither carries frontmatter."""
        sync_world.generate()
        result = run_shell(f'exec python3 "{ROOT}/.github/scripts/check-frontmatter.py" --mode synced',
                           cwd=sync_world.repo)
        assert result.returncode == 1, result.output
        assert "::error file=docs/guide.md,line=1" in result.output
        assert "::warning file=README.md,line=1" in result.output

    def test_enforce_and_warn_ignore_the_lock(self, git_repo, run_shell):
        files = {".github/template-sync.lock": lock("docs/guide.md"), ".github/template-sync": LIST,
                 "docs/guide.md": doc(*GOOD), "README.md": BROKEN}
        assert run_in(git_repo, files, run_shell).returncode == 1
        assert run_in(git_repo, {}, run_shell, mode="warn").returncode == 0


class TestTheWiring:
    def test_ci_runs_the_action_with_the_input(self):
        text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        assert "uses: tannergolden/standards/.github/actions/check-frontmatter@v1" in text
        assert "mode: ${{ inputs.frontmatter }}" in text

    def test_the_input_reports_without_failing_by_default(self):
        from conftest import workflow_inputs

        assert workflow_inputs(".github/workflows/ci.yml")["frontmatter"]["default"] == "warn"

    def test_the_action_runs_the_script_and_lint_docs_runs_it_here(self):
        from conftest import load_yaml

        action = load_yaml(".github/actions/check-frontmatter/action.yml")
        assert "../../scripts/check-frontmatter.py" in action["runs"]["steps"][0]["run"]
        assert "python3 .github/scripts/check-frontmatter.py" in (ROOT / "Makefile").read_text(encoding="utf-8")

    def test_every_place_that_names_the_modes_names_synced(self):
        """The script accepts it, so the action, its forwarder and ci.yml's input must offer it."""
        from conftest import load_yaml, workflow_inputs

        for rel in (".github/actions/check-frontmatter/action.yml", "actions/check-frontmatter/action.yml"):
            assert "synced" in load_yaml(rel)["inputs"]["mode"]["description"], rel
        assert "synced" in workflow_inputs(".github/workflows/ci.yml")["frontmatter"]["description"]

    def test_the_script_refuses_a_mode_it_does_not_know(self, git_repo, run_shell):
        result = run_in(git_repo, {"README.md": doc(*GOOD)}, run_shell, mode="lenient")
        assert result.returncode == 2, result.output
        assert "invalid choice" in result.output


class TestTheSpecificationAgrees:
    def section(self) -> str:
        text = SPEC.read_text(encoding="utf-8")
        start = text.index("## 🗂️ Frontmatter Metadata")
        return text[start:text.index("\n## ", start + 1)]

    def test_every_type_has_its_row_and_no_other_does(self):
        rows = [line for line in self.section().splitlines() if line.startswith("| `")]
        listed = {line.split("`")[1] for line in rows}
        assert set(check.TYPES) <= listed
        assert listed - set(check.TYPES) == {"title", "description", "type", "keywords", "status"}

    def test_the_statuses_and_the_records_own_fields_are_named(self):
        section = self.section()
        for word in (*check.STATUSES, "date", "evidence", "verified", "focus", "decision"):
            assert f"`{word}`" in section, word
        for status in check.DECISION_STATUSES:
            assert f"`{status.capitalize()}`" in section, status
        assert f"Up to {['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'][check.MAX_KEYWORDS]}" in section
