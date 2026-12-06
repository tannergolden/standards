<!--
title: '📐 ENGINEERING STANDARDS'
description: 'The engineering standards every repository on this account follows: what they cover, how to follow them, where to ask about them, and the rights reserved. Read it first, then the Standards Index.'
type: index
keywords: [engineering practices, best practices, style guide, conventions, handbook, playbook]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📐 ENGINEERING STANDARDS

<a name="top"></a>

**The engineering practices every repository on this account follows.**

_Followed by link, never copied._

</div>

---

## 💡 What It Is

This repository holds the standards every repository on this account follows: how a change is
written, tested, reviewed and released; how code, interfaces and documents are built; and how each
repository is set up, secured and run. Each standard gives its rules, the reason for each, and the
sources behind them.

- **They bind every repository on this account.** A repository's own documents may set another rule
  for its own files, and theirs then wins, unless the standard says its rule holds in every
  repository.
- **It holds Markdown documents and nothing else.** It has no license, `.gitignore`,
  `.gitattributes`, `.editorconfig`, `CODEOWNERS`, `Makefile` or agent instruction file, which
  [Repository Hygiene](docs/operations/Repository-Hygiene.md#-what-every-repository-holds) and the
  standards it names ask of every other repository.
- **Its community health files**, such as the contributing guide and the security policy, come from
  the account's [`.github` repository](https://github.com/tannergolden/.github).

---

## 🚀 Getting Started

1. **Open the [Standards Index](docs/README.md)**, which lists every document and where to start for
   a task.
2. **Read [Guiding Principles](docs/introduction/Guiding-Principles.md) first.** Every other rule
   rests on it.
3. **Link to a standard, never copy it.** A copy stops changing when the standard does. From another
   repository, link with `blob/HEAD/`, which follows this repository's default branch, such as
   `https://github.com/tannergolden/standards/blob/HEAD/docs/README.md`.

---

## 📦 What's Inside

| Folder                                               | Holds                                                                                             |
| :--------------------------------------------------- | :------------------------------------------------------------------------------------------------ |
| [`docs/introduction/`](docs/README.md#-introduction) | The principles behind every rule, the environment every repository assumes, and how AI takes part |
| [`docs/distribution/`](docs/README.md#-distribution) | How a change moves from a branch to a release: commits, tests, pull requests, pipelines, versions |
| [`docs/technical/`](docs/README.md#-technical)       | How code, interfaces, documents and decisions are written                                         |
| [`docs/operations/`](docs/README.md#-operations)     | How a repository is set up, protected, kept, secured and run                                      |
| [`docs/references/`](docs/README.md#-references)     | What to look up while you work: Git commands, labels and terms                                    |

---

## 💬 Getting Help

- **Ask a question, suggest an idea or point out an error** in the account's forum, the
  [Discussions of its `.github` repository](https://github.com/tannergolden/.github/discussions).
- **Report a security flaw privately**, such as advice here that would leave a repository open to
  attack: use this repository's [Security tab](https://github.com/tannergolden/standards/security),
  never an issue or a discussion.
- **Changes arrive by pull request from collaborators**, as
  [Pull Requests & Code Reviews](docs/distribution/Pull-Requests-&-Code-Reviews.md) sets out. With
  no license, this repository takes no outside contributions, so suggest a change in the forum.
- **[@tannergolden](https://github.com/tannergolden) maintains it.**

---

## 📜 Rights

No license is granted: all rights reserved. Under GitHub's Terms of Service, other GitHub users can
still view and fork this public repository, as
[Licensing A Repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)
explains.

---

## 🔗 See Also

- [Standards Index](docs/README.md): every standard and reference, and where to start for a task.
- [Document Styling & Formatting](docs/technical/Document-Styling-&-Formatting.md): how every
  document here, this one included, is written.

The sources behind it:

- GitHub's
  [About The Repository README File](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes):
  what a README tells a visitor, and why it links to longer documents.
- GitHub's
  [Licensing A Repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository):
  what a public repository without a license allows.

---

<div align="center">

**One place for the rules, read by link.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). All rights reserved.

</div>
