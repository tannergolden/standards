<!--
title: '📦 DEPENDENCY MANAGEMENT'
description: 'How every repository on this account chooses, adds, updates, audits and removes the code it depends on. Read it before you add a dependency, merge an update or answer a security alert.'
type: standard
keywords: [dependabot, supply chain, lockfile, sbom, vulnerability alerts, license policy, dependency review, open source]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📦 DEPENDENCY MANAGEMENT

<a name="top"></a>

**How this account chooses, adds, updates, audits and removes the code it depends on.**

_Depend on less, know what you depend on, and keep it current._

</div>

---

## 💡 What It Covers

Every repository on this account follows this standard for each of its dependencies: code it builds
or runs with that you did not write. That covers packages, runtimes, container images, GitHub
Actions and copied code, with everything they pull in.

[Guiding Principles](../introduction/Guiding-Principles.md) says why a dependency counts as your
own code. This standard says how you choose one, add it, keep it current, answer its alerts and
remove it.

Dependabot, GitHub's dependency tool, does the routine work, and a person decides what merges.

---

## 🔍 Choosing A Dependency

Prefer the standard library, then a dependency the repository already has. Add one only when
neither does the job, and only after it passes these checks:

| Check           | Passes when                                                                                        | Where to look                                                    |
| :-------------- | :------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------- |
| **Maintenance** | A release and commits within the last 12 months, and ideally more than one maintainer              | The project's repository and its registry page                   |
| **Security**    | No known vulnerability in the version you take, past ones fixed promptly, and a way to report one  | [OSV.dev](https://osv.dev/), and the project's OpenSSF Scorecard |
| **Provenance**  | Signed, or published with an attestation that ties it to its source, where the registry offers one | Its registry page                                                |
| **License**     | Its SPDX identifier is on the [allowlist](#-license-policy)                                        | Its registry page and its license file                           |
| **Size**        | Few transitive dependencies, and no install script without a clear reason                          | The lockfile's diff in the pull request                          |
| **Stability**   | A stable release, not an alpha or a beta, and a stated policy for breaking changes                 | Its version history and changelog                                |
| **Adoption**    | Wide use, so more people watch its security and answer questions about it                          | Its downloads and dependents on the registry                     |

A small library that is finished may go a year without a commit; read its code instead. Say in the
pull request that adds a dependency what you checked, and why it earns its place.

---

## ➕ Adding A Dependency

- **Install it from the project's registry**, through the package manager: the ecosystem's default
  registry, unless the repository's configuration names another. Never install from a download
  link, an archive someone sent or a personal fork.
- **Check that it is the package you meant.** Copy its name from the project's own documentation,
  then check the registry page: the publisher, the linked source repository, its age and its
  downloads. A name close to a popular package's name is a common attack, called typosquatting.
- **Check a name an AI tool suggested the same way.** It may not exist, or an attacker may have
  registered it after seeing tools invent it
  ([Artificial Intelligence](../introduction/Artificial-Intelligence.md)).
- **Commit the lockfile, and change it only through the package manager.** It records the exact
  version of every package, transitive ones included. CI installs from it and fails when it no
  longer matches the manifest, with the command
  [Environment & Technologies](../introduction/Environment-&-Technologies.md) gives for each
  ecosystem.
- **Pin what no lockfile covers by its hash**: a container image by its digest, and an action by
  its full commit SHA ([GitHub Actions](#github-actions)).
- **Declare a tool that only builds, tests or checks the code as a development dependency**, so it
  never ships.
- **Treat copied code as a dependency.** Prefer the package. Where you must copy, keep its license,
  note its source and version beside it, and check it for vulnerabilities as you would a package.

---

## 🤖 Keeping Dependencies Current

Turn on the dependency graph, Dependabot alerts, Dependabot malware alerts and Dependabot security
updates in every repository with dependencies
([Repository Settings](Repository-Settings.md)). Dependabot then opens two kinds of
pull request:

- **Security updates** fix a vulnerable dependency. Dependabot opens one for each alert that has a
  patched version, raising the dependency to the lowest version that fixes it. They keep no
  schedule and wait for no cooldown.
- **Version updates** keep everything else current, as `.github/dependabot.yml` sets out below.

A person reviews and merges each one, as any other change, and none merges itself.

### Version Updates

[Environment & Technologies](../introduction/Environment-&-Technologies.md) pins every runtime,
image and package in a committed file. `.github/dependabot.yml` holds one entry for each kind of pin
the repository has:

| Pin                                           | Entry                                                        | What its pull request moves                            |
| :-------------------------------------------- | :----------------------------------------------------------- | :----------------------------------------------------- |
| **Packages**, in a manifest and its lockfile  | The ecosystem's own, such as `npm`, `uv`, `cargo` or `gomod` | The version, in the manifest and lockfile together     |
| **Actions and reusable workflows**            | `github-actions`                                             | The commit SHA, and the version in its comment         |
| **An image in a Dockerfile or Containerfile** | `docker`                                                     | The tag and the digest                                 |
| **A dev container's Features**                | `devcontainers`                                              | Each Feature's major tag, and `devcontainer-lock.json` |
| **`rust-toolchain.toml`**                     | `rust-toolchain`                                             | The toolchain's version                                |

No entry moves `.nvmrc`, `.python-version`, `.tool-versions`, Go's `toolchain` line or an image
named in `devcontainer.json`. Check those by hand once a month. Move each that is behind in a
`build` pull request. A runtime goes to the highest patch of a release its maintainers still
support, and an image to the digest its tag points to.

Every entry sets the same five things:

- **A weekly schedule**, so updates arrive in batches small enough to review, and to trace a
  failure back to.
- **A seven-day cooldown**: a release must be a week old before Dependabot proposes it. Most
  malicious releases are caught and pulled within days, so the wait keeps them out. For an image,
  the wait holds only on a registry whose publication dates Dependabot trusts.
- **Minor and patch updates in one group**, and each major update alone. A major version may break
  the code, so its notes get a reading of their own.
- **Conventional Commits messages**: `commit-message`, with `prefix: 'build'` and
  `include: 'scope'`, starts each commit and pull request title with `build(deps):`, or
  `build(deps-dev):` for a development dependency. The title becomes the squash commit
  ([Conventional Commits](../distribution/Conventional-Commits.md)).
- **Branch names** from `pull-request-branch-name`, such as
  `build/npm-and-yarn/<dependency>-<version>`. They start with `build/`, in lowercase with hyphens,
  as [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md) asks of a
  tool that has the setting.

For a repository with npm packages, the file reads:

```yaml
version: 2
updates:
  # One entry for each package ecosystem in the repository.
  - package-ecosystem: 'npm'
    directory: '/'
    schedule:
      interval: 'weekly'
    # A release must be a week old before Dependabot proposes it.
    cooldown:
      default-days: 7
    # Titles read build(deps): or build(deps-dev): and become the squash commit.
    commit-message:
      prefix: 'build'
      include: 'scope'
    # Branches start with build/, in lowercase with hyphens.
    pull-request-branch-name:
      prefix: 'build'
      word-separator: '-'
      branch-name-case: 'lowercase'
    # Minor and patch updates arrive together; each major update arrives alone.
    groups:
      npm:
        patterns: ['*']
        update-types: ['minor', 'patch']
  # The workflows, an action at the root, and every composite action.
  - package-ecosystem: 'github-actions'
    directories: ['/', '/.github/actions/*']
    schedule:
      interval: 'weekly'
    cooldown:
      default-days: 7
    commit-message:
      prefix: 'build'
      include: 'scope'
    pull-request-branch-name:
      prefix: 'build'
      word-separator: '-'
      branch-name-case: 'lowercase'
    groups:
      github-actions:
        patterns: ['*']
        update-types: ['minor', 'patch']
```

Merge an update once its checks pass and you have read what changed, starting with the release notes
Dependabot adds to the pull request. A branch must be up to date with its base before it merges
([Branch Protection](Branch-Protection.md)). So merge Dependabot's pull requests one
at a time, and after each merge, comment `@dependabot rebase` on the next. Dependabot rebases one by
itself when it conflicts with its base.

When an update breaks the build, push the fix to its branch, or close it and open a pull request
that does the work. Dependabot stops rebasing a branch once anyone else pushes to it, so update that
branch yourself before it merges. To hold a dependency back, add an `ignore` rule to the file, with
a comment above it that says why. An `@dependabot ignore` comment would keep that choice outside the
repository.

### GitHub Actions

An action runs inside your workflow with its token and secrets, so a compromised action reaches
everything the workflow can.

- **Pin every action and reusable workflow to a full commit SHA**, taken from the action's own
  repository, never a fork. A tag can be moved to other code; a commit cannot.
- **Pin a commit that a release tag points to**, with the tag in a comment on the same line.
  Dependabot then moves the SHA and the comment together to the next release. From an untagged
  commit, it moves to the action's last commit instead, which may not be a release.
- **List every folder that holds a composite action** in the `github-actions` entry's
  `directories`. The value `/` covers only the workflows and an action at the root, and a glob
  covers folders added later.

A pinned step reads:

```yaml
- uses: actions/checkout@<full-commit-sha> # <version>
```

> [!IMPORTANT]
> **Dependabot raises no alert for an action pinned to a SHA**: its alerts cover only actions
> referenced by version. The weekly version updates are what keep those pins current, so the
> `github-actions` entry is never left out.

[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md) sets how
workflows are secured.

---

## 🔐 Vulnerabilities & Malware

### Dependency Review

In a public repository, the dependency review action runs on every pull request, and its check is
required ([Branch Protection](Branch-Protection.md)). It fails a pull request that
adds a runtime dependency with a known vulnerability of any severity, or a license outside the
[allowlist](#-license-policy). It also shows the OpenSSF Scorecard of each dependency that changes.

A private repository on this account cannot run it: GitHub offers it there only to organizations
with GitHub Code Security or GitHub Advanced Security. There, the reviewer reads the lockfile's
diff, and Dependabot alerts catch what that misses after merge.

### Alerts

Dependabot alerts on each vulnerable dependency in the dependency graph, and on each package
flagged as malware. For most alerts, the fix is Dependabot's security update: review it and merge
it. Close each alert within its time, counted from the day it opens:

| Alert                                                                        | Close within | Why                                                   |
| :--------------------------------------------------------------------------- | :----------- | :---------------------------------------------------- |
| **Malware**                                                                  | 1 day        | It may already have run, so it is an incident at once |
| **Known exploited**: in CISA's Known Exploited Vulnerabilities (KEV) catalog | 3 days       | Attackers already use it: CISA's shortest timeline    |
| **Critical** or **high** severity                                            | 14 days      | Severe if used: CISA's next shortest timeline         |
| **Moderate** or **low** severity                                             | 60 days      | The OpenSSF's limit for medium severity and above     |

Look up each alert's CVE in the KEV catalog when it opens. A vulnerability that joins the catalog
later gets 3 days from that day, if that ends sooner than its own deadline.

- **An alert closes when its fix merges**, or when you dismiss it with a comment that proves the
  reason. Only these reasons fit: the vulnerable code is not used, the alert is wrong, or the risk
  is tolerable. Never dismiss one for lack of time.
- **Work on alerts by severity first**, then by the exploit likelihood (EPSS) and reachability
  GitHub shows, runtime before development. None of these closes an alert by itself.
- **When no fixed version exists**, replace or remove the dependency. Otherwise, show that the
  vulnerable code cannot be reached, and dismiss the alert with that evidence.
- **Scan what the dependency graph cannot see.** It leaves out container images, so CI scans each
  image the repository builds with a scanner that reads OSV.dev, such as OSV-Scanner.
- **Leave GitHub's preset rule that dismisses malware alerts turned off.** It would also dismiss a
  package that is malicious in every version.

> [!CAUTION]
> **Malware can run the moment it is installed.** Remove the package, and treat every machine and
> CI run that installed it as exposed. Rotate each secret it could reach
> ([Security & Secrets](Security-&-Secrets.md)), and follow
> [Incident Response & Postmortems](Incident-Response-&-Postmortems.md).

---

## 📜 License Policy

Every dependency has a license that permits how you use it. Code with no license stays under its
author's exclusive copyright, so it is never added.

| Kind                | SPDX identifiers                                                                                   | Rule                                                                            |
| :------------------ | :------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------ |
| **Permissive**      | `0BSD`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `BSL-1.0`, `ISC`, `MIT`, `Unlicense`, `Zlib` | Allowed: this is the allowlist                                                  |
| **Weak copyleft**   | Such as `MPL-2.0`, `LGPL-3.0-or-later` and `EPL-2.0`                                               | Only with the owner's approval, for a use that meets its conditions             |
| **Strong copyleft** | Such as `GPL-3.0-or-later` and `AGPL-3.0-or-later`                                                 | Only with the owner's approval, where the whole work may carry the same license |
| **None or unknown** | No license, or one no tool can identify                                                            | Refused until a person identifies the license                                   |

- **A permissive license** asks that its copyright and license notices stay with the code, so ship
  them with every build.
- **A weak copyleft license** asks that changes to its own files be shared under the same license.
  A larger work that uses it may keep its own terms.
- **A strong copyleft license** extends that to the whole work that includes it, once you
  distribute it. The AGPL also counts use over a network as distribution.

Dependency review enforces the list, read from `.github/dependency-review-config.yml` through the
action's `config-file` input. Its `allow-licenses` names the permissive identifiers. Each approved
exception is named by its package URL in `allow-dependencies-licenses`, with a comment above it that
says why. A license the action cannot identify is reported but does not fail the check, so the
reviewer looks it up. In a private repository, the reviewer checks the license of each dependency
the lockfile adds.

---

## 🧾 Software Bill Of Materials

A software bill of materials (SBOM) lists every component a build contains, so whoever holds it can
tell whether a vulnerability found later affects them.

- **Generated in CI for every release**, from the build that made each asset, never by hand.
  [Releases & Versioning](../distribution/Releases-&-Versioning.md) attaches one to each compiled
  asset and container image, with an attestation that signs it in a public repository.
- **In SPDX or CycloneDX**, in a version of the format that its maintainers have not deprecated.
- **Every component, transitive ones included**: its name, version, producer, license, hash, and an
  identifier such as a package URL (purl).
- **How the components depend on each other.**
- **The SBOM's own details**: who made it, when, with which tool and its version, and whether
  before, during or after the build.
- **Unknowns marked as unknown**, never left out, so a reader knows what the SBOM does not know.

Between releases, export the dependency graph as an SPDX SBOM, from the repository or through the
REST API. It lists what the manifests and lockfiles declare, not what a build contains.

---

## 🧹 Removing Dependencies

Remove a dependency when:

- Nothing uses it any more.
- The standard library, or another dependency you already have, does the same job.
- It is unmaintained: archived or deprecated by its maintainers, or a year without a release while
  its security issues stay open.
- It has a vulnerability with no fix, and none is coming.
- Its license changed to one outside the allowlist.

Remove it with the package manager, so the manifest and the lockfile change together, in a `build`
commit of its own. Before each release, read the list of direct dependencies, and ask of each one
whether it still earns its place.

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): why a dependency is treated as your
  own code.
- [Environment & Technologies](../introduction/Environment-&-Technologies.md): the install command
  for each ecosystem, which never changes the lockfile.
- [Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md): how
  workflows and the pipeline are secured.
- [Releases & Versioning](../distribution/Releases-&-Versioning.md): the SBOM, checksums and
  attestations each release carries.
- [Security & Secrets](Security-&-Secrets.md): rotating a secret, and reporting a
  vulnerability in this account's own code.
- [Incident Response & Postmortems](Incident-Response-&-Postmortems.md): what to do
  once malware has run.
- [Artificial Intelligence](../introduction/Artificial-Intelligence.md): checking what an AI tool
  suggests.
- [Repository Settings](Repository-Settings.md): where the dependency graph and
  Dependabot are turned on.
- [Branch Protection](Branch-Protection.md): the rulesets that make dependency review
  a required check.
- [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md) and
  [Conventional Commits](../distribution/Conventional-Commits.md): the branch names and titles
  Dependabot follows.

The sources behind it:

- [Dependabot Options Reference](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference):
  schedules, cooldowns, groups, commit messages and branch names.
- [Dependabot Alerts](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-alerts),
  [Dependabot Security Updates](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-security-updates)
  and [Dependabot Malware Alerts](https://docs.github.com/en/code-security/concepts/supply-chain-security/malware-alerts).
- [Dependency Review](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-review)
  and the [dependency review action](https://github.com/actions/dependency-review-action).
- [Secure Use Reference](https://docs.github.com/en/actions/reference/security/secure-use): pinning
  actions, and keeping them current.
- [Exporting A Software Bill Of Materials](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/establish-provenance-and-integrity/export-dependencies-as-sbom).
- The OpenSSF's
  [Concise Guide For Evaluating Open Source Software](https://best.openssf.org/Concise-Guide-for-Evaluating-Open-Source-Software),
  [Concise Guide For Developing More Secure Software](https://best.openssf.org/Concise-Guide-for-Developing-More-Secure-Software),
  [Best Practices Criteria](https://www.bestpractices.dev/en/criteria/0) and
  [Scorecard Checks](https://github.com/ossf/scorecard/blob/main/docs/checks.md).
- [OSV.dev](https://osv.dev/): the open source vulnerability database.
- [Dependency Cooldowns](https://cooldowns.dev/): how long malicious releases stay live.
- [2026 Minimum Elements For A Software Bill Of Materials](https://www.cisa.gov/resources-tools/resources/2026-minimum-elements-software-bill-materials-sbom),
  from CISA and its partners, and the [SPDX](https://spdx.dev/use/specifications/) and
  [CycloneDX](https://cyclonedx.org/specification/overview/) specifications.
- [BOD 26-04](https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk)
  and the [KEV Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog), from CISA.
- [A03:2025 Software Supply Chain Failures](https://owasp.org/Top10/2025/A03_2025-Software_Supply_Chain_Failures/),
  from the OWASP Top 10.
- [Choose A License](https://choosealicense.com/licenses/) and the
  [SPDX License List](https://spdx.org/licenses/).
- [We Have A Package For You!](https://arxiv.org/abs/2406.10279): how often AI models invent
  package names.

---

<div align="center">

**Every dependency chosen on purpose, pinned, and kept current.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
