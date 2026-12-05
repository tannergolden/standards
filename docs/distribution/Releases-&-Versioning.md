<!--
title: '🚢 RELEASES & VERSIONING'
description: 'How releases are cut, versioned, and published.'
type: guide
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🚢 RELEASES & VERSIONING

<a name="top"></a>

**Scaling software delivery with semantic precision.**

_Immutable tags. Automated changelogs. Reliable rollbacks._

</div>

---

## 🎯 Our Delivery Philosophy

We treat every production release as a permanent milestone. Our process is designed to ensure that every version is traceable, auditable, and easily reversible if issues arise.

- **Accountability**: Only tag from the `Release` branch after validated promotion.
- **Automation**: Use Conventional Commits to derive version bumps and draft notes.
- **Stability**: Never reuse a version tag or modify a tag once pushed.

---

## 🔢 Versioning Policy (SemVer)

We strictly adhere to `MAJOR.MINOR.PATCH` increments based on the intent of the changes merged since the last milestone.

| Type      | Indicator                      | Impact                                                   |
| :-------- | :----------------------------- | :------------------------------------------------------- |
| **MAJOR** | `feat!:` or `BREAKING CHANGE:` | Incompatible API or structural changes.                  |
| **MINOR** | `feat:`                        | New functionality added in a backward-compatible manner. |
| **PATCH** | `fix:`, `perf:`, `chore:`      | Backward-compatible bug fixes and maintenance.           |

---

## 🏔️ Versioning Milestones

The project lifecycle moves through standardized phases to coordinate testing and integration.

The automated tagging derives the **release level from the version number itself** (not from the branch): versions below `0.7.5` tag as `development`, `0.7.5` and above as `preview`, and `1.0.0` and above as `release`.

| Level           | Version threshold | What it signals                       |
| :-------------- | :---------------- | :------------------------------------ |
| **development** | `< 0.7.5`         | High-velocity integration & features. |
| **preview**     | `>= 0.7.5`        | Feature-complete staging.             |
| **release**     | `>= 1.0.0`        | Final production stable.              |

---

## 🏷️ The Information-Rich Tag

Automated tags are designed to provide maximum context at a glance.

> [!NOTE]
> Format: `v{Version}-{Level}.{YYMMDDHHMM}.g{ShortSHA}` - where `{Level}` is `development`, `preview`, or `release`, computed from the version thresholds above (a manually dispatched tag may carry a branch name instead).
>
> **Example**: `v0.1.0-development.2601072132.g7b3f1a`

> [!IMPORTANT]
> **A Python package that reads its version from git cannot parse this tag on its own.** setuptools-scm, and hatch-vcs, which uses it, stop the build at the first such tag with `Can't parse version from tag`. Tell it where the version is, in `pyproject.toml`:
>
> ```toml
> [tool.setuptools_scm]  # with hatch-vcs: [tool.hatch.version.raw-options]
> tag_regex = '^v(?P<version>\d+\.\d+\.\d+)(?:-.*)?$'
> ```
>
> The newest setuptools-scm also takes it as `regex` under `[tool.setuptools_scm.tag]`, and warns that `tag_regex` is deprecated.

---

## 🗺️ Promotion & Delivery Flow

Our release lifecycle involves intentional environmental handoffs.

```mermaid
flowchart LR
    Exp[Experimental] -- "Base Sync" --> Dev[Development]
    Dev -- "Validation PR" --> Prev[Preview]
    Prev -- "Certified PR" --> Rel[Release]
    Rel -- "Tag vX.Y.Z" --> Rel
```

### The Checklist

- [ ] **Preview** validated: Smoke tests are green; metrics are stable.
- [ ] **SemVer** checked: Type of bump matches the commit history.
- [ ] **Breaking Changes** documented: Migration notes are clear and actionable.
- [ ] **Rollback Verified**: The previous tag is deployable and functional.

---

## 📝 Automated Release Notes

We favor **Commit-Driven Documentation**. Our release workflows parse Conventional Commits and categorize them automatically to ensure our users see a clear, high-signal changelog.

1. **✨ Features** (`feat`)
2. **🐛 Bug Fixes** (`fix`)
3. **🔒 Security** (`security`)
4. **📚 Documentation & Styling** (`docs`, `style`)
5. **⚡ Performance** (`perf`)
6. **♻️ Refactoring** (`refactor`)
7. **⏪ Reverts** (`revert`)
8. **🔧 Miscellaneous** (`chore`, `ci`, `build`)

`test` commits are deliberately skipped from the changelog - they matter to CI, not to release readers.

---

## 🔥 Hotfix Protocol

Emergency fixes bypass the standard path but must maintain strict hygiene.

1. Branch `hotfix/<ticket>` from `Release`.
2. Apply minimal fix + targeted test.
3. PR into `Release` → Merge → Tag Patch (e.g., `v1.4.1`).
4. **Mandatory Back-merge**: Synchronize `Release` into `Development` (and `Preview`) immediately.

---

## ⏪ Rollback & Re-Deploy

- **Revert the PR** that introduced the issue, or
- **Deploy a previous tag**:

```bash
git fetch --tags
git checkout v1.4.0
```

Keep build artifacts for recent tags to enable one-click rollbacks.

---

## 🔐 Compliance & Provenance

- Keep tags **signed** (developer GPG/SSH) or enforce signed commits (recommended).
- Emit **build metadata** (commit SHA, tag, date) into the app/version endpoint (recommended).
- Build **provenance is attested automatically** at publish on public repositories (`actions/attest-build-provenance` in `release-publish.yml`) - verify any artifact with `gh attestation verify`.
- A **CycloneDX SBOM** rides along with every release, attached as `sbom-<tag>.cdx.json` - the dependency inventory the artifacts were built from. It is produced by cataloging the tree rather than by an ecosystem-native tool, so a Go, Rust, or Python release carries one exactly as a JavaScript release does. Best-effort: a repository with no dependency manifests attaches nothing rather than failing the release.
- The **licence** rides along too: `LICENSE`, or `LICENSE.md`, `LICENSE.txt` or `COPYING`, is attached under its own name, so the terms a downloaded asset came under travel with it whatever the licence in git says later (OpenSSF OSPS-LE-03.02).

---

## 🧰 GitHub Actions - Release Workflows

The repository employs a suite of automated workflows to ensure a consistent, traceable, and reliable release process. These workflows handle everything from generating draft release notes to publishing official releases with a clean user-facing `README.md`.

> [!NOTE]
> **Inert in the template repository itself.** In the template, `Development` IS the released version - no releases are drafted or published there. A job-level guard activates this entire chain only in repositories created from the template.

### 1. `release-notes.yml` - Release Notes Drafter

Maintains **one evolving draft release per branch**: weekly (Monday 05:00 UTC) - or on manual dispatch, which bypasses the activity gate (the weekly run skips quietly unless the branch has accumulated **3+ commits** since the last tag) - it computes the next SemVer with git-cliff, prunes the superseded drafts in the branch's tag namespace, and publishes a fresh draft tagged `v<next>-<branch>.next`. Set the final tag in the release form when you publish, and replace the hidden ✍️ SUMMARY prompt at the top of the draft with two or three sentences for the people who install it: what changed for them, whether to upgrade, and anything they must do. The sections under it are drawn from the commit log, which is a record of the work, not a summary of the release. The closing thanks names contributors by GitHub username, which git-cliff reads through the pull request list; where the job cannot read that list (a private repository, since the job asks for no pull-request scope, or one with pull requests turned off), the draft is written without the thanks and the run says so in a notice. `release-publish.yml` does the same for the notes it writes.

### 2. `release-publish.yml` - Publish Release

Core workflow for creating official releases and attaching artifacts. Its `release` job declares no deployment environment, and a stub that calls a reusable workflow cannot add one, so what gates a release is the `Release` branch ruleset rather than environment reviewers; Settings → Environments is where the `preview` deploy takes its reviewers and secrets. Publishing a drafted release builds and attaches artifacts while keeping the drafted notes; a manual `workflow_dispatch` computes the version and changelog itself, and **skips quietly when fewer than 5 commits have landed since the last tag** - so a hand-dispatched run that appears to do nothing usually just hasn't met the threshold. A manual run creates its tag at the commit it built. GitHub can refuse the workflow token that for a commit behind the default branch, and the release step then fails with a 403: dispatch it from the default branch, or publish a draft by hand so the tag exists first. At packaging time it also produces a **release-ready README**: anything between `<!-- internal:start -->` and `<!-- internal:end -->` markers is stripped from the copy attached to the release. The README in git is never modified - cleaning happens in the artifact only, so long-lived branches never diverge over presentation.

### 3. `publish-package.yml` - Publish To A Registry

A GitHub Release and a package release are **not the same thing**. `release-publish.yml` cuts a tag and attaches a tarball, which is the whole deliverable for a project consumed by tag. It is not the deliverable for a library: nobody runs `npm install` against a GitHub tarball. This workflow covers the second half - npm, PyPI, crates.io, and any OCI registry (GHCR by default) - as four independent, opt-in jobs.

Three behaviours are worth knowing before you wire it up:

- **An opt-in job with no credential fails; it does not skip.** Everywhere else in these standards a missing secret degrades quietly. Here it would mean a green check over a release that never reached the registry, which is the worst thing this workflow could do.
- **Already-published is a no-op, not an error.** Each job asks the registry first, so re-running after fixing an unrelated step does not need anyone to reason about which half already happened.
- **`dry-run` is a real rehearsal.** It builds, validates, and packages exactly as a live run does, and stops before the write. Use it before the first publish and after any change to the stub.

npm and crates.io publish through **trusted publishing**: the job exchanges the run's OIDC identity for a credential that lives minutes, so the repository stores no registry secret at all. Set it up once per package:

- **Name the calling workflow.** The trusted publisher on npmjs.com or crates.io names the repository and the workflow file that calls this one, such as `release.yml`, never `publish-package.yml`. On npm, its allowed actions must include `npm publish`.
- **Publish the first version with a token.** Both registries offer a trusted publisher only for a package that already exists, so `NPM_TOKEN` or `CARGO_REGISTRY_TOKEN` carries the first version. Delete the secret once the trusted publisher works.
- **npm needs npm 11.5.1 or later.** Node 22 ships npm 10, so set `node-version: '24.x'` in the stub. The job says so before it builds anything. npm is removing direct publishing with a token, announced for January 2027.
- **PyPI still needs `PYPI_API_TOKEN`.** PyPI refuses trusted publishing from a reusable workflow ([pypi/warehouse#11096](https://github.com/pypi/warehouse/issues/11096)). Without the token, the job tries anyway and reports PyPI's refusal.

### 4. `release.yml` - Cut Release, For A Repository Consumed By Tag

An action, a reusable workflow or a kit is not installed; it is pinned, and the pin is a **moving major tag**: `@v1` follows every release in the line, so a fix reaches every consumer on their next run with nobody editing a workflow. `release-publish.yml` cannot produce that tag - its information-rich `vX.Y.Z-branch.<stamp>` is right for a deliverable that is downloaded and wrong for one that is resolved - so a repository consumed by tag calls **`release.yml`** from a stub of its own instead. One dispatch names `vX.Y.Z`; the run refuses a commit that is not already on the default branch and a version that does not move forward within its major, and a version of an earlier major on a commit that holds a later one's release: once the default branch holds `v2`, a `v1` fix is cut from a `v1.x` branch, which the integration ruleset protects. It then proves the candidate with the files a consumer resolves (`required-files`) and the check that shows it works (`check-command`), then tags the version, force-moves the major, publishes the release with generated notes, and prunes the release pages it superseded and keeps every tag. Tags are lightweight, so what GitHub verifies is the commit. A version tag is never moved or deleted, so a version pin lasts for good and is the one a consumer rolls back to; the major moves by the release alone. A pin fixes the file it names, and the actions and workflows that file calls follow the major line whatever the pin. A repository whose own consumers read a release page at a full version, such as a hub a machine installs from by version, passes `keep-versions: true`, and every page it publishes stays.

Called, never copied: the guards are the point, and a copy stops receiving them. The stub is a dozen lines, shown in the [workflow inventory](../../.github/workflows/README.md#pruning-and-release).

Containers build **one architecture by default and any number natively**. Set `container-platforms: 'linux/amd64,linux/arm64'` and each architecture is built on a runner that _is_ that architecture, then combined into a single manifest list - so `docker pull` resolves correctly on Apple Silicon and Graviton without the image ever being emulated. The conventional alternative, QEMU emulation in one job, is both slow enough to time real builds out and an extra image to trust inside a job holding a registry credential. A single-architecture build skips the fan-out entirely and pushes exactly the tags you asked for.

### 5. `prune-releases.yml` - Prune Releases, By Hand

A published release is the changelog for its version: its page carries the notes, and the tarball and SBOM built for it. So nothing deletes one on its own. The template's release stub runs this prune only as its `prune` task, dispatched by a person, and the dispatch is a dry run until `dry-run` is turned off; it keeps the newest release, deletes the pages before it, and leaves every tag where it is. 🏷️ Cut Release is the exception by design: a repository consumed by tag shows one current release page, so each cut prunes the pages it superseded, and keeps every tag.

---

## ✅ Release Readiness Checklist

- [ ] **Preview** validated: QA smoke green, metrics acceptable.
- [ ] Version set appropriately (SemVer) and communicated.
- [ ] Migration notes (if any) are in **Breaking changes**.
- [ ] Security scans/Software Composition Analysis (SCA) green.
- [ ] Rollback plan: previous tag installable.
- [ ] Owners available to monitor after release.

---

## ❓ Frequently Asked Questions (FAQ)

- **Where do we bump the version?**
  Nowhere by hand: git-cliff computes the next version from Conventional Commit history (`release-notes.yml` drafts it, `release-publish.yml` tags it). `package.json` stays at its seed version and is not the source of truth.

- **How do Conventional Commits map to SemVer?**
  `BREAKING CHANGE` or `!` ⇒ **MAJOR**, any `feat` ⇒ **MINOR**, otherwise ⇒ **PATCH**.

- **Do docs-only changes cause a release?**
  Up to team policy. If you want docs to skip releases, exclude them from bump logic (e.g., no bump when only `docs` since last tag).

---

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/v1/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Released with confidence. Scaled for impact.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
