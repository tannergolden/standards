<!--
title: '🔐 SECURITY & SECRETS'
description: 'Secret handling, scanning, and incident response for the repository.'
type: standard
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🔐 SECURITY & SECRETS

<a name="top"></a>

**Hardening the engineering perimeter through zero-trust credential governance.**

_Zero-trust architecture. Ephemeral credentials. Automated oversight._

</div>

---

## 🎯 Our Security Objectives

We prioritize security from the very first commit. Our objective is to minimize the blast radius of any individual credential and ensure that all environmental access is auditable, revocable, and temporary.

- **Zero Leakage**: No secrets in source code, commits, or logs.
- **Least Privilege**: Grant only the minimum permissions required for any specific task.
- **Verified Identity**: Commit signing (GPG/SSH) strongly recommended for all contributors - enforceable via a ruleset once every committer signs (see [Branch Protection](Branch-Protection.md)).
- **Rapid Recovery**: Standardized protocols for immediate rotation and incident response.

---

## 🧱 The Golden Rules of Secrets

1. **Never Commit Secrets**: Use `.env.example` placeholders only.
2. **Prefer OIDC**: Use short-lived tokens via OpenID Connect instead of static cloud keys.
3. **Isolate Environments**: Maintain strictly distinct secrets for `Development`, `Preview`, and `Release`.
4. **Automate Scanning**: Every Pull Request is gated by automated secret detection, with gitleaks at the version `tannergolden/environment` pins, on every repository whoever owns it.

---

## 📦 Where Secrets Live

| Location                 |       Status       | Strategic Use Case                                      |
| :----------------------- | :----------------: | :------------------------------------------------------ |
| **Source Code / PRs**    | 🚫 **PROHIBITED**  | Never treat Git as a storage layer for secrets.         |
| **GitHub Environments**  |  ✅ **APPROVED**   | Store environment-specific secrets with reviewer gates. |
| **Cloud Secret Manager** | ✅ **RECOMMENDED** | Preferred for runtime application configuration.        |
| **Local `.env.local`**   | ⚠️ **RESTRICTED**  | Developer use only. Must be present in `.gitignore`.    |

---

## 🤖 The Automation App

Five shared workflows do what the built-in `GITHUB_TOKEN` cannot: push workflow files, open pull requests whose checks run, approve Dependabot's pull requests, and write settings and rulesets. They used to need personal access tokens, `BOT_ACCESS_TOKEN` and `ADMIN_TOKEN`, stored in every repository that runs them, and a leaked classic token is its owner's whole account. **A GitHub App is the preferred route.** Each job that needs more than the built-in token mints an installation token from it, which lasts an hour, holds only the permissions the App was granted, reaches only the repositories the App is installed on, and acts as the App rather than as you. The personal tokens still work, unchanged, as the fallback.

A stub passes the App by name, beside the personal token it already passes:

```yaml
uses: tannergolden/standards/.github/workflows/auto-format.yml@v1
with:
  app-id: ${{ vars.BOT_APP_ID }} # a repository variable: an App ID is not secret
secrets:
  BOT_APP_PRIVATE_KEY: ${{ secrets.BOT_APP_PRIVATE_KEY }}
  BOT_ACCESS_TOKEN: ${{ secrets.BOT_ACCESS_TOKEN }}
```

| The calling repository has                                     | Each job acts with                                                                                                                                         |
| :------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The `BOT_APP_ID` variable and the `BOT_APP_PRIVATE_KEY` secret | A token minted from the App. A key GitHub refuses, or an App not installed on the repository, fails the job and names the fix: it never falls back quietly |
| Only one of the two                                            | The personal token, with a warning that half the App is configured                                                                                         |
| Neither                                                        | `BOT_ACCESS_TOKEN` or `ADMIN_TOKEN`, exactly as before, and without those the built-in token wherever the workflow can use it                              |

The minting is one composite action, [`app-token`](../../.github/actions/app-token/README.md), with openssl and curl: the key is written to a file only the runner's user can read and deleted in the same step, and the token is masked before anything could print it.

### What the App needs, workflow by workflow

| Workflow                                       | Repository permissions, each **Read and write** unless marked | For                                                                                                     |
| :--------------------------------------------- | :------------------------------------------------------------ | :------------------------------------------------------------------------------------------------------ |
| `apply-standards.yml`                          | Administration; Contents: Read                                | Settings and rulesets; Contents to read a private repository's workflows before a ruleset requires them |
| `auto-format.yml`, `auto-index.yml`            | Contents, Pull requests, Workflows                            | Push the topic branch and open its pull request, files under `.github/workflows/` included              |
| `template-sync.yml`                            | Contents, Pull requests, Workflows                            | The same, and reading a private template, on which the App must be installed too                        |
| `dependabot-automerge.yml`                     | Pull requests                                                 | Retitle and approve Dependabot's pull requests                                                          |
| `standards-drift.yml`, in this repository only | Administration: Read                                          | Read every repository's settings and rulesets; its token is narrowed to read                            |

GitHub adds **Metadata: Read** to every App by itself, and none of these needs **Issues**: the issues they keep are written with the built-in token. One App for all of them holds the union, **Administration**, **Contents**, **Pull requests** and **Workflows**, with no account permissions; how to create and install it is in [🙋 What You Do By Hand](../introduction/What-You-Do-By-Hand.md#the-automation-app).

A key can mint any token its App was granted, however narrow the token a workflow asks for. For 🧭 Standards Drift that means the key stored in `tannergolden/standards` could mint a token that writes settings; a second App holding only **Administration: Read**, stored there under the same two names and installed on the same repositories, keeps a key that can write out of that repository.

> [!IMPORTANT]
> **A Dependabot run reads only Dependabot secrets.** For `dependabot-automerge.yml`, store `BOT_APP_PRIVATE_KEY` under **Settings → Secrets and variables → Dependabot** as well. Without it there, that run warns that half the App is configured and falls back to `BOT_ACCESS_TOKEN`, as before.

> [!NOTE]
> **🔁 Intelligence Sync still takes `BOT_ACCESS_TOKEN`.** It calls `tannergolden/intelligence`'s workflow, which declares that secret and no App inputs, and a token minted in one job cannot be handed to a workflow another job calls. It moves to the App once the hub's workflow can mint one itself.

---

## 🧭 Rotation & Expiry Policy

| Secret Category          | Persistence | Target Lifetime | Rotation Event        |
| :----------------------- | :---------- | :-------------- | :-------------------- |
| **CI/CD Tokens**         | Ephemeral   | 1 Hour          | Automatic per job.    |
| **API Keys (3rd Party)** | Static      | 90 Days         | Calendar-based.       |
| **Database Credentials** | Static      | 6 Months        | Periodic Maintenance. |

> [!IMPORTANT]
> A compromised secret must be rotated **instantly**. Do not wait for a maintenance window if a leak is confirmed.

---

## 🔍 Automated Guardians

| Tool                       | Focus                                                                         | Cycle                             |
| :------------------------- | :---------------------------------------------------------------------------- | :-------------------------------- |
| **Gitleaks**               | Secret & Pattern Detection (CI layer).                                        | Every Commit / PR.                |
| **GitHub Secret Scanning** | Platform-native detection + **push protection** (applied by Apply Standards). | Continuous, at the boundary.      |
| **Dependabot**             | Vulnerable Dependencies (SCA).                                                | Continuous.                       |
| **CodeQL**                 | Semantic Security Flaws (SAST).                                               | Every PR / Weekly (public repos). |
| **Harden-Runner**          | Runner Egress Audit.                                                          | Every job run.                    |

> [!NOTE]
> **Disclosure is wired too**: **🎯 Apply Standards** enables **private vulnerability reporting** with `apply-settings`, so coordinated disclosure (Security tab → Report a vulnerability) works once you have run it - see [`SECURITY.md`](https://github.com/tannergolden/.github/blob/Development/SECURITY.md). It is a public-repository feature, and the run says so and skips rather than failing on a private one.
>
> **Initialisation does not do this.** It rewrites identity and deletes what only the template needs, and it touches no setting. Until Apply Standards has run with `apply-settings: true`, these are off.
>
> **On a public repository it does remove the issue route.** Every issue there is public, so a vulnerability filed through `.github/ISSUE_TEMPLATE/Vulnerability-Report.yaml` would be published; initialisation deletes that form when the repository is public, and private vulnerability reporting is the intake. A private repository keeps the form, since private vulnerability reporting is not offered there.

---

## 🧯 Incident Response Protocol

If a secret is inadvertently committed to the repository, follow this immediate containment path:

1. **REVOKE**: Invalidate the compromised credential at the provider level immediately.
2. **ROTATE**: Provision a new secret and update the relevant GitHub Environment.
3. **AUDIT**: Check logs to verify if the compromised secret was used by unauthorized actors.
4. **PREVENT**: Update local `.gitignore` and CI filters to prevent a recurrence.

> [!CAUTION]
> Rewriting Git history to remove a secret is second-order priority. The first priority is always **REVOCATION**. Once a key hit the network, it is public regardless of history purging.

---

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/Development/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Identities verified. Perimeter hardened.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
