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
  its rulesets check each one before it merges. The only direct push creates `Archived`; the owner
  force-pushes to repair history.
- **Shared history never moves.** Force pushes and deletions are blocked, so commits others build
  on and pinned release tags stay put.
- **GitHub enforces the rules, so nobody has to remember them.** A rule kept by habit fails the day
  someone forgets it.

The account's settings workflow sets the rulesets in every repository, as
[Setting & Changing The Rulesets](#-setting--changing-the-rulesets) describes.

### Rulesets, Not Classic Branch Protection

Rulesets hold every protected branch and tag on this account, and classic branch protection rules
are not used. Where one exists, convert it with **Convert to ruleset** in the branch settings, then
delete it: a leftover rule still applies.

- **Nobody passes a ruleset unless its bypass list names them**, the owner included. A classic rule
  exempts admins unless told not to, and on a repository owned by a personal account it can take no
  bypass list.
- **Rulesets layer.** Every rule of every ruleset on a branch applies, the strictest winning, where
  only one classic rule can.
- **Anyone with read access can see them**, on the repository's rules page (`/rules`) and in the
  merge box of a blocked pull request.
- **A ruleset can be disabled without being deleted**, and rulesets protect tags as well as
  branches.

GitHub offers rulesets on public repositories under every plan, and on private ones under GitHub
Pro, Team or Enterprise Cloud. A private repository without them follows this standard all the
same; only the enforcement is missing.

---

## 🧱 The Rulesets

Every repository carries these rulesets, named for their purpose and set **Active**. The table shows
what the branch rulesets hold; the sections after it say why, and describe the tag ruleset.

| Rule               | Integration                                          | Preview           | Release                  | Experimental   |
| :----------------- | :--------------------------------------------------- | :---------------- | :----------------------- | :------------- |
| **Targets**        | The default branch, `Development` and `Experimental` | `Preview`         | `Release`                | `Experimental` |
| **Pull request**   | Required                                             | Required          | Required                 | As Integration |
| **Merge methods**  | Squash, and merge commit                             | Merge commit only | Merge commit, and squash | As Integration |
| **Status checks**  | Required                                             | Required          | Required                 | As Integration |
| **Code scanning**  | Required if public                                   | Not required      | Not required             | As Integration |
| **Signed commits** | Required                                             | Required          | Required                 | As Integration |
| **Approvals**      | Zero while one maintainer works alone                | As Integration    | As Integration           | As Integration |
| **Force pushes**   | Blocked                                              | Blocked           | Blocked                  | Blocked        |
| **Deletion**       | Blocked                                              | Blocked           | Blocked                  | Blocked        |
| **Bypass list**    | The repository admin role: the owner                 | Empty             | Empty                    | Empty          |

The experimental ruleset itself only blocks deletion: the rest of its column comes from the
integration ruleset, which targets `Experimental` too.

Each branch takes the merge method its pull requests need. A topic branch, a hotfix included, lands
by squash. A promotion and the back-merge of `Release` into `Development` land by merge commit, so
the commits they carry stay in the history, as
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md#-merging) sets out.
No ruleset requires linear history, which would refuse those merge commits.

### The Integration Ruleset

The integration ruleset holds the branches that topic branches merge into. It targets `Development`
and `Experimental` by name, and the default branch as such, so it follows the default through each
phase and holds `Experimental` in every one.

- **Require a pull request before merging**, with squash and merge commits as its merge methods.
- **Require status checks to pass before merging**, without **Require branches to be up to date
  before merging**, as [Required Checks](#-required-checks) sets out.
- **Require code scanning results** on a public repository, as [Code Scanning](#code-scanning) sets
  out.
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

### The Promotion Rulesets

The Preview and Release rulesets hold the branches that carry what is about to ship and what has
shipped. Each requires a pull request, the [Required Checks](#-required-checks) and signed
commits, and blocks force pushes and deletion. They differ
in merge methods alone: `Preview` takes only promotions, and `Release` also takes squashed hotfixes.

- **Required checks gate every merge**, so a hotfix pull request into `Release` cannot merge
  unchecked, and neither can a promotion.
- **No up-to-date rule.** A promotion's head never holds the merge commit the last promotion left on
  its base, so it could never count as up to date. Never update a promotion's head from its base:
  that merge would land on the lower tier.

Their bypass lists are empty, so the owner cannot rewrite or delete these branches by accident
either. Doing that takes disabling a ruleset first, a deliberate step. Blocking deletion also keeps
GitHub from deleting `Preview` or `Release` as the head branch of a merged promotion.

### The Experimental Ruleset

The experimental ruleset holds `Experimental` and blocks its deletion, with an empty bypass list.
Automatic branch deletion would otherwise remove it when the pull request that promotes it into
`Development` merges.

The integration ruleset holds `Experimental` too, in every phase, so it takes changes only as every
other branch does: by pull request from a topic branch, with passing checks and signed commits, and
no push or force-push but the owner's, to repair history. Once `Experimental` is not the default,
it holds spikes, which never reach `Development`: a proved idea reaches it on a topic branch of its
own.

### The Release Tags Ruleset

A tag ruleset targets the pattern `v*.*.*`. It names all three parts of a version, so it matches
every release, pre-releases included, and no shorter tag such as `v1`. Its rules are
**Restrict updates**, **Restrict deletions** and **Block force pushes**. Its bypass list holds the
repository admin role, set to **Always allow**.

Once a release tag exists, nobody moves it, the owner included. A version names one commit for good,
so whoever pins it gets the same code every time. Deletion is blocked too, because a tag deleted and
created again could name another commit. Creating one stays open to anyone with write access, since
each release adds one.

The bypass exempts an admin from all three rules, moving a tag included, so the owner uses it for
one thing: to delete a tag the release check refused, which never had a release and so was never
pinned, and tag that version again on the right commit. Leaving it in place works too, since the
next tag moves past its number. A published release's tag can't be deleted even through the bypass:
release immutability holds it.

[Releases & Versioning](../distribution/Releases-&-Versioning.md) sets the tag names. Release
immutability, which [Repository Settings](Repository-Settings.md) turns on, also locks a published
release's tag and assets, and keeps the tag name from ever being reused.

---

## ✅ Required Checks

The integration, Preview and Release rulesets require these checks to pass before a pull request
merges. They are named here by what they do;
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
- **Commit lint**: the pull request's title and description, and every commit it adds, merges
  included, follow [Conventional Commits](../distribution/Conventional-Commits.md).
- **Workflow lint**: every workflow parses and passes its security audit.
- **Prose lint**: every Markdown file meets [Document Styling](../technical/Document-Styling-&-Formatting.md)
  and its links resolve.
- **License check**: the license is the one the owner chose, or there is none and the README says
  so.
- **Hygiene**: the files every repository holds at its root are present, with LF line endings, and
  no ignored, oversized or never-committed file is tracked.
- **Branch flow**: the pull request moves along
  [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md): a topic branch
  into the default branch, a promotion one tier up, a hotfix into `Release`.

The checks that only set labels, such as a pull request's size, are never required: they describe
a change rather than judge it.

Each ruleset requires them this way:

- **Each check names GitHub Actions as its source.** Anyone with write access can set a status under
  any name. A check tied to the app that runs it counts only when that app reports it.
- **Every required check runs on every pull request.** A workflow skipped by a path or branch filter
  leaves its check pending, so the pull request cannot merge. A job skipped by a condition reports
  success, so it passes without running.
- **The ruleset names each check exactly as it reports.** A job reports under its job name, and a
  job in a reusable workflow as `<job name> / <reusable job name>`. Required checks ignore which
  workflow, matrix entry or event reported them, so no two jobs share a name.
- **Checks pass on the pull request's last commit**, and no ruleset requires that commit to be up
  to date with its base. The required checks judge only what the pull request brings, so updating
  the branch would run them again for the same answer. The pushes to each long-lived branch check
  the merged result, a promotion's checks run on the exact commit it promotes, and GitHub still
  refuses a pull request that conflicts with its base.

A merge queue would test the merged result without updating each branch by hand. GitHub offers one
only to repositories owned by an organization, so this account relies on the checks each push to a
long-lived branch runs, and on each promotion's checks, in its place.

A repository with no workflows, such as one of documents only, has no job to report a check, so its
rulesets leave out the status checks rule, and keep every other rule this standard sets.

### Code Scanning

On a public repository, the integration ruleset also turns on **Require code scanning results**,
with CodeQL as the required tool and **Security alerts** set to **High or higher**. A pull request
then cannot merge while code scanning finds an open alert at that level, or while its analysis is
missing or still running. **Alerts** stays at **None**, so only security alerts block.

The rule needs results for each change, so turn it on once the repository holds a language CodeQL
reads. The promotion rulesets leave it out: default setup scans pull requests into the default
branch and protected branches, and a missing analysis would hold a promotion or a hotfix. What they
carry was scanned on its way into the integration branch, and a hotfix is scanned when its
back-merge reaches it.

A private repository on a personal account has no code scanning: review covers it
([Security & Secrets](Security-&-Secrets.md)).

---

## 👥 Reviews & Approvals

Changes to the integration and promotion branches arrive by pull request, reviewed as
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out. Their
rulesets decide how many approvals a merge needs.

- **While one maintainer works alone, the rulesets require zero approvals.** GitHub never lets an
  author approve their own pull request, so one required approval would block every merge. The pull
  request still records the change, and the checks still gate it.
- **Once a second maintainer joins, the rulesets require at least one approval**, with code owner
  review.
- **An approval covers the version it saw.** A commit that changes the pull request's diff
  dismisses it, even an update from the base branch. Someone other than the last person to push
  must approve.
- **With two maintainers, a reviewer suggests changes instead of pushing them.** After a reviewer's
  push, neither could approve: the author never approves their own pull request.
- **Code owner review reads `CODEOWNERS`** ([Repository Hygiene](Repository-Hygiene.md)), where
  every maintainer owns every path.

**An approval from a workflow or a bot never counts as review.** `CODEOWNERS` lists only people, so
a bot's approval cannot meet the code owner rule.
[Repository Settings](Repository-Settings.md) keeps off the setting that lets workflows create and
approve pull requests: one switch grants both. An AI agent's approval never counts either;
[Artificial Intelligence](../introduction/Artificial-Intelligence.md) sets out what an agent may do.

---

## 🔐 Signed Commits

Every ruleset but the experimental one requires signed commits: every commit a pull request brings
in shows as **Verified** on GitHub.
[Conventional Commits](../distribution/Conventional-Commits.md) makes signing the rule; the rulesets
make it hold where nobody can skip it.

- **GitHub checks every commit the pull request introduces**, the topic branch's own included. A
  squash or merge commit that GitHub makes is signed by GitHub, but an unsigned commit on the topic
  branch still blocks it.
- **An unverifiable signature counts as none**: an **Unverified** commit is blocked, but under
  vigilant mode a **Partially verified** one passes.
- **A bot's commit is Verified only when the bot makes it through GitHub's API as itself**, with no
  custom author or committer. A commit made with `git` on a workflow runner carries no signature
  unless the workflow signs it, so the rule blocks it. Before you turn the rule on, check that every
  bot opening pull requests in the repository makes Verified commits.

---

## 🌿 Through A Repository's Life

The default branch moves with the repository's phase, as
[Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md) sets out. The
integration ruleset moves with it, because it targets the default branch rather than a name.

- **In every phase**, the integration ruleset holds `Experimental` and `Development` by name:
  changes arrive by pull request with passing checks, and only the owner may push or force-push.
- **`Release` is never the default.** `Development` stays the default until the repository is
  archived, so the Release ruleset alone holds `Release`, and only promotions and hotfixes reach it.
  It names nobody in its bypass list, so even the owner cannot push to `Release` directly,
  force-push it or delete it.
- **To archive**, the owner pushes the last changes to an `Archived` branch, which no ruleset
  targets yet. The owner sets the Preview, Release and experimental rulesets to **Disabled** first,
  since they block deleting their branches and name nobody who may bypass them.
  Making `Archived` the default then brings it under the integration ruleset, and the settings
  workflow leaves the disabled rulesets as they are. The owner deletes the other long-lived
  branches, `Development` and `Experimental` through the bypass. The release tags ruleset stays,
  since the tags outlive the branches.

---

## 🔧 Setting & Changing The Rulesets

The account's [Repository Settings Workflow][settings-workflow], in its `.github` repository,
creates each ruleset this standard sets in every repository the account owns, and corrects one that
differs. It names each repository's required checks as the workflows on its default branch report
them, leaving out a workflow whose pull request trigger is filtered by branch or path, and sets the
approvals by how many maintainers it has. It keeps what a repository adds, such as another rule or
required check, and reports a required check no workflow reports. It removes a rule this standard
rules out: linear history from any ruleset, code scanning from the Preview and Release rulesets,
and anything but deletion from the experimental ruleset. While `Archived` is the default branch, it
leaves the Preview, Release and experimental rulesets disabled, as archiving left them.

1. Change this standard first, in a pull request.
2. Run the settings workflow without applying it, and read what it would change.
3. Run it again, applying it, then open a repository's rules page (`/rules`) and confirm that each
   branch and tag shows the rulesets it should.

A ruleset changes only when what it guards changes, such as a renamed check or a second
maintainer. When a job behind a required check is renamed, add the new name to the ruleset right
before the pull request that renames the job merges, or that pull request waits on the old name.
The next run of the settings workflow reports the old name, which you then remove.

**Never disable or bypass a ruleset to land a pull request a rule blocks**: fix what the rule found.
A disabled ruleset leaves its branches open while it is off. The **Rule Insights** page lists each
push and merge the rulesets checked, and whether it passed, failed or was bypassed.

When a ruleset is itself wrong, such as one that requires a check nothing reports, the settings
workflow can delete the five rulesets it creates, in every repository or only in those it names.
Correct this standard or the repository before its next run, which creates them again.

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
| The merge method you chose is not allowed                                  | The branch's ruleset allows only the methods its pull requests need                        | Squash a topic branch; merge a promotion or the back-merge with a merge commit          |
| A push to a long-lived branch is refused                                   | Changes reach it only by pull request                                                      | Push a topic branch and open a pull request                                             |
| A force push to `Preview` or `Release` is refused                          | Its ruleset blocks it for everyone                                                         | Land the change through a pull request                                                  |
| GitHub refuses to change the default branch                                | A ruleset that blocks force pushes holds the branch, and its bypass list does not name you | The owner sets that ruleset to **Disabled** for the change, then back to **Active**     |

---

## 🔗 See Also

- [Documentation](../README.md): every standard on this account.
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

[settings-workflow]: https://github.com/tannergolden/.github/blob/HEAD/docs/operations/Repository-Settings-Workflow.md

---

<div align="center">

**Protected by rules, not by memory.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
