<!--
title: '🔒 BRANCH PROTECTION'
description: 'The rulesets that hold the long-lived branches and release tags of every repository on this account: what each rule does, who may bypass it, and why. Read it before you set or change a ruleset, or when one blocks a push or a merge.'
type: standard
keywords: [rulesets, protected branches, bypass list, required status checks, signed commits, tag protection, force push, code owners]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔒 BRANCH PROTECTION

<a name="top"></a>

**The rulesets that hold this account's long-lived branches and release tags, and why.**

_What others build on never moves under them._

</div>

---

## 💡 What Protection Is For

Every repository on this account protects its long-lived branches (`Experimental`, `Development`,
`Preview` and `Release`) and its release tags with rulesets. A ruleset is a named set of rules that
GitHub enforces on the branches or tags it targets.
[Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md) sets out what each
branch is for; this standard sets out what holds it, and why.

- **Every change is recorded and checked.** A long-lived branch takes changes by pull request, and
  its rulesets check each one before it merges. The only direct pushes are to `Experimental` once it
  is not the default, the one that creates `Archived`, and the owner's history repairs.
- **Shared history never moves.** Force pushes and deletions are blocked, so a commit others built
  on, or a release tag someone pinned, stays where it is.
- **GitHub enforces the rules, so nobody has to remember them.** A rule kept by habit fails the day
  someone forgets it, or works in a hurry.

The repository's owner sets the rulesets by hand, in its settings, as
[Setting & Changing The Rulesets](#-setting--changing-the-rulesets) describes.

### Rulesets, Not Classic Branch Protection

Rulesets hold every protected branch and tag on this account, and classic branch protection rules
are not used. Where one exists, convert it with **Convert to ruleset** in the branch settings, then
delete it: a leftover rule still applies.

- **Nobody passes a ruleset unless its bypass list names them**, the owner included. A classic rule
  exempts admins unless told not to, and on a repository owned by a personal account it can take no
  bypass list.
- **Rulesets layer.** Several can hold one branch, and every rule of each applies, the strictest
  version winning. Only one classic rule applies to a branch at a time.
- **Anyone with read access can see them**, on the repository's rules page (`/rules`) and in the
  merge box of a blocked pull request.
- **A ruleset can be disabled without being deleted**, and rulesets protect tags as well as
  branches.

GitHub offers rulesets on public repositories under every plan, and on a private repository only
where the owner's plan includes them. A private repository without them follows this standard all
the same; only the enforcement is missing.

---

## 🧱 The Rulesets

Every repository carries these rulesets, named for their purpose and set **Active**. The table shows
what the branch rulesets hold; the sections after it say why, and describe the tag ruleset.

| Rule               | Integration                                    | Promotion                             | Experimental                        |
| :----------------- | :--------------------------------------------- | :------------------------------------ | :---------------------------------- |
| **Targets**        | The default branch, and `Development`          | `Preview` and `Release`               | `Experimental`                      |
| **Pull request**   | Required, with squash merges only              | Required                              | Not required                        |
| **Status checks**  | Required, on a branch up to date with its base | Not required                          | Not required                        |
| **Linear history** | Required                                       | Not required                          | Not required                        |
| **Signed commits** | Required                                       | Required                              | Not required                        |
| **Approvals**      | Zero while one maintainer works alone          | Zero while one maintainer works alone | None: no pull request rule          |
| **Force pushes**   | Blocked                                        | Blocked                               | Allowed to anyone with write access |
| **Deletion**       | Blocked                                        | Blocked                               | Blocked                             |
| **Bypass list**    | The repository admin role: the owner           | Empty                                 | Empty                               |

### The Integration Ruleset

The integration ruleset holds the branch that topic branches merge into. It targets `Development` by
name, and the default branch as such, so it follows the default through each phase.

- **Require a pull request before merging**, with squash as the only allowed merge method: each
  pull request lands as one commit, as
  [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out.
- **Require status checks to pass before merging**, with **Require branches to be up to date before
  merging**, as [Required Checks](#-required-checks) sets out.
- **Require linear history**: a second guard, so no merge commit lands even if the allowed merge
  methods widen.
- **Require signed commits**, as [Signed Commits](#-signed-commits) sets out.
- **Block force pushes** and **Restrict deletions**: the history others build on never moves, and
  the branch cannot be removed.

Its bypass list holds the repository admin role, set to **Always allow**, because the jobs below
happen outside a pull request. On a repository owned by a personal account, only the owner holds
that role. The owner uses the bypass only for what a rule cannot express:

- **Moving the default branch** at each phase. GitHub refuses that change to an admin while a
  force-push block holds the branch, unless they may bypass the ruleset that sets it.
- **Repairing history**: removing content that must not stay in it, for a legal or privacy reason.
  A leaked credential is revoked first, as [Security & Secrets](Security-&-Secrets.md) sets out,
  because rewriting history removes no copy already made.

> [!IMPORTANT]
> The bypass lifts every rule of the ruleset for the owner, not only the force-push block. A direct
> push, or a merge without its checks or approvals, would pass as well. GitHub records each use
> among the rule insights. The owner uses it for those jobs alone, and merges by pull request like
> everyone else.

### The Promotion Ruleset

The promotion ruleset holds `Preview` and `Release`, which carry what is about to ship and what has
shipped. It requires a pull request and signed commits, and blocks force pushes and deletion.

Its bypass list is empty, so the owner cannot rewrite or delete these branches by accident either.
Doing that takes disabling the ruleset first, a deliberate step. Blocking deletion also stops GitHub
deleting `Preview` or `Release` as a head branch, when a pull request from it merges. The ruleset
sets no merge method of its own, so the repository's merge settings apply, as
[Repository Settings](Repository-Settings.md) sets out.

### The Experimental Ruleset

The experimental ruleset holds `Experimental` and blocks its deletion, with an empty bypass list.
Automatic branch deletion would otherwise remove it when the pull request that promotes it into
`Development` merges.

Once `Experimental` is not the default, deletion is its only protection: anyone with write access
may push and force-push to it. Its work reaches `Development` only by a pull request, which the
integration ruleset checks.

### The Release Tags Ruleset

A tag ruleset targets the pattern `v*.*.*`. The pattern names all three parts of a version, so it
matches every release, pre-releases included, and no shorter tag such as `v1`. Its rules are
**Restrict updates**, **Restrict deletions** and **Block force pushes**, with an empty bypass list.

Once a release tag exists, nobody moves or deletes it, the owner included. A version names one
commit for good, so whoever pins it gets the same code every time. Deletion is blocked too, because
a tag deleted and created again could name another commit. Creating one stays open to anyone with
write access, since each release adds one.

[Releases & Versioning](../distribution/Releases-&-Versioning.md) sets the tag names, and decides
whether a published release is made immutable. That locks its tag and assets, and keeps the tag
name from ever being reused.

---

## ✅ Required Checks

The integration ruleset requires these checks to pass before a pull request merges. They are named
here by what they do;
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md) defines
each one and the job that reports it.

- **Lint, test and build**: the project's own lint, test and build pass.
- **Dependency review**: no added dependency carries a known vulnerability, or a license outside the
  allowlist [Dependency Management](Dependency-Management.md) sets. A personal account's private
  repository cannot run it, so that repository's ruleset leaves this check out.
- **Secret scanning**: no credential is added, as [Security & Secrets](Security-&-Secrets.md) sets
  out.
- **The sign-off check**: every commit carries its author's `Signed-off-by:` trailer, as
  [Conventional Commits](../distribution/Conventional-Commits.md) sets out.

The ruleset requires them this way:

- **Each check names GitHub Actions as its source.** Anyone with write access can set a status under
  any name. A check tied to the app that runs it counts only when that app reports it.
- **Every required check runs on every pull request.** A workflow skipped by a path or branch filter
  leaves its check pending, so the pull request cannot merge. A job skipped by a condition reports
  success, so it passes without running.
- **The ruleset names each check exactly as it reports.** A job reports under its job name, and a
  job in a reusable workflow as `<job name> / <reusable job name>`. Required checks ignore which
  workflow, matrix entry or event reported them, so no two jobs share a name.
- **Checks pass on the pull request's last commit, on a branch up to date with its base.** A pull
  request that falls behind is updated before it merges, so what the checks passed is what lands.

A merge queue would test the merged result without updating each branch by hand. GitHub offers one
only to repositories owned by an organization, so this account uses the up-to-date rule in its
place.

---

## 👥 Reviews & Approvals

Changes to the integration and promotion branches arrive by pull request, reviewed as
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out. Their
rulesets decide how many approvals a merge needs.

- **While one maintainer works alone, the rulesets require zero approvals.** GitHub never lets an
  author approve their own pull request, so one required approval would block every merge. The pull
  request still records the change, and the checks still gate it.
- **Once a second maintainer joins, the rulesets require one or more approvals**, with review from
  code owners, so a second person agrees to each change.
- **An approval covers the version it saw.** A commit that changes the pull request's diff
  dismisses it, even an update from the base branch. Someone other than the last person to push
  must approve.
- **With two maintainers, a reviewer suggests changes rather than pushing them.** The author cannot
  approve their own pull request, so nobody could approve the reviewer's push.
- **Code owner review reads `CODEOWNERS` from the pull request's base branch**, so each branch that
  takes pull requests carries the file. It lists every maintainer against every path, so each can
  approve the others' work.

**An approval from a workflow or a bot never counts as review.** `CODEOWNERS` lists only people, so
a bot's approval cannot meet the code owner rule.
[Repository Settings](Repository-Settings.md) keeps off the setting that lets workflows create and
approve pull requests: one switch grants both. An AI agent's approval never counts either;
[Artificial Intelligence](../introduction/Artificial-Intelligence.md) sets out what an agent may do.

---

## 🔐 Signed Commits

The integration and promotion rulesets require signed commits: every commit a pull request brings
in shows as **Verified** on GitHub.
[Conventional Commits](../distribution/Conventional-Commits.md) makes signing the rule; the rulesets
make it hold where nobody can skip it.

- **GitHub checks every commit the pull request introduces**, the topic branch's own included. A
  squash merge lands one commit that GitHub signs itself, but an unsigned commit on the topic branch
  still blocks it.
- **A signature GitHub cannot verify counts as none**: the commit shows as **Unverified**, and is
  blocked. Under vigilant mode, a commit GitHub shows as **Partially verified** passes.
- **A bot's commit is Verified only when the bot makes it through GitHub's API as itself**, with no
  custom author or committer. A commit made with `git` on a workflow runner carries no signature
  unless the workflow signs it, so the rule blocks it. Before you turn the rule on, check that every
  bot opening pull requests in the repository makes Verified commits.

---

## 🌿 Through A Repository's Life

The default branch moves with the repository's phase, as
[Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md) sets out. The
integration ruleset moves with it, because it targets the default branch rather than a name.

- **While `Experimental` is the default**, the integration ruleset holds it like `Development`:
  changes arrive by pull request with passing checks, and only the owner may push or force-push.
- **Once `Development` is the default**, `Experimental` keeps only its own ruleset.
- **Once `Release` is the default**, the integration and promotion rulesets both hold it, and every
  rule of both applies. The promotion ruleset names nobody in its bypass list, so even the owner
  cannot push to `Release` directly, force-push it or delete it.
- **To archive**, the owner pushes the last changes to an `Archived` branch, which no ruleset
  targets yet. The owner sets the promotion and experimental rulesets to **Disabled** first, since
  GitHub would refuse to move the default off `Release` while the promotion ruleset holds it.
  Making `Archived` the default then brings it under the integration ruleset. The owner deletes the
  other long-lived branches, `Development` through the bypass. The release tags ruleset stays, since
  the tags outlive the branches.

---

## 🔧 Setting & Changing The Rulesets

The owner sets each ruleset by hand, in each repository, under **Settings > Rules > Rulesets**:

1. Create it as a branch ruleset, or as a tag ruleset for release tags, named for its purpose, with
   its enforcement status **Active**.
2. On the integration ruleset alone, add the repository admin role to the bypass list, set to
   **Always allow**.
3. Add its targets, and select the rules [The Rulesets](#-the-rulesets) lists, with the settings
   this standard gives them.
4. Create it, then open the repository's rules page (`/rules`) and confirm that each branch and tag
   shows the rulesets it should.

A ruleset changes only when what it guards changes, such as a renamed check or a second
maintainer. When a job behind a required check is renamed, rename the check in the ruleset right
before the pull request that renames the job merges; otherwise it waits on the old name.

**Never disable or bypass a ruleset to land a pull request a rule blocks**: fix what the rule found.
A disabled ruleset leaves its branches open for as long as it is off. **Settings > Rules >
Insights** lists each push and merge the rulesets checked, and whether it passed, failed or was
bypassed.

---

## 🧯 When A Rule Blocks You

The merge box of a blocked pull request names the rule that blocks it, and the repository's rules
page (`/rules`) lists every active ruleset.

| Symptom                                                                    | Why                                                                                        | What to do                                                                              |
| :------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------- |
| A required check stays **Expected**, waiting for its status to be reported | Nothing reports a check by that name: a job was renamed, or a filter skipped its workflow  | Make the workflow run on every pull request, or rename the check in the ruleset         |
| A required check was not set by the expected GitHub App                    | A status under that name came from another source                                          | Run the check again from its workflow; a status set by hand never counts                |
| The branch is out of date with the base branch                             | The base moved after the checks ran                                                        | Update the branch from the merge box, or rebase it and push with `--force-with-lease`   |
| Unsigned or Unverified commits block the merge                             | A commit on the topic branch is not Verified                                               | Set up signing, rewrite the branch's commits signed, and push with `--force-with-lease` |
| A push to a long-lived branch is refused                                   | Changes reach it only by pull request                                                      | Push a topic branch and open a pull request                                             |
| A force push to `Preview` or `Release` is refused                          | The promotion ruleset blocks it for everyone                                               | Land the change through a pull request                                                  |
| GitHub refuses to change the default branch                                | A ruleset that blocks force pushes holds the branch, and its bypass list does not name you | The owner sets that ruleset to **Disabled** for the change, then back to **Active**     |

---

## 🔗 See Also

- [Standards Index](../README.md): every standard on this account.
- [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md): the branches
  these rulesets hold, and the phases that move the default.
- [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md): how a pull
  request is reviewed and merged.
- [Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md): the
  jobs behind the required checks.
- [Repository Settings](Repository-Settings.md): the merge methods and workflow permissions the
  rulesets rely on.
- [Conventional Commits](../distribution/Conventional-Commits.md): signing and sign-off.
- [Security & Secrets](Security-&-Secrets.md): secret scanning, and what to do when a credential
  leaks.
- [Releases & Versioning](../distribution/Releases-&-Versioning.md): release tags and immutable
  releases.

The sources behind it:

- [About Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets),
  [Available Rules For Rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets),
  [Creating Rulesets For A Repository](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository)
  and
  [Managing Rulesets For A Repository](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository):
  the rules, the bypass list and the insights.
- [About Protected Branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches):
  classic branch protection, and how it differs.
- [Troubleshooting Required Status Checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)
  and [Status Checks](https://docs.github.com/en/pull-requests/reference/status-checks): when a
  required check passes, waits or blocks.
- [About Commit Signature Verification](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification):
  what Verified means, for people and for bots.
- [About Code Owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
  and
  [Managing A Merge Queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue):
  code owner review, and who can have a merge queue.
- [Immutable Releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases):
  what locks a published release's tag.
- [OpenSSF Scorecard: Branch-Protection](https://github.com/ossf/scorecard/blob/HEAD/docs/checks.md#branch-protection):
  how branch protection is scored, tier by tier.
- [SLSA Source Track Requirements](https://slsa.dev/spec/v1.2/source-requirements): protected
  branches, continuous controls, and tags that never move.
- [Source Code Management Platform Configuration Best Practices](https://best.openssf.org/SCM-BestPractices/):
  the OpenSSF's settings for a default branch.

---

<div align="center">

**Protected by rules, not by memory.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
