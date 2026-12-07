<!--
title: '💻 GIT COMMANDS'
description: 'The Git commands that carry out the branching, commit and release standards of this account, and when to use each. Read it to set up Git, start a SHA-256 repository and its first commit, work on a topic branch, repair a commit, resolve a conflict, recover work, tag a release or clean up after a merge.'
type: reference
keywords: [git cheat sheet, ssh signing, sign-off, force-with-lease, rebase, merge conflict, reflog, sha-256, empty commit]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 💻 GIT COMMANDS

<a name="top"></a>

**The Git commands that carry out this account's branching, commit and release standards.**

_Know what a command changes, and what undoes it, before you run it._

</div>

---

## 💡 What It Covers

This reference holds the commands, and when to use each. The rules they carry out stay in their own
documents, linked where a command depends on one and listed in [See Also](#-see-also).

- **A value in angle brackets is yours to fill in**, such as `<type>/<topic>` for a branch name.
- **`<default-branch>` is the repository's default branch**, which changes with its phase. A
  hotfix works from `Release` in its place.
- **The commands need the Git version that
  [Environment & Technologies](../introduction/Environment-&-Technologies.md) sets.** Run
  `git --version` to see yours.
- **The remote is `origin`**, the repository on GitHub you cloned from.

---

## 🔧 Setting Up Git

Run these once on each machine. `--global` writes to your own Git configuration, so each setting
applies in every repository on the machine, unless a repository sets its own.

### Identity

```bash
git config --global user.name "<your-name>"
git config --global user.email "<id>+<username>@users.noreply.github.com"
```

Commit with GitHub's no-reply address, so your own address stays out of the history. The form that
starts with your account's ID keeps your commits linked to you, even after you change your username.
`<id>` is that number, which `gh api user --jq .id` prints. Under **Settings > Emails**, select
**Keep my email addresses private**, so commits you make on GitHub, such as merging a pull
request, use it too.

To see the name and address your next commit in a repository will carry, and the file that sets
each, run these inside it:

```bash
git config --show-origin user.name
git config --show-origin user.email
```

### Commit Signing With SSH

```bash
# Make a key for signing, and set a passphrase when asked, or use an SSH key you have
ssh-keygen -t ed25519 -C "<id>+<username>@users.noreply.github.com" -f ~/.ssh/<key-name>
# Sign every commit and every tag with it
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/<key-name>.pub
git config --global commit.gpgsign true
git config --global tag.gpgsign true
# Add the public key to your GitHub account as a signing key
gh ssh-key add ~/.ssh/<key-name>.pub --type signing
```

Without the GitHub CLI, add the public key under **Settings > SSH and GPG keys** as a signing key.
A key you also use to sign in to GitHub goes on the account twice, once for each use. A GPG key
works too, set up as GitHub's guide to telling Git about your signing key shows.

### Verifying Signatures Locally

Git trusts an SSH signature only from a key in your allowed signers file. Any other key, or no
file, fails `git verify-commit` and `git tag -v`.

```bash
# Trust your own key: one line per signer, with the address, then the public key
echo "<id>+<username>@users.noreply.github.com $(cat ~/.ssh/<key-name>.pub)" >> ~/.ssh/allowed_signers
git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
# Check the signature on the last commit
git log --show-signature -1
```

### Defaults That Suit The Workflow

```bash
# Make Experimental the first branch of each repository that git init starts, as on this account
git config --global init.defaultBranch Experimental
# Let the first git push of a branch create it on GitHub and track it
git config --global push.autoSetupRemote true
# Make --force-with-lease also check that your branch took in what you fetched
git config --global push.useForceIfIncludes true
# Drop the remote-tracking branch of each branch deleted on GitHub, such as after a merge
git config --global fetch.prune true
# Make git pull rebase your commits onto what it fetched, never merge
git config --global pull.rebase true
# Show the text both sides started from in each conflict, and trim the lines they share
git config --global merge.conflictStyle zdiff3
# Record how you resolved a conflict, and replay it when the same conflict recurs
git config --global rerere.enabled true
```

The setting that makes SHA-256 the default has its own section, next.

---

## 🆔 SHA-256 Object IDs

Every repository on this account uses SHA-256 object IDs. A repository's hash algorithm is set when
it is created and never changes, and Git cannot push or fetch between repositories that use
different ones. This account needs Git 2.47 or later, the first release that reads
`init.defaultObjectFormat` below. GitHub asks less: Git 2.41 is the first release that keeps the
hash algorithm when it clones an empty repository, and that is GitHub's own floor.

| Task                               | How                                                                     | Note                                                                   |
| :--------------------------------- | :---------------------------------------------------------------------- | :--------------------------------------------------------------------- |
| Create a repository on GitHub      | Choose **SHA-256** as its hash algorithm when you create it             | Or set `hash_algorithm` to `sha256` through the REST API               |
| Clone one, even while it is empty  | `git clone <url>`                                                       | Takes the hash algorithm from GitHub                                   |
| Start one on your machine          | `git init --object-format=sha256 <directory>`                           | Push it only to an empty SHA-256 repository                            |
| Make SHA-256 the default           | `git config --global init.defaultObjectFormat sha256`                   | Read from Git 2.47 on: an earlier Git still creates SHA-1 repositories |
| Check a repository on your machine | `git rev-parse --show-object-format`                                    | Prints `sha256` or `sha1`                                              |
| Check a repository on GitHub       | `gh api repos/<owner>/<repository>/hash-algorithm --jq .hash_algorithm` | Asks GitHub's REST API                                                 |

Judge a repository's format by these checks, never by the length of its object IDs.

---

## 🌱 The First Commit

Every repository's history starts with one empty commit on `Experimental`, as
[Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md#-the-default-branch-by-phase)
sets out. Write its message to a file first:

```text
chore(repository): 🌱 start the experimental branch

A branch needs a commit before it can exist, and Experimental is the
default branch from the first day, so every branch starts from this
empty commit. It holds no files, so each file after it arrives on a
topic branch, by a pull request of its own.
```

In a new repository, cloned while it is still empty, make the commit on `Experimental` and cut the
other long-lived branches from it:

```bash
# Name the unborn branch Experimental, whatever name the clone gave it
git switch --orphan Experimental
git commit --allow-empty -s -F <message-file>
git push -u origin Experimental
git push origin Experimental:Development Experimental:Preview Experimental:Release
```

In a repository whose first commit is anything else, rewrite the history so the empty commit comes
first. Every later commit is replayed on it and gets a new ID, so do it before anyone else builds
on the branch, then push it with `git push --force-with-lease`. The rulesets block that push, so
make it before the settings workflow first runs, or have the owner lift the rule for that one push:

```bash
# Start a branch with no history and no files, and make the empty commit on it
git switch --orphan new-root
git commit --allow-empty -s -F <message-file>
# Replay every commit of Experimental on top of it, the old first commit included
git rebase --onto new-root --root Experimental
git branch -D new-root
```

Where the old first commit only holds files GitHub added when it created the repository, such as a
README, skip the rebase: run `git switch Experimental` and `git reset --hard new-root` in its
place, and bring those files back on a topic branch.

---

## 🌿 Daily Work

### Start A Branch

Start each topic branch from the default branch as it stands on GitHub:

```bash
git switch <default-branch>
git pull
git switch -c <type>/<topic>
```

`<type>` is a Conventional Commits type, as in `feat/sign-in-page`. A hotfix starts the same way
from `Release`, as `hotfix/<topic>`.

### Commit With A Sign-Off

```bash
# Stage the changes that belong to this task, reviewing each one
git add -p
# Stage a file Git does not track yet
git add <file>
# Commit with your sign-off; commit.gpgsign signs the commit
git commit -s
```

To credit a co-author, add their trailer above your sign-off, which stays the last line:

```bash
git -c trailer.where=start commit -s --trailer "Co-Authored-By: <co-author>"
```

`<co-author>` is their name, then their address in angle brackets. Without `trailer.where=start`,
Git puts the trailer below your sign-off. Both lines are in place when your editor opens: write any
other footer, such as `Closes:`, directly above them, in the order
[Conventional Commits](../distribution/Conventional-Commits.md#-footers--trailers) sets. With `-m`,
the trailer lands above such a footer instead. How an AI is credited is set in
[Artificial Intelligence](../introduction/Artificial-Intelligence.md).

### Push The Branch

```bash
git push -u origin HEAD
```

The first push creates and tracks the branch; then `git push` is enough, as it is from the start
with `push.autoSetupRemote`.

### Sync By Rebasing

Replay your commits on the default branch as it stands on GitHub, then replace your branch there:

```bash
git fetch origin
git rebase origin/<default-branch>
# Run the repository's lint and test commands, then push the rebased branch
git push --force-with-lease
```

`--force-with-lease` replaces the branch only if GitHub still holds what you last fetched, and
`push.useForceIfIncludes` adds the check that your branch includes it. Force-push only your own
topic branch: rewriting commits others have built on breaks their work.

### Fix An Earlier Commit

Fold a fix into the commit it belongs to, so each commit still holds one task. Stage the fix, then:

```bash
# Fold it into the last commit
git commit --amend --no-edit
# Or fold it into an earlier commit on your branch
git commit --fixup=<commit>
git rebase -i --autosquash origin/<default-branch>
```

The rebase opens its plan with each fix-up moved below its target; save the plan to run it. Then
push with `git push --force-with-lease`.

---

## 🩹 Repairing A Sign-Off Or Signature

[Conventional Commits](../distribution/Conventional-Commits.md) requires a sign-off and a signature
on every commit. Add what is missing, then run `git push --force-with-lease`:

| Missing   | On the last commit                                  | On every commit of the branch                                  |
| :-------- | :-------------------------------------------------- | :------------------------------------------------------------- |
| Sign-off  | `git commit --amend --no-edit --signoff`            | `git rebase --signoff origin/<default-branch>`                 |
| Signature | `git commit --amend --no-edit --gpg-sign`           | `git rebase --force-rebase --gpg-sign origin/<default-branch>` |
| Both      | `git commit --amend --no-edit --signoff --gpg-sign` | `git rebase --signoff --gpg-sign origin/<default-branch>`      |

- **Rebase onto `origin/<default-branch>`, not `@{upstream}`.** Once the branch is pushed, its
  upstream is its own copy on GitHub, and the commits already pushed fall outside the range. The
  rebase also brings the branch up to date, as a sync does.
- **A signed commit that GitHub shows as Unverified** needs its key on your account as a signing
  key, and its committer address verified there. Add what is missing, then sign the commits again.
- **A commit with the wrong author**: set `user.name` and `user.email`, then run
  `git commit --amend --reset-author` and fix its sign-off.

---

## 🔀 Resolving Conflicts

A rebase stops at each commit that Git cannot replay cleanly on the default branch. At each stop:

1. Run `git status`, which lists the conflicted files under **Unmerged paths**.
2. Edit each file to the result you want, and delete the markers. With `zdiff3`, the text after
   `<<<<<<<` is the branch rebased so far, after `|||||||` the text before your commit, and after
   `=======` your commit's.
3. Run `git diff --check`, which reports any conflict marker left behind.
4. Run `git add <file>` for each resolved file, or `git rm <file>` to accept that it was deleted.
5. Run `git rebase --continue`, and repeat until the rebase finishes.
6. Run the checks, then push with `git push --force-with-lease`.

- **`git rebase --abort`** stops the rebase and puts the branch back as it was.
- **To keep one side of a file whole**, run `git restore --theirs <file>` for your commit's
  version, or `--ours` for the branch rebased so far. Then run `git add <file>`. A rebase swaps the
  usual meaning of ours and theirs.
- **With `rerere.enabled` set**, Git applies a resolution it recorded before. Review the file, then
  `git add` it.

---

## 🧯 Recovering Work

Your clone's reflog records each move of a branch, so committed work can come back. Uncommitted
work has no such record.

| To                                       | Run                                    | What it changes                                           |
| :--------------------------------------- | :------------------------------------- | :-------------------------------------------------------- |
| Find a commit you lost                   | `git reflog`                           | Nothing: it lists where `HEAD` has pointed, newest first  |
| Bring a lost commit back                 | `git switch -c <branch-name> <commit>` | Adds a branch at that commit                              |
| Undo the last rebase, reset or amend     | `git reset --keep @{1}`                | Moves the branch back to where it was before              |
| Take back the last commit, keep its work | `git reset --soft HEAD~1`              | Moves the branch only, and leaves the work staged         |
| Drop the last commit and its changes     | `git reset --keep HEAD~1`              | Moves the branch and resets the files that commit changed |
| Unstage a file                           | `git restore --staged <file>`          | The staging area only                                     |
| Discard your changes to a file           | `git restore <file>`                   | The file in your working tree, for good                   |
| Get a file back as it was in a commit    | `git restore --source=<commit> <file>` | The file in your working tree, replacing any change to it |
| Undo a commit on a shared branch         | `git revert <commit>`                  | Adds a commit that reverses it                            |

`git reset --keep` stops rather than overwrite a file you have changed but not committed. The reflog
lives only in your clone, so it holds nothing from another machine. Git expires its entries after
the time `gc.reflogExpire` sets. Entries for commits the branch no longer holds, such as those an
amend or a rebase replaced, go sooner, after `gc.reflogExpireUnreachable`.

A squash merge puts a pull request on its base branch as one commit. Run `git revert <commit>` on a
topic branch to undo the whole pull request, through a pull request of its own. The **Revert**
button on the merged pull request does the same and opens its pull request.

> [!CAUTION]
> `git restore <file>` and `git reset --hard` overwrite uncommitted changes, which the reflog cannot
> bring back. To move a branch, use `git reset --keep`, which stops instead.

---

## 🚀 Tagging A Release

[Releases & Versioning](../distribution/Releases-&-Versioning.md) sets when `Release` is tagged and
how the tag is named. Run these on `Release` after the merge you release:

```bash
git switch Release
git pull --ff-only
# Show the last release's tag, skipping pre-releases and a moving major tag such as v2
git describe --abbrev=0 --match 'v*.*.*' --exclude '*-*'
# Make an annotated, signed tag, then push that tag alone
git tag -s v<version> -m "Release <version>"
git push origin tag v<version>
# Check a tag's signature
git tag -v v<version>
```

Push a tag by name: `git push --tags` sends every tag in your clone, stray ones included. Without
`--match`, `git describe` can print a major tag that moved onto the same commit after the release.

### Merging A Hotfix Back

After a hotfix merges into `Release`, bring it to `Development` on a branch of its own, so the pull
request is up to date with `Development`:

```bash
git fetch origin
git switch -c chore/back-merge-<version> origin/Development
# Merge Release in with your sign-off, and write the message in the editor
git merge --no-ff --signoff origin/Release
git push -u origin HEAD
```

If it conflicts, resolve each file as [Resolving Conflicts](#-resolving-conflicts) shows, where
ours is `Development` and theirs is `Release`. Then finish with `git commit -s`, since
`git merge --continue` drops the sign-off. Open the pull request into `Development`, and merge it
with **Create a merge commit**, as
[Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md#-hotfixes) sets
out.

---

## 🧹 Cleaning Up Merged Branches

GitHub deletes a topic branch when its pull request merges, as
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out. Delete your
clone's copy yourself:

```bash
git switch <default-branch>
git pull
# List your branches: one whose branch on GitHub was deleted shows [gone]
git branch --format "%(refname:short) %(upstream:track)"
git branch -D <type>/<topic>
```

`fetch.prune` makes `git pull` drop the remote-tracking branch, which marks the local one `[gone]`.
A squash merge puts the branch's changes in a commit of its own, so Git never sees the branch as
merged and `git branch -d` refuses it. Delete it with `-D` once its pull request shows as merged.
To delete a branch you abandoned unmerged, run
`git push origin --delete <type>/<topic>`.

---

## 🔗 See Also

- [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md): the branches,
  where each starts and how work moves between them.
- [Conventional Commits](../distribution/Conventional-Commits.md): the commit message, the sign-off
  and the signature.
- [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md): review, squash
  merging and branch deletion.
- [Releases & Versioning](../distribution/Releases-&-Versioning.md): when to tag and how to name a
  tag.
- [Environment & Technologies](../introduction/Environment-&-Technologies.md): the Git version, and
  the commands each repository lists.
- [Artificial Intelligence](../introduction/Artificial-Intelligence.md): how an AI is credited on a
  commit.

---

<div align="center">

**The command, and when to run it.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
