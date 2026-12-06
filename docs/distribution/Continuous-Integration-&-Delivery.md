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
nothing, such as one that holds only documents, deploys nothing, so only the rules for checks apply
to it. A library ships by publishing to a package registry, as
[Releases & Versioning](Releases-&-Versioning.md) describes, and the rules here for building and
credentials still hold.

### The Terms

- **Continuous integration**: everyone merges small changes into the shared branch at least daily,
  and the pipeline checks each one.
- **Continuous delivery**: every change that passes the pipeline is ready to reach production
  whenever a person decides.
- **Continuous deployment**: every change that passes the pipeline reaches production with no
  person deciding.
- **Artifact**: what a build produces, such as a package, a container image or a folder of static
  files. A release's artifacts are its assets.
- **Candidate**: what `Preview` holds, deployed and validated before it is promoted into `Release`.
- **Environment**: a place an artifact runs, such as `Preview`, and the GitHub setting of that name
  that guards deploys to it.

This account practices continuous delivery. A promotion into `Preview` deploys there. A release
deploys to `Release` once a person publishes it, as
[Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md) and
[Releases & Versioning](Releases-&-Versioning.md) describe.

---

## ✅ Continuous Integration

### What Every Change Runs

Every push to any branch, and every pull request, runs `make setup`, then `make lint`, `make test`
and `make build`. [Environment & Technologies](../introduction/Environment-&-Technologies.md)
defines these targets, so a person, an agent and the pipeline run the same commands. A workflow
calls them, and never repeats their work in steps of its own.

- **Run them before you push.** The pipeline's run is the one that counts: a fresh runner, with
  dependencies installed from the lockfile, gives every change the same reference environment.
- **A pull request is checked as merged.** Its checks run on the result of merging it into its base
  branch, not on its branch alone.
- **Other standards add checks**, such as a secret scan, to the same pipeline.
  [Required Checks](#required-checks) lists the ones a merge needs.
- **The workflows are code.** They live in the repository and change by pull request, reviewed like
  any other change.

### Fast Feedback

The checks on a change report within about ten minutes, while the change is still fresh in your
mind.

- **Run checks in parallel**: lint, test and build as separate jobs, with a matrix only across the
  platforms and versions the project supports.
- **Cache dependencies**, keyed on the lockfile. A run with an empty cache must pass and give the
  same result.
- **Cancel a pull request's run when a later push supersedes it.** A run on a branch is never
  cancelled or replaced, so every merge is checked.
- **Set `timeout-minutes` on every job**, so a hung job fails at a limit you chose, not at GitHub's
  default of hours.
- **Catch each fault as early as you can.** When a later stage finds one, add a test to the earliest
  stage that could have caught it.

### Where Each Test Runs

[Testing Strategy](Testing-Strategy.md) sizes each test by what it may use. Each size runs at the
first stage that can give it what it needs:

| Stage                       | Where it runs                         | What it runs                                                                                   |
| :-------------------------- | :------------------------------------ | :--------------------------------------------------------------------------------------------- |
| Every push and pull request | A fresh runner                        | `make test`: the small and medium tests, and the large tests that need no deployed environment |
| Each deploy to `Preview`    | Against the deployed `Preview`        | The smoke test, then the large tests that need a deployed environment, given its address       |
| Each deploy to `Release`    | Against production                    | The smoke test, then a watch on the service level objectives                                   |
| On a schedule               | The default branch, on a fresh runner | What takes too long for `make test`, such as a long generated run                              |

### When A Check Fails

- **A failed check on a long-lived branch comes before any other work.** Whoever merged the change
  fixes it or reverts it.
- **Revert when a fix takes longer than about ten minutes**, then fix the change on its topic
  branch.
- **A re-run diagnoses a failed check, and never fixes one.** A check that passes and fails on the
  same code is a bug, handled as [Testing Strategy](Testing-Strategy.md#-flaky-tests) sets out for
  flaky tests.

### Required Checks

A pull request into the default branch or `Development` merges only once these checks pass.
[Branch Protection](../operations/Branch-Protection.md#-required-checks) requires each one by the
name its job reports:

| Check                | Job                        | What the job runs                                                                                           |
| :------------------- | :------------------------- | :---------------------------------------------------------------------------------------------------------- |
| Lint, test and build | `lint`, `test` and `build` | `make setup`, then its own target                                                                           |
| Dependency review    | `dependency-review`        | GitHub's dependency review action, which fails when the change adds a dependency with a known vulnerability |
| Secret scanning      | `secret-scan`              | A secret scanner, such as gitleaks, over every commit the pull request adds                                 |
| Sign-off             | `sign-off`                 | A check that every commit the pull request adds ends with its author's `Signed-off-by:`                     |

GitHub offers dependency review only to a personal account's public repositories. A private
repository has no `dependency-review` job, and its ruleset leaves that check out.

- **Each check is a job of its own**, so GitHub Actions reports it. A check created through the API
  with the workflow's token can stay Expected, though it passed.
- **Keep each job's name.** A ruleset requires a check by its name, so rename a job only as
  [Branch Protection](../operations/Branch-Protection.md) sets out.
- **A required job that needs another job runs with `if: always()`**, and fails unless each job it
  needs succeeded. Otherwise a failure upstream skips it, and a skipped job may not block the merge.

One workflow that reports the lint, test, build and dependency review checks, under the security
rules below:

<details>
<summary>A continuous integration workflow</summary>

```yaml
name: Integration

on:
  push:
  pull_request:

# Grant nothing by default: each job asks for what it needs.
permissions: {}

concurrency:
  # One group per pull request, so a later push cancels the run it supersedes.
  # Any other run gets a group of its own, so nothing cancels it.
  group: ${{ github.workflow }}-${{ github.event_name == 'pull_request' && github.ref || github.run_id }}
  cancel-in-progress: true

defaults:
  run:
    # Stop at the first failing command, inside pipes too.
    shell: bash

jobs:
  check:
    # Each job reports under the name of the check it runs: lint, test or build.
    name: ${{ matrix.target }}
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      # Read the code, and nothing else.
      contents: read
    strategy:
      fail-fast: false
      matrix:
        target: [lint, test, build]
    steps:
      # A full commit SHA, with the version it carries in the comment.
      - uses: actions/checkout@<full-commit-sha> # <version>
        with:
          persist-credentials: false
      - run: make setup
      - env:
          TARGET: ${{ matrix.target }}
        run: make "$TARGET"

  dependency-review:
    # It compares a pull request with its base, so it runs on pull requests alone.
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      # Read the code, and nothing else.
      contents: read
    steps:
      - uses: actions/checkout@<full-commit-sha> # <version>
        with:
          persist-credentials: false
      - uses: actions/dependency-review-action@<full-commit-sha> # <version>
```

</details>

---

## 🚀 Continuous Delivery

### From Branch To Environment

| When                                    | The pipeline                                                      | Deploys to            |
| :-------------------------------------- | :---------------------------------------------------------------- | :-------------------- |
| A push to any branch, or a pull request | Runs the checks                                                   | No environment        |
| A promotion merges into `Preview`       | Runs the checks, then builds, deploys and validates the candidate | `Preview`             |
| A version tag is pushed on `Release`    | Builds the release from the tag, and drafts it                    | No environment        |
| A person publishes the release          | Deploys the release's assets                                      | `Release`: production |

A repository may give `Development` an environment of its own, deployed the same way as `Preview`.

### Build Repeatably

Every build runs from version control on a fresh runner, with every tool, action and dependency
pinned. The same tree then builds the same artifact every time, as
[Make Every Build Repeatable](../introduction/Guiding-Principles.md#make-every-build-repeatable)
asks. That is how what `Preview` validated is what ships: a release is built again from the same
tree, never carried over from `Preview`.

- **A release builds from its tag.** CI builds the assets from the signed tag on `Release`. It
  attaches them, with their SBOMs and attestations, to a draft release that a person publishes.
  [Releases & Versioning](Releases-&-Versioning.md#-cutting-a-release) sets out each step.
- **The tag's tree is the tree `Preview` validated.** A promotion squash-merges `Preview` into
  `Release`, which gets a commit of its own but the same files. Before you tag a promotion,
  `git diff --quiet origin/Preview origin/Release` confirms it: it exits with 0 only when they
  match.
- **A hotfix skips `Preview`.** Its pull request's checks are its validation, as they are for every
  fix once `Release` is the default branch.
- **A build that ships nothing is a check.** Outside a deploy or a release, `make build` proves the
  tree still builds, and its output is discarded.
- **Configuration comes from the environment.** What differs between `Preview` and `Release` is set
  on each environment and read at deploy or run time, never built in.
- **Deploy from a release or a registry, never from a workflow artifact.** GitHub deletes those
  once the repository's retention period ends, and a rollback may need one later.

### Deploy Only From The Pipeline

Every deploy runs in the pipeline, from a workflow in the repository. Nothing deploys from a laptop,
a cloud console or a script run by hand, and no `make` target deploys. A person decides, and the
pipeline acts.

- **One set of deploy steps.** `Preview` and `Release` deploy through the same steps; only the
  environment's configuration differs.
- **Steps that are safe to repeat.** Each step leaves the same result whether it runs once, or again
  after a failure.
- **Infrastructure and configuration too.** Changes to them ship from files in the repository,
  through the pipeline, so any environment can be rebuilt from version control.
- **A person deploys by promoting, publishing or dispatching.** To deploy an earlier release, run
  the deploy workflow by hand (`workflow_dispatch`) on that release's tag. The environment's rules
  still apply.
- **Deploy only verified assets.** The deploy to `Release` checks each asset against its release,
  as [What A Release Ships](Releases-&-Versioning.md#-what-a-release-ships) shows, and stops at any
  mismatch.
- **`Preview` mirrors `Release`** as closely as the project allows: the same kind of infrastructure,
  with production-like configuration, so a fault shows there first.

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
- **One deploy at a time.** Each deploy job takes a concurrency group named for its environment,
  without `cancel-in-progress`, so a deploy never stops halfway.
- **A reviewer guards `Release` once a second maintainer joins.** It then requires one, with
  self-review prevented, where the repository's plan offers it. While one maintainer works alone,
  publishing the release is the approval.
- **On GitHub Free, a private repository has no environments.** Its deploy job checks the branch or
  tag itself, and keeps its secrets as [Security & Secrets](../operations/Security-&-Secrets.md)
  sets out.

### Verify Every Deploy

- **Smoke test it.** After each deploy, the pipeline checks that the service starts, answers and
  reports the commit it was built from. The deploy fails if it does not.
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

Deploying puts a version in an environment; releasing lets users reach it. Keep the two apart where
you can, so a release can be undone without a deploy.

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

- **Roll back through the pipeline.** Turn the flag off, move blue-green traffic back, or run the
  deploy workflow on the previous release's tag, which deploys that release's own assets again.
- **Never patch a running system by hand.** A fix reaches production the way every change does.
- **Roll back without waiting, where the platform allows.** A failed smoke test, or a canary that
  drifts from the rest, undoes its deploy automatically.
- **Treat a deploy that harmed users as an incident**, as
  [Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md) sets out.

---

## 🔐 Securing The Pipeline

A workflow that deploys can change production, so whoever controls a workflow controls what ships.
These rules cover how a workflow is written, pinned and given its permissions.
[Security & Secrets](../operations/Security-&-Secrets.md) covers the secrets it uses.

### Tokens & Permissions

- **Grant nothing by default.** Each workflow opens with `permissions: {}`, and each job grants only
  the scopes it needs, with a comment saying why.
- **Grant `id-token: write` only to a job that signs in to a cloud or a registry, or attests an
  artifact.** It lets the job request an OpenID Connect token, and grants nothing else.
- **Reach a cloud by OpenID Connect, never with a long-lived key**, and handle every other secret as
  [Security & Secrets](../operations/Security-&-Secrets.md) sets out.
- **Keep the token from later steps.** Check out with `persist-credentials: false`, so no later step
  reuses the token through Git, unless one must push.
- **Back these rules with the repository's Actions settings**, as
  [Repository Settings](../operations/Repository-Settings.md#-actions) sets out.

### Actions From Other Repositories

- **Pin every action and reusable workflow from another repository to a full commit SHA**, GitHub's
  own included, with its version in a comment. A tag can be moved; a commit cannot.
- **Take the SHA from the action's own repository**, never from a fork of it.
- **Lock them where GitHub offers it.** A workflow dependency lockfile also pins every action that
  an action calls. It leaves out reusable workflows, so pin those by SHA.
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

- **Check pull requests on the `pull_request` event.** A run for a fork gets a read-only token and
  no secrets, and GitHub runs Dependabot's pull requests the same way.
- **Never check out, build or run a pull request's code in a run that holds secrets or a write
  token.** Runs on `pull_request_target`, `workflow_run` and comment events can hold both. That
  includes running a `make` target, since the pull request controls the `Makefile`.
- **Never set `allow-unsafe-pr-checkout`.** `actions/checkout` refuses to check out a fork's pull
  request on `pull_request_target` and `workflow_run`, and that input lifts the refusal.
- **Avoid `pull_request_target`.**
  [Repository Settings](../operations/Repository-Settings.md#-actions) keeps GitHub's policy that
  blocks it in public repositories.
- **Treat what a pull request's run produced as data.** No later workflow runs an artifact, a cache
  or an output from it.
- **Pass untrusted text through `env:`.** A title, a branch name or a comment reaches a `run:` step
  only as an environment variable, never through `${{ }}` in the script.
- **Read an outside contributor's pull request before you approve its run.** In a public
  repository, Repository Settings holds every such run until a maintainer approves it.

### Runners, Caches & Provenance

- **Run on GitHub-hosted runners.** Each job gets a fresh, isolated machine, discarded after it. A
  public repository never uses a self-hosted runner, since anyone can open a pull request.
- **Build what deploys or ships without a cache.** The jobs that build the candidate and the release
  set `cache-mode: none`, so no poisoned cache can change what ships.
- **Attest in the job that builds.** In a public repository, the release build attests each asset
  with GitHub's artifact attestations, which meets SLSA Build Level 2. Building in a reusable
  workflow can meet Level 3.
- **Check the workflows themselves**: lint them with a checker such as actionlint, and scan them
  with a security audit such as zizmor or CodeQL.
- **Give the workflow files a code owner once a second maintainer joins**, so no change to the
  pipeline merges unreviewed. [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) covers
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
DORA finds that precise data is often not worth that first investment.

---

## 🔗 See Also

- [Standards Index](../README.md): every standard on this account.
- [Guiding Principles](../introduction/Guiding-Principles.md): why every build is repeatable, every
  change has a way back, and delivery is measured.
- [Environment & Technologies](../introduction/Environment-&-Technologies.md): the `make` targets
  every pipeline runs.
- [Testing Strategy](Testing-Strategy.md): the sizes of test, and what to do with a flaky one.
- [Branch Protection](../operations/Branch-Protection.md): the rulesets that require the checks.
- [Repository Settings](../operations/Repository-Settings.md): the Actions settings behind these
  rules.
- [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md): the branches, promotions and
  hotfixes.
- [Releases & Versioning](Releases-&-Versioning.md): the tags, the release steps and rolling back.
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

The sources behind it:

- [Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html), by Martin
  Fowler: the practice, the ten-minute build and fixing a broken build first.
- [Continuous Delivery Patterns](https://continuousdelivery.com/implementing/patterns/), by Jez
  Humble: the deployment pipeline, and deploying the same way everywhere.
- DORA's [Continuous Integration Capability](https://dora.dev/capabilities/continuous-integration/),
  [Continuous Delivery Capability](https://dora.dev/capabilities/continuous-delivery/),
  [Deployment Automation](https://dora.dev/capabilities/deployment-automation/) and
  [Software Delivery Metrics](https://dora.dev/guides/dora-metrics/).
- GitHub's [Secure Use Reference](https://docs.github.com/en/actions/reference/security/secure-use),
  [Securely Using pull_request_target](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target),
  [Script Injections](https://docs.github.com/en/actions/concepts/security/script-injections) and
  [Workflow Dependency Lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles).
- GitHub's [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect),
  [Deployments And Environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments),
  [Managing Environments For Deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments),
  [Viewing Deployment History](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/view-deployment-history)
  and [Artifact Attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations).
- GitHub's [Workflow Syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax),
  [Control Workflow Concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency),
  [Dependency Caching Reference](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching)
  and [Dependency Review](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review).
- GitHub's [Troubleshooting Required Status Checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks):
  when a required check passes, waits or is skipped.
- [SLSA Build Track Basics](https://slsa.dev/spec/latest/build-track-basics): the levels of build
  integrity.
- [Patterns For Managing Source Code Branches](https://martinfowler.com/articles/branching-patterns.html),
  by Martin Fowler: why a promotion carries exactly what was tested.
- [Blue Green Deployment](https://martinfowler.com/bliki/BlueGreenDeployment.html),
  [Canary Release](https://martinfowler.com/bliki/CanaryRelease.html) and
  [Dark Launching](https://martinfowler.com/bliki/DarkLaunching.html), on martinfowler.com.
- [Feature Toggles](https://martinfowler.com/articles/feature-toggles.html), by Pete Hodgson.
- [Canarying Releases](https://sre.google/workbook/canarying-releases/), in Google's Site
  Reliability Workbook.
- [Config](https://12factor.net/config), from The Twelve-Factor App: configuration kept in the
  environment.

---

<div align="center">

**Integrate daily, pin every input, and let only the pipeline deploy.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
