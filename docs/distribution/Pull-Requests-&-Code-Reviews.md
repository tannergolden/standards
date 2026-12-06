<!--
title: '🤝 PULL REQUESTS & CODE REVIEWS'
description: 'How a change is sized, opened, described, reviewed and merged as a pull request on this account. Read it before you open, review or merge one.'
type: standard
keywords: [pr, review comments, conventional comments, squash merge, draft pull request, codeowners, auto-merge, merge queue]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🤝 PULL REQUESTS & CODE REVIEWS

<a name="top"></a>

**How a change on this account is sized, opened, described, reviewed and merged.**

_Each merge leaves the code better than before._

</div>

---

## 💡 What It Covers

A pull request proposes merging one branch into another, so people can review the change before it
lands. This standard covers every pull request in every repository on this account: its size, its
title and body, its review and its merge. It binds authors and reviewers alike.
[Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md) sets which branches take pull
requests, and from where.

Review is where a second person reads a change before it lands. It catches defects, but at least
half its comments are about keeping the code clear and maintainable. It also spreads knowledge of
the code beyond its author. A pull request written or reviewed with AI also follows
[Artificial Intelligence](../introduction/Artificial-Intelligence.md).

---

## 📏 Sizing A Pull Request

**A pull request holds one self-contained change**: everything a reviewer needs to judge it, and
nothing that belongs in a change of its own. The system works after it merges. These rules size a
pull request from a topic branch; a promotion between long-lived branches carries changes already
reviewed.

- **Aim for 100 to 400 changed lines, and split anything past about 1,000.** Changed lines are
  lines added plus lines removed. A small change is reviewed sooner and more thoroughly, introduces
  fewer bugs and rolls back more cleanly. A reviewer may decline a pull request for its size alone.
- **Count what a person reads.** Leave out lockfiles, generated files and files deleted whole,
  which nobody reviews line by line.
- **Files count too.** The more files a change spreads across, the less useful its review. A
  mechanical change across many files, such as a rename, goes in a pull request of its own.
- **A refactoring or a reformat goes in a pull request of its own**, ahead of the change that needs
  it. Mixed in, it hides the change in behavior, and once squashed the two cannot be reverted
  apart. A small cleanup in the lines you touch may stay.
- **Tests and documents ride with the change.** A change in behavior brings its tests, as
  [Testing Strategy](Testing-Strategy.md) sets out, and updates the documents it affects.
- **Each task is its own commit**, so a reviewer can step through the change one task at a time.
  Tidy the commits before you ask for review; the squash merge lands them as one.

**To split a change, stack it**: pull requests that each hold one step and build on the one below.
They merge from the bottom up, and each leaves the system working. Or split it by layer, or by
feature. If a change cannot be split, agree with its reviewer before you write it, and say why in
its body.

---

## 🚀 Opening A Pull Request

1. **Agree on a large change before you build it**, in the issue it will close. A change nobody
   wanted wastes the most work when it is turned down late.
2. **Open it from a topic branch** into the base branch that Branching Strategy & Workflow names.
   Open it as a draft while it is not ready: a draft cannot be merged, and GitHub asks no code
   owner to review it.
3. **Review it yourself before anyone else does.** Read the whole diff as a reviewer would, take out
   accidental changes, and run `make lint` and `make test`, the commands CI runs.
4. **Ask for review.** Select **Ready for review**, which requests the code owners' review, and
   request any other reviewer the change needs.

---

## 📝 The Title & Body

> [!IMPORTANT]
> The title and body become the squash commit on the base branch. Write them for a reader of the
> history, who has only the commit, as much as for the reviewer.

- **The title follows [Conventional Commits](Conventional-Commits.md)**, `type(scope): subject`,
  and says what the change does: `fix(auth): reject expired reset tokens`, never `fix: bug`.
- **The title stays within 65 characters.** The squash merge adds the pull request's number to it,
  such as `(#123)`, and the commit's title must still fit in 72.
- **The body says what changed and why**: the problem, why this approach over others, what it
  leaves out, and where a reviewer should start.
- **It says how the change was tested**: the tests, steps a reviewer can follow, and screenshots or
  clips of a visual change with alt text.
- **It names the risk**: who or what the change affects, what could break, any step after it
  merges, and how to undo it. It calls out changes to dependencies, sign-in, permissions, workflows
  and code that handles secrets or private data.
- **It links the issues it closes**, a keyword for each, such as `Closes: #123`. GitHub closes them
  when the pull request merges into the default branch. It ignores the keyword in a pull request
  into any other branch, so there you close the issue by hand.
- **It marks a breaking change twice**: a `!` right before the title's colon, and a
  `BREAKING CHANGE:` footer at the end of the body, as
  [Conventional Commits](Conventional-Commits.md#-breaking-changes) sets out. The branch's own
  commit messages do not land, so both marks go here.
- **It stands on its own.** Put the context in the body rather than behind a link, which a later
  reader may find broken or closed to them.

The account's pull request template, served by its
[`.github` repository](https://github.com/tannergolden/.github), lays out these parts in every
repository that has no template of its own.

---

## 👥 Reviewers & Approvals

- **Zero approvals are required while one maintainer works alone**, so nothing deadlocks: GitHub
  does not let authors approve their own pull requests. The required checks still gate each merge,
  and the author reviews the diff as a reviewer would before merging.
- **One approval or more is required once a second maintainer joins**, with review from code
  owners. [Branch Protection](../operations/Branch-Protection.md) sets out how the rulesets enforce
  it.
- **`CODEOWNERS` names who owns each path.** GitHub requests the owners' review when a pull request
  that is not a draft changes their files, reading the file on the base branch. Each owner needs
  write access.
- **Ask reviewers who know the code**, and add one who is learning it where you can. Reviewers who
  have worked on the files give more useful comments, and review is how the others learn them.
- **A request for changes from someone with write access blocks the merge** on a branch that
  requires pull requests, until they approve. If they are not available, someone else with write
  access may dismiss the review, with a comment that says why.

---

## 🔍 Reviewing

**Approve a pull request once it makes the code better overall, even if it is not perfect.** No
code is perfect, only better, so ask for what matters and let the rest go. Never approve a change
that makes the code worse, outside an emergency.

- **Respond within one business day.** Finish the focused task you are in first, then review, or at
  least reply with when you will.
- **Read the description first.** If the change should not happen at all, say so at once and
  courteously, with what to do instead.
- **Then read the main part, and send any design problem straight away**: it may change the rest,
  and the author may be building on it.
- **Then read every line, in context.** Open the whole file where the diff hides what surrounds a
  change. Mark each file **Viewed** as you finish it; GitHub clears the mark if the file changes.
- **Leave formatting and style to the checks.** What a formatter or linter enforces is never a
  review comment, and a style preference that no standard sets is a `nit:` at most.
- **Say which parts you reviewed** when you cannot judge all of it. Ask for a reviewer who can,
  such as for security, privacy, accessibility or concurrency.
- **Review an emergency fix for correctness first**, and review it again in full once the emergency
  is over.

Look for these, design first:

- **Design**: does the change belong here, and do its parts fit the rest of the system?
- **Behavior**: does it do what the author meant, and is that good for its users? Think through
  edge cases and concurrency, and try a visible change yourself.
- **Complexity**: can a reader understand it fast, and does it build only what is needed?
- **Tests**: would they fail if the code broke?
- **Security**: what does it change in dependencies, sign-in, permissions, workflows, or the
  handling of secrets and private data?
- **Names and comments**: does each name say what it holds, and each comment say why?
- **Documents**: do they change with the behavior they describe?
- **Configuration and build files**: did they get the care the code got? Reviews tend to give them
  less.
- **Good work**: what did the author do well? Say so, and why.

---

## 💬 Review Comments

Start each comment with a label, so the author knows what blocks the merge:

| Label         | Use it for                                                                 | Blocks the merge     |
| :------------ | :------------------------------------------------------------------------- | :------------------- |
| `issue:`      | A defect, a security or privacy risk, a missing test, or a broken standard | Yes                  |
| `question:`   | Something you cannot judge until the author explains it                    | Until it is answered |
| `suggestion:` | A better way, with the reason it is better                                 | No                   |
| `nit:`        | Polish the author may skip                                                 | No                   |
| `praise:`     | Something done well, and why it works                                      | No                   |

- **Comment on the code, never on its author, and say why.** Write "This lock is held across the
  network call, so one slow server blocks every reader", not "Why did you lock this?"
- **Point out the problem and let the author choose the fix**, unless a direct suggestion is
  clearer. For a small, exact edit, leave a suggested change, which the author commits from the
  comment.
- **Send your comments as one review**, which notifies the author once. Submit it with the decision
  that matches them: **Request changes** while an `issue:` is open, **Comment** while a `question:`
  waits on its answer, and **Approve** once neither does.
- **Approve with comments** when what is left is optional, minor, or sure to be done, and say
  which.
- **Keep each thread on the change.** Feedback outside its scope becomes an issue that links back
  to the comment.

---

## 🔁 Answering A Review

- **Answer every comment**: fix it, or say why not. Read each for what it is trying to say, and
  never answer in anger.
- **Fix the code, not the thread.** Where a reviewer could not follow the code, make it clearer, or
  add a comment that says why it is there. An answer in the thread helps no later reader.
- **Push fixes to the same branch as further commits**, so the reviewer sees what changed since
  their review. Commit a batch of suggested changes as one commit.
- **Mark a conversation resolved** once it is settled, and ask for another review after a large
  change.
- **Disagree with reasons.** Give the trade-off you weighed and ask what the reviewer weighs
  differently: facts and data outweigh preference. If you still disagree, talk it through, record
  the outcome in the pull request, and let the maintainer decide. Never let a pull request stall on
  a disagreement.
- **Clean up before merging, not later.** Complexity the change adds leaves before it merges,
  because a promised follow-up rarely comes. A wider problem it exposes becomes an issue.

---

## 🔀 Merging

A pull request is ready to merge when its required checks pass, as
[Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md) sets out, and its
required approvals are in. No request for changes or `issue:` comment is open, and every
conversation is resolved. The author merges it, or a maintainer where the author cannot.

- **Squash and merge, and nothing else.** The repository's default squash message is the pull
  request title and description, so they become one commit on the base branch. The head branch is
  deleted on merge, and the rules that block deleting a long-lived branch keep a promotion's head.
- **Settle the title and body in the pull request**, never in the merge box, so the pull request
  and its commit say the same thing. Before you merge, read them as the commit they become, held
  to the rules of [Conventional Commits](Conventional-Commits.md#-the-body), lines wrapped at 72
  included. They describe the final change, and hold nothing the history does not need, such as
  the template's guidance comments.
- **Turn on auto-merge** when all that is left is waiting for checks or approvals, and GitHub
  merges once they pass. Settle the title and body first, because GitHub asks for the commit
  message when you turn it on. A push from someone without write access turns it off.
- **Use a merge queue on a busy branch, where GitHub offers one**, set to squash. It tests each pull
  request together with the base branch and those queued ahead, so no author has to update a branch
  and wait.
- **Undo a merged pull request with Revert**, which opens a pull request that reverts its commit.

---

## 🔗 See Also

- [Conventional Commits](Conventional-Commits.md): the title's format, and the commits on the
  branch.
- [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md): topic branches, stacked
  branches, promotions, and the branch each pull request targets.
- [Branch Protection](../operations/Branch-Protection.md): how the rulesets enforce review and
  squash merging.
- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): the checks a pull
  request must pass.
- [Testing Strategy](Testing-Strategy.md): the tests a change brings.
- [Artificial Intelligence](../introduction/Artificial-Intelligence.md): pull requests written or
  reviewed with AI.

The sources behind it:

- [Google's Code Review Developer Guide](https://google.github.io/eng-practices/review/): the
  standard of review, what to look for, speed, comments, pushback, small changes and descriptions.
- GitHub Docs: [Pull Requests](https://docs.github.com/en/pull-requests/reference/pull-requests),
  [Helping Others Review Your Changes](https://docs.github.com/en/pull-requests/concepts/helping-others-review-your-changes),
  [Reviewing Proposed Changes](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/reviewing-proposed-changes-in-a-pull-request),
  [About Code Owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners),
  [Pull Request Merges](https://docs.github.com/en/pull-requests/reference/pull-request-merges),
  [Automatically Merging A Pull Request](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request),
  [Managing A Merge Queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
  and
  [Linking A Pull Request To An Issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue).
- Microsoft Research:
  [Characteristics Of Useful Code Reviews](https://www.microsoft.com/en-us/research/publication/characteristics-of-useful-code-reviews-an-empirical-study-at-microsoft/)
  and
  [Code Reviews Do Not Find Bugs](https://www.microsoft.com/en-us/research/publication/code-reviews-do-not-find-bugs-how-the-current-code-review-best-practice-slows-us-down/).
- [DORA: Working In Small Batches](https://dora.dev/capabilities/working-in-small-batches/).
- The [Conventional Commits Specification](https://www.conventionalcommits.org/en/v1.0.0/), for
  marking a breaking change, and [Conventional Comments](https://conventionalcomments.org/), for
  the comment labels.

---

<div align="center">

**One change, reviewed with care, kept as one clear commit.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
