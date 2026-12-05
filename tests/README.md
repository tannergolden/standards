<!--
title: '🧪 TESTS'
description: 'The pytest suite over the scripts, the workflows'' shell and the actions, run by make test and 🚦 Self Checks.'
type: index
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧪 TESTS

<a name="top"></a>

**The suite over everything that ships.**

_Every script, every shell block._

</div>

---

## 💡 What This Folder Is For

`python3 -m pytest` runs every file here (see [`pytest.ini`](../pytest.ini)): the scripts in [`.github/scripts/`](../.github/scripts/README.md), the shell inside the workflows and the actions, and the contracts the documents promise. [`conftest.py`](conftest.py) holds the shared fixtures, and [The Test Suite](../docs/technical/internals/Test-Suite.md) says how a test reads and runs a shipped step, what each fixture does, and what every file here keeps.

---

## 📝 File Log

<!-- AUTO-INDEX:BEGIN dir=. style=log -->

| Entry                                                                              | Purpose                                                                                           |
| :--------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------ |
| [`accepted-risk-rationale.py`](accepted-risk-rationale.py)                         | An accepted security finding is only accepted while its reason is true.                           |
| [`api-version-expiry.py`](api-version-expiry.py)                                   | Every script asks GitHub for one REST API version, and this fails before GitHub stops serving it. |
| [`apply-settings-groups.py`](apply-settings-groups.py)                             | Every setting is compared before it is written, and a skip says why.                              |
| [`apply-settings-validation.py`](apply-settings-validation.py)                     | A settings file that yields nothing, or names what it cannot, must fail.                          |
| [`apply-standards-dry-run.py`](apply-standards-dry-run.py)                         | A dry run must be visible in every job that performs one.                                         |
| [`auto-format-isolation.py`](auto-format-isolation.py)                             | The code that formats never runs where a secret can be read.                                      |
| [`auto-format-own-config.py`](auto-format-own-config.py)                           | Auto-format formats with the repository's own Prettier configuration when it has one.             |
| [`auto-format-preconditions.py`](auto-format-preconditions.py)                     | Auto-format must skip when it cannot run, not fail.                                               |
| [`automerge-requires-a-check.py`](automerge-requires-a-check.py)                   | Auto-merge is queued only once the base branch requires a check.                                  |
| [`branch-name-promotions.py`](branch-name-promotions.py)                           | A promotion is not a misnamed branch, and a fork's branch is not ours to name.                    |
| [`ci-env.py`](ci-env.py)                                                           | CI_ENV reaches the project's own commands, masked, and nothing else.                              |
| [`ci-failure-alert-scope.py`](ci-failure-alert-scope.py)                           | The escalator must only escalate runs from the repository it guards.                              |
| [`ci-failure-conclusions.py`](ci-failure-conclusions.py)                           | The escalator must react to every conclusion that means "broken".                                 |
| [`ci-failure-issues-off.py`](ci-failure-issues-off.py)                             | The escalator must work in a repository with issues turned off.                                   |
| [`ci-runners.py`](ci-runners.py)                                                   | Lint, Test & Build runs where the project builds, and checks out what it needs.                   |
| [`ci-stage-resolution.py`](ci-stage-resolution.py)                                 | The primary required check must never report green having run nothing.                            |
| [`cliff-config.py`](cliff-config.py)                                               | The changelog config must use keys git-cliff actually reads.                                      |
| [`codeql-languages.py`](codeql-languages.py)                                       | CodeQL analyzes the languages a repository has, the way each one can be analyzed.                 |
| [`commit-identity.py`](commit-identity.py)                                         | Who a commit is by: never an AI, and signed off by its author.                                    |
| [`commit-rule-parity.py`](commit-rule-parity.py)                                   | The local commitlint config must reject what the CI gate rejects.                                 |
| [`commit-type-parity.py`](commit-type-parity.py)                                   | The Conventional Commit type list is encoded five times, not three.                               |
| [`config-parity.py`](config-parity.py)                                             | The root editor and markdownlint configs match the golden path template's.                        |
| [`conftest.py`](conftest.py)                                                       | Shared fixtures for the standards test suite.                                                     |
| [`container-tagging.py`](container-tagging.py)                                     | `latest` must never follow a prerelease, whatever fired the run.                                  |
| [`crate-in-a-workspace.py`](crate-in-a-workspace.py)                               | The crates.io job reads the crate it was pointed at, not the workspace's first.                   |
| [`dco-truncation.py`](dco-truncation.py)                                           | A required gate must not pass because it only saw part of the evidence.                           |
| [`dependabot-major-updates.py`](dependabot-major-updates.py)                       | A major update in any commit of a Dependabot pull request holds all of it.                        |
| [`doc-index-gate.py`](doc-index-gate.py)                                           | A check that inspected zero files must not report success.                                        |
| [`documentation-inventories.py`](documentation-inventories.py)                     | An inventory that claims to be complete must be complete.                                         |
| [`documented-commands-exist.py`](documented-commands-exist.py)                     | Every `make` command a script here tells someone to run must exist.                               |
| [`documents-stay.py`](documents-stay.py)                                           | Cut Release must refuse to drop a document the last release published.                            |
| [`draft-prune-scope.py`](draft-prune-scope.py)                                     | The draft prune must only delete drafts this workflow created.                                    |
| [`footer-licence-link.py`](footer-licence-link.py)                                 | Every footer links to the licence file and names no licence.                                      |
| [`forwarder-parity.py`](forwarder-parity.py)                                       | Every forwarder at an old address offers exactly what the action it forwards to does.             |
| [`frontmatter-check.py`](frontmatter-check.py)                                     | Every document says what it is before it is opened.                                               |
| [`generated-docs-are-formatter-stable.py`](generated-docs-are-formatter-stable.py) | A generator and the formatter must not fight over the same file.                                  |
| [`generators-are-gated.py`](generators-are-gated.py)                               | The generated documents must be checked by something that runs.                                   |
| [`harness.py`](harness.py)                                                         | Tests for the test harness itself.                                                                |
| [`init-template-concurrency.py`](init-template-concurrency.py)                     | A workflow that force-pushes a rewritten tree must not race itself.                               |
| [`init-template-readme.py`](init-template-readme.py)                               | A generated repository's README describes the new project, not the template it came from.         |
| [`init-template-removal.py`](init-template-removal.py)                             | What only the template needs never reaches a generated repository, bar a workflow.                |
| [`init-template-sentinel.py`](init-template-sentinel.py)                           | Initialisation looks for its sentinel before it fetches any history.                              |
| [`init-template-shape.py`](init-template-shape.py)                                 | The initial commit describes the template a repository came from, read from its tree.             |
| [`init-template-substitution.py`](init-template-substitution.py)                   | The identity substitutions, which shipped without a gate.                                         |
| [`init-template-visibility.py`](init-template-visibility.py)                       | A public repository never keeps the issue form that would publish a vulnerability.                |
| [`issue-ops-authorization.py`](issue-ops-authorization.py)                         | Slash commands need a relationship to the repository, not just a slash.                           |
| [`java-selection.py`](java-selection.py)                                           | A non-integer java-version must fall back, not crash the step.                                    |
| [`label-registry-parsing.py`](label-registry-parsing.py)                           | The label registry is YAML, so both quoting styles must parse.                                    |
| [`label-validation-is-single.py`](label-validation-is-single.py)                   | One validator for the label taxonomy, not two that disagree.                                      |
| [`link-check-summary.py`](link-check-summary.py)                                   | The link-check summary step must read the file lychee writes.                                     |
| [`machined-blocks.py`](machined-blocks.py)                                         | A block marked with its own hash must still match it.                                             |
| [`machined-folder-logs.py`](machined-folder-logs.py)                               | A folder log is generated from the folder, or it is a list that drifts.                           |
| [`make-setup-probe.py`](make-setup-probe.py)                                       | `make setup` is optional everywhere, so nowhere may assume it exists.                             |
| [`make-target-probes.py`](make-target-probes.py)                                   | Every `make` target probe finds a target that is there, under the shell Actions runs it with.     |
| [`merge-queue.py`](merge-queue.py)                                                 | Every required check passes on a merge group, where there is no pull request.                     |
| [`node-package-managers.py`](node-package-managers.py)                             | The package manager package.json names is the one that runs, with its cache.                      |
| [`node-version-file.py`](node-version-file.py)                                     | A `.nvmrc` can name CI's Node.js version.                                                         |
| [`npm-publish-probe.py`](npm-publish-probe.py)                                     | The already-published probe must read the registry as the publisher.                              |
| [`npm-workspace-ranges.py`](npm-workspace-ranges.py)                               | A package with a `workspace:` range is refused before anything is published.                      |
| [`open-pr-own-branch.py`](open-pr-own-branch.py)                                   | Open-pr.sh adopts only a pull request from this repository's own branch.                          |
| [`private-pull-request-scan.py`](private-pull-request-scan.py)                     | Every event is scanned by the toolchain's gitleaks, without the pull request API.                 |
| [`prune-deployment-scope.py`](prune-deployment-scope.py)                           | An empty environment name must not widen a destructive prune.                                     |
| [`prune-run-defaults.py`](prune-run-defaults.py)                                   | Two wrappers around one destructive action must not disagree on safety.                           |
| [`publish-checkout-inputs.py`](publish-checkout-inputs.py)                         | The publishing workflows fetch what CI fetches: Git LFS objects and submodules.                   |
| [`pypi-tooling-hashes.py`](pypi-tooling-hashes.py)                                 | The PyPI job installs its default tooling by hash, for every Python it may run.                   |
| [`pypi-version-check.py`](pypi-version-check.py)                                   | The PyPI job says when nothing new will reach the index.                                          |
| [`README.md`](README.md)                                                           | This file.                                                                                        |
| [`release-assets.py`](release-assets.py)                                           | A release carries the licence its assets were released under.                                     |
| [`release-callable.py`](release-callable.py)                                       | Cut Release is callable, and a call gets the same guards a dispatch does.                         |
| [`release-guard.py`](release-guard.py)                                             | Cut Release must refuse a commit that is not on the release line.                                 |
| [`release-notes-errors.py`](release-notes-errors.py)                               | A hand-written error message must be reachable.                                                   |
| [`release-pruning.py`](release-pruning.py)                                         | Deleting a published release is a decision a person makes.                                        |
| [`release-tag-contract.py`](release-tag-contract.py)                               | A version tag is kept for good, a major moves by release alone, and four files must agree.        |
| [`required-checks.py`](required-checks.py)                                         | Every required check comes from GitHub Actions, and nothing behind one can forge it.              |
| [`ruleset-preflight.py`](ruleset-preflight.py)                                     | An unreadable workflow directory is a token problem, and must say so.                             |
| [`schedule-documentation.py`](schedule-documentation.py)                           | The schedule page states two rules the repository itself breaks.                                  |
| [`script-error-messages.py`](script-error-messages.py)                             | A script must name the problem, not print a Python traceback.                                     |
| [`script-requirements.py`](script-requirements.py)                                 | The template's own scripts get their requirements before CI runs them.                            |
| [`small-correctness.py`](small-correctness.py)                                     | Three narrow defects, each one an unknown being read as a benign answer.                          |
| [`spelling-check.py`](spelling-check.py)                                           | The spelling check annotates each typo on its line, then fails on any.                            |
| [`stub-delivery-docs.py`](stub-delivery-docs.py)                                   | Only one mechanism installs trigger stubs, and the docs must name it.                             |
| [`template-identity-rewrite.py`](template-identity-rewrite.py)                     | Dotfiles are not suffixes, so three entries could never match.                                    |
| [`template-sync-decisions.py`](template-sync-decisions.py)                         | Every decision the planner can make, for every situation it can be in.                            |
| [`template-sync-edges.py`](template-sync-edges.py)                                 | The edges review and real use of template sync found, each pinned where it was found.             |
| [`template-sync-list.py`](template-sync-list.py)                                   | The list an owner edits, and git's matcher reading it.                                            |
| [`template-sync-lock.py`](template-sync-lock.py)                                   | The lock is read strictly, and written the same way every time.                                   |
| [`template-sync-mapping.py`](template-sync-mapping.py)                             | Template sync through a mapping, for a repository DEFINED as a delta of its template.             |
| [`template-sync-names-are-data.py`](template-sync-names-are-data.py)               | A file name is data: it never becomes a workflow command, and never breaks out of its code span.  |
| [`template-sync-properties.py`](template-sync-properties.py)                       | Template sync under random histories, and the broken designs it rejects.                          |
| [`template-sync-redraw-isolation.py`](template-sync-redraw-isolation.py)           | A template's redraw command never runs where a secret can be read.                                |
| [`template-sync-run.py`](template-sync-run.py)                                     | Template sync, end to end, on real repositories.                                                  |
| [`template-sync-workflow.py`](template-sync-workflow.py)                           | The workflow, the action and init: the shell around the engine, as shipped.                       |
| [`toolchain-from-the-environment.py`](toolchain-from-the-environment.py)           | Every checker comes from the environment's toolchain, at the version it pins.                     |
| [`trusted-publishing.py`](trusted-publishing.py)                                   | Npm and crates.io publish without a stored token, and say why when they cannot.                   |
| [`unreadable-pull-requests.py`](unreadable-pull-requests.py)                       | A pull request list the API refuses must not fail the run that asks for it.                       |

<!-- AUTO-INDEX:END -->

---

<div align="center">

**Tested here, before a consumer finds it.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
