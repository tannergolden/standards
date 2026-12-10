<!--
title: '🧩 UNIVERSAL WORKFLOWS'
description: 'Which GitHub Actions workflows every repository calls from the shared .github repository, which it keeps in its own, and the rules each kind must meet. Read it before you add, move or change a workflow or a caller.'
type: standard
keywords: [reusable workflows, workflow_call, caller workflow, shared ci, central workflows, github actions, .github repository, workflow groups, actions list, workflow names]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧩 UNIVERSAL WORKFLOWS

<a name="top"></a>

**Which workflows every repository calls from `.github`, and which it keeps for itself.**

_Share what never runs the code; keep what does._

</div>

---

## 💡 What It Covers

The standards set the engineering rules for every repository on this account. Some of those rules
a tool can check the same way in any repository, such as a secret scan or a commit title check. The
account's [`.github` repository](https://github.com/tannergolden/.github) holds the
workflows that check them, once, and every repository calls them. Everything that depends on a
repository's own code stays in that repository.

This standard sets which workflows belong in `.github`, the rules they meet, and how a repository
calls them. `.github`'s own `docs/` say how each of its workflows and callers works, and point back
here for the rules. The rules for writing, pinning and securing any workflow are in
[Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md), and hold for both kinds.

### The Terms

- **Universal workflow**: a reusable workflow in `.github`, one that runs on `workflow_call`, which
  checks or tends any repository without knowing its code.
- **Caller workflow**: a short workflow in a repository that says when each universal workflow runs
  and what it may touch, and holds no logic of its own.
- **Repository-specific workflow**: a workflow a repository writes for itself, because it needs that
  repository's code, toolchain, secrets or deploy targets.

### Why Every Repository Holds Callers

On a personal account, GitHub runs a workflow in a repository only when a file in that repository
names it. Rulesets that require a central workflow and workflow templates are offered to
organizations only. Community health files are inherited from `.github`, but workflows are not. So
the logic lives once in `.github`, and each repository holds the small files that call it.

`.github` stays public: a public repository can call only a public workflow.

---

## 🧭 Where Each Workflow Lives

| Kind                         | Lives in                              | File                                                                  | Name in the Actions list                                   |
| :--------------------------- | :------------------------------------ | :-------------------------------------------------------------------- | :--------------------------------------------------------- |
| Universal workflow           | `.github`'s `.github/workflows/`      | For the jobs it groups, with no prefix, such as `baseline-checks.yml` | Plain, such as `Baseline Checks`                           |
| `.github`'s own callers      | `.github`'s `.github/workflows/`      | `.github-<caller>.yml`, such as `.github-pull-request.yml`            | An emoji of its own, then plain, such as `🔀 Pull Request` |
| A repository's callers       | The repository's `.github/workflows/` | `<caller>.yml`, such as `pull-request.yml` and `push.yml`             | The same as `.github`'s, such as `🔀 Pull Request`         |
| Repository-specific workflow | The repository's `.github/workflows/` | For what it does, such as `integration.yml` or `deploy.yml`           | Plain, such as `Integration`                               |

GitHub reads reusable workflows only from `.github/workflows/` itself, never a folder inside it, so
names keep the two kinds apart. `.github`'s own callers start with `.github-`, its name, so no one
takes one for a workflow to call.

### Names In The Actions List

GitHub's Actions list shows every workflow file in `.github/workflows/`, by its `name:`, the
reusable ones included. So the names say which workflows start runs:

- **Only a caller's name starts with an emoji**, one of its own, then a plain name in title case,
  such as `🔀 Pull Request` or `⏰ Schedule`. The emoji marks the workflows a reader opens to see
  what ran on an event.
- **Every other workflow has a plain name**: a universal workflow, which only runs when a caller
  calls it, and a repository-specific workflow. Its name says what it does, such as
  `Baseline Checks` or `Integration`.
- **`.github`'s settings workflow is the one exception**, as `⚙️ Settings`, since it is the one
  workflow a person starts by hand, by picking it from the list.
- **A caller keeps the same name and emoji in every repository**, so the list reads the same
  everywhere.

### Deciding Where A Workflow Goes

Ask of the workflow, in order:

1. **Does it build, install or run the repository's code**, or need its toolchain, its secrets or a
   place it deploys to? Then it is repository-specific.
2. **Does it meet every rule in [The Universal Rules](#-the-universal-rules)?** Then it belongs in
   `.github`, and every repository calls it.
3. **Otherwise it is repository-specific**, until it can be rewritten to meet them.

A workflow two repositories need is not universal for that alone. It belongs in `.github` only when
it meets every rule, so that any repository can call it without setup.

### Kept Out

| Workflow                                         | Why it is not universal                                                                                  | Where it lives instead                                                                                           |
| :----------------------------------------------- | :------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------- |
| Lint, test and build                             | Runs the repository's code, with its toolchain                                                           | The repository, as [Lint, Test & Build](#lint-test--build) sets out                                              |
| Deploy                                           | Needs the repository's artifact, secrets and environments                                                | The repository, as Continuous Integration & Delivery sets out                                                    |
| CodeQL and other code analysis                   | Needs each repository's languages and build steps                                                        | Default setup, or the repository's own workflow, as Repository Settings sets out                                 |
| Formatting that commits its fixes                | Writes to the repository's branches, with its own formatter set-up                                       | Nowhere: the repository's `lint` job reports it, and the author fixes it                                         |
| Applying labels, settings and rulesets           | Changes repository settings, which `GITHUB_TOKEN` cannot, so it needs an administrator token as a secret | `.github`, in its one workflow of its own started by hand, the [Repository Settings Workflow][settings-workflow] |
| Merging Dependabot's pull requests automatically | Merges into protected branches, which these standards leave to a person                                  | Nowhere: a person merges each update                                                                             |
| OpenSSF Scorecard                                | Accepts results only from a workflow in the scored repository itself                                     | The repository, if it runs one                                                                                   |

### Lint, Test & Build

[Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md#what-every-change-runs)
has every pull request, and every push to a long-lived branch, run the repository's lint, test and
build, each as a job of its own: the setup steps, then the command the repository's README lists, as
[Environment & Technologies](../introduction/Environment-&-Technologies.md#-the-commands-every-repository-lists)
sets out. The workflow that runs them has the same shape in every repository, yet it is
repository-specific:

- **It runs the repository's code.** The scripts, build files and dependencies its commands call
  belong to the repository, and a pull request can change them, so a universal workflow that ran
  them would break the first rule.
- **Each repository's toolchain is its own.** Its setup steps install the runtime and dependencies
  that repository pins, with its ecosystem's own tools, so the run depends on the repository, not
  on `.github`.

So each repository holds its own integration workflow, written from the example in
[Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md#required-checks). Its
`lint`, `test` and `build` checks sit beside `.github`'s checks in the same rulesets, as
[Branch Protection](../operations/Branch-Protection.md#-required-checks) requires.

Its `lint` job checks the repository's code alone: formatters in check mode, linters and type
checks. The [document checks](../technical/Document-Styling-&-Formatting.md#-checking-a-document)
(markdownlint, Prettier on Markdown, typos, lychee and the writing rules) run only in `.github`'s
Prose Lint job, never again in the repository, as
[What A Repository May Change](#what-a-repository-may-change) sets out.

---

## 📏 The Universal Rules

A workflow belongs in `.github` only if it meets every one of these. Each follows from what a shared
workflow is: code that runs in every repository, under that repository's token, without anyone
there reading it first.

1. **It knows nothing of the caller's code.** It never builds, installs or runs that code. It reads
   only Git history, text files, workflow files, the pull request, issues, or what GitHub already
   computes, such as the dependency graph or the detected license. That is what lets one file serve
   every language and framework.
2. **It needs no setup in the caller.** With no inputs and no configuration files, it runs and
   applies the standards' defaults. Inputs, or a repository's own configuration files for the tool,
   may narrow or extend it, as [What A Repository May Change](#what-a-repository-may-change) sets
   out. The one exception is a fact only the repository can state, such as the license it grants:
   that input is required and has no default, since any default would be wrong for some
   repository.
3. **It uses no secrets.** It works with the caller's `GITHUB_TOKEN` alone, so nothing is stored in,
   or passed from, any repository.
4. **It asks for the least it needs.** It opens with `permissions: {}`, and each job grants only
   what it uses, with a comment saying why, as
   [Tokens & Permissions](Continuous-Integration-&-Delivery.md#tokens--permissions) sets out. The
   caller grants exactly the same on its calling job, and the called workflow can only lower it.
5. **Its tools are pinned.** Every action is pinned to a full commit SHA, with its version in a
   comment. Every tool it downloads is pinned to an exact version and checked against its SHA-256,
   by a checksum or a hash-locked install, before it runs.
6. **Nothing reaches a script unchecked.** Event values and inputs reach a `run:` step only through
   `env:`, never as `${{ }}` inside the script.
7. **It supports SHA-256 repositories only.** Every repository on this account uses SHA-256 object
   IDs, as
   [Environment & Technologies](../introduction/Environment-&-Technologies.md#-git-for-sha-256-repositories)
   sets out, so a commit ID is 64 characters. A universal workflow may refuse a SHA-1 repository
   rather than carry a second path for it.

### Coping With Every Repository

A universal workflow runs in repositories it has never seen, so it handles what differs between
them, and fails only on a real finding:

- **A feature turned off.** In a repository with pull requests or issues turned off, a workflow
  that needs them stops with a notice saying why, and passes. One that has nothing left to do
  without them, such as tracking a failure in an issue, warns instead.
- **A read-only token.** A run that Dependabot or a fork starts holds a read-only token, whatever
  the caller grants. A workflow that writes, such as one that sets a label, reports what it would
  write and passes. A scheduled run of the same workflow, which holds the caller's grant, then
  writes it. It never turns to `pull_request_target` for a write token, as
  [Pull Requests From Forks](Continuous-Integration-&-Delivery.md#pull-requests-from-forks) sets
  out.
- **A label the repository lacks.** A workflow that sets a label warns when the label is missing,
  rather than fail. The labels come from [Repository Labels](../references/Repository-Labels.md).
- **A check the repository cannot run.** A caller leaves out the job, as a private repository leaves
  out dependency review, which GitHub offers a personal account only in public repositories.

### What A Repository May Change

- **Inputs**, for what differs by design, such as the license a repository expects or the names of
  its release branches. Everything else takes `.github`'s defaults.
- **The tool's own configuration file** in the repository, where the tool reads one, such as
  `.gitleaks.toml` or `_typos.toml`, to narrow or extend a check for that repository. It holds
  settings only: a configuration that loads code, such as a JavaScript file, a plugin or a shared
  package, would run the caller's code, so a universal workflow refuses it and names the file.
- **Never a copy.** A repository never copies a universal workflow into its own folder to change
  it. A change every repository needs goes to `.github`; one that only this repository needs goes
  through an input or a configuration file, and its own documents say why, as
  [Documentation](../README.md#-how-to-read-these) allows.
- **Never the same check twice.** A repository-specific workflow never repeats a check a universal
  workflow makes. Two copies of one check drift apart, and then disagree.

---

## 📞 Calling The Universal Workflows

Each repository calls `.github` through six callers, one for each kind of event, never one per
universal workflow. Every job in a caller runs on every event that starts it, so a pull request
lists each check once, and none as skipped:

| Caller                 | A repository's file       | Runs on                                                                                                        | Holds the workflows that                                                     |
| :--------------------- | :------------------------ | :------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------- |
| 🔀 Pull Request        | `pull-request.yml`        | A pull request opened, reopened, pushed to, edited or relabeled                                                | Gate a merge, such as the secret scan and sign-off, and hold it to the rules |
| 🏁 Pull Request Closed | `pull-request-closed.yml` | A pull request closed                                                                                          | Delete the branch of one closed unmerged                                     |
| 📤 Push                | `push.yml`                | A push to a long-lived branch                                                                                  | Check what merged, and track a failing branch in an issue                    |
| ⏰ Schedule            | `schedule.yml`            | A daily schedule                                                                                               | Sweep for stale items, wrong labels, and new findings on an unchanged tree   |
| 🔔 Tracking            | `tracking.yml`            | An issue closed, a pull request opened, reopened, marked ready, made a draft or closed, or a release published | Keep the status label of each issue true as its work moves                   |
| 🏷️ Release Tag         | `release-tag.yml`         | A pushed version tag                                                                                           | Check the tag and draft its release                                          |

`.github`'s own callers are the same six, named `.github-<caller>.yml`. Its `docs/` list each
workflow in its callers, with its inputs and the permissions its calling job grants. A caller that
runs on more than one event, as Tracking does, keys its concurrency group on the event and the
item, so one event's run never cancels another's.

### Grouping Shared Jobs By Event

The Actions list shows each reusable workflow as well as each caller, so one file per check would
crowd it. So `.github` groups its jobs: the jobs that run on exactly the same events share one
reusable workflow, and each caller calls the groups for its events.

| Group               | Holds                                          | Runs on                                |
| :------------------ | :--------------------------------------------- | :------------------------------------- |
| Baseline Checks     | Secret Scan, Workflow Lint, Repository Hygiene | Pull requests, pushes and the schedule |
| Content Checks      | Prose Lint, License Check, Merge Conflict      | Pull requests and pushes               |
| Pull Request Checks | Sign-off, Commit Lint, Branch Flow             | Pull requests                          |
| Pull Request Triage | Pull Request Size, Pull Request Labels         | Pull requests and the schedule         |
| Daily Upkeep        | Needs Info then Stale, Bot Pull Requests       | The schedule                           |

- **A group holds only jobs that run on all of its events.** A job that would skip on one of them
  lists as a skipped check on every such run, so it goes to the group for its own events instead.
  A job with nothing to do on one event, such as Merge Conflict on Dependabot's pull request, runs
  and passes with a note saying why, rather than skip.
- **A job whose events match no group starts one of its own**, called from the caller of each of
  its events, never from a caller of its own. A job alone in its group, such as Issue Status or
  Release, keeps its own file.
- **A job a repository may leave out stays alone**, such as Dependency Review, which a private
  repository's caller drops, so leaving it out drops nothing else.
- **Each job keeps its own ID and name inside the group.** Its check reports as
  `<group> / <job name>`, such as `baseline-checks / Gitleaks`, and its inputs pass through the
  group, named for the job where two jobs would share a name, such as `sign-off-exempt-authors`.
- **A group's calling job grants every permission its jobs need**, and each job inside asks only
  for its own.
- **Jobs in one group may depend on each other**, as Stale runs after Needs Info with
  `if: always()`, since a run of the group holds them all.

### What A Caller Holds

- **Only calling jobs.** Each job holds `uses:`, and where it needs them `with:` and `needs:`, with
  `if: always()` on a job that must run after a failed one. A step of its own would be logic outside `.github`, unshared and unreviewed there.
- **`permissions: {}` at the top**, and on each calling job exactly the permissions its called
  workflow lists, each with a comment saying why.
- **No secrets.** A caller passes none, and never `secrets: inherit`.
- **No manual trigger.** A caller runs on events and schedules alone, never `workflow_dispatch`, as
  [Every Run Has A Cause](Continuous-Integration-&-Delivery.md#every-run-has-a-cause) sets out.
- **Job IDs and names that match the check names.** A called job reports as
  `<calling job> / <called job>`, so the calling job's name is the first half of the check that
  [Branch Protection](../operations/Branch-Protection.md#-required-checks) requires.
- **The concurrency group** from
  [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md#fast-feedback), so a
  later push to a pull request cancels the run it supersedes and nothing else is cancelled. A
  release run never cancels.

### Pinning A Release

A repository calls each universal workflow at the commit of a published `.github` release, with the
version in a comment, as
[Actions From Other Repositories](Continuous-Integration-&-Delivery.md#actions-from-other-repositories)
requires of every reusable workflow from another repository:

```yaml
jobs:
  baseline-checks:
    name: baseline-checks
    permissions:
      contents: read # check out the repository
    uses: tannergolden/.github/.github/workflows/baseline-checks.yml@<release-commit> # <version>
```

Here `<release-commit>` is the full commit ID of the release, and `<version>` its tag, such as
`v1.0.0`.

- **`.github`'s own callers call by local path**, `./.github/workflows/<file>.yml`, which GitHub
  resolves to the same commit. A pull request to `.github` is then checked by the versions it
  changes, and a broken workflow fails in `.github` before any repository can pin it.
- **Dependabot moves the pins.** The `github-actions` entry in each repository's
  `.github/dependabot.yml` covers reusable workflows, and moves the commit and its comment to each
  `.github` release, as
  [Dependency Management](../operations/Dependency-Management.md#github-actions) sets out. A
  person reviews and merges that pull request like any other.
- **The workflow audit allows `.github`'s pins, and only those.** Where zizmor, the workflow
  auditor, counts only a 40-character ID as a pin, the repository's `.github/zizmor.yml` lets
  `.github`'s references through by name, so a reference to any other repository is still
  checked.

> [!IMPORTANT]
> `.github` is a SHA-256 repository, so its commit IDs are 64 characters. If GitHub does not resolve
> a 64-character ID in `uses:`, a repository cannot pin `.github` by commit. Calling it by the
> release's version tag instead is an exception to
> [Actions From Other Repositories](Continuous-Integration-&-Delivery.md#actions-from-other-repositories),
> which only the account's owner grants, and only for `.github`.

---

## 🔁 Changing A Universal Workflow

`.github` releases like any other repository, as
[Releases & Versioning](Releases-&-Versioning.md) sets out, so a repository moves to a change only
when its pin does.

- **Every release is `v<major>.<minor>.<patch>`**, and published releases are immutable: the tag
  never moves, so the version in each caller's comment stays true.
- **No moving tag, such as `v1`.** A tag that moves changes what every caller of it runs, with
  nothing in the caller to review, and can take away a workflow a caller still names.
- **A breaking change is marked** as [Conventional Commits](Conventional-Commits.md) sets out, and
  raises the version as Releases & Versioning sets. For `.github`, a change is breaking when it
  removes or renames a workflow, an input, an output or a called job, which renames its check;
  moves a job to another group, which renames its check too;
  changes a default so a passing repository fails; or asks the caller for more permissions.
- **A rule changes in its standard first.** The universal workflow that checks it follows, and its
  header comment names the standard it enforces.
- **A workflow moves when it fits the other kind.** A repository-specific workflow that every
  repository needs, and that meets every universal rule, moves to `.github`, and each copy gives way
  to a call. A universal workflow that comes to need a repository's code leaves `.github`.

---

## 🔗 See Also

- [Documentation](../README.md): every standard on this account.
- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): how every workflow is
  written, pinned and secured, and the checks a merge needs.
- [Branch Protection](../operations/Branch-Protection.md): the rulesets that require the checks
  callers report.
- [Repository Settings](../operations/Repository-Settings.md): the Actions settings that let a
  repository call `.github`.
- [Dependency Management](../operations/Dependency-Management.md): how Dependabot keeps the pins on
  actions and `.github` current.
- [Security & Secrets](../operations/Security-&-Secrets.md): the secrets a repository-specific
  workflow may hold, and secret scanning.
- [Repository Hygiene](../operations/Repository-Hygiene.md): the community health files `.github`
  shares, and closing stale items.
- [Guiding Principles](../introduction/Guiding-Principles.md): why tools check every change, and
  why every build is repeatable.
- [Glossary](../references/Glossary.md): the terms these documents use.

[settings-workflow]: https://github.com/tannergolden/.github/blob/HEAD/docs/operations/Repository-Settings-Workflow.md

---

<div align="center">

**Write each check once, and let every repository call it.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
