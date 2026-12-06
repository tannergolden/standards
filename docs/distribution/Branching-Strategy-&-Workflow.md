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

- **One branch takes all work.** Every change reaches the default branch on a topic branch, by pull
  request. A hotfix, which goes to `Release`, is the one exception.
- **Topic branches live for hours, or a day or two at most.** A branch drifts further from its base
  every day it runs, and merges harder for it.
- **Work moves up one tier at a time, and only by pull request.** The tiers are `Experimental`,
  `Development`, `Preview` and `Release`, each a step closer to users, and each step up is a
  promotion. The one merge down, the back-merge, takes `Release` into `Development` after a hotfix.
- **In development, only promotions reach `Preview`, and only promotions and hotfixes reach
  `Release`**, so users run what `Preview` validated, plus any hotfix.
- **`Development` stays releasable**, because everything on it moves up together.

The head of each tier shows what has reached that stage of a release. The rules keep the tiers from
drifting apart, the usual trouble with a branch per environment.

---

## 🌿 The Long-Lived Branches

Every repository has the four tiers from its first day, and `Archived` at the end of its life.

| Branch         | Holds                                                        | Takes changes from                                                                   |
| :------------- | :----------------------------------------------------------- | :----------------------------------------------------------------------------------- |
| `Experimental` | The first work, until development starts; after that, spikes | Topic branches while it is the default; after that, direct pushes                    |
| `Development`  | Everything integrated toward the next release                | Topic branches, the promotion from `Experimental`, and the back-merge from `Release` |
| `Preview`      | The release candidate, validated before it reaches users     | Promotion from `Development`                                                         |
| `Release`      | What users run, tagged at each release                       | Promotion from `Preview`, hotfixes, and every fix once the project is completed      |
| `Archived`     | The final state of a repository no longer maintained         | The one push that creates it                                                         |

- **The names are written exactly so**, capitals included, and no other branch takes one of them in
  any letter case.
- **No other branch lives long.** A feature branch ends with its pull request, and tags on
  `Release`, not branches, mark each release.
- **Protection holds them**: no direct push to a long-lived branch, except `Experimental` once it is
  not the default, and the one push that creates `Archived`.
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

1. **On the first day**, start the repository on `Experimental` as its default, and cut
   `Development`, `Preview` and `Release` from its first commit.
2. **Into development**, promote `Experimental` into `Development` by pull request, so `Development`
   starts from everything built so far. Make `Development` the default, then retarget every pull
   request still open against `Experimental`.
3. **Once completed**, promote `Development` up to `Release` a last time, then make `Release` the
   default.
4. **To archive**, merge or close every open pull request. Push the default branch's tip to a
   branch named `Archived` first: once `Archived` is the default, protection holds it to pull
   requests. Make `Archived` the default. Lift the block on deleting the long-lived branches, as
   Branch Protection sets out, then delete every branch but `Archived`.

Once development starts, `Experimental` is a sandbox for spikes. It takes direct pushes and
rewrites, and nothing on it is promoted again. An idea proved there reaches `Development` on a topic
branch cut from `Development`. Never base a topic branch on `Experimental` then: its history can be
rewritten under you.

---

## 🔀 How Work Moves

Work moves between branches only along these paths, and only by pull request:

| From             | Into               | When                                                          | Phase                    |
| :--------------- | :----------------- | :------------------------------------------------------------ | :----------------------- |
| A topic branch   | The default branch | Every change                                                  | Every phase but Archived |
| `Experimental`   | `Development`      | A promotion, once, as development starts                      | Into development         |
| `Development`    | `Preview`          | A promotion: `Development` holds changes worth releasing      | In development           |
| `Preview`        | `Release`          | A promotion: the candidate passed validation                  | In development           |
| `hotfix/<topic>` | `Release`          | A defect in `Release` that cannot wait for the next promotion | In development           |
| `Release`        | `Development`      | The back-merge, at once after a hotfix                        | In development           |

Nothing else merges between the long-lived branches, and the one other move is the push that
creates `Archived`. No promotion skips a tier, and no merge goes down a tier except the back-merge.
While the repository is in development, the paths form one loop:

```mermaid
flowchart LR
    accTitle: How work moves between branches in development
    accDescr: Topic branches merge into Development, and Experimental merges into it once. Development is promoted into Preview, and Preview into Release. A hotfix branch merges into Release, and Release is merged back into Development.
    topic[Topic branch] -->|pull request| dev[Development]
    exp[Experimental] -->|once| dev
    dev -->|promotion| prev[Preview]
    prev -->|promotion| rel[Release]
    hotfix[Hotfix branch] -->|pull request| rel
    rel -->|back-merge| dev
```

---

## 🍃 Topic Branches

A topic branch carries one change, by pull request, into the default branch, or into `Release` for a
hotfix. Every change starts on one, whoever makes it, a person or an agent.

### Naming

- **Name it `<type>/<topic>`**: a type from [Conventional Commits](Conventional-Commits.md), then a
  few lowercase words joined by hyphens, such as `feat/sign-in-page`, `fix/login-redirect` or
  `docs/glossary`.
- **`hotfix/<topic>` is the one other prefix**, for a fix cut from `Release` while the repository is
  in development.
- **The name says what the work is**, never who or which tool made it.
- **Set a tool that opens pull requests to follow the rule** where it has a setting for branch
  names, such as Dependabot's prefix
  ([Dependency Management](../operations/Dependency-Management.md)). Otherwise its branch keeps the
  tool's name: renaming a pull request's head branch closes the pull request.

### Life Of A Topic Branch

- **Start from the tip of the default branch**, fetched first so it is up to date.
- **Hold one goal**, as [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) sets out.
- **Merge it within a day or two**, counting the time in review. Larger work lands in steps that
  each work on their own, with unfinished parts hidden behind a feature flag.
- **Keep few branches open at once**, and rebase the rest as each one merges.
- **Sync it by rebasing onto the tip of its base**, before review and whenever it falls behind or
  conflicts. Resolve conflicts on the topic branch, and run the checks again before you push.
- **Push a rebased branch with `--force-with-lease`**, never `--force`, which can drop commits
  someone else pushed.
- **Rebase only a branch no one else has built on.** Rewriting commits others have based work on
  leaves them to untangle it.
- **Delete it once it merges, and never reuse it.** A branch reused after a squash merge carries its
  squashed commits into the next pull request, and the same conflicts can come back.

A contributor without write access works the same way in a fork, and opens the pull request against
this repository's default branch. [Git Commands](../references/Git-Commands.md) holds the commands
for each step.

### Stacking On Unmerged Work

Branch from the default branch, unless the next goal needs code that is still in review. Then stack:

1. **Branch from the branch under review**, the parent, and open the pull request against it. The
   pull request then shows only the next goal's commits.
2. **Keep the stack short.** Rebase each child whenever its parent changes, and merge the stack
   from the bottom up.
3. **Move the child once the parent squash-merges.** The parent's commits reach the default branch
   as one commit the child does not share. Rebase the child onto the default branch with
   `git rebase --onto`, leaving the parent's commits behind, and push it with `--force-with-lease`.
4. **Check the child's base before it merges.** GitHub retargets its pull request to the parent's
   base when the parent's branch is deleted after merging.

---

## 🚀 Promotion

Promotion merges a tier into the one above it, by pull request. `Experimental` takes its one
promotion as development starts. From then on, while the repository is in development:

1. **Promote `Development` into `Preview`** by pull request, once it holds changes worth releasing
   and its checks pass.
2. **Validate the candidate on `Preview`**, as
   [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md) sets out.
3. **Promote `Preview` into `Release`** by pull request, once the candidate passes.
4. **Tag the release on `Release`**, as [Releases & Versioning](Releases-&-Versioning.md) sets out.

Four rules keep the tiers matched:

- **Unfinished work merges hidden behind a feature flag, or not at all**, since everything on
  `Development` moves up together.
- **A defect found on `Preview` is fixed on `Development`**, by a topic branch, and promoted again.
- **A tier holds no change of its own, configuration included.** What differs between environments
  is set in each environment, never committed to one tier.
- **Work keeps landing on `Development` while `Preview` is validated**, so nothing freezes for a
  release.

---

## 🧯 Hotfixes

A hotfix repairs a defect in `Release` that cannot wait for the next promotion. Anything less urgent
takes the normal path through `Development`.

1. **Cut `hotfix/<topic>` from `Release`.**
2. **Make the smallest change that fixes the defect**, with a test that fails without it. Each
   hotfix branch holds one defect.
3. **Merge it into `Release` by pull request**, and tag the release.
4. **Merge `Release` back into `Development`** by pull request, at once.
5. **Clean up anything rushed later**, on a topic branch from the default branch.

> [!IMPORTANT]
> The back-merge comes before anything else is promoted. The next promotion then carries the fix to
> `Preview`, and `Release` again matches what `Preview` validated.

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
- [Standards Index](../README.md): every standard on this account.

The sources behind it:

- [Trunk Based Development](https://trunkbaseddevelopment.com/) and its
  [Short-Lived Feature Branches](https://trunkbaseddevelopment.com/short-lived-feature-branches/):
  one integration branch, and branches that last a day or two.
- [DORA: Trunk-Based Development](https://dora.dev/capabilities/trunk-based-development/): few
  active branches, merged at least daily, with no code freezes.
- [Patterns For Managing Source Code Branches](https://martinfowler.com/articles/branching-patterns.html):
  maturity, environment, hotfix and experimental branches.
- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow) and
  [A Successful Git Branching Model](https://nvie.com/posts/a-successful-git-branching-model/), with
  its note of reflection.
- [gitworkflows](https://git-scm.com/docs/gitworkflows) and Pro Git's
  [Branching Workflows](https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows) and
  [Rebasing](https://git-scm.com/book/en/v2/Git-Branching-Rebasing): branches merged upward, topic
  branches, and when a rebase is safe.
- [Software Engineering At Google: Version Control And Branch Management](https://abseil.io/resources/swe-book/html/ch16.html):
  why long-lived development branches cost more than they save.
- [Pull Request Merges](https://docs.github.com/en/pull-requests/reference/pull-request-merges),
  [Managing Branches Within Your Repository](https://docs.github.com/en/pull-requests/how-tos/commit-changes/managing-branches-within-your-repository)
  and [Renaming A Branch](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-branches-in-your-repository/renaming-a-branch):
  how GitHub treats a squash-merged branch, a deleted base and a renamed head.
- [git-push](https://git-scm.com/docs/git-push) and [git-rebase](https://git-scm.com/docs/git-rebase):
  `--force-with-lease` and `--onto`.

---

<div align="center">

**One road in, one road up.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
