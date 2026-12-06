<!--
title: '🔧 REPOSITORY SETTINGS'
description: 'The settings every repository on this account carries, from its description to merging, security and Actions, and why each is set. Read it when you create a repository or change one of its settings.'
type: standard
keywords: [github settings, repository configuration, about section, merge methods, squash merge, dependabot, secret scanning, actions permissions]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔧 REPOSITORY SETTINGS

<a name="top"></a>

**The settings every repository on this account carries, and why each is set.**

_Every switch is set on purpose, for a reason written here._

</div>

---

## 💡 What It Covers

Every repository on this account carries the settings below, each with its reason beside it. You
set them by hand in the repository's **Settings**: when you create it, and again whenever this
document changes. A repository that needs another value says so, and why, in its own documents,
and that value then wins.

These belong to other documents:

- **Rulesets**, which hold branches to pull requests and checks:
  [Branch Protection](Branch-Protection.md).
- **Labels**, which the account's issue forms apply, so every repository needs them:
  [Repository Labels](../references/Repository-Labels.md).
- **What each security feature is for**, and how to answer its alerts:
  [Security & Secrets](Security-&-Secrets.md).
- **Dependabot's version updates**, which a file in the repository sets:
  [Dependency Management](Dependency-Management.md).

Community health files, such as the contributing guide and the security policy, come from the
account's [`.github` repository](https://github.com/tannergolden/.github). GitHub shows them in
every repository without its own, whatever its visibility. It serves them only from a public
`.github` repository, so that one stays public. A repository carries its own copy only where it must
differ, and that copy replaces the account's. A license is the exception: GitHub has no default
one, so each repository carries its own or has none.

Everything else on the settings pages, such as Pages, webhooks, environments and deploy keys, is
wiring a project sets for itself.

---

## 🚀 Creating A Repository

Three choices on GitHub's form are costly or impossible to change later, so make them first:

- **The name**: short and lowercase, with words joined by hyphens, since every URL and clone
  command repeats it. GitHub allows only ASCII letters, digits, `.`, `-` and `_`.
- **The visibility**: public for work meant for others that holds nothing private, and private for
  everything else. Making a repository public later publishes its whole history and every past
  workflow log, so decide before the first push.
- **The hash algorithm**: SHA-256, as every repository on this account uses
  ([Environment & Technologies](../introduction/Environment-&-Technologies.md)). It can never
  change once the repository exists.

Then set everything else below before the first pull request, so the first change lands under the
same rules as every later one.

---

## 🪪 The About Box

The **About** box on the repository's page describes it to someone who has not opened it yet.

- **Description**: one sentence, written by hand, that says what the repository does and how, in
  about 150 characters at most. It is the one line GitHub shows: in the About box, on the preview
  card, and in the page's title and summary. Search engines and link previews read that title and
  summary. The preview card cuts what runs past its first lines, so put what it does first.
- **Website**: the project's own site or documentation, as a full `https://` address, or empty
  where there is none.
- **Topics**: the words someone would search for, such as its purpose, subject, language and
  community, in lowercase words joined by hyphens. A topic's name is public even on a private
  repository, so a private repository's topics name nothing private.
- **Social preview**: GitHub's generated card, which draws the name, the description, the owner's
  avatar and the repository's counts, so it changes with the repository. Upload an image only for a
  project with a look of its own, at 1280 by 640 pixels on a solid background.

---

## 📑 Features

Turn on only the tabs the repository uses, so every tab a visitor opens has something in it.

| Feature           | Setting                                                                                              | Why                                                                                                                                                                                         |
| :---------------- | :--------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Issues**        | On, for everyone who can see the repository                                                          | Bugs and requests arrive here, through the account's shared issue forms                                                                                                                     |
| **Pull requests** | On: open to everyone where the repository has a license, and to collaborators only where it has none | Every change arrives by pull request. GitHub's terms license a contribution only under a license the repository shows, so a repository without one takes no outside code                    |
| **Discussions**   | Off, unless the repository runs a forum of its own                                                   | Questions and ideas go to the account's forum, in the Discussions of its `.github` repository                                                                                               |
| **Wikis**         | Off, unless the repository uses one                                                                  | Documentation lives in the repository, where it changes in the same pull request as the code and is reviewed with it. A wiki takes edits outside review, and search engines index few wikis |
| **Projects**      | Off, unless a project is linked to the repository                                                    | A project belongs to the account, not the repository, so the tab shows nothing until one is linked                                                                                          |

---

## 🌿 Merging & Commits

These make the merge button do what
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) describes. The
rulesets in [Branch Protection](Branch-Protection.md) allow no other merge method.

| Setting                                                   | Value                                                                             | Why                                                                                                                                                                                    |
| :-------------------------------------------------------- | :-------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Allow squash merging**                                  | On, and the only method: **Allow merge commits** and **Allow rebase merging** off | Each pull request lands as one commit on its base branch                                                                                                                               |
| The default message for a squash merge                    | **Pull request title and description**                                            | The title, written as a [Conventional Commit](../distribution/Conventional-Commits.md), becomes the commit's subject, and the description its body, so what was reviewed is what lands |
| **Always suggest updating pull request branches**         | On                                                                                | Offers **Update branch** on any pull request behind its base, so its checks run against what it will merge into. The squash merge drops the merge commit that update adds              |
| **Allow auto-merge**                                      | On                                                                                | Anyone with write access can set a pull request to merge itself once every requirement is met. A push from someone without write access turns it off                                   |
| **Automatically delete head branches**                    | On                                                                                | A topic branch goes once it merges, and its pull request can restore it. The rulesets that block deleting a long-lived branch keep a promotion's head, such as `Development`, in place |
| **Require contributors to sign off on web-based commits** | On                                                                                | A commit made in the browser, such as an edit or a merge, carries a sign-off like one made with `git commit -s`. GitHub signs it too, so it shows as Verified                          |

---

## 🔐 Security

[Security & Secrets](Security-&-Secrets.md) says what each feature is for and how to
answer its alerts. This is where each one is switched on.

### Every Repository

| Setting                         | Value | Why                                                                                                                                                                                                                                      |
| :------------------------------ | :---- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Dependency graph**            | On    | Lists every package the repository depends on, which Dependabot alerts need                                                                                                                                                              |
| **Dependabot alerts**           | On    | Warns when a dependency has a known vulnerability                                                                                                                                                                                        |
| **Dependabot security updates** | On    | Opens a pull request that moves a vulnerable dependency to a fixed version                                                                                                                                                               |
| **Dependabot malware alerts**   | On    | Warns when a dependency is a package known to be malware. Dependabot alerts must be on first                                                                                                                                             |
| **Enable release immutability** | On    | A published release's tag and files can never change, and each release carries an attestation that proves it. A release is published with its files already attached ([Releases & Versioning](../distribution/Releases-&-Versioning.md)) |

Turn on the first three once for the account as well, in its **Code security** settings, so every
repository you create starts with them.

### Every Public Repository

On a personal account, GitHub offers these to public repositories only, so a private repository
relies on the scans [Security & Secrets](Security-&-Secrets.md) sets out.

| Setting                             | Value         | Why                                                                                                                                                                                         |
| :---------------------------------- | :------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Private vulnerability reporting** | On            | Gives a reporter a private way in, which the account's security policy points to                                                                                                            |
| **Secret Protection**               | On            | Turns on secret scanning, which searches the whole history, and the issues, pull requests and discussions, for secrets and raises an alert for each                                         |
| **Push protection**                 | On            | Blocks a push that holds a secret before it reaches the repository                                                                                                                          |
| **CodeQL analysis**                 | Default setup | GitHub's recommended start, which picks the languages and queries itself and needs no workflow file. Where the repository holds no language CodeQL reads, it runs nothing until one arrives |

Use advanced setup, a CodeQL workflow in the repository, only for a need default setup cannot meet.
The two never run side by side: turning default setup on disables that workflow.

---

## 🤖 Actions

A workflow runs with the repository's token and secrets, so these settings decide what may run, and
with how much. How workflows are written, pinned and locked belongs to
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md).

| Setting                                                                | Value                                                                                                                                                                                                                              | Why                                                                                                                                               |
| :--------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Actions permissions**                                                | **Allow tannergolden, and select non-tannergolden, actions and reusable workflows**, with **Allow actions created by GitHub** on, **Allow actions by Marketplace verified creators** off, and every other action named in the list | An action runs with the job's token and secrets, so every action from outside the account is a choice someone made on purpose                     |
| **Require actions to be pinned to a full-length commit SHA**           | On                                                                                                                                                                                                                                 | Whoever controls an action's repository can move its tag, but not a commit SHA. A workflow dependency lockfile meets the rule as well             |
| **Workflow permissions**                                               | Read access to contents and packages only, GitHub's default for a personal account                                                                                                                                                 | A job that declares no `permissions` can read the code and its packages, and nothing more. A job that needs more asks for it in its workflow file |
| **Allow GitHub Actions to create and approve pull requests**           | Off, GitHub's default for a personal account                                                                                                                                                                                       | No workflow opens or approves a pull request with the built-in token, so a workflow never approves a change in a reviewer's place                 |
| **Approval for running fork pull request workflows from contributors** | **Require approval for all external contributors**, on a public repository                                                                                                                                                         | A first-time rule lapses once someone has any change merged, even a typo fix, so every outside contributor's run waits for a maintainer           |
| The default event policy that blocks `pull_request_target`             | Kept, on a public repository                                                                                                                                                                                                       | That event runs with the repository's secrets. A workflow that truly needs it gets a policy that allows it for that one workflow file             |
| **Check, workflow run, status, artifact and log retention**            | GitHub's default                                                                                                                                                                                                                   | The window deletes checks and statuses along with logs, so a shorter one strips older pull requests of their checks                               |

---

## ⏳ Over A Repository's Life

The default branch follows the repository's phase, and you move it by hand, as
[Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md) sets out.

### Going Public

> [!CAUTION]
> Going public publishes every commit and every past workflow log at once, and anything copied
> before you notice a mistake stays copied.

1. Scan the whole history for secrets, and rotate any you find, since deleting the commit does not
   take a secret back ([Security & Secrets](Security-&-Secrets.md)).
2. Delete the workflow runs and artifacts whose logs you would not publish.
3. Check that the license, the README and the description say what you mean to publish.
4. Change the visibility, then turn on the settings for every public repository above.

### Going Private

Going private erases the repository's stars and watchers, leaves its forks public, and stops the
security features this account has only on public repositories. What was public stays wherever it
was copied, so going private hides the future, not the past.

### Archiving

A repository no longer maintained is archived, in the order
[Repository Hygiene](Repository-Hygiene.md) sets out. Archiving makes it read-only for
everyone and keeps its history, issues and links, all of which deleting it would lose, so archive
rather than delete.

---

## 🔗 See Also

- [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md): the
  long-lived branches, and the default branch for each phase.
- [Branch Protection](Branch-Protection.md): the rulesets that hold branches to pull
  requests and checks.
- [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md): how a pull
  request is shaped, reviewed and merged.
- [Security & Secrets](Security-&-Secrets.md): what each security feature is for,
  and what covers a private repository.
- [Dependency Management](Dependency-Management.md): how dependencies stay current
  and safe.
- [Repository Labels](../references/Repository-Labels.md): the labels every repository carries.
- [Repository Hygiene](Repository-Hygiene.md): what keeps a repository clean over
  time, archiving included.

The sources behind it:

- [Managing Security And Analysis Settings For Your Repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-security-and-analysis-settings-for-your-repository)
  and
  [Managing Security And Analysis Features](https://docs.github.com/en/account-and-profile/how-tos/account-settings/managing-security-and-analysis-features):
  the security settings, for a repository and for an account.
- [Managing GitHub Actions Settings For A Repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository):
  allowed actions, pinning, the token, fork approval and retention.
- [Configuring Commit Squashing](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/configuring-commit-squashing-for-pull-requests),
  [Managing Auto-Merge](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-auto-merge-for-pull-requests-in-your-repository),
  [Managing The Automatic Deletion Of Branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-the-automatic-deletion-of-branches)
  and
  [Managing The Commit Signoff Policy](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-the-commit-signoff-policy-for-your-repository):
  the merge settings.
- [Classifying Your Repository With Topics](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics)
  and
  [Customizing Your Repository's Social Media Preview](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview):
  the About box.
- [Disabling Pull Requests](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/disabling-pull-requests),
  [About Wikis](https://docs.github.com/en/communities/documenting-your-project-with-wikis/about-wikis)
  and the
  [GitHub Terms Of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service),
  section D.6: the features, and contributions under a repository's license.
- [Creating A Default Community Health File](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/creating-a-default-community-health-file):
  the files the `.github` repository serves.
- [Setup Types For Code Scanning](https://docs.github.com/en/code-security/concepts/code-scanning/setup-types)
  and
  [Immutable Releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases):
  default setup, and locked releases.
- [Secure Use Reference](https://docs.github.com/en/actions/reference/security/secure-use) and
  [Securely Using pull_request_target](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target):
  the risks behind the Actions settings.
- [Setting Repository Visibility](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility),
  [About Repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/about-repositories)
  and
  [Archiving Repositories](https://docs.github.com/en/repositories/archiving-a-github-repository/archiving-repositories):
  a repository's life, from its hash algorithm to its archive.
- [Source Code Management Platform Configuration Best Practices](https://best.openssf.org/SCM-BestPractices/):
  the OpenSSF's checks for a repository's token, alerts, scanning and allowed actions.
- [Control Your Snippets In Search Results](https://developers.google.com/search/docs/appearance/snippet):
  how search engines show a page's summary.

---

<div align="center">

**The same switches in every repository, each with its reason.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
