<!--
title: '💬 CONVENTIONAL COMMITS'
description: 'How every commit on this account is titled, explained, credited, signed off and signed. Read it before you write a commit, title a pull request or review either.'
type: standard
keywords: [commit message, commit types, breaking change, git trailers, co-authored-by, signed-off-by, dco, signed commits]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 💬 CONVENTIONAL COMMITS

<a name="top"></a>

**How every commit on this account is titled, explained, credited, signed off and signed.**

_The diff shows what changed. The message says why._

</div>

---

## 💡 What It Covers

Every commit in every repository on this account follows this standard, whoever writes it: a
person, or an AI agent working with one. A repository's own documents may set another rule for
its own commits, and theirs then wins.

A commit is read long after it is written: in review, in `git log` and `git blame`, and by the
tools that write a changelog. So every commit:

- **Says what it changes**, in a title a person can scan and a tool can parse.
- **Says why**, in a body only its author could write.
- **Names the person who answers for it**, and carries a signature that proves where it came from.

The format is [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/), held
to three rules the specification leaves optional. Every title has a scope, every commit has a body,
and a breaking change is marked in both the title and a footer. The trailers, the sign-off and the
signature come from Git and GitHub.

A bot's own commits, such as Dependabot's, take the type and scope its configuration sets. The
rest of this standard binds the people and agents who write commits.

---

## 🧱 The Shape Of A Commit

A message has three parts, with one blank line between each:

```text
<type>(<scope>): <emoji> <subject>

<body: why the change, wrapped at 72 characters>

<footers and trailers, one to a line, with Signed-off-by: last>
```

The emoji is optional. A whole commit reads like this:

```text
fix(auth): 🐛 accept sign-in tokens from clocks that run ahead

A token records when it was issued, and the server refuses one dated
in the future. A phone whose clock runs a few seconds fast receives a
token the server calls not yet valid, so sign-in fails on correct
credentials and says nothing useful.

Allow sixty seconds of forward skew. The phone's clock is not the
server's to set, and the token's expiry still limits how long it lives.

Closes: #142
Co-Authored-By: <co-author's name and address>
Signed-off-by: <your name and no-reply address>
```

---

## 🪧 The Title

Git treats the text up to the first blank line as the commit's title, and uses it throughout. So
the title is one line: `<type>(<scope>): <subject>`. An emoji may come before the subject, and a
breaking change puts a `!` before the colon.

A pull request's title follows this format too, since a squash merge makes it the commit's title,
with its number added, such as `(#22)`.
[Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) owns that title.

### Type

| Type       | For a change that                                               | Emoji, such as |
| :--------- | :-------------------------------------------------------------- | :------------- |
| `feat`     | Adds a feature or a capability for the people who use it        | ✨             |
| `fix`      | Fixes a bug                                                     | 🐛 or 🩹       |
| `docs`     | Changes documentation only                                      | 📝             |
| `style`    | Changes formatting only, leaving what the code does as it is    | 🎨             |
| `refactor` | Restructures code without fixing a bug or adding a feature      | ♻️             |
| `perf`     | Makes something faster or lighter                               | ⚡             |
| `test`     | Adds missing tests or corrects existing ones                    | 🧪             |
| `build`    | Changes the build system or external dependencies               | 📦             |
| `ci`       | Changes the configuration and scripts of continuous integration | ⚙️             |
| `chore`    | Maintains the repository without touching source or tests       | 🧹             |
| `revert`   | Reverts an earlier commit                                       | ⏪             |
| `security` | Closes a vulnerability, or hardens the project against one      | 🔒             |

- **A change that fits two types is two changes**, so it is two commits.
- **The type tells a release tool how the version moves**: `feat`, `fix` and a breaking change move
  it, and [Releases & Versioning](Releases-&-Versioning.md) sets how.
- **Topic branches take the same types**, named `<type>/<topic>`:
  [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md) sets them out.

### Scope

- **Every title has a scope**, which the specification leaves optional, so a log of a hundred
  commits still answers "where?".
- **The scope is a lowercase, kebab-case noun** naming the area changed, such as a module, a folder
  or a document's topic: `auth`, `deps`, `conventional-commits`.
- **An area keeps its scope** from one commit to the next, so the log can be searched by it. A
  change to the repository as a whole takes `repository`.

### Subject

- **It gives an order to the codebase**, in the imperative: `add`, `fix`, `remove`, never `added`
  or `adds`.
- **It is lowercase from its first word**, with no full stop. A name keeps its own capitals, as
  `GitHub` does.
- **It says what changes**, not which files changed or that work happened:
  `match names with a typo`, never `update search.py` or `fix bug`.
- **One emoji may come first**, then a space, chosen for what the change does. It never stands in
  for a word.

### Length

The whole title is at most 72 characters, its type, scope and emoji included. Shorter is better:
the title is often all a reader sees, in `git log --oneline` and in a list of pull requests.

### Titles, Good And Bad

| Title                                               | What is wrong                          | Written well                                                       |
| :-------------------------------------------------- | :------------------------------------- | :----------------------------------------------------------------- |
| `fix(auth): fix login bug`                          | Says nothing the type did not          | `fix(auth): accept tokens from clocks that run ahead`              |
| `feat(search): Added fuzzy matching.`               | Past tense, a capital and a full stop  | `feat(search): match names with a typo in them`                    |
| `docs: update readme`                               | No scope, and "update" says nothing    | `docs(readme): list the tools the setup installs`                  |
| `fix!(api): reject requests with no content type`   | The `!` belongs right before the colon | `fix(api)!: reject requests with no content type`                  |
| `build(deps): bump the parser and fix the date bug` | Two changes in one commit              | `build(deps): bump the parser`, then `fix(dates): read week dates` |

---

## 💥 Breaking Changes

A change that breaks what others rely on, such as an interface, a command, a file path or a
setting, is marked twice:

- **A `!` right before the colon** of the title, as in `feat(api)!: drop the v1 endpoints`, which
  shows wherever the title does.
- **A `BREAKING CHANGE:` footer**, the first footer, saying in a sentence or two what breaks and
  what a user does about it.

The specification asks for either mark. This account asks for both, so neither a one-line log nor
a changelog can miss the break. Any type can carry one, and `BREAKING CHANGE` is always written in
capitals. The body explains the rest: why the break is worth it, and how to move across.

---

## 📝 The Body

Every commit has a body, however small the change: the diff already shows what changed, and only
the body can say why. It starts after one blank line, and its lines wrap at 72 characters.
`git log` indents a message by four spaces, so each line still fits in 80 columns. A URL or a line
of output that cannot break may run longer.

The body says, in this order and as far as each applies:

1. **The problem**: what is wrong without the change, in the present tense.
2. **The change and its reason**: what it does, in the imperative, and why this way.
3. **What was weighed**: the alternatives set aside, and what the change leaves out on purpose.
4. **The evidence**: the error a user saw, or the numbers behind a claim about speed or size.

- **It stands on its own.** Summarize the issue or the discussion it came from, rather than only
  linking to it.
- **It names another commit by short hash and title**, as
  `git show -s --pretty=reference <commit>` prints them.
- **It is plain text**: paragraphs, and lists with a hyphen where they help. It follows the
  [Plain Words](../technical/Document-Styling-&-Formatting.md#plain-words) of Document Styling, and
  never uses an em dash or an en dash.

---

## 🧾 Footers & Trailers

The message ends with one block of footers and trailers, after one blank line, with no blank line
inside it. Each line is `Key: value`, the key in letters, digits and hyphens; `BREAKING CHANGE` is
the one key with a space. Git finds trailers only in that last block, so nothing follows it.

| Line               | Goes in when                                     | Example                                               |
| :----------------- | :----------------------------------------------- | :---------------------------------------------------- |
| `BREAKING CHANGE:` | The change breaks what others rely on            | `BREAKING CHANGE: the v1 endpoints are gone; call v2` |
| `Refs:`            | The change relates to an issue or undoes commits | `Refs: #142`                                          |
| `Closes:`          | The change finishes an issue                     | `Closes: #142`                                        |
| `Co-Authored-By:`  | Someone else helped make this commit             | `Co-Authored-By: <name and address>`                  |
| `Signed-off-by:`   | Always, as the very last line                    | `Signed-off-by: <your name and no-reply address>`     |

The lines keep the order of the table, and any other trailer, such as one a tool adds, goes above
the sign-off. GitHub closes an issue named in `Closes:` once the commit reaches the default branch.

### Co-Authors

- **Each co-author gets one `Co-Authored-By:` line**, a person or an AI, on each commit they helped
  make and on no other.
- **A person is named with their agreement**, and with the address they want used. An address on
  their GitHub account credits them with the contribution, and their GitHub no-reply address keeps
  a private one out of the history.

### Reverts

A revert takes the `revert` type and the scope of what it undoes. Its subject says what comes out,
its body says why, and a `Refs:` footer names the reverted commits by hash. Rewrite the message
`git revert` writes, or the title of the pull request GitHub's **Revert** button opens, into this
form before it merges.

---

## 🪪 Sign-Off

The last line of every commit is the `Signed-off-by:` of the person who answers for it. With it,
they certify the [Developer Certificate of Origin](https://developercertificate.org/): that they
have the right to submit the change. They also agree that a record of it, sign-off included, is
kept indefinitely.

- **Only a person can certify it**, so an AI is credited as a co-author and never signs off:
  [Artificial Intelligence](../introduction/Artificial-Intelligence.md) sets out how.
- **It matches the author.** The author is the person who answers for the change, and the sign-off
  carries the same name and address. That address is your ID-based GitHub no-reply address, which
  keeps a private inbox out of a history copied into every clone. The ID-based form also survives
  a change of username.
- **It is made on purpose, every time.** Git has no setting that makes `git commit` add it by
  default, so that every sign-off is made knowingly. `git commit -s` adds it as the committer,
  which is you when you make the commit. `git revert -s` does the same for a revert.
- **GitHub's web interface has no `-s`.** There, the setting **Require contributors to sign off on
  web-based commits** signs off each edit and merge in its author's name.
  [Repository Settings](../operations/Repository-Settings.md) turns it on.

---

## 🔐 Signed Commits

Every commit is signed with an SSH or GPG key, so GitHub shows it as **Verified**.

> [!IMPORTANT]
> **Signing is not signing off, and every commit does both.** The signature proves whose key made
> the commit. The sign-off is a statement its author makes about it.

- **GitHub checks a signature against the keys on an account.** Add your public key to your
  account. An SSH key goes in as a **signing key**, so one you already sign in with is added again.
  The commit's committer address must be a verified address on that same account.
- **GitHub signs the commits it makes itself**, a squash merge included, and they show as Verified
  too.
- **GitHub shows no status for an unsigned commit**, and **Unverified** for a signature it cannot
  verify. Before its pull request merges, sign such a commit with a key on your account.
- **Signing needs no step per commit.** [Git Commands](../references/Git-Commands.md) sets Git up
  to sign every commit it makes.

---

## 🌿 What A Commit Holds

Each commit does one task. A pull request holds one goal, and each task toward it is its own
commit. A reviewer can then step through the change one task at a time.

- **A task is one change a reviewer can judge on its own**: a fix, a step toward a feature, a
  refactor. One change made across many files for one reason stays one commit.
- **Formatting, moves and renames each take a commit of their own**, so the diff of the real change
  stays readable. A move changes nothing in the code it moves.
- **A title that needs "and" names two tasks**, so the work is two commits.
- **Nothing secret goes in a commit**, in its changes or its message, and a later commit that
  deletes it does not take it back. [Security & Secrets](../operations/Security-&-Secrets.md) says
  what to do when one lands.

---

## 🧯 Fixing A Commit

- **Before its pull request merges**, fix a commit that breaks this standard on its topic branch.
  Reword it, add the missing sign-off or sign it again, then push with `--force-with-lease`.
  [Git Commands](../references/Git-Commands.md) has the commands.
- **Once it merges, treat it as final**: Pro Git calls pushed work final unless there is good
  reason to change it. [Branch Protection](../operations/Branch-Protection.md) decides who may ever
  rewrite a long-lived branch.

---

## 🔗 See Also

- [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md): the title and body that a
  squash merge turns into a commit.
- [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md): topic branches, named with the
  same types.
- [Releases & Versioning](Releases-&-Versioning.md): how types and breaking changes set the version
  and the changelog.
- [Git Commands](../references/Git-Commands.md): signing, signing off and rewording, step by step.
- [Artificial Intelligence](../introduction/Artificial-Intelligence.md): how an AI is credited on a
  commit.
- [Security & Secrets](../operations/Security-&-Secrets.md): what never enters a commit.
- [Repository Settings](../operations/Repository-Settings.md): the sign-off GitHub adds to commits
  made on the web.
- [Document Styling & Formatting](../technical/Document-Styling-&-Formatting.md): the plain words a
  message is written in.

The sources behind it:

- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/): the format.
- [git-commit](https://git-scm.com/docs/git-commit),
  [git-interpret-trailers](https://git-scm.com/docs/git-interpret-trailers) and
  [gitfaq](https://git-scm.com/docs/gitfaq): the title, the trailers and the sign-off.
- [Git's SubmittingPatches](https://git-scm.com/docs/SubmittingPatches), the Linux kernel's
  [Submitting Patches](https://www.kernel.org/doc/html/latest/process/submitting-patches.html) and
  [Pro Git on contributing](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project):
  what a message says, and how work splits into commits.
- Pro Git's [Rewriting History](https://git-scm.com/book/en/v2/Git-Tools-Rewriting-History): why
  pushed work is treated as final.
- The [Developer Certificate of Origin](https://developercertificate.org/), and the kernel's
  [AI Coding Assistants](https://www.kernel.org/doc/html/latest/process/coding-assistants.html):
  what a sign-off certifies, and who can make it.
- GitHub's
  [Creating A Commit With Multiple Authors](https://docs.github.com/en/pull-requests/how-tos/commit-changes/creating-a-commit-with-multiple-authors),
  [About Commit Signature Verification](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification)
  and
  [Managing The Commit Signoff Policy](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/managing-the-commit-signoff-policy-for-your-repository).

---

<div align="center">

**Every commit says what it changes, why, and who answers for it.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
