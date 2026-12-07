<!--
title: '🧹 REPOSITORY HYGIENE'
description: 'What every repository on this account holds at its root, what it never commits, and how its branches, issues and pull requests are cleaned up. Read it when you start, tidy or archive a repository.'
type: standard
keywords: [gitignore, gitattributes, editorconfig, codeowners, community health files, git lfs, large files, archive]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧹 REPOSITORY HYGIENE

<a name="top"></a>

**What every repository holds, what it keeps out, and how it is cleaned up.**

_Every file earns its place, and nothing stays past its use._

</div>

---

## 💡 What It Covers

This standard says what every repository on this account holds, what it keeps out of Git, and how
it is tidied as it ages. A repository's own documents may set another rule for its own files, and
theirs then wins.

These aims decide the rules below:

- **A clone holds the project and nothing else**: no build output, no installed dependencies, no
  secrets and no one person's setup.
- **Every repository opens the same way**, with the same files at its root, so a reader knows
  where to look in any of them.
- **What is finished is closed out**: merged branches, stale issues and pull requests, and
  repositories no one maintains.

---

## 📦 What Every Repository Holds

Every repository on this account holds these files at its root from the start: the first pull
requests after its empty first commit add them, before any other change, so their rules cover
every file that follows:

| File             | Holds                                                                       | Read by                                                       |
| :--------------- | :-------------------------------------------------------------------------- | :------------------------------------------------------------ |
| `README.md`      | What the project is, how to start, and where to get help                    | Every visitor first: GitHub shows it on the repository's page |
| `LICENSE`        | The full text of the repository's license, where it has one                 | GitHub, which detects the license and names it on the page    |
| `.gitignore`     | The untracked files Git ignores                                             | Git                                                           |
| `.gitattributes` | Line endings, binary files, generated files and Git LFS tracking            | Git, and GitHub for diffs and language statistics             |
| `.editorconfig`  | Character set, line endings, final newline, trailing spaces and indentation | Editors, some through a plugin                                |
| `CODEOWNERS`     | Who reviews changes to each path                                            | GitHub, which asks them to review changes to their paths      |

Other standards add files of their own.
[Environment & Technologies](../introduction/Environment-&-Technologies.md) adds the runtime pins
and any dev container,
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md) the
workflows in `.github/workflows/`, [Dependency Management](Dependency-Management.md) each manifest
and lockfile, and [Artificial Intelligence](../introduction/Artificial-Intelligence.md) an
`AGENTS.md` where a repository gives agents instructions.

### The README

- **It answers a visitor's first questions**: what the project does and why, how to start, where to
  get help, and who maintains it.
- **It holds only what a reader needs to start**, and links to everything longer, which lives
  under `docs/`.
- **Where the layout is not obvious, it maps each top-level folder** and what it holds; added code
  goes beside code of its kind.
- **It follows [Document Styling & Formatting](../technical/Document-Styling-&-Formatting.md).** No
  README sits in `.github/`, where GitHub would show it in place of the root one.

### The License

- **A licensed repository holds `LICENSE` at its root**, with the license's published text and its
  copyright line filled in. GitHub detects the license by comparing this file with known licenses,
  so it holds one license as published, and the README explains anything more.
- **The copyright line keeps the year the work was first published**, and is never moved forward
  each year.
- **A repository without a license says `All rights reserved.` in its README footer**, as
  [Document Styling](../technical/Document-Styling-&-Formatting.md#-footer-composition) sets out.
  The owner keeps every right by law: no one may copy, share or build on the work, but GitHub's
  terms let others view and fork a public repository.
- **The license never comes from the account's `.github` repository**: GitHub leaves default files
  out of clones and downloads.

### Line Endings & File Types

`.gitattributes` tells Git how to store each kind of file, and tells GitHub how to show it. Every
repository's file starts with the first line below, then marks each binary type and generated path
the repository holds:

```gitattributes
# Store every text file with LF line endings, and check it out with LF.
* text=auto eol=lf

# Binary files: never converted, and never diffed or merged as text.
*.png binary
*.jpg binary
*.webp binary
*.woff2 binary
*.pdf binary
*.zip binary

# Generated files: diffs hidden on GitHub, and left out of the language statistics.
<generated-folder>/** linguist-generated
```

- **`* text=auto eol=lf` comes first**: Git stores and checks out every file it finds is text with
  LF, whatever `core.autocrlf` says.
- **Every binary type is marked `binary`**: Git then never converts its line endings, or diffs or
  merges it as text.
- **Every generated file Git tracks is marked `linguist-generated`**, so GitHub hides its diff by
  default and leaves it out of the language statistics. GitHub already detects many, such as
  `package-lock.json` and minified files, so mark the rest.
- **A folder's pattern ends in a double star**, `<folder>/**`, since here the folder alone does not
  reach the files inside it.
- **A later line overrides an earlier one**, so an exception follows the rule: a file that must keep
  CRLF takes `text eol=crlf` below.
- **A change to these rules lands with the files it changes**: run `git add --renormalize .`, and
  commit the result in the same pull request.

### Editor Settings

`.editorconfig` gives every editor the rules every text file follows, so a file is right when it is
saved:

```editorconfig
# The top-most EditorConfig file: editors look no higher.
root = true

# Every file: UTF-8 without a byte order mark, LF line endings,
# a newline at the end, and no space at the end of a line.
[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true

# gofmt indents Go code with tabs.
[*.go]
indent_style = tab
```

- **`root = true` stops the search here**, so no `.editorconfig` above the repository on someone's
  disk applies.
- **The `[*]` section applies the rules** of Document Styling's
  [Characters & Encoding](../technical/Document-Styling-&-Formatting.md#-characters--encoding) to
  every text file.
- **Each language's indentation gets a section of its own**, as
  [Code Style & Naming](../technical/Code-Style-&-Naming.md) sets out.
- **It agrees with `.gitattributes`**: a file kept in CRLF takes `end_of_line = crlf` too, or every
  save rewrites its line endings.
- **A comment takes a line of its own**: the specification reads a `#` after a value as part of the
  value.
- **Every editor you use reads it**, through a plugin where the editor needs one.

### Code Owners

`CODEOWNERS` names who reviews each path. While the account's owner maintains a repository alone,
it holds one line:

```codeowners
* @tannergolden
```

- **One file, at the root.** GitHub uses the first `CODEOWNERS` in `.github/`, the root or
  `docs/`, in that order, so `.github/` holds none.
- **GitHub reads it from each pull request's base branch**, so every long-lived branch carries it.
- **The last matching line wins**, so every owner of a path goes on that one line.
- **Every owner it names has write access.** GitHub skips a line it cannot read, and marks the
  error when you open the file on GitHub.
- **The account's owner keeps the file itself**: once it names anyone else, its last lines give
  `/CODEOWNERS` and `/.github/` to that owner.
- **Whether a code owner must approve** is set in
  [Branch Protection](Branch-Protection.md).

### Community Health Files

- **They come from the account's [`.github` repository](https://github.com/tannergolden/.github).**
  GitHub shows each of its files, such as `CONTRIBUTING.md` and `SECURITY.md`, in every repository
  on the account that lacks its own.
- **A repository holds its own only where it needs something different**, and its file then
  replaces the account's file of that type.
- **Issue templates come all or none**: a repository's own issue template or `config.yml` drops all
  of the account's.

### Names

Documents are named as Document Styling's
[File Naming & Title Case](../technical/Document-Styling-&-Formatting.md#-file-naming--title-case)
sets out. Code, and the files and folders that hold it, follow its language's conventions, which
[Code Style & Naming](../technical/Code-Style-&-Naming.md) sets out.

---

## 🚫 What Never Gets Committed

> [!IMPORTANT]
> Git keeps every committed file in the repository's history, even after a later commit deletes it.
> Keep a file out before its first commit: removing it afterwards means rewriting history.

| What                         | Such as                                                           | Where it goes instead                                                                                |
| :--------------------------- | :---------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------- |
| Secrets                      | API keys, tokens, passwords, private keys                         | Where [Security & Secrets](Security-&-Secrets.md) keeps them                                         |
| Build output                 | `dist/`, `build/`, compiled files, coverage reports, logs, caches | Rebuilt from source; a release carries what users download                                           |
| Dependency folders           | `node_modules/`, `.venv/`                                         | Installed from the manifest and its lockfile, which are committed, as Dependency Management sets out |
| Local environment files      | `.env`, `.env.local`                                              | A committed `.env.example` that names each variable with a placeholder value                         |
| Large binaries               | Videos, data sets, database dumps, archives, installers           | A release asset, Git LFS or storage outside Git, as [Large Files](#large-files) sets out             |
| Personal editor and OS files | `.DS_Store`, editor backups, personal IDE settings                | Each person's global ignore file                                                                     |

### Ignoring Files

- **`.gitignore` lists the project's output, dependency folders and local files**, and is committed
  so every clone shares it. Start it from the `gitignore` template GitHub publishes for the
  project's language.
- **Each person's own files go in their global ignore file**, `~/.config/git/ignore` by default: an
  editor's backups, or an operating system's `.DS_Store`. A repository may list the common ones as
  well.
- **A file only your clone makes goes in `.git/info/exclude`**, which is never committed.
- **Editor settings a project shares may be committed**, such as `.vscode/settings.json` and
  `.vscode/extensions.json`. GitHub's template for the editor keeps the personal ones out.

### Large Files

Git keeps every version of every file, so a large file weighs down every clone, for good. GitHub
recommends no file over 1 MB and a repository ideally under 1 GB, and refuses a push that holds a
file over 100 MiB.

- **What the project builds is never committed.** Packages, installers and compiled binaries are
  attached to a release as assets, whose total size and bandwidth GitHub does not limit
  ([Releases & Versioning](../distribution/Releases-&-Versioning.md)).
- **A binary over 1 MB that the source needs goes in Git LFS**, such as a video, a recording or a
  design file. Track its type with `git lfs track "<pattern>"` before its first commit: tracking
  does not move a file already in history.
- **Data sets, database dumps and backups stay out of Git**, which is not made to share databases
  or keep backups.
- **Git LFS is the exception, not the default.** Every download of an LFS file, by a clone, a fork
  or a workflow, counts against the owner's bandwidth. GitHub Pages cannot serve LFS files, and a
  template repository cannot use them.

---

## 🌿 Keeping Branches Clean

[Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md) names the
long-lived branches; every other branch is a topic branch, living until its pull request closes.

- **The default branch always works**: it builds and passes its checks. A change reaches it only
  through a pull request whose required checks pass ([Branch Protection](Branch-Protection.md)), and
  a break on it comes first
  ([Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md)).
- **A merged topic branch is deleted**, as [Repository Settings](Repository-Settings.md) sets out.
- **A branch whose pull request closed unmerged is deleted too.** GitHub can restore it from the
  pull request if the work returns.
- **A topic branch idle for three months is finished or deleted**, and GitHub lists it under
  **Stale** on the branches page.
- **Your clone follows**: `git fetch --prune` drops branches GitHub deleted, and your own copy goes
  once its pull request closes.

---

## 💤 Closing Stale Issues & Pull Requests

- **An issue or pull request is stale when it waits on its author and sees no activity for 30
  days.** It waits on an answer to a question, or on a change someone asked for. An issue the owner
  means to work on is never closed for its age.
- **A stale item first gets a comment** that says what it waits on, and that it closes in 14 days
  without an answer.
- **Every close says why, in a comment.** An issue closes as completed, as not planned, or as a
  duplicate of the issue it links.
- **A scheduled workflow may do the warning and the closing**, with the `actions/stale` action.
  GitHub's example of it covers issues only, closing them as not planned; the same action's pull
  request settings cover the rest.

An issue or a pull request that waits on its author moves through these states:

```mermaid
stateDiagram-v2
    accTitle: How an issue or pull request goes stale and closes
    accDescr: An open issue or pull request waits on its author once someone asks a question or a change. When the author answers, it is open again. After 30 days with no activity it is stale, and a comment warns that it closes in 14 days. An answer returns it to open; with no answer, it closes. An open item also closes when it is completed, not planned, or a duplicate.
    direction LR
    state "Waiting on author" as Waiting
    [*] --> Open
    Open --> Waiting: Question asked
    Waiting --> Stale: 30 days quiet
    Stale --> Closed: 14 days, no answer
    Waiting --> Open: Answered
    Stale --> Open: Answered
    Open --> Closed: Done or not planned
    Closed --> [*]
```

---

## 🏁 Archiving A Repository

A repository no one maintains any longer is archived, in this order:

1. Close every open issue, with a comment that says the repository is being archived.
2. Say at the top of the README, and in the repository's description, that it is no longer
   maintained, and what replaces it, if anything.
3. Settle every open pull request and leave `Archived` as the default and only branch, by the steps
   in [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md).
4. Archive it last, under **Danger Zone** in its settings: its code, branches, issues and pull
   requests become read-only for everyone.

---

## ✅ Checking A Repository

These commands check a clone against this standard:

```bash
# List tracked files that an ignore rule matches. The list should be empty.
git ls-files --cached --ignored --exclude-standard

# Show the rule, and the file it is in, that ignores a path.
git check-ignore --verbose <path>

# Show each file's line endings in the index and the working tree, and its attributes.
git ls-files --eol

# Show every attribute set on a path, such as binary or linguist-generated.
git check-attr --all <path>
```

On GitHub, a public repository's community profile checks it for the recommended community health
files, under **Insights > Community Standards**. GitHub's `git-sizer` tool shows what makes a
repository large.

---

## 🧯 When Something Slips Through

- **A file in `.gitignore` is still tracked**: an ignore rule never untracks a file Git already
  tracks. Run `git rm --cached <path>`, then commit, and the rule keeps it out from then on.
- **A `!` rule cannot bring back a file in an ignored folder.** Ignore `<folder>/*` instead, then
  re-include it with `!<folder>/<file>`.
- **GitHub refuses a push for a file over its limit.** If the last commit added it, run
  `git rm --cached <path>` and `git commit --amend --no-edit`. For an earlier commit, rewrite
  history with `git filter-repo`. Then ignore the file, or track it with Git LFS.
- **Build output or a large file reached a topic branch**: delete it in another commit before the
  pull request merges. A squash merge brings the branch's end state to the base branch, not its
  intermediate commits.
- **It reached a long-lived branch**: delete it in another commit, and the history keeps it.
  Rewriting that history takes a force-push, and
  [Branch Protection](Branch-Protection.md) sets which long-lived branches allow one,
  and to whom.
- **A secret was committed**: follow [Security & Secrets](Security-&-Secrets.md) at
  once.
- **Every line of a file shows as changed**: its line endings changed. Check `.gitattributes`, run
  `git add --renormalize .`, and commit.

---

## 🔗 See Also

- [Repository Settings](Repository-Settings.md): the settings behind these rules, such
  as deleting head branches on merge.
- [Security & Secrets](Security-&-Secrets.md): where secrets live, and what to do
  when one is committed.
- [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md): the long-lived
  branches, and `Archived`.
- [Branch Protection](Branch-Protection.md): the rulesets that hold the default branch
  to pull requests.
- [Dependency Management](Dependency-Management.md): manifests, lockfiles and their
  updates.
- [Releases & Versioning](../distribution/Releases-&-Versioning.md): releases, and the assets they
  carry.
- [Document Styling & Formatting](../technical/Document-Styling-&-Formatting.md): how the README and
  every other document are written and named.
- [Code Style & Naming](../technical/Code-Style-&-Naming.md): names and indentation for code.

---

<div align="center">

**A repository holds the project, and only the project.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
