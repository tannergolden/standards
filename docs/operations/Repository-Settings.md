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

Every repository on this account carries the settings below, each with its reason beside it. The
account's [Repository Settings Workflow][workflow], in its `.github` repository, applies them to
every repository the account owns, except an archived one, which is read-only, and a fork, which
keeps its upstream project's settings so it can still sync: run it when you create a repository,
and again whenever this document changes. It is the one workflow on the account started by hand,
since it changes every repository at once and a person should read what it would change first. A
run can be limited to the repositories it names, to try a change on one repository first.

- **One value for every repository.** A repository that needs another value changes this document
  first, so the workflow applies the change everywhere and never sets one repository back. The one
  exception is who may open issues and pull requests, which the owner opens by hand, as
  [Features](#-features) sets out.
- **What depends on the repository is read from it**, such as whether it has a license, uses its
  wiki or runs CodeQL from a workflow of its own.
- **What GitHub offers no API for is set by hand**, such as the About box, a Discussions category no
  form serves, the account's own code security settings and Dependabot malware alerts. The workflow
  lists these at the end of each run.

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
account's [`.github` repository](https://github.com/tannergolden/.github), as
[Repository Hygiene](Repository-Hygiene.md) sets out. GitHub serves them only from a public `.github`
repository, so that one stays public.

Everything else on the settings pages, such as Pages, webhooks, environments and deploy keys, is
wiring a project sets for itself.

---

## 🚀 Creating A Repository

Three choices on GitHub's form are costly or impossible to change later, so make them first:

- **The name**: short and lowercase, with words joined by hyphens, since every URL and clone
  command repeats it. GitHub allows only ASCII letters, digits, `.`, `-` and `_`.
- **The visibility**: public for work meant for others that holds nothing private, and private for
  everything else. Settle it before the first push, since going public later publishes everything
  [Going Public](#going-public) warns of.
- **The hash algorithm**: SHA-256, which
  [Environment & Technologies](../introduction/Environment-&-Technologies.md) sets for every
  repository, and which can never change later.

Then run the settings workflow, and set what it lists by hand, before the first pull request, so
the first change lands under the same rules as every later one.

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
Issues and pull requests start limited to collaborators, so a repository takes nothing from the
public until the owner chooses to.

| Feature           | Setting                                           | Why                                                                                                                                                                                                                                                          |
| :---------------- | :------------------------------------------------ | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Issues**        | On, for collaborators only                        | Issues track the work, through the account's shared issue forms. Anyone else reaches the owner through the repository's discussions                                                                                                                          |
| **Pull requests** | On, for collaborators only                        | Every change arrives by pull request. A repository opened to everyone needs a license first: GitHub's terms license a contribution only under a license the repository shows                                                                                 |
| **Discussions**   | On                                                | Each repository runs its own forum: questions and ideas go there, through the account's shared discussion forms, and each release starts a discussion in its Announcements category. Delete GitHub's Show and tell category by hand, since no form serves it |
| **Wikis**         | Off, unless the repository uses one               | Documentation lives in the repository, where it changes in the same pull request as the code and is reviewed with it. A wiki takes edits outside review, and search engines index few wikis                                                                  |
| **Projects**      | Off, unless a project is linked to the repository | A project belongs to the account, not the repository, so the tab shows nothing until one is linked                                                                                                                                                           |

To open a repository's issues or pull requests to everyone, change it by hand in the repository's
settings. The workflow limits both to collaborators the first time it sets a repository up, while
the repository holds none of its rulesets, and afterwards leaves an opening as the owner made it,
noting it in each run.

---

## 🌿 Merging & Commits

These make merging work as
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) describes. The
repository allows two methods, and [Branch Protection](Branch-Protection.md) holds each branch to
the one its pull requests need.

| Setting                                                   | Value                  | Why                                                                                                                                                                                                                                                                                                   |
| :-------------------------------------------------------- | :--------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Allow squash merging**                                  | On                     | A topic branch's pull request lands as one commit on its base branch                                                                                                                                                                                                                                  |
| The default message for a squash merge                    | **Pull request title** | The title, written as a [Conventional Commit](../distribution/Conventional-Commits.md), becomes the whole commit, and the number GitHub adds, such as `(#123)`, links it to the pull request. The description stays there, where its Markdown renders, rather than in the history, where it would not |
| **Allow merge commits**                                   | On                     | A promotion and the back-merge keep their commits, so a later one never carries them again                                                                                                                                                                                                            |
| The default message for a merge commit                    | **Pull request title** | A promotion or the back-merge lands with its title, as a squash commit does, and its description stays in the pull request, where its Markdown renders                                                                                                                                                |
| **Allow rebase merging**                                  | Off                    | It writes each commit again, and GitHub cannot sign the commits it writes that way                                                                                                                                                                                                                    |
| **Always suggest updating pull request branches**         | On                     | Offers **Update branch** on any pull request behind its base, so its checks run against what it will merge into. The squash merge drops the merge commit that update adds                                                                                                                             |
| **Allow auto-merge**                                      | On                     | Anyone with write access can set a pull request to merge itself once every requirement is met, as [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out                                                                                                            |
| **Automatically delete head branches**                    | On                     | A topic branch goes once it merges, and its pull request can restore it. [Branch Protection](Branch-Protection.md) sets which long-lived branches it may not delete                                                                                                                                   |
| **Require contributors to sign off on web-based commits** | On                     | A commit made in the browser, such as a file edit, carries a sign-off like one made with `git commit -s`. GitHub signs it too, so it shows as Verified                                                                                                                                                |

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

On a personal account, GitHub offers these on public repositories only. A private one relies on
the scans in [Security & Secrets](Security-&-Secrets.md).

| Setting                             | Value         | Why                                                                                                                                                                                         |
| :---------------------------------- | :------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Private vulnerability reporting** | On            | Gives a reporter a private way in, which the account's security policy points to                                                                                                            |
| **Secret Protection**               | On            | Turns on secret scanning, which searches the whole history, and the issues, pull requests and discussions, for secrets and raises an alert for each                                         |
| **Push protection**                 | On            | Blocks a push that holds a secret before it reaches the repository                                                                                                                          |
| **CodeQL analysis**                 | Default setup | GitHub's recommended start, which picks the languages and queries itself and needs no workflow file. Where the repository holds no language CodeQL reads, it runs nothing until one arrives |

Use advanced setup, a CodeQL workflow in the repository, only for a need default setup cannot meet.
One such need is common: default setup skips pull requests from forks, so a repository opened to
pull requests from everyone needs a CodeQL workflow for those pull requests to be scanned before
they merge. The two never run side by side: turning default setup on disables
that workflow, and the settings workflow leaves default setup off wherever the repository has one.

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
> Going public publishes every commit and every past workflow log at once, and nothing someone
> copies before you notice a mistake can be taken back.

1. Scan the whole history for secrets, and rotate any you find: deleting a commit takes no secret
   back ([Security & Secrets](Security-&-Secrets.md)).
2. Delete the workflow runs and artifacts whose logs you would not publish.
3. Check that the license, the README and the description say what you mean to publish.
4. Change the visibility, then run the settings workflow, which turns on the settings for every
   public repository above.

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
- [Repository Settings Workflow][workflow]: how the account's `.github` repository applies these
  settings.

[workflow]: https://github.com/tannergolden/.github/blob/HEAD/docs/operations/Repository-Settings-Workflow.md

---

<div align="center">

**The same switches in every repository, each with its reason.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
