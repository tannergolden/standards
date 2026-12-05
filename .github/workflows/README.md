<!--
title: '⚙️ REUSABLE WORKFLOWS'
description: 'Every callable workflow, the stub that calls it, and what any repository needs to adopt them.'
type: index
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# ⚙️ REUSABLE WORKFLOWS

<a name="top"></a>

**Every workflow published here, and the stub that calls it.**

_Your repository holds triggers. The logic lives here._

</div>

---

## 🚀 Adopting These In Any Repository

Nothing here assumes your language, your branch names, or your account. Five things are worth
knowing before the first stub.

**1. Pin a tag.** `@v1` moves with each release in the v1 line and is the normal choice. A version
pin such as `@v1.9.0` lasts for good, since no version tag is ever moved or deleted, and is the one to
roll back to. Never pin `@Development`.

**2. Three job ids are fixed.** A called workflow reports its checks as `<your job id> / <job name>`,
so branch protection depends on the id you write in your stub. If you apply the published rulesets,
use `ci`, `secrets`, and `pr`, and trigger each of those stubs on `merge_group` as well, or a merge
queue never gets their result. Full explanation in [`data/README.md`](../../data/README.md).

**3. Tell CI how to build.** `ci.yml` runs your command, or a Makefile target of the same name, or
nothing. If nothing resolves it **fails on purpose**, because a check that checked nothing still
reports green to branch protection.

```yaml
jobs:
  ci:
    uses: tannergolden/standards/.github/workflows/ci.yml@v1
    with:
      lint-command: 'golangci-lint run'
      test-command: 'go test ./...'
      build-command: 'go build ./...'
```

**4. Secrets are opt-in.** Workflows that take secrets declare them optional; add `secrets: inherit`
where a workflow lists any. Without them the workflow degrades and says so rather than failing. The
five that once needed a personal access token prefer a GitHub App: pass `app-id: ${{ vars.BOT_APP_ID }}`
under `with:`, since an input is never inherited, and the `BOT_APP_PRIVATE_KEY` secret; see
[🔐 Security & Secrets → The Automation App](../../docs/operations/Security-&-Secrets.md#-the-automation-app).

**5. A trigger file must live in your repository.** GitHub will not run a `workflow_call` definition
that lives somewhere else. Generating from a template installs every stub for you; adding one by
hand is a copy-paste of the `uses:` block. **🎯 Apply Standards** does not write them - it applies
labels, settings and rulesets through the API and never touches your tree. See
[Getting Them Running](#-getting-them-running).

---

## 📦 The Workflows

### Gates

| Workflow             | Job name                  | Notes                                                                                                                          |
| :------------------- | :------------------------ | :----------------------------------------------------------------------------------------------------------------------------- |
| `ci.yml`             | `🧪 Lint, Test & Build`   | Required check, frontmatter included, on any runner. Registry tokens through `CI_ENV`. Also spelling, links, dependency review |
| `gitleaks.yml`       | `🔍 Scan for Secrets`     | Required check. Full history; skipped, which passes, in a merge queue                                                          |
| `semantic-pr.yml`    | `✍️ DCO Sign-Off`         | Required check, plus title, branch-name and per-commit message validation                                                      |
| `lint-workflows.yml` | `🧰 Actionlint + zizmor`  | Workflows are code with credentials attached                                                                                   |
| `codeql.yml`         | `🔍 Analyze (<language>)` | Languages detected, or named in `languages`. Public repositories                                                               |

### Operations

| Workflow                   | Does                                                                                                                                                    |
| :------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `governance.yml`           | Welcomes newcomers, labels pull requests, ages out and locks threads, syncs labels                                                                      |
| `auto-format.yml`          | Repairs formatting drift as a pull request. Any formatter                                                                                               |
| `auto-index.yml`           | Regenerates every machined index, folder logs included, as a pull request                                                                               |
| `issue-ops.yml`            | `/assign`, `/unassign`, `/label` slash commands                                                                                                         |
| `ci-failure-alert.yml`     | Opens an issue when a watched workflow fails, closes it on recovery                                                                                     |
| `dependabot-automerge.yml` | Approves and queues patch and minor updates. Majors need a human                                                                                        |
| `apply-standards.yml`      | Writes the label taxonomy and, opt-in, every repository setting with a standard value and the rulesets; a dry run with `fail-on-drift` is a drift check |
| `init-template.yml`        | Claims a generated repository for its new owner, once, then goes inert                                                                                  |
| `standards-version.yml`    | Opens one issue when a newer major exists. Never edits a pin                                                                                            |
| `template-sync.yml`        | Brings a generated repository up to date with its template as one pull request, only when its owner runs it; checks the list in a template              |

### Pruning and release

| Workflow              | Does                                                                                                                                                                                    |
| :-------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `prune.yml`           | Scheduled sweep: superseded deployments and old workflow runs                                                                                                                           |
| `prune-drafts.yml`    | Deletes every draft release. Dispatch only, deliberately separate                                                                                                                       |
| `prune-releases.yml`  | ⚠️ Deletes PUBLISHED releases a newer one supersedes, from a dispatch-only stub. `dry-run` defaults true; `delete-tags` sweeps superseded version tags, where no tag ruleset refuses it |
| `prune-runs.yml`      | Deletes old workflow runs, with a day window and a recent-commit window                                                                                                                 |
| `release-notes.yml`   | Maintains one evolving draft release per branch                                                                                                                                         |
| `release-publish.yml` | Builds, packages, attests, and publishes. Attaches an SBOM and the licence                                                                                                              |
| `release.yml`         | ⚠️ Cuts `vX.Y.Z`, force-moves the `vX` every consumer pins, and prunes every older release page, unless the caller keeps them. Keeps every tag. Refuses an unmerged commit              |
| `publish-package.yml` | Publishes to npm, PyPI, crates.io, or any OCI registry. Each opt-in. Containers go multi-arch natively                                                                                  |
| `preview-deploy.yml`  | Builds and deploys to a preview environment                                                                                                                                             |

> [!IMPORTANT]
> **`release-publish.yml` and `publish-package.yml` do different jobs.** The first cuts a
> GitHub Release with a tarball attached, which is the whole deliverable for a project consumed by
> tag. The second pushes to the registry people actually install from. A library needs both; a
> repository whose deliverable is a tag needs only the first.

> [!IMPORTANT]
> **`release.yml` is for a repository that other repositories pin by tag**: an action, a reusable
> workflow, a kit. `release-publish.yml` computes an information-rich tag and never writes a moving
> major, so it cannot produce the `@v1` a stub resolves. This one does: the `vX.Y.Z` just cut, the
> `vX` force-moved onto it, the release page, and every superseded release page pruned, in one run,
> with every tag kept. A stub whose own consumers read a release page at a full version passes
> `keep-versions: true`, and every page it publishes stays. It refuses
> a commit that is not on the default branch and a version that does not move forward, then proves
> the candidate with the files and the check the stub names:
>
> ```yaml
> # .github/workflows/cut-release.yml
> name: '🏷️ Cut Release'
> on:
>   workflow_dispatch:
>     inputs:
>       version:
>         description: 'Version to publish, as vX.Y.Z'
>         required: true
>         type: string
>       move-major:
>         description: 'Also move the major tag (vX) to this release'
>         type: boolean
>         default: true
> permissions: {}
> jobs:
>   release:
>     permissions:
>       contents: write # create tags, publish the release, prune superseded pages
>     uses: tannergolden/standards/.github/workflows/release.yml@v1
>     with:
>       version: ${{ inputs.version }}
>       move-major: ${{ inputs.move-major }}
>       required-files: 'action.yml src/kit.py'
>       check-command: 'make check'
> ```
>
> Where `.github/scripts/requirements.txt` exists, Python is set up and the file is installed,
> hashes required, before the check runs, so a check that runs the repository's own scripts has
> what they import. The file is called `cut-release.yml` in the calling repository because
> `release.yml` there is already the stub for the notes, publish, package and prune chain.

---

## 🌿 Getting Them Running

The shared workflows cannot fire on their own. **GitHub only runs a workflow that lives in the
repository being pushed to**, so a small trigger file has to exist in yours. That file is the one
thing ever copied; everything behind the `uses:` stays here.

### The fast way

Generate your repository from the golden path template,
[tannergolden/path](https://github.com/tannergolden/path), and every trigger workflow arrives
installed and grouped: eighteen files covering the checks, governance, the release chain,
maintenance, the standards lifecycle, the machined indexes, template sync, the stub ceilings, an
OpenSSF Scorecard and the shared agent rules. Fifteen are stubs pinned to `@v1`; 🔁 Intelligence
Sync calls `tannergolden/intelligence` at `@v0`; and `verify-stubs.yml` and `scorecard.yml` are
complete workflows of the template's own. Template sync brings those files up to date afterwards, as
a pull request, whenever you run it: all but `cut-release.yml`, which each repository keeps as its
own. The checks run in the template too, the three required ones among them, so what it ships is
checked before a repository generated from it runs it. Jobs with an `is_template` guard naming the
golden path template are silent there and come alive in the repository generated from it, and
`release.yml` and initialisation stay silent in every template. `cut-release.yml` is the reverse: it
runs only in a template until a repository released by tag - a kit, an action - adopts it.
`template-sync.yml` checks its list there.

Then run **🎯 Apply Standards** once for the label taxonomy, once more for the repository
settings, and, when you are ready for branch protection, the rulesets:

```yaml
# .github/workflows/apply-standards.yml
name: '🎯 Apply Standards'
on:
  workflow_dispatch:
    inputs:
      dry-run:
        type: boolean
        default: true
permissions: {}
jobs:
  apply:
    permissions:
      contents: read # check the calling repository out when labels-file names a file in it
      issues: write # apply the label taxonomy
    uses: tannergolden/standards/.github/workflows/apply-standards.yml@v1
    with:
      dry-run: ${{ inputs.dry-run }}
    secrets: inherit
```

> [!IMPORTANT]
> **`dry-run` defaults to `true`, and it covers labels as well as settings and rulesets.** A stub
> that passes nothing therefore plans and writes nothing, on all three. That default is the right
> way round for a ruleset, which can block every merge in the repository, so the first dispatch is
> deliberately a plan. **Uncheck `dry-run` on the second dispatch to actually apply the taxonomy.**
> Every job says which it did in the run summary.

> [!WARNING]
> **The `permissions:` on a calling job is a ceiling, not a grant.** A called workflow can never
> hold more than the job that called it, so a scope missing here fails the whole run _before the
> first job starts_ - no job, no step, no log, just a run marked `startup_failure`. Leaving the
> block off does not mean "no ceiling": it means the repository's **default** token permissions
> become the ceiling, and on a repository set to read-only that silently caps every write scope.
> Every calling job therefore names the union of what the workflow it calls asks for, and the
> templates ship a `verify-stubs.yml` that proves it stays that way.

**No trigger workflow names your default branch.** A branch name written into a trigger goes stale
the instant somebody renames the branch, and the workflow then stops firing silently - no error,
just nothing. The checks resolve it at run time instead: a pull request always runs, and a direct
push runs only when the ref is the repository's own default branch, whatever it happens to be
called. That also stops a branch with an open pull request running every check twice.

### The manual way

Copy what you want from a template repository's `.github/workflows/` -
[tannergolden/path](https://github.com/tannergolden/path/tree/Development/.github/workflows) carries
the full set, already pinned to `@v1`. No token needed.

### Either way, do two things before merging

1. **Tell `checks.yml` how your project builds** via `lint-command`, `test-command`, `build-command`, or
   a Makefile with those targets. With neither, the job fails on purpose.
2. **Do not rename the job ids.** `ci`, `secrets`, and `pr` are what the rulesets expect.

---

## 🔬 Validating A Change Here

This repository publishes these workflows and calls two of them on itself, both by local path, so
nothing here resolves `@v1` against its own tree. `self-checks.yml` calls `codeql.yml`, and
`self-dependabot.yml` calls `dependabot-automerge.yml` (a separate file because a `workflow_call`
workflow has no trigger of its own and cannot call itself). In both, the workflow that runs is the
one in the diff under review, while the actions inside it resolve their published pins exactly as
they would for a consumer.

`intelligence-sync.yml` is the third local file, and calls nothing here: it is the stub from
[tannergolden/intelligence](https://github.com/tannergolden/intelligence) that keeps the universal
rules for AI agents in this repository's `AGENTS.md` current, as one pull request each release.

`standards-drift.yml` is the fourth, and calls its actions by local path as `self-checks.yml` does.
Once a week it compares every repository the GitHub App is installed on with the published settings
and rulesets, with a read-only App token and the same dry runs 🎯 Apply Standards uses, and keeps one
issue here naming the public repositories that drift and counting the private ones. Without the App
it skips, green.

Check a change against the working tree before it ships: `actionlint` over `.github/workflows/`,
`shellcheck` over `.github/scripts/`, `ruff` over the Python, and the generators under `.github/scripts/` run with
`--check`. Reading the tree directly is the only way to validate a change **to** an action, since
every published path resolves a pin and would exercise the released copy rather than the diff.

---

## ⚠️ Things That Will Surprise You Once

- **A required check whose caller job is skipped never reports.** The `<job id> / <job name>` check
  is never created, so the pull request waits on it rather than passing. A job skipped _inside_ the
  called workflow is different: GitHub reports it as Success, which satisfies a required check. The
  DCO job still has no bot skip, for another reason: a skip keyed to whoever triggered the run, or
  opened the pull request, would wave through a person's commits on a bot's branch, so bots are
  exempted commit by commit inside the check.
- **CodeQL, dependency review, and Scorecard publishing need a public repository** (or Advanced
  Security). They skip rather than fail, so a private repository does not go permanently red.
- **The default `GITHUB_TOKEN` cannot push workflow files**, and the checks on a pull request it
  opens wait until someone with write access approves them. Automation degrades gracefully and
  says which limit it hit.
- **Settings and rulesets need the GitHub App or an admin token.** The default token cannot write
  either regardless of the permissions a job requests, and the settings job checks a personal token
  administers the repository before it compares anything.
- **`uses: ./...` does not work inside a reusable workflow.** A relative path resolves against the
  _calling_ repository's checkout, which is why every internal reference here is absolute and pinned.

---

<div align="center">

**Triggers are yours. Logic is shared. Neither is copied.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
