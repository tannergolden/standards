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

Every commit in every repository on this account follows this standard, whoever or whatever writes
it: a person, an AI agent working with one, a bot such as Dependabot, or a GitHub workflow, action
or script that commits by itself. A repository's own documents may set another rule for its own
commits, and theirs then wins.

A commit is read long after it is written: in review, in `git log` and `git blame`, and by the
tools that write a changelog. So every commit:

- **Says what it changes**, in a title a person can scan and a tool can parse.
- **Says why**, in a body only its author could write.
- **Names the person who answers for it**, and carries a signature that proves where it came from.

The format is [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/), held
to three rules the specification leaves optional. Every title has a scope, every commit has a body,
and a breaking change is marked in both the title and a footer. The trailers, the sign-off and the
signature come from Git and GitHub.

A tool meets every rule here as a person does: the title's format and type, the body that says
why, the trailers and the sign-off. Configure each tool to meet them. Dependabot's `commit-message`
setting, with `prefix: 'build'` and `include: 'scope'`, gives titles such as
`build(deps): bump <dependency> from <old> to <new>`, as
[Dependency Management](../operations/Dependency-Management.md) sets out. Dependabot has no setting
for the emoji, so its pull request's title gets one, such as `build(deps): 📦 bump …`, before the
squash merge makes that title the commit's. A workflow that commits
writes its whole message to this standard. Where a tool has no setting for a rule, its work is
brought in line before it merges, as
[Guiding Principles](../introduction/Guiding-Principles.md#a-person-answers-for-every-change) sets
out.

---

## 🧱 The Shape Of A Commit

A message has three parts, with one blank line between each:

```text
<type>(<scope>): <emoji> <subject>

<body: why the change, wrapped at 72 characters>

<footers and trailers, one to a line, with Signed-off-by: last>
```

Every title carries one emoji. A whole commit reads like this:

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
the title is one line: `<type>(<scope>): <emoji> <subject>`, and a breaking change puts a `!`
before the colon.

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
- **The type tells a release tool how the version moves**, as
  [Releases & Versioning](Releases-&-Versioning.md) sets out.
- **Topic branches take the same types**, named `<type>/<topic>`:
  [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md) sets them out.

### Scope

- **Every title has a scope**, so a log of a hundred commits still answers "where?".
- **The scope is a kebab-case noun** naming the area changed, such as a module, folder or topic:
  `auth`, `deps`, `conventional-commits`.
- **An area keeps its scope** across commits, so the log can be searched by it. A change to the
  whole repository takes `repository`.

### Subject

- **It gives an order to the codebase**, in the imperative: `add`, `fix`, `remove`, never `added`
  or `adds`.
- **It is lowercase from its first word**, with no full stop. A name keeps its own capitals, as
  `GitHub` does.
- **It says what changes**, not which files or that work happened:
  `match names with a typo`, never `update search.py` or `fix bug`.
- **It starts with one emoji**, then a space, chosen for what the change does, such as the one
  beside its type in the table above. It never stands in for a word, so the title reads the same
  without it.

### Length

The whole title is at most 72 characters, its type, scope and emoji included. Shorter is better:
the title is often all a reader sees, in `git log --oneline` and in a list of pull requests.

### Titles, Good And Bad

| Title                                                  | What is wrong                          | Written well                                                             |
| :----------------------------------------------------- | :------------------------------------- | :----------------------------------------------------------------------- |
| `fix(auth): 🐛 fix login bug`                          | Says nothing the type did not          | `fix(auth): 🐛 accept tokens from clocks that run ahead`                 |
| `feat(search): ✨ Added fuzzy matching.`               | Past tense, a capital and a full stop  | `feat(search): ✨ match names with a typo in them`                       |
| `docs: 📝 update readme`                               | No scope, and "update" says nothing    | `docs(readme): 📝 list the tools the setup installs`                     |
| `docs(readme): list the tools the setup installs`      | No emoji                               | `docs(readme): 📝 list the tools the setup installs`                     |
| `fix!(api): 🐛 reject requests with no content type`   | The `!` belongs right before the colon | `fix(api)!: 🐛 reject requests with no content type`                     |
| `build(deps): 📦 bump the parser and fix the date bug` | Two changes in one commit              | `build(deps): 📦 bump the parser`, then `fix(dates): 🐛 read week dates` |

---

## 💥 Breaking Changes

A change that breaks what others rely on, such as an interface, a command, a file path or a
setting, is marked twice:

- **A `!` right before the colon** of the title, as in `feat(api)!: ✨ drop the v1 endpoints`, which
  shows wherever the title does.
- **A `BREAKING CHANGE:` footer**, the first footer, saying in a sentence or two what breaks and
  what a user does about it.

The specification asks for either mark. This account asks for both, so neither a one-line log nor
a changelog can miss the break. Any type can carry one, and `BREAKING CHANGE` is always in
capitals. The body explains the rest: why the break is worth it, and how to move across.

---

## 📝 The Body

Every commit has a body, however small the change: the diff already shows what changed, and only
the body can say why. It starts after one blank line, and its lines wrap at 72 characters.
`git log` indents a message by four spaces, so each line still fits in 80 columns. A URL or a line
of output that cannot break may run longer. A merge commit has a body too: the repository's
settings leave it blank, so write it in the merge box.

The body says, in this order and as far as each applies:

1. **The problem**: what is wrong without the change, in the present tense.
2. **The change and its reason**: what it does, in the imperative, and why this way.
3. **What was weighed**: the alternatives set aside, and what the change leaves out on purpose.
4. **The evidence**: the error a user saw, or the numbers behind a claim about speed or size.

- **It stands on its own.** Summarize the issue or the discussion it came from, rather than only
  linking to it.
- **It names another commit by short hash, title and date**, as
  `git show -s --pretty=reference <commit>` prints them.
- **It is plain text**: paragraphs, and hyphen lists where they help. It follows the
  [Plain Words](../technical/Document-Styling-&-Formatting.md#plain-words) of Document Styling,
  with no em or en dash.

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
| `Signed-off-by:`   | Always, as the last line you write               | `Signed-off-by: <your name and no-reply address>`     |

The lines keep the order of the table, and any other trailer goes above the sign-off. Where GitHub
adds a trailer below it as it merges a pull request, such as `Co-authored-by:`, leave it. GitHub
closes an issue named in `Closes:` once the commit reaches the default branch.

### Co-Authors

- **Each co-author gets one `Co-Authored-By:` line**, a person or an AI, on each commit they helped
  make and on no other.
- **A person is named with their agreement**, and with the address they want used. An address on
  their GitHub account credits them with the contribution, and their GitHub no-reply address keeps
  a private one out of the history.
- **An AI is credited by its `Co-Authored-By:` line alone.** No line in the message links the
  agent's session, chat or run, such as a `Claude-Session:` trailer or a session URL. Readers
  cannot open that private record, and the history keeps the link after the session ends, so turn
  off any tool setting that adds one.

### Reverts

A revert takes the `revert` type and the scope of what it undoes. Its subject says what comes out,
its body says why, and a `Refs:` footer names the reverted commits by hash. Rewrite the message
`git revert` writes, or the title of the pull request GitHub's **Revert** button opens, into this
form before it merges.

---

## 🪪 Sign-Off

The last line of every commit you write is the `Signed-off-by:` of the person who answers for it.
With it, they certify the Developer Certificate of Origin: that they created the change, or received
it unchanged from someone who certified it, and have the right to submit it. They also agree that a
record of it, sign-off included, is kept indefinitely.

The certificate speaks of the open source license a project names. A repository without a license
names none, so there the sign-off certifies the rest: who made the change, and their right to
submit it.

- **Only a person can certify it**, so an AI is credited as a co-author and never signs off:
  [Artificial Intelligence](../introduction/Artificial-Intelligence.md) sets out how. A bot signs
  off in its own name but certifies nothing: a person's sign-off on the merge does, as below.
- **It matches the author.** You author the commits you write, and your sign-off carries the same
  name and address. That address is your ID-based GitHub no-reply address, which keeps a private
  inbox out of a history copied into every clone. The ID-based form also survives a change of
  username.
- **It is made on purpose, every time.** Git has no setting that makes `git commit` add it by
  default, and calls adding one a conscious act. `git commit -s` adds it as the committer, which is
  you when you make the commit. `git revert -s` does the same for a revert.
- **GitHub's web interface has no `-s`.** There, the setting **Require contributors to sign off on
  web-based commits** signs off each commit made there, a merge included, in the name of whoever
  makes it.
  [Repository Settings](../operations/Repository-Settings.md) turns it on.
- **A bot or a workflow signs off as itself.** Its commit on its own branch is authored and signed
  off in its own name, so the sign-off names its author. Dependabot's commits end with
  `Signed-off-by: dependabot[bot] <support@github.com>`, as its commits show; GitHub's
  documentation does not describe it. A workflow that commits signs off with the identity it
  commits as.
- **A person answers for everything that lands.** A bot's or a workflow's commit reaches a
  long-lived branch only through its pull request's squash merge, which a person with write
  access reviews and merges.

---

## 🔐 Signed Commits

Every commit is signed with an SSH or GPG key, so GitHub shows it as **Verified**.

> [!IMPORTANT]
> **Signing is not signing off, and every commit does both.** The signature proves whose key made
> the commit. The sign-off is a statement its author makes about it.

- **GitHub checks a signature against the keys on an account.** Add your public key to your
  account. An SSH key goes in as a **signing key**, so one you already sign in with is added again.
  Commit with an address verified on that same account.
- **GitHub signs the commits it makes itself**, a squash merge included, and they show as Verified
  too.
- **GitHub shows no status for an unsigned commit**, and **Unverified** for a signature it cannot
  verify. Before its pull request merges, sign such a commit with a key on your account.
- **Signing needs no step per commit.** [Git Commands](../references/Git-Commands.md) sets Git up
  to sign every commit it makes.

---

## 🌿 What A Commit Holds

Each commit does one task, so a reviewer can step through a pull request one task at a time.

- **A task is one change a reviewer can judge on its own**: a fix, a step toward a feature, a
  refactor. One change made across many files for one reason, such as a rename, stays one commit.
- **Formatting, moves and renames each take a commit of their own**, so the diff of the real change
  stays readable. A move changes nothing in the code it moves, so its diff shows only where it went.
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

- [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md): the title that a squash
  merge turns into a commit, and the body it links to.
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

---

<div align="center">

**Every commit says what it changes, why, and who answers for it.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
