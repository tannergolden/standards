<!--
title: '🔄 CONTINUOUS INTEGRATION & DELIVERY'
description: 'How every repository on this account checks each change, builds what it ships and deploys it, through its pipeline alone. Read it before you write or change a workflow, a required check or a deploy.'
type: standard
keywords: [ci/cd, github actions, deployment pipeline, required checks, environments, canary release, feature flags, dora metrics]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔄 CONTINUOUS INTEGRATION & DELIVERY

<a name="top"></a>

**How every change is checked, built and deployed, by the pipeline alone.**

_Production runs only what the pipeline built and tested._

</div>

---

## 💡 What It Covers

A repository's pipeline is the set of GitHub Actions workflows that check each change, build what
ships and deploy it. Every pipeline on this account follows this standard. A repository that ships
nothing, such as one of documents, needs only the rules for checks. A library ships by publishing to
a package registry, as [Releases & Versioning](Releases-&-Versioning.md) describes, and these rules
for building and credentials still hold.

### The Terms

- **Continuous integration**: everyone merges small changes into the shared branch at least daily,
  and the pipeline checks each one.
- **Continuous delivery**: every change that passes the pipeline is ready to reach production
  whenever a person decides.
- **Continuous deployment**: every change that passes the pipeline reaches production with no
  person deciding.
- **Artifact**: what a build produces, such as a package, a container image or a folder of static
  files. A release's artifacts are its assets.
- **Candidate**: the artifact built once from what `Preview` holds, validated there, and released
  unchanged.
- **Environment**: a place an artifact runs, such as `Preview`, and the GitHub setting of that name
  that guards deploys to it.

This account practices continuous delivery. A promotion into `Preview` deploys there. A release
deploys to `Release` once a person publishes it, as
[Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md) and
[Releases & Versioning](Releases-&-Versioning.md) describe.

---

## ✅ Continuous Integration

### What Every Change Runs

Every pull request, and every push to a long-lived branch, runs the repository's lint, test and
build, each as a job of its own: the setup steps, then the command the README lists for it. The setup steps
install the runtime from its pin file, and the dependencies with a frozen install of the lockfile.
[Environment & Technologies](../introduction/Environment-&-Technologies.md#-the-commands-every-repository-lists)
defines these commands, so a person, an agent and the pipeline run the same ones. A workflow calls
them, and never repeats their work in steps of its own.

- **Run them before you push.** The pipeline's run is the one that counts: a fresh runner, with
  dependencies installed from the lockfile, gives every change the same reference environment. When
  your run and the pipeline's disagree, the pipeline's result stands.
- **A pull request is checked as merged.** Its checks run on the result of merging it into its base
  branch, not on its branch alone.
- **A topic branch is checked through its pull request**, never on a push of its own. A run on both
  lists each check twice on the pull request, so a push runs the checks only on a long-lived branch
  [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md) names.
- **`.github` adds the checks every repository shares**, such as the secret scan and the document
  checks, through the repository's callers, as [Universal Workflows](Universal-Workflows.md) sets
  out. A repository's own workflows never repeat one. [Required Checks](#required-checks) lists the
  ones a merge needs.
- **The workflows are code.** They live in the repository and change by pull request, reviewed like
  any other change.

### Fast Feedback

The checks on a change report within about ten minutes, while the change is still fresh in your
mind.

- **Run checks in parallel**: lint, test and build as separate jobs, with a matrix only across the
  platforms and versions the project supports.
- **Cache dependencies**, keyed on the lockfile. A run with an empty cache must pass and give the
  same result.
- **Cancel a pull request's run when a later push supersedes it.** Never cancel a run on a branch,
  so every merge is checked.
- **Set `timeout-minutes` on every job**, so a hung job fails at a limit you chose, not at GitHub's
  default of hours.
- **Catch each fault as early as you can.** When a later stage finds one, add a test to the earliest
  stage that could have caught it.

### Where Each Test Runs

[Testing Strategy](Testing-Strategy.md) sizes each test by what it may use. Each size runs at the
first stage that can give it what it needs:

| Stage                    | Where it runs                         | What it runs                                                                                      |
| :----------------------- | :------------------------------------ | :------------------------------------------------------------------------------------------------ |
| Every run of the checks  | A fresh runner                        | The `test` job: the small and medium tests, and the large tests that need no deployed environment |
| Each deploy to `Preview` | Against the deployed `Preview`        | The smoke test, then the large tests that need a deployed environment, given its address          |
| Each deploy to `Release` | Against production                    | The smoke test, then a watch on the service level objectives                                      |
| On a schedule            | The default branch, on a fresh runner | What takes too long for the `test` job, such as a long generated run                              |

### When A Check Fails

- **A failed check on a long-lived branch comes before any other work.** Whoever merged the change
  fixes it or reverts it.
- **Revert when a fix takes longer than about ten minutes**, then fix the change on its topic
  branch.
- **A re-run diagnoses a failed check, never fixes it.** A check that passes and fails on the same
  code is flaky ([Testing Strategy](Testing-Strategy.md#-flaky-tests)).

### Required Checks

A pull request into the default branch, `Development`, `Preview` or `Release` merges only once these
checks pass, a hotfix's included.
[Branch Protection](../operations/Branch-Protection.md#-required-checks) requires each by the name
its job reports, so rename a job only as it sets out:

| Check                | Reported as                                  | What the job runs                                                                                            |
| :------------------- | :------------------------------------------- | :----------------------------------------------------------------------------------------------------------- |
| Lint, test and build | `lint`, `test` and `build`                   | The setup steps, then the repository's own lint, test or build command                                       |
| Dependency review    | `dependency-review / Dependency review`      | `.github`'s dependency review, which fails when the change adds a dependency with a known vulnerability      |
| Secret scanning      | `baseline-checks / Gitleaks`                 | `.github`'s secret scan, with a scanner such as gitleaks, over every commit the pull request adds            |
| Sign-off             | `pull-request-checks / Sign-off`             | `.github`'s check that every commit the pull request adds ends with its author's `Signed-off-by:`            |
| Commit lint          | `pull-request-checks / Conventional commits` | `.github`'s check that the title, description and every commit, merges included, follow Conventional Commits |
| Workflow lint        | `baseline-checks / Workflow lint`            | `.github`'s workflow parser and security audit, over every workflow                                          |
| Prose lint           | `content-checks / Prose lint`                | `.github`'s Markdown format, style and link checks                                                           |
| License check        | `content-checks / License check`             | `.github`'s check that the license is the one the owner chose                                                |
| Hygiene              | `baseline-checks / Repository hygiene`       | `.github`'s check of the root files, line endings and tracked files                                          |
| Branch flow          | `pull-request-checks / Branch flow`          | `.github`'s check that the pull request goes from and to the branches Branching Strategy & Workflow allows   |

The repository's own workflow runs `lint`, `test` and `build`. The others are jobs in `.github`'s
shared workflows, grouped by the events that run them, which the repository's `pull-request.yml`
caller runs, as
[Calling The Universal Workflows](Universal-Workflows.md#-calling-the-universal-workflows) sets
out; a repository never writes its own copy. Each reports as the group's calling job, then the
job's name. GitHub offers dependency review only to a personal account's public repositories, so a
private repository's caller has no `dependency-review` job.

- **Each check is a job of its own**, so GitHub Actions reports it. A check the workflow's token
  creates through the API can stay Expected after it passes, and block the merge.
- **The quarantine run is never required.** It still reports the flaky tests moved into it, as
  [Testing Strategy](Testing-Strategy.md#-flaky-tests) sets out.
- **A required job that needs another job runs with `if: always()`**, and fails unless each job it
  needs succeeded. Otherwise a failure upstream skips it, and a skipped job may not block the merge.

A repository's own workflow reports the lint, test and build checks, under the security rules
below. This example is for a Node.js repository; another ecosystem swaps in its own setup action,
pin file and commands:

<details>
<summary>A continuous integration workflow, for a Node.js repository</summary>

```yaml
name: Integration

on:
  # A topic branch is checked through its pull request, so a push runs only on a long-lived branch.
  push:
    branches: [Experimental, Development, Preview, Release]
  pull_request:

# Grant nothing by default: each job asks for what it needs.
permissions: {}

concurrency:
  # One group per pull request, so a later push cancels the run it supersedes.
  # Any other run gets a group of its own, so nothing cancels it.
  group: ${{ github.workflow }}-${{ github.event_name == 'pull_request' && github.event.pull_request.number || github.run_id }}
  cancel-in-progress: true

defaults:
  run:
    # Stop at the first failing command, inside pipes too.
    shell: bash

jobs:
  check:
    # Each job reports under the name of the check it runs: lint, test or build.
    name: ${{ matrix.command }}
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      # Read the code, and nothing else.
      contents: read
    strategy:
      fail-fast: false
      matrix:
        # The package.json scripts behind the commands the README lists.
        command: [lint, test, build]
    steps:
      # A full commit SHA, with the version it carries in the comment.
      - uses: actions/checkout@<full-commit-sha> # <version>
        with:
          persist-credentials: false
      # Install the runtime from its pin file.
      - uses: actions/setup-node@<full-commit-sha> # <version>
        with:
          node-version-file: .nvmrc
      # Install the dependencies exactly as the lockfile records them.
      - run: npm ci
      - env:
          COMMAND: ${{ matrix.command }}
        run: npm run "$COMMAND"
```

</details>

---

## 🚀 Continuous Delivery

### From Branch To Environment

| When                                             | The pipeline                                                              | Deploys to            |
| :----------------------------------------------- | :------------------------------------------------------------------------ | :-------------------- |
| A pull request, or a push to a long-lived branch | Runs the checks                                                           | No environment        |
| A promotion merges into `Preview`                | Runs the checks, then builds, stores, deploys and validates the candidate | `Preview`             |
| A version tag is pushed on `Release`             | Checks the tag's tree against the candidate, and readies the draft        | No environment        |
| A person publishes the release                   | Deploys the release's assets                                              | `Release`: production |

A repository may give `Development` an environment of its own, deployed the same way as `Preview`.

### Build Repeatably

Every build runs from version control on a fresh runner, with every tool, action and dependency
pinned. The same tree then builds the same artifact every time, as
[Make Every Build Repeatable](../introduction/Guiding-Principles.md#make-every-build-repeatable)
asks. Even so, what ships is built only once: DORA and Continuous Delivery both ask for the same
package in every environment, so what users run is exactly what `Preview` validated.

- **Build the candidate once.** A promotion into `Preview` builds it from the merged commit, with
  its SBOMs and attestations. CI stores it on the draft release of its version, and an image in its
  registry, then deploys that artifact to `Preview` and, once published, to `Release`.
- **Release only what `Preview` validated.** Once `Release` is tagged, CI compares the tag's tree
  with the commit the candidate was built from: `git diff --quiet <commit> <tag>` exits with 0 when
  they match. They differ only when `Release` holds what `Preview` lacks, such as a hotfix not yet
  promoted, and the release then fails.
- **A hotfix skips `Preview`**, the one change that does: its pull request's checks validate it,
  and CI builds its release once, from the tag it gets on `Release`.
- **A build that ships nothing is a check.** Every other run of the `build` job proves the tree
  builds, and its output is thrown away.
- **Configuration comes from the environment.** What differs between `Preview` and `Release` is set
  on each environment and read at deploy or run time, never built in.
- **Deploy from a release or a registry, never from a workflow artifact.** GitHub deletes those
  once the repository's retention period ends, and a rollback may need one later.

The candidate's path from the promotion to production, with the point where each failure stops it:

```mermaid
flowchart LR
    accTitle: The candidate's path to production
    accDescr: A promotion into Preview builds the candidate once and deploys it to Preview. If validation fails, the fix goes to Development and is promoted again. If it passes, Preview is promoted into Release and tagged. If the tag's tree does not match the candidate's commit, the release fails. If it matches, a person publishes the release and the same candidate deploys to production, where a failed smoke test rolls it back.
    promo[Promote into Preview] --> build[Build once]
    build --> val{Passes on Preview?}
    val -->|no| fix[Fix on Development]
    fix --> promo
    val -->|yes| tag[Promote and tag]
    tag --> tree{Same tree?}
    tree -->|no| stop[Release fails]
    tree -->|yes| pub[Publish and deploy]
    pub --> smoke{Smoke test passes?}
    smoke -->|no| back[Roll back]
```

### Deploy Only From The Pipeline

Every deploy runs in the pipeline, from a workflow in the repository. Nothing deploys from a laptop,
a cloud console or a script run by hand, and no command a README lists deploys. A person decides,
and the pipeline acts.

- **One set of deploy steps.** `Preview` and `Release` deploy through the same steps; only the
  environment's configuration differs.
- **Steps that are safe to repeat.** Each step leaves the same result whether it runs once, or again
  after a failure.
- **Infrastructure and configuration too** ship from the repository through the pipeline, so version
  control can rebuild any environment.
- **An infrastructure change shows its plan in its pull request**: what the tool would create,
  change or destroy. Only the pipeline applies it.
- **The infrastructure state file never enters Git.** It can hold secrets in plain text, so it lives
  in a remote store that encrypts it at rest.
- **Fix drift in code.** Where live infrastructure differs from its code, apply the code again, or
  change the code to keep what changed.
- **A schema change runs in the deploy**, from the artifact being deployed, as
  [Database Changes & Migrations](Database-Changes-&-Migrations.md) sets out.
- **A person deploys by promoting or publishing**, never by starting a deploy workflow by hand, as
  [Every Run Has A Cause](#every-run-has-a-cause) sets out. To deploy an earlier release again,
  re-run the deploy from that release's own workflow run. The environment's rules still apply.
- **Deploy only verified assets.** The deploy to `Release` checks each asset against its release, as
  [What A Release Ships](Releases-&-Versioning.md#-what-a-release-ships) shows, and stops at the
  first asset that does not match.
- **`Preview` mirrors `Release`** as closely as it can, with production-like infrastructure and
  configuration, so faults show there first.

### Environments

Each deploy job names its GitHub environment, `Preview` or `Release`, with the job's `environment:`
key. The environment then applies its protection rules, holds its secrets and records each
deployment, so anyone can see which version runs where.

> [!IMPORTANT]
> Create and protect each environment in the repository's settings before any workflow names it. A
> workflow that names a missing environment creates it, with no protection rules.

- **Each environment deploys only from its own refs.** `Preview`'s deployment rule names the
  `Preview` branch, and `Release`'s names the release tags, `v*.*.*`. The deploy to `Release` skips
  a pre-release, which that pattern also matches.
- **One deploy at a time**: an environment's deploy jobs share a concurrency group, without
  `cancel-in-progress`, so none stops halfway.
- **A reviewer guards `Release` once a second maintainer joins.** It then requires one, with
  self-review prevented, where the repository's plan offers it. While one maintainer works alone,
  publishing the release is the approval.
- **A private repository on GitHub Free has no environments**: its deploy job checks the ref, and
  [Security & Secrets](../operations/Security-&-Secrets.md) covers its secrets.

### Verify Every Deploy

- **Smoke test it.** After each deploy, the pipeline checks that the service starts, answers and
  reports its build commit, or fails the deploy.
- **Watch `Release` against its objectives.** Roll back a deploy that breaks the service level
  objectives [Performance & Reliability](../operations/Performance-&-Reliability.md) sets.

### Validate The Candidate

A promotion into `Preview` deploys the candidate, and the pipeline validates it there. It passes
when each of these does:

1. **The checks**, run on the merged commit on `Preview`.
2. **The deploy**, through the same steps `Release` uses.
3. **The smoke test**, as [Verify Every Deploy](#verify-every-deploy) sets out.
4. **The large tests** that need a deployed environment, run against `Preview`.
5. **Any further test the change calls for**, such as exploratory testing by a person, or a load
   test against the service level objectives.

A candidate that fails goes no further: fix it on `Development`, and promote again, as
[Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md#-promotion) sets out. One that
passes is ready for the promotion checklist in
[Releases & Versioning](Releases-&-Versioning.md#-cutting-a-release).

---

## 🚦 Releasing Safely

Deploying puts a version in an environment; releasing lets users reach it. If you can, keep them
apart, so a rollback needs no deploy.

### Choose A Strategy

A service with users should reach them through one of these strategies, chosen by the risk of the
change:

| Strategy     | How it works                                                                                                          | How it rolls back                           | Use it for                                      |
| :----------- | :-------------------------------------------------------------------------------------------------------------------- | :------------------------------------------ | :---------------------------------------------- |
| Blue-green   | The idle one of two identical production environments takes the deploy, then the router moves all traffic to it       | Move the traffic back                       | A service that must switch versions all at once |
| Canary       | The deploy serves a small share of traffic first, and widens only while its errors and latency stay close to the rest | Send its share back to the previous version | Most changes to a service with steady traffic   |
| Feature flag | The code deploys switched off, then a flag turns it on for chosen users, then for everyone                            | Turn the flag off                           | A feature released apart from its deploy        |
| Dark launch  | The deploy does the feature's work in production without showing users the result                                     | Stop the hidden work                        | Measuring a change's load before users see it   |

### Feature Flags

Unfinished work merges hidden behind a feature flag, as
[Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md#-promotion) sets out.

- **A release flag is short-lived.** Remove it, with the code path it replaced, once its feature is
  fully released.
- **Test both states.** While a flag lives, the pipeline tests the artifact with it on and with it
  off.

---

## 🧯 Rolling Back

Know how you will undo a change before it ships, and keep that way back fast and tested, as
[Keep A Fast Way Back](../introduction/Guiding-Principles.md#keep-a-fast-way-back) asks.
[Releases & Versioning](Releases-&-Versioning.md#-rolling-back) sets when to roll back and what
follows. The pipeline carries it out:

- **Roll back through the pipeline.** Turn the flag off, move blue-green traffic back, or re-run
  the deploy from the previous release's own workflow run, which deploys that release's assets
  again. GitHub re-runs a workflow run for 30 days after it first ran; past that, revert the change
  and release the next version.
- **Never patch a running system by hand.** A fix reaches production the way every change does.
  During an incident, a change made by hand to stop the harm is recorded, then undone or made
  permanent through the pipeline, as
  [Mitigate First](../operations/Incident-Response-&-Postmortems.md#mitigate-first) sets out.
- **Roll back without waiting, where the platform allows.** A failed smoke test, or a drifting
  canary, undoes its deploy automatically.
- **Treat a deploy that harmed users as an incident**, as
  [Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md) sets out.

---

## 🔐 Securing The Pipeline

A workflow that deploys can change production, so whoever controls a workflow controls what ships.
These rules cover how a workflow is written, pinned and given its permissions.
[Security & Secrets](../operations/Security-&-Secrets.md) covers the secrets it uses.

### Every Run Has A Cause

Every workflow runs on an event or a schedule, and none takes a manual trigger
(`workflow_dispatch`). An event records why each run happened, a schedule runs whether or not
anyone remembers, and a deploy happens because a release was promoted or published, not because
someone pressed a button.

The one exception is the account's
[Repository Settings Workflow](https://github.com/tannergolden/.github/blob/HEAD/docs/operations/Repository-Settings-Workflow.md),
in its `.github` repository. It changes the settings of every repository at once, so a person
starts it, after reading what it would change.

### Tokens & Permissions

- **Grant nothing by default.** A workflow opens with `permissions: {}`; a job grants only what it
  needs, and comments why.
- **Grant `id-token: write` only to a job that signs in to a cloud or a registry, or attests an
  artifact.** It lets the job request an OpenID Connect (OIDC) token, and grants nothing else.
- **Reach a cloud by OpenID Connect, never with a long-lived key**, and handle every other secret as
  [Security & Secrets](../operations/Security-&-Secrets.md) sets out.
- **Keep the token from later steps.** Check out with `persist-credentials: false`, so no later step
  reuses it in Git, unless one pushes.
- **Back these rules with the repository's Actions settings**, as
  [Repository Settings](../operations/Repository-Settings.md#-actions) sets out.

### Actions From Other Repositories

- **Pin every action and reusable workflow from another repository to a full commit SHA**, GitHub's
  own included, with its version in a comment. A tag can be moved; a commit cannot.
- **Take the SHA from the action's own repository**, never from a fork of it.
- **Lock them where GitHub offers it.** A workflow dependency lockfile also pins every action that
  an action calls. It leaves out reusable workflows, so pin those by full commit SHA.
- **Read an action's code before you adopt it.** It runs with the job's token and secrets.
- **Keep the pins current**, as [Dependency Management](../operations/Dependency-Management.md)
  sets out.
- **Every action and tool that reads Git supports SHA-256 object IDs**, `actions/checkout` and the
  secret scanner included. Pin a release that does, as
  [Environment & Technologies](../introduction/Environment-&-Technologies.md) requires of every Git
  tool.

### Pull Requests From Forks

> [!CAUTION]
> A workflow that runs a pull request's code with a secret or a write token hands both to whoever
> opened it.

- **Check pull requests on the `pull_request` event.** A run for a fork, or for Dependabot, gets a
  read-only token and no secrets.
- **Never check out, build or run a pull request's code in a run that holds secrets or a write
  token.** Runs on `pull_request_target`, `workflow_run` and comment events can hold both. That
  includes running any of the repository's commands, since the pull request controls its scripts,
  build files and dependencies.
- **Never set `allow-unsafe-pr-checkout`.** `actions/checkout` refuses to check out a fork's pull
  request on `pull_request_target` and `workflow_run`, and that input lifts the refusal.
- **Avoid `pull_request_target`.**
  [Repository Settings](../operations/Repository-Settings.md#-actions) keeps GitHub's policy that
  blocks it in public repositories.
- **Treat what a pull request's run produced as data.** No later workflow runs an artifact, a cache
  or an output from it.
- **Pass untrusted text through `env:`.** A title, branch name or comment reaches a `run:` step as
  an environment variable, never `${{ }}`.
- **Read an outside contributor's pull request before you approve its run.** Repository Settings
  holds such runs in a public repository.

### Runners, Caches & Provenance

- **Run on GitHub-hosted runners.** Each job gets a fresh, isolated machine, discarded after it. A
  public repository never uses a self-hosted runner, since anyone can open a pull request.
- **Build what deploys or ships without a cache.** Candidate and release builds set
  `cache-mode: none`, so no cache can poison them.
- **Attest in the job that builds.** In a public repository, the candidate build, or a hotfix's
  release build, attests each asset with GitHub's artifact attestations, which meets SLSA Build
  Level 2. Building in a reusable workflow can meet Level 3.
- **Check the workflows themselves**: lint them with a checker such as actionlint, and audit them
  with a scanner such as zizmor.
- **Give the workflow files a code owner once a second maintainer joins**, so no pipeline change
  merges unreviewed, as [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) sets out for
  code owners.

---

## 📈 Measuring Delivery

Each application or service that deploys measures its delivery with the metrics
[Measure Speed And Stability Together](../introduction/Guiding-Principles.md#measure-speed-and-stability-together)
names. It uses them as that principle says: to choose what to improve, never as a target.

| Metric                          | What it measures                                                                    | Read it from                                                      |
| :------------------------------ | :---------------------------------------------------------------------------------- | :---------------------------------------------------------------- |
| Change lead time                | How long a change takes from commit to running in production                        | When each change merged, and the `Release` deploy that carried it |
| Deployment frequency            | How often `Release` deploys                                                         | The `Release` environment's deployment history                    |
| Failed deployment recovery time | How long a failed deploy takes to recover from                                      | The failed deploy, and the rollback or hotfix that ended it       |
| Change fail rate                | The share of deploys that need immediate intervention, such as a rollback or hotfix | Each rollback and hotfix, against the deploys in the same period  |
| Deployment rework rate          | The share of deploys made, unplanned, because of an incident in production          | The deploys each incident report names                            |

GitHub keeps each environment's deployment history: the commit each deploy carried, its status and
its workflow run. Name the deploy that each rollback or hotfix repairs, in its pull request or its
run, so the record shows it. Count from these records by hand before you build tooling to do it:
DORA warns that integrations for precise data might not be worth that first investment.

---

## 🔗 See Also

- [Documentation](../README.md): every standard on this account.
- [Guiding Principles](../introduction/Guiding-Principles.md): why every build is repeatable, every
  change has a way back, and delivery is measured.
- [Environment & Technologies](../introduction/Environment-&-Technologies.md): the commands every
  pipeline runs.
- [Universal Workflows](Universal-Workflows.md): the checks every repository calls from `.github`.
- [Testing Strategy](Testing-Strategy.md): the sizes of test, and what to do with a flaky one.
- [Branch Protection](../operations/Branch-Protection.md): the rulesets that require the checks.
- [Repository Settings](../operations/Repository-Settings.md): the Actions settings behind these
  rules.
- [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md): the branches, promotions and
  hotfixes.
- [Releases & Versioning](Releases-&-Versioning.md): the tags, the release steps and rolling back.
- [Database Changes & Migrations](Database-Changes-&-Migrations.md): how a deploy runs a schema
  change.
- [Conventional Commits](Conventional-Commits.md): the sign-off that the sign-off check reads.
- [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md): how a pull request merges, and
  code owners.
- [Security & Secrets](../operations/Security-&-Secrets.md): the secrets a workflow uses, and
  secret scanning.
- [Dependency Management](../operations/Dependency-Management.md): keeping action pins and
  dependencies current.
- [Performance & Reliability](../operations/Performance-&-Reliability.md): service level objectives
  and error budgets.
- [Observability](../operations/Observability.md): the logs, metrics and traces that show how a
  deploy behaves.
- [Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md): when a deploy
  harms users.

---

<div align="center">

**Integrate daily, pin every input, and let only the pipeline deploy.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
