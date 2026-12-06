<!--
title: '🚢 RELEASES & VERSIONING'
description: 'How every repository on this account numbers, tags, describes, ships and rolls back a release. Read it before you cut a release, write release notes or deprecate anything others depend on.'
type: standard
keywords: [semver, semantic versioning, calver, changelog, release notes, git tag, rollback, deprecation]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🚢 RELEASES & VERSIONING

<a name="top"></a>

**How a change becomes a numbered, signed and documented release, and how one is undone.**

_A published version names the same thing forever._

</div>

---

## 💡 What It Covers

Every repository on this account whose work others install, run, call or deploy releases it this
way. That covers a package, a GitHub Action, a command-line tool, an application and a service.

A release is one version of the code on `Release`, named by a signed tag. It is published as a
GitHub release, with its notes and everything built from it. This standard sets the version number,
the tag, the notes, what a release ships, deprecation and rollback. How a change reaches `Release`
is set in [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md), and how it is built
and deployed in [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md).

---

## 🔢 Version Numbers

Anything others depend on follows [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html)
(SemVer): a library, a package, a GitHub Action, a command-line tool or an API. Its version is
`MAJOR.MINOR.PATCH`, and its README says it follows SemVer, so users know what each number promises.

- **Declare the public API** in the code or the documentation: the functions, commands, options,
  inputs, outputs, file formats and settings others rely on. What it leaves out may change in any
  release.
- **A change is breaking when a user must change to keep working.** Removing or renaming part of
  the public API breaks it, and so does changing what it accepts, returns or does by default.
- **Each number only grows**, compared as a number, so `1.10.0` follows `1.9.0`. A version is never
  reused.
- **Every build records its version and commit**, so a downloaded file or a running service can say
  what it is.

The changes since the previous release set the next version, and their Conventional Commits say
which change is which ([Conventional Commits](Conventional-Commits.md)):

| Change since the previous release                                                        | Bump       | Example                                      |
| :--------------------------------------------------------------------------------------- | :--------- | :------------------------------------------- |
| A breaking change: `!` after the type or scope, or a `BREAKING CHANGE:` footer, any type | MAJOR      | `feat(api)!: require a token on every route` |
| A feature (`feat`), or anything in the public API marked deprecated                      | MINOR      | `feat(search): add date filters`             |
| Any other change to what ships, such as `fix`, `perf` or `refactor`                      | PATCH      | `fix(auth): refresh expired tokens`          |
| Nothing that ships, such as `docs`, `test` or `ci` alone                                 | No release | `ci(build): cache the toolchain`             |

The largest bump wins. A MINOR resets PATCH to `0`, and a MAJOR resets both. A dependency update
counts as what it changes for your users: a fix is a PATCH, a feature a MINOR and a break a MAJOR.

### Initial Development

Major version zero is for initial development, and anything in it may change at any time. Start
at `0.1.0`. Until `1.0.0`, a breaking change bumps MINOR and anything else bumps PATCH, which is how
npm and Cargo read a `0.y.z` range. Release `1.0.0` once anyone runs it in production or builds on
its API.

### Pre-Releases

A candidate others test before the release may carry a pre-release version: `1.4.0-rc.1`, then
`1.4.0-rc.2`. It sorts before `1.4.0`, promises no compatibility, and is marked as a pre-release on
GitHub.

### Calendar Versions

An application or service that nothing depends on by version may use
[Calendar Versioning](https://calver.org/) (CalVer) instead. Its version is `YYYY.M.MICRO`: the
year and month of the release, then a count that starts at `0` each month, such as `2026.12.0`, then
`2026.12.1`. Leave the month unpadded, so the version stays valid SemVer and sorts like one.

CalVer says nothing about breaking changes, so anything with a public API stays on SemVer. The API a
service offers keeps its own version, as
[API Design & Versioning](../technical/API-Design-&-Versioning.md) sets out. A repository chooses
its scheme at its first release and keeps it.

---

## 📌 Tags

Each release is one annotated, signed tag, named `v` and the version: `v1.4.0`. The `v` belongs to
the tag's name; the version is `1.4.0`, which is what manifests and registries carry.

- **Annotated and signed.** `git tag -s` signs the tag with the SSH or GPG key that signs your
  commits, and GitHub shows it as Verified. Annotated tags are Git's tags for releases, and
  `git describe` skips lightweight ones by default.
- **On `Release`, after the merge.** Tag the commit that the merge left on `Release`: a promotion
  from `Preview`, a hotfix, or a fix once `Release` is the default branch. A pre-release tag goes
  on the `Preview` commit it was built from.
- **Nothing but the version.** No branch name, date or commit hash goes in a tag: the release
  records them.
- **The version's source of truth.** A manifest that holds the version, such as `package.json`,
  takes it from the tag when the build runs. Where the version must be committed, a check fails the
  release when the two differ.
- **Protected.** Turn on release immutability, so the tag of a published release cannot move or be
  deleted ([What A Release Ships](#-what-a-release-ships)). A tag ruleset on `v*.*.*` blocks
  updating and deleting every version tag ([Branch Protection](../operations/Branch-Protection.md)).

Tag from an up-to-date `Release`, then push that one tag. Never push with `--tags`, which pushes
every tag in your clone:

```bash
git switch Release
git pull --ff-only
git tag -s v<version> -m "Release <version>"
git push origin tag v<version>
```

`git tag -v v<version>` checks the signature. With no release workflow, create the draft release
from the pushed tag by hand:

```bash
gh release create v<version> --verify-tag --draft --generate-notes
```

`--verify-tag` stops the command when the tag is missing. Without it, `gh` creates the tag from the
default branch, which is not `Release` while the repository is in development.

> [!CAUTION]
> A pushed version tag never moves, and is never deleted or reused. Git never changes a tag
> someone has already fetched, so two people would hold different code under one version. A wrong
> tag is answered with the next version.

A repository that publishes a GitHub Action may also keep a major tag, such as `v2`, tied to no
release. It moves to each release in its line, as GitHub's guide for actions describes. Move it with
`git tag -f -s v2 -m "Move v2 to v<version>"` on the release's commit, then push it alone with
`git push --force origin tag v2`. It is the only tag that moves, and `v*.*.*` leaves it free.

---

## 📝 Release Notes & Changelog

Every release has notes, written for the people who install it: what changed for them, never a dump
of the commit log.

The notes are drawn from the pull requests merged since the previous release. Each pull request is
squash-merged, so its title becomes one Conventional Commit, and that title is the line a reader
sees. Write it for them, as [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) sets
out.

The notes open with a summary a person writes: what changed for the reader, whether to upgrade, and
anything they must do. The changes follow, grouped by kind, in this order:

1. **Breaking changes**, each with the steps to move.
2. **Deprecations**, each with its replacement and the MAJOR that removes it.
3. **Security fixes**, each linked to its security advisory
   ([Security & Secrets](../operations/Security-&-Secrets.md)).
4. **Features**, then **fixes**, then **performance**: `feat`, `fix` and `perf`.
5. **Everything else a user can see**, such as reverts, documentation and dependency updates.

An empty group is left out, and so are changes no user can see: tests, CI, formatting and
refactoring.

A tool gathers the changes: a changelog tool that reads the Conventional Commits, or GitHub's
generated release notes. GitHub's list the merged pull requests, credit the contributors and link
the full changelog, and `.github/release.yml` sorts them into these groups by label
([Repository Labels](../references/Repository-Labels.md)). Either way, a person writes the summary
and reads every line before the release is published.

The releases page is the changelog: one entry for every version, each with its date. A repository
whose package is installed from a registry may also keep `CHANGELOG.md`, generated from the same
commits in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) form. A release page stays
on GitHub, while the file goes wherever the code goes. Notes stay open to correction: when one
missed a breaking change, add it.

---

## 🚀 Cutting A Release

Release often, in small batches: the fewer changes a release carries, the cheaper it is to roll
back.

1. **Promote** `Development` into `Preview` by pull request, and try the candidate there.
2. **Choose the version** from the changes since the previous tag, by the
   [bump table](#-version-numbers). A tool that reads Conventional Commits may propose it, and a
   person confirms it.
3. **Promote** `Preview` into `Release` by pull request, with the checklist below in its
   description.
4. **Tag** the merged commit on `Release` and push the tag, as [Tags](#-tags) shows.
5. **Build**: CI builds the assets from the tag, with every tool and dependency pinned, so the tree
   `Preview` validated builds the same way again. It attaches them, with their SBOMs and
   attestations, to a draft release with generated notes.
6. **Publish**: write the summary, check every group and every asset, then publish the draft.
7. **Watch** the release where it runs, ready to roll it back.

A person signs the tag and publishes the release, and CI builds and drafts, so no signing key ever
lives in CI.

The checklist, to copy into the promotion pull request:

- [ ] Every check is green on `Preview`, and the candidate works where it will run.
- [ ] The version matches the changes since the previous release.
- [ ] Every breaking change and deprecation has its steps written down for the notes.
- [ ] The previous release can be deployed again, and works with any data this one changes.
- [ ] Someone who can roll back will watch the release after it ships.

### Hotfixes

A fix that cannot wait for the next promotion goes straight to `Release`:

1. Branch `hotfix/<topic>` from `Release`.
2. Make the smallest change that fixes it, with a test that fails without it.
3. Open a pull request into `Release`. Once it merges, tag the next version, a PATCH under SemVer,
   and release it as above.
4. Merge `Release` back into `Development` by pull request at once, so every later release keeps
   the fix.

A hotfix carries one fix, and anything else waits for the next promotion.

---

## 📦 What A Release Ships

A published release carries:

- **The signed tag and the notes**, with the source archives GitHub adds to every release.
- **The assets**, built by CI from the tagged commit, never on a laptop, and each named with its
  version.
- **A checksum for each asset.** GitHub computes every asset's SHA-256 digest at upload and shows
  it beside the asset. An asset also offered for download elsewhere ships with a checksums file,
  such as `SHA256SUMS`.
- **A software bill of materials (SBOM)** for each compiled asset and container image: the list of
  every component built into it, in SPDX or CycloneDX.
- **Attestations**, in a public repository: GitHub's artifact attestations sign the provenance of
  each asset and its SBOM. Anyone checks one with `gh attestation verify`.
- **The license**, where the repository has one. GitHub's source archives hold it, and every
  archive you build includes it.

Turn on release immutability in every repository that publishes releases
([Repository Settings](../operations/Repository-Settings.md)). Once a release is published, its tag
and assets cannot change, and its tag name cannot be used again. GitHub also records a signed
release attestation of the tag, the commit and every asset. The title and notes stay editable.

> [!IMPORTANT]
> Immutability starts at publishing, so build every release as a draft, attach every asset, and only
> then publish it.

The README says how to verify a release. `gh release verify v<version>` checks the release, and
`gh release verify-asset v<version> <file>` checks a downloaded file against it.

A package goes to its registry from CI, as part of the same release. Publish by trusted publishing
wherever the registry offers it: the registry trusts the workflow's short-lived identity, so no
long-lived token is stored ([Security & Secrets](../operations/Security-&-Secrets.md)). A publish
that fails fails the release, and never passes quietly.

---

## ⏳ Deprecation

Nothing in a public API disappears without warning. To retire part of it:

1. **Ship the replacement first**, or in the same release.
2. **Mark the old part deprecated in a MINOR release**, as SemVer requires. The notes and the
   documentation name its replacement and the MAJOR that removes it. Where the language or tool
   allows, using it shows a warning.
3. **Keep both for at least one MINOR release**, and longer for anything widely used, so users move
   in their own time.
4. **Remove it only in a MAJOR release**, listed under breaking changes with the steps to move.

A repository on CalVer has no MAJOR to wait for: its README states a notice period, and removal
waits for it. How an API tells its callers about a deprecation is set in
[API Design & Versioning](../technical/API-Design-&-Versioning.md).

---

## 🧯 Rolling Back

**Roll back first, and find the cause second.** When a release breaks something, or seems to,
deploy the previous release again, from its own assets rather than a rebuild, then investigate. A
hurried fix on top of a broken release takes you further from a state you know works.

Roll forward with a [hotfix](#hotfixes) only when going back would do more harm, such as when the
release changed data the previous version cannot read. A package others install has no deploy to
undo: its way back is the next version, with the broken one marked.

Every release keeps its way back:

- **The previous release stays deployable.** Never delete a release, a package version or an image
  you may need to go back to.
- **A data change ships in steps.** First comes a release that works with the data before and
  after the change, then the change itself, then the release that needs it. Either release can then
  roll back without undoing the data.
- **Rollbacks are rehearsed.** When none has happened for a while, roll back a healthy release on
  purpose, and fix whatever gets in the way.

Then:

1. **Fix the cause**: revert the pull request that caused it, or fix it, and release the next
   version.
2. **Mark the broken version** with a warning at the top of its notes. Yank or deprecate it in its
   package registry, so installers skip it or warn about it. A `CHANGELOG.md` marks it `[YANKED]`.
3. **Undo a misnumbered break.** When a MINOR or PATCH broke something, release a version that
   restores compatibility, and save the break for the next MAJOR.

An outage a release causes is an incident:
[Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md) sets out who
leads it, who is told and how it is reviewed.

---

## 🔗 See Also

- [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md): the branches, and how a change
  is promoted to `Release`.
- [Conventional Commits](Conventional-Commits.md): the commit types a version and its notes are
  read from.
- [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md): the titles that become the
  notes.
- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): the pipeline that
  builds, attests and deploys a release.
- [Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md): what happens
  when a release causes an incident.
- [API Design & Versioning](../technical/API-Design-&-Versioning.md): an API's own versions, and how
  it signals a deprecation.
- [Dependency Management](../operations/Dependency-Management.md): how this account chooses and
  updates the versions it depends on.
- [Branch Protection](../operations/Branch-Protection.md): the rulesets that guard `Release` and the
  version tags.
- [Repository Settings](../operations/Repository-Settings.md): where release immutability is turned
  on.

The sources behind it:

- [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html), and its FAQ on deprecation, the
  `v` prefix and `0.y.z`.
- [Calendar Versioning](https://calver.org/): when a date-based version fits, and why it stays
  unpadded.
- [The Conventional Commits specification](https://www.conventionalcommits.org/en/v1.0.0/): how a
  commit maps to a version bump.
- [Keep a Changelog](https://keepachangelog.com/en/1.1.0/): notes for people, and yanked releases.
- [git-tag](https://git-scm.com/docs/git-tag): annotated and signed tags, and why a pushed tag is
  never changed.
- GitHub's [About Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases),
  [Automatically Generated Release Notes](https://docs.github.com/en/repositories/releasing-projects-on-github/automatically-generated-release-notes),
  [Immutable Releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)
  and [Artifact Attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations).
- [Using Immutable Releases And Tags To Manage Your Action's Releases](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/using-immutable-releases-and-tags-to-manage-your-actions-releases):
  the moving major tag.
- [OpenSSF OSPS Baseline](https://baseline.openssf.org/): release identifiers, notes, signed
  checksums, SBOMs and licenses.
- [SLSA Build Track](https://slsa.dev/spec/v1.2/build-track-basics): signed provenance from a hosted
  build.
- [Trusted Publishers For All Package Repositories](https://repos.openssf.org/trusted-publishers-for-all-package-repositories)
  (OpenSSF).
- [Reliable Releases And Rollbacks](https://cloud.google.com/blog/products/gcp/reliable-releases-and-rollbacks-cre-life-lessons)
  (Google) and [Canarying Releases](https://sre.google/workbook/canarying-releases/) (Google SRE):
  roll back first, and keep releases small.
- [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html): expand, migrate and
  contract.

---

<div align="center">

**Number it, sign it, ship it, and keep the way back open.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
