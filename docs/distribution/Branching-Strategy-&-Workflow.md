<!--
title: '🌿 BRANCHING STRATEGY & WORKFLOW'
description: 'The long-lived branches, the default branch in each phase of a repository, and how topic branches, promotions and hotfixes move work between them. Read it before you create, name, sync, promote or delete a branch.'
type: standard
keywords: [branch naming, feature branch, topic branch, default branch, promotion, hotfix, stacked pull requests, git flow]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🌿 BRANCHING STRATEGY & WORKFLOW

<a name="top"></a>

**Where every change starts, how it moves up the branches, and when each branch ends.**

_Branch briefly, merge often, and promote only upward._

</div>

---

## 💡 What It Covers

This standard sets the branches of every repository on this account, and how work moves between
them. [Branch Protection](../operations/Branch-Protection.md) enforces it, and
[Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) sets how each pull request is
reviewed and merged.

Five rules hold the model together:

- **One branch takes all work.** Every change but a hotfix reaches the default branch on a topic
  branch, by pull request.
- **Topic branches live for hours, or a day or two at most.** A branch drifts further from its base
  every day it runs, and merges harder for it.
- **Work moves up one tier at a time, and only by pull request.** The tiers are `Experimental`,
  `Development`, `Preview` and `Release`, each a step closer to users; each step up is a promotion.
  The one merge down is the back-merge of `Release` into `Development` after a hotfix.
- **In development, `Preview` takes only promotions, and `Release` only those and hotfixes**:
  users run what `Preview` validated, or a hotfix too urgent to wait for the next promotion.
- **`Development` stays releasable**, because everything on it moves up together.

The head of each tier shows what has reached that stage of a release, such as what users run on
`Release`. The rules keep the tiers from drifting apart, the usual trouble with a branch per
environment.

---

## 🌿 The Long-Lived Branches

Every repository has the four tiers from its first day, and `Archived` at the end of its life.

| Branch         | Holds                                                        | Takes changes from                                                                   |
| :------------- | :----------------------------------------------------------- | :----------------------------------------------------------------------------------- |
| `Experimental` | The first work, until development starts; after that, spikes | Topic branches, by pull request, in every phase                                      |
| `Development`  | Everything integrated toward the next release                | Topic branches, the promotion from `Experimental`, and the back-merge from `Release` |
| `Preview`      | The release candidate, validated before it reaches users     | Promotion from `Development`                                                         |
| `Release`      | What users run, tagged at each release                       | Promotion from `Preview`, hotfixes, and every fix once the project is completed      |
| `Archived`     | The final state of a repository no longer maintained         | The one push that creates it                                                         |

- **The names are written exactly so**, capitals included, and no other branch takes one of them in
  any letter case.
- **No other branch lives long.** A feature branch ends with its pull request, and tags on
  `Release`, not branches, mark each release.
- **Protection holds them**: no direct push to a long-lived branch, `Experimental` included, except
  the one push that creates `Archived`.
  [Branch Protection](../operations/Branch-Protection.md) sets the full rules for each branch.

---

## 🌱 The Default Branch By Phase

The default branch is where topic branches start and where their pull requests land. It follows the
repository's phase:

| Phase          | Default branch | Where work lands                               | Ends when                               |
| :------------- | :------------- | :--------------------------------------------- | :-------------------------------------- |
| Experimental   | `Experimental` | Into `Experimental`; nothing is promoted       | The repository is ready for development |
| In development | `Development`  | Into `Development`, then up one tier at a time | The project is completed                |
| Completed      | `Release`      | The occasional fix, into `Release`             | It is no longer maintained              |
| Archived       | `Archived`     | Nowhere                                        | Never                                   |

The owner moves the default branch by hand, in the repository's settings, and it never moves back.
Protection follows the default branch, so each move also changes which branch the default branch's
rules hold. Each phase starts like this:

1. **On the first day**, give `Experimental` its first commit, make it the default, and cut
   `Development`, `Preview` and `Release` from that commit. The first commit is empty, with the
   message [The First Commit's Message](#the-first-commits-message) shows. In a new
   repository, make that commit. In one whose first commit is anything else, such as the README
   GitHub can add when it creates a repository, rewrite its history so the empty commit comes
   first, before anyone else builds on it.
   [Git Commands](../references/Git-Commands.md#-the-first-commit) shows both.
2. **Into development**, promote `Experimental` into `Development` by pull request, so `Development`
   starts from everything built so far. Make `Development` the default, then retarget every pull
   request still open against `Experimental`.
3. **Once completed**, promote `Development` up to `Release` a last time, then make `Release` the
   default.
4. **To archive**, merge or close every open pull request. Push the default branch's tip to a
   branch named `Archived` first: once `Archived` is the default, protection holds it to pull
   requests. Lift the rules that block moving the default and deleting branches, as Branch
   Protection sets out. Make `Archived` the default, then delete every branch but `Archived`.

Once development starts, `Experimental` holds spikes. A spike reaches it like any other change, on
a topic branch cut from `Experimental` and merged by pull request, and `Experimental` is never
promoted again. An idea proved there reaches `Development` on a topic branch cut from
`Development`, never from `Experimental`, which holds other spikes `Development` never takes.

### The First Commit's Message

Every repository's first commit has the same message, so its history starts the same way:

```text
chore(repository): 🌱 start the experimental branch

A branch needs a commit before it can exist, and Experimental is the
default branch from the first day, so every branch starts from this
empty commit. It holds no files, so each file after it arrives on a
topic branch, by a pull request of its own.

Co-Authored-By: <name and address of each AI that shaped it>
Signed-off-by: <your name and no-reply address>
```

- **The title is the same in every repository**, with the `chore` type, since the commit changes
  no file.
- **The body says why the commit exists**: a branch needs one, and it holds no files, so every file
  after it arrives by pull request. It wraps at 72 characters, as
  [Conventional Commits](Conventional-Commits.md#-the-body) sets out.
- **The trailers come last**: a `Co-Authored-By:` line for each AI that shaped the commit, then
  your sign-off, which `git commit -s` adds.

---

## 🔀 How Work Moves

Work moves between branches only along these paths, and only by pull request. A topic branch lands
as one squashed commit; a long-lived branch lands by a merge commit, which keeps its commits:

| From             | Into               | When                                                          | Lands as     |
| :--------------- | :----------------- | :------------------------------------------------------------ | :----------- |
| A topic branch   | The default branch | Every change, in every phase but Archived                     | A squash     |
| A topic branch   | `Experimental`     | A spike, once `Experimental` is not the default               | A squash     |
| `Experimental`   | `Development`      | A promotion, once, as development starts                      | Merge commit |
| `Development`    | `Preview`          | A promotion: `Development` holds changes worth releasing      | Merge commit |
| `Preview`        | `Release`          | A promotion: the candidate passed validation                  | Merge commit |
| `hotfix/<topic>` | `Release`          | A defect in `Release` that cannot wait for the next promotion | A squash     |
| `Release`        | `Development`      | The back-merge, at once after a hotfix                        | Merge commit |

Nothing else merges between the long-lived branches, and the one other move is the push that
creates `Archived`. No promotion skips a tier, and no merge goes down a tier except the back-merge.

A long-lived branch never squashes, because it keeps working after the merge. Squashed, its next
pull request would carry commits already merged, and resolve the same conflicts again, as GitHub's
own guidance warns. A merge commit also keeps each topic's commit in the history of `Release`, so
release notes and the version read every change since the last tag.

A merge commit says why it was made, like any other commit: its body names what it brings and why
now, as [The Merge Commit's Message](#the-merge-commits-message) shows.

This history shows one release and one hotfix while the repository is in development:

```mermaid
%%{init: {'gitGraph': {'mainBranchName': 'Release', 'mainBranchOrder': 0}}}%%
gitGraph
    accTitle: Topic branches squash; promotions and the back-merge make merge commits
    accDescr: One release and one hotfix. Release, Preview and Development start from the same commit. A topic branch with two commits lands on Development as one squashed commit, and the branch itself is left behind. Development is promoted into Preview, and Preview into Release, each by a merge commit, and Release is tagged v1.4.0. A hotfix branch cut from Release lands on it as one squashed commit, tagged v1.4.1. Release is then merged back into Development by a merge commit.
    commit id: "start"
    branch Preview order: 2
    branch Development order: 3
    commit id: "earlier work"
    branch feat/search order: 4
    commit id: "task 1"
    commit id: "task 2"
    checkout Development
    commit id: "squash"
    checkout Preview
    merge Development id: "promotion"
    checkout Release
    merge Preview id: "promotion " tag: "v1.4.0"
    branch hotfix/token order: 1
    commit id: "fix"
    checkout Release
    commit id: "squash " tag: "v1.4.1"
    checkout Development
    merge Release id: "back-merge"
```

---

## 🍃 Topic Branches

A topic branch carries one change, by pull request, into the default branch, into `Experimental`
for a spike once development starts, or into `Release` for a hotfix. Every change starts on one,
whoever makes it, a person or an agent.

### Naming

- **Name it `<type>/<topic>`**: a [Conventional Commits](Conventional-Commits.md) type, then
  lowercase words joined by hyphens, such as `feat/sign-in-page`.
- **`hotfix/<topic>` is the one other prefix**, for a fix cut from `Release` while the repository is
  in development.
- **The name says what the work is**, never who or which tool made it.
- **An AI agent names its branch by the same rule**, never with a name its tool makes up, such as
  `claude/quirky-keller-imeznx`: a tool's prefix and a session's random words say nothing about
  the work. Where the tool assigns a branch like that, the agent creates a `<type>/<topic>` branch
  for the work and opens the pull request from it. A branch with a made-up name is never opened as
  a pull request, and Branch Flow fails one that is, since its prefix is not a commit type.
- **Set a tool that opens pull requests to follow the rule** where it has a setting for branch
  names, such as Dependabot's prefix
  ([Dependency Management](../operations/Dependency-Management.md)). Otherwise its branch keeps the
  tool's name: renaming a pull request's head branch closes it.

### Life Of A Topic Branch

- **Start from the tip of the branch it merges into**, fetched first so it is up to date: the
  default branch, or `Experimental` for a spike.
- **Hold one goal**, as [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) sets out.
- **Merge it within a day or two**, counting the time in review. Larger work lands in steps that
  each work on their own.
- **Keep few branches open at once**, and rebase the rest as each one merges.
- **Sync it by rebasing onto the tip of its base**, before review and whenever it falls behind or
  conflicts. Resolve conflicts on the topic branch, and run the checks again before you push.
- **Push a rebased branch with `--force-with-lease`**, never `--force`, which can drop commits
  someone else pushed.
- **Rebase only a branch no one else has built on.** Rewriting commits others have based work on
  leaves them to untangle it.
- **Delete it once it merges, and never reuse it.** A branch reused after a squash merge carries its
  squashed commits into the next pull request, and the same conflicts can come back.

Where a repository takes pull requests from everyone, a contributor without write access works the
same way in a fork, and opens the pull request against its default branch.
[Git Commands](../references/Git-Commands.md) holds the commands for each step.

### Stacking On Unmerged Work

Branch from the default branch, unless the next goal needs code that is still in review. Then stack:

1. **Branch from the branch under review**, the parent, and target the pull request at it, so it
   shows only the next goal's commits.
2. **Keep the stack short.** Rebase each child whenever its parent changes, and merge the stack
   from the bottom up.
3. **Move the child once the parent squash-merges.** The parent lands as one commit the child does
   not share. Rebase the child onto the default branch with `git rebase --onto`, leaving the
   parent's commits behind, and push it with `--force-with-lease`.
4. **Check the child's base before it merges.** GitHub retargets it to the parent's base when the
   parent's branch is deleted on merge.

---

## 🚀 Promotion

Promotion merges a tier into the one above it, by pull request. `Experimental` is promoted once, as
development starts. Then, while the repository is in development, each release moves up like this:

1. **Promote `Development` into `Preview`** by pull request, once it holds changes worth releasing,
   as [When To Promote](#when-to-promote) sets out, and its checks pass.
2. **Validate the candidate on `Preview`**, as
   [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md) sets out.
3. **Promote `Preview` into `Release`** by pull request, once the candidate passes.
4. **Tag the release on `Release`**, as [Releases & Versioning](Releases-&-Versioning.md) sets out.

Four rules keep the tiers matched:

- **Unfinished work merges hidden behind a feature flag, or not at all**, since everything on
  `Development` moves up together.
- **A defect found on `Preview` is fixed on `Development`**, by a topic branch, and promoted again.
- **A tier holds no change of its own, configuration included.** What differs per environment is
  set there, never in a tier.
- **Work keeps landing on `Development` while `Preview` is validated**, so nothing freezes for a
  release.

### When To Promote

A promotion into `Preview` carries a batch of finished work, so each candidate is worth validating
and each release worth reading about:

- **Promote once `Development` holds a change that ships**: at least one pull request merged since
  the last promotion with `semver: patch` or higher, as
  [Repository Labels](../references/Repository-Labels.md#semantic-versioning) sets out. Changes
  labeled `semver: none`, such as docs, tests and CI, never call for a promotion on their own; they
  go up with the next one.
- **Batch the rest.** Promote at a natural break, such as a finished feature or a milestone, rather
  than after each merge.
- **Keep one promotion open per tier.** Open the next into a tier only once the last one into it has
  merged or closed, so promotions do not open one after another.
- **Two fixes promote alone, at once**: a security fix, and a fix for a defect found on `Preview` or
  `Release`. A defect in `Release` too urgent even for that takes a [hotfix](#-hotfixes).

### The Merge Commit's Message

A promotion lands as a merge commit whose message follows the same shape as the first commit's. The
repository's settings leave a merge commit's description blank, so write its body and trailers in
the merge box, as [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) sets out. A
repository's first promotion, from its pull request 17, reads:

```text
chore(promotion): 🚀 promote Experimental to Development (#17)

Development starts from everything built on Experimental so far, as
the move into development in Branching Strategy & Workflow sets out.
This merge brings in the 16 changes merged there, #1 to #16, and keeps
each as its own commit. Development becomes the default branch next,
so topic branches start from it and merge into it.

Co-Authored-By: <name and address of each AI that shaped it>
Signed-off-by: <your name and no-reply address>
```

- **The title is the pull request's**, which GitHub fills in with its number:
  `chore(promotion): 🚀 promote <tier> to <tier above>`, with the `chore` type, since the changes it
  carries keep their own commits.
- **The body says what the merge brings and why now**: the pull requests merged into the lower tier
  since its last promotion, by number, and the reason to promote, such as development starting,
  changes worth releasing, or a candidate that passed validation. It ends with what follows, such
  as a new default branch or a release tag.
- **The trailers come last**, as on the first commit: a `Co-Authored-By:` line for each AI that
  shaped it, then your sign-off, written in the box.

The back-merge after a hotfix takes the same shape, naming the hotfix it brings back into
`Development`.

---

## 🧯 Hotfixes

A hotfix repairs a defect in `Release` that cannot wait for the next promotion. Anything less urgent
goes through `Development`.

1. **Cut `hotfix/<topic>` from `Release`.**
2. **Make the smallest change that fixes the defect**, with a test that fails without it. Each
   hotfix branch holds one defect.
3. **Merge it into `Release` by pull request**, and tag the release.
4. **Merge `Release` back into `Development`** at once. Merge `Release` into a branch cut from
   `Development`, such as `chore/back-merge-<version>`, so it is up to date, resolve any conflict
   there, and land it on `Development` by pull request, with a merge commit.
5. **Clean up anything rushed later**, on a topic branch from the default branch.

> [!IMPORTANT]
> The back-merge comes before anything else is promoted. The next promotion then carries the fix to
> `Preview`, and `Release` again matches what `Preview` validated, fix included.

Once `Release` is the default, every fix is an ordinary topic branch cut from it, such as
`fix/<topic>`, and nothing is merged back.

---

## 🔗 See Also

- [Branch Protection](../operations/Branch-Protection.md): the rules that hold each branch to this
  model.
- [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md): what one pull request holds, and
  how it is reviewed and merged.
- [Conventional Commits](Conventional-Commits.md): the types a branch name starts with.
- [Releases & Versioning](Releases-&-Versioning.md): the tags and release notes on `Release`.
- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): the checks each pull
  request passes, and how a candidate on `Preview` is validated.
- [Testing Strategy](Testing-Strategy.md): the failing test every fix brings, a hotfix included.
- [Git Commands](../references/Git-Commands.md): the commands that carry out each step.
- [Glossary](../references/Glossary.md): the terms these documents use.
- [Documentation](../README.md): every standard on this account.

---

<div align="center">

**One road in, one road up.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
