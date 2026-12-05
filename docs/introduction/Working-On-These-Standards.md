<!--
title: '🧰 WORKING ON THESE STANDARDS'
description: 'How to change this repository itself: what a merge reaches, the tools, the one command that proves a change and what it runs, what must change together, running a script by hand, and what to do when a check fails. Read it before your first change here.'
type: guide
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🧰 WORKING ON THESE STANDARDS

<a name="top"></a>

**How to change the standards themselves, and prove the change before it ships.**

_Merged is not released._

</div>

---

## 💡 What A Merge Here Reaches

Nothing, until a release. Consumers pin `@v1`
([Consuming These Standards](../../README.md#-consuming-these-standards)), and every reusable
workflow here calls the composite actions at `@v1` too, so a merge to `Development` changes nothing
a consumer runs. A release moves `v1` onto the merged commit, and from then on every repository
pinned to it runs the change on its next workflow run, with no pull request of its own to catch it.
[Releasing These Standards](../distribution/Releasing-These-Standards.md) covers that step.

The proof therefore has to happen here, before the release, and one command is all of it:
`make check`. **No workflow runs on a push or a pull request here.** Every file in
[`.github/workflows/`](../../.github/workflows/README.md) is published for other repositories to
call, and none is a gate for this one, so a pull request shows no checks: run `make check` before
you push. **🏷️ Cut Release** runs the same command, with the same tools, in a job that cannot
write, and tags nothing from a commit that fails it
([What The Run Refuses](../distribution/Releasing-These-Standards.md#%EF%B8%8F-what-the-run-refuses)).
How each layer resolves is in [Automation Architecture](../technical/internals/Automation-Architecture.md).

---

## ⚙️ Tools

The [development container](../../.devcontainer/README.md) is the environment image,
`ghcr.io/tannergolden/environment:1`, which holds every tool the checks use, at the versions 🏷️ Cut
Release installs through the environment's toolchain action, and adds jq for the suite:

| Tool                           | Needed by                                                               |
| :----------------------------- | :---------------------------------------------------------------------- |
| ruff, pytest                   | `make lint`, `make test`                                                |
| PyYAML                         | The suite: `tests/conftest.py` imports it                               |
| jq                             | The suite: its fake `gh` applies `--jq` with the real `jq`              |
| Prettier                       | `make lint-format`                                                      |
| actionlint, shellcheck, zizmor | `make lint-workflows`: actionlint runs shellcheck on every `run:` block |
| typos, lychee, gitleaks        | The suite: three files run the real tool where it is installed, or skip |

Outside the container, on Linux, install the same tools with the environment's own installer,
`toolchain/install.sh --user`, from a checkout of
[`tannergolden/environment`](https://github.com/tannergolden/environment), and jq from your system.
The installer is built for Linux only, so on a Mac, work in the container. `make setup` checks that
ruff, pytest, Prettier, actionlint and zizmor are on `PATH`.

> [!IMPORTANT]
> **No workflow here pins a tool the toolchain holds.** Those versions are the environment's: move
> one in `tannergolden/environment`, and once a release moves its `v1`, 🏷️ Cut Release and every
> consumer's checks run it the next time each runs, and this container once it pulls `:1` again.
> The action and the image both come from the environment's releases, `v1.0.0` the first.

---

## 🚀 Every Check, One Command

`make check` runs the five targets below, in this order, and stops at the first that fails.
`make help` lists every target.

| Target                | Checks                                                                                                                                                                             | When it fails                                                  |
| :-------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------- |
| `make lint`           | ruff over every script and test, with the rules in `.ruff.toml`                                                                                                                    | `make lint-fix` repairs what ruff can                          |
| `make lint-docs`      | Every machined index and label table against the tree, every document's frontmatter, the six copies of the commit type list, and the root configs against the golden path template | `make docs-index` redraws the indexes and tables               |
| `make lint-format`    | Prettier over the Markdown, YAML, JSON and JavaScript, with the config this repository publishes                                                                                   | The command in [When A Check Fails](#-when-a-check-fails)      |
| `make lint-workflows` | actionlint, then zizmor at its pedantic persona, over the workflows, the actions and the forwarders                                                                                | Fix the finding, or accept it with its reason                  |
| `make test`           | The suite: the scripts, the shell inside the workflows and actions, the documents' promises, and that every script, `action.yml`, YAML and JSON file here is well-formed           | [The Test Suite](../technical/internals/Test-Suite.md) has how |

```bash
make check
```

`make lint-docs` reads three of the golden path template's files over HTTPS, so it needs the
network. zizmor does not: the target runs it offline. `make lint-workflows ZIZMOR_FLAGS=` adds the
audits that check each pinned action against its own repository, which need `GH_TOKEN` to hold a
token that can read those repositories, and 🏷️ Cut Release runs it that way.

Two things `make check` does not do. It does not scan the code for security findings: no workflow
here runs CodeQL on this repository, so that is CodeQL's default setup, in the repository's
settings, or nothing. And it loads no action as a runner would: the suite runs the shell inside the
actions and checks each `action.yml` is whole, and the first job to load a changed action is a
consumer's, after the release.

---

## 🌿 What Changes Together

Most changes here have a second half somewhere else. Where a test holds it, the test fails until both
halves land; the rest is held by review.

| When you                                                                           | Also change                                                                                                                                                                                                                                      | Held by                                                                                           |
| :--------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------ |
| Add a reusable workflow                                                            | Its row in [`.github/workflows/README.md`](../../.github/workflows/README.md), the count in the root README's table, and the stub that calls it in its header comment, as the others carry theirs                                                | `tests/documentation-inventories.py`; the count, by review                                        |
| Give a header stub a schedule                                                      | Minute `00`, an hour no other header example takes, and a row in [Automation Schedules](../distribution/automation/Automation-Schedules.md)                                                                                                      | `tests/schedule-documentation.py`; the row, by review                                             |
| Add a composite action                                                             | `.github/actions/<name>/action.yml` with a `README.md` like its siblings', its row in the table of [`.github/actions/README.md`](../../.github/actions/README.md), and the root README's count. No forwarder: it never had an old address        | `tests/published-files-are-well-formed.py`; the folder logs by `make lint-docs`                   |
| Change an action's inputs or outputs                                               | Its forwarder, `actions/<name>/action.yml`, which declares the same ones and passes each on ([ADR-0001](../adrs/ADR-0001-Actions-And-Scripts-Live-In-Github.md))                                                                                 | Review only                                                                                       |
| Add a script                                                                       | A kebab-case name, the standard library only, and a docstring or leading comment whose first line says what it does: that line is its row in [`.github/scripts/README.md`](../../.github/scripts/README.md). Its tests in `tests/`               | `make lint-docs` for its row; `tests/documented-commands-exist.py` for any `make` target it names |
| Add a file to `data/`                                                              | Its name in [`data/README.md`](../../data/README.md)                                                                                                                                                                                             | `tests/documentation-inventories.py`                                                              |
| Add a repository setting                                                           | Its reason in its group's block (`_why`, `_why_actions`, `_why_security` or `_why_releases`), or the key in `_excluded` with the reason it is left out; a new group is also named in [Repository Settings](../operations/Repository-Settings.md) | `tests/apply-settings-groups.py`                                                                  |
| Rename or restyle a label                                                          | `renamed_from:` on a rename, then `make docs-index` to redraw [Repository Labels](../references/Repository-Labels.md)                                                                                                                            | `make lint-docs`                                                                                  |
| Change the commit type list                                                        | All six copies `check-type-parity.py` names                                                                                                                                                                                                      | `make check-types`, inside `make lint-docs`                                                       |
| Add, move or retitle a document                                                    | Its hidden frontmatter, the folder logs (`make docs-index`), and its row in the hand-curated [Standards Index](../README.md) when it sits under `docs/`                                                                                          | `make lint-docs`; the index row, by review                                                        |
| Rename a required check, remove an input, or change a default so behaviour changes | Nothing in this major: it is breaking, and waits for the next one ([Choosing The Version](../distribution/Releasing-These-Standards.md#-choosing-the-version))                                                                                   | Review only                                                                                       |

---

## 🔧 Running A Script By Hand

The scripts that act on a repository through the API run from a clone, with `gh auth login` done or a
token in the environment. Each names what it reads at the top of the file. **They do not share a
dry-run default**, so check this table before the first run:

| Script                   | Acts on                                                         | With `DRY_RUN` unset | To flip it              |
| :----------------------- | :-------------------------------------------------------------- | :------------------- | :---------------------- |
| `apply-rulesets.sh`      | `TARGET_REPO`, else the repository `gh` points at               | Plans only           | `DRY_RUN=false` applies |
| `apply-settings.py`      | `TARGET_REPO`, else the repository `gh` points at               | Plans only           | `DRY_RUN=false` applies |
| `sync-labels.sh`         | `GITHUB_REPOSITORY`, with `GH_TOKEN` and `LABELS_FILE` required | **Writes**           | `DRY_RUN=true` plans    |
| `prune-deployments.py`   | `GITHUB_REPOSITORY`, with `GITHUB_TOKEN` required               | **Deletes**          | `DRY_RUN=1` plans       |
| `prune-workflow-runs.py` | `GITHUB_REPOSITORY`, with `GITHUB_TOKEN` required               | **Deletes**          | `DRY_RUN=1` plans       |

```bash
bash .github/scripts/apply-rulesets.sh
TARGET_REPO=owner/name DRY_RUN=false bash .github/scripts/apply-rulesets.sh
GITHUB_REPOSITORY=owner/name GITHUB_TOKEN="$(gh auth token)" DRY_RUN=1 python3 .github/scripts/prune-deployments.py
```

Hand a token over on the command line, as the last line does, rather than writing it into a file in
the clone.

---

## 🧯 When A Check Fails

| Failure                                  | Usual cause                                                                 | Fix                                                                                                                                                                     |
| :--------------------------------------- | :-------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `make lint-docs`: an index is stale      | A document or file added, moved or retitled without a redraw                | `make docs-index`, then commit what it changed                                                                                                                          |
| `make lint-docs`: frontmatter            | A document without the hidden frontmatter, or with a field it may not carry | The annotation names the file, the line and the problem: [Frontmatter Metadata](../technical/interface/Document-Styling-&-Formatting.md#%EF%B8%8F-frontmatter-metadata) |
| `make lint-docs`: the type list          | One copy of the commit types changed alone                                  | `make check-types` names the copy that differs                                                                                                                          |
| `make lint-docs`: a shared config        | A root config changed here or in the golden path template alone             | `make check-config` names the pair; change the template's first                                                                                                         |
| `make lint-format`                       | A file Prettier would rewrite                                               | `prettier --config config/prettierrc.json --ignore-path config/prettierignore --write <file>`                                                                           |
| `make lint`                              | A lint finding in a script or a test                                        | `make lint-fix`, then fix what is left by hand                                                                                                                          |
| `make lint-workflows`: actionlint        | A workflow GitHub would refuse, or a shellcheck finding in a `run:` block   | The message names the file, the line and the rule                                                                                                                       |
| `make lint-workflows`: zizmor            | A security finding in a workflow or an action                               | Fix it. One that does not apply is accepted with its reason beside it: in `config/zizmor.yml`, keyed by file name, or inline as `# zizmor: ignore[<audit>]`             |
| `make test`: a file does not parse       | A comment or a trailing comma in a JSON file, or a script with a typo       | Every JSON file here is strict JSON; `tests/published-files-are-well-formed.py` names the file                                                                          |
| `make test`: a path an action names      | An action names a path under `$GITHUB_ACTION_PATH` that is not there        | The same file names the action and the path                                                                                                                             |
| `make test`: anything else               | A behaviour, or a document a test reads, changed                            | Run the one file, `python3 -m pytest tests/<file>.py`; its docstring says what it protects. [The Test Suite](../technical/internals/Test-Suite.md) has the rest         |
| 🏷️ Cut Release: 🧪 Prove These Standards | Any of the above, on the commit being released                              | Nothing was tagged. Fix it in a pull request, merge, and dispatch again                                                                                                 |

---

## 🔗 See Also

- [Releasing These Standards](../distribution/Releasing-These-Standards.md), for the step after the merge.
- [Automation Architecture](../technical/internals/Automation-Architecture.md), for how a workflow, an
  action and a script fit and the shape each keeps.
- [The Test Suite](../technical/internals/Test-Suite.md), for writing a test.
- [Conventional Commits](../distribution/Conventional-Commits.md), for the commit messages the gates
  here check.

---

<div align="center">

**Prove it here, because nothing downstream will.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
