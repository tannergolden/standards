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
title and body, its review and its merge. It binds authors and reviewers alike, and a bot's pull
request, such as Dependabot's, is held to it and reviewed and merged like any other.
[Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md) sets which branches take pull
requests, and from where.

Review is where a second person reads a change before it lands. It catches defects, but at least
half its comments are about keeping the code maintainable. It also spreads knowledge of the code. A
pull request written or reviewed with AI follows
[Artificial Intelligence](../introduction/Artificial-Intelligence.md).

---

## 📏 Sizing A Pull Request

**A pull request holds one self-contained change**: everything a reviewer needs to judge it, and
nothing that belongs in a change of its own. The system works after it merges. These rules size a
topic branch's pull request; a promotion carries changes already reviewed.

- **Aim for 100 to 400 changed lines, and split anything past about 1,000.** Lines added and
  removed both count. A small change is reviewed sooner and more thoroughly, brings fewer bugs and
  rolls back more cleanly. A reviewer may decline one for size alone.
- **Count what a person reads.** Leave out lockfiles, generated files and files deleted whole,
  which nobody reviews line by line.
- **Files count too.** The more files a change spreads across, the less useful its review. A
  mechanical change across many files, such as a rename, goes in a pull request of its own.
- **A refactoring or a reformat goes in a pull request of its own**, ahead of the change that needs
  it. Mixed in, it hides the change in behavior, and once squashed the two cannot be reverted
  apart. A small cleanup in the lines you touch may stay.
- **Tests and documents ride with the change.** A change in behavior brings its tests, as
  [Testing Strategy](Testing-Strategy.md) sets out, and updates the documents it affects in the same
  pull request.
- **Each task is its own commit**, so a reviewer can step through the change one task at a time.
  Tidy the commits before you ask for review; the squash merge lands them as one.

**To split a change, stack it**: pull requests that each hold one step and build on the one below.
They merge from the bottom up, and each leaves the system working. Or split it by layer or feature.
If a change cannot be split, agree with the reviewer first, and say why in its body.

---

## 🚀 Opening A Pull Request

1. **Agree on a large change before you build it**, in the issue it will close. A change nobody
   wanted wastes most when turned down late.
2. **Never open a duplicate.** Search the open and merged pull requests for the same change first.
   If one holds it, push to its branch, or reopen it if it closed unmerged. Change a merged one's
   labels or body on it, never through a new pull request.
3. **Open it from a topic branch** into the base branch that Branching Strategy & Workflow names.
   Open it as a draft while it is not ready: a draft cannot be merged, and GitHub asks no code
   owner to review it.
4. **Review it yourself before anyone else does.** Read the whole diff as a reviewer would, take out
   accidental changes, and run the repository's lint and test commands, the ones CI runs.
5. **Ask for review.** Select **Ready for review**, which requests the code owners' review, and
   request any other reviewer the change needs.

---

## 📝 The Title & Body

> [!IMPORTANT]
> A squash merge makes the title the whole commit on the base branch, and the number GitHub adds,
> such as `(#123)`, links it back to the body. Write both for a reader of the history, who starts
> from that one line, as much as for the reviewer.

- **The title follows [Conventional Commits](Conventional-Commits.md)**, its emoji included, and
  says what the change does: `fix(auth): 🐛 reject expired reset tokens`, never `fix: bug`.
- **The title stays within 65 characters.** The squash merge adds the pull request's number, such
  as `(#123)`, and the result must fit in 72.
- **The body says what changed and why**: the problem, why this approach, what it leaves out, and
  where a reviewer should start, in a Summary laid out as [The Summary](#the-summary) sets out.
- **It shows the change works**, in a Validation section laid out as [Validation](#validation) sets
  out: the tests that pin it, the checks it passed, and what nobody checked.
- **It names the risk**, in a Risk & Rollback section laid out as
  [Risk & Rollback](#risk--rollback) sets out: who the change reaches and when, what could break,
  any step after it merges, and how to undo it.
- **It links the issues it closes**, a keyword for each, such as `Closes: #123`. GitHub closes them
  when the pull request merges into the default branch. It ignores the keyword in a pull request
  into any other branch, so there you close the issue by hand.
- **It marks a breaking change twice**: a `!` right before the title's colon, and a
  `BREAKING CHANGE:` footer at the end of the body, as
  [Conventional Commits](Conventional-Commits.md#-breaking-changes) sets out. The squash commit
  keeps only the title, so the `!` is the mark the history carries, and the footer says what
  breaks.
- **It stands on its own.** Put the context in the body rather than behind a link, which a later
  reader may find broken or closed to them.

The account's pull request template, served by its
[`.github` repository](https://github.com/tannergolden/.github), lays out these parts in every
repository without its own template. Every pull request follows its repository's template, a bot's
included. Where a bot cannot fill it in, as Dependabot cannot, the Bot Pull Requests workflow from
that `.github` repository lays the bot's description out in it, and the reviewer checks the result
as they would anyone's.

### The Summary

Every pull request's Summary takes the same shape, so a reader learns why before what, and can
match each part of the diff to the commit that made it:

1. **One opening paragraph on why.** Give the problem as a chain of cause and effect: who relies
   on what, what goes wrong for them today, and the decision that fixes it. End it by counting the
   commits, such as "Three commits:".
2. **One bullet per commit, in the order they land.** Start each with the commit's emoji and its
   `type(scope)` as code, then say in prose what the commit does and why. Where a commit does
   several things, give each its own nested bullet. A promotion gives no bullet to the merge
   commit of an earlier promotion or back-merge it carries: that merge adds no change of its own,
   and each commit it brought already has a bullet. Name such merges in the `Left out:` line, and
   count the bullets rather than the commits, such as "Forty-six changes, one bullet each:".
3. **Where to start the review**, said in the bullet of the commit to read first: the file, and
   where in it, such as "Start the review with `fill()` in `daily-upkeep.yml`."
4. **A closing line that starts `Left out:`**, naming what the change leaves alone on purpose and
   why, or "Left out: nothing." when it leaves nothing.

Write it in full detail, so a reviewer who reads only the Summary could predict the diff:

- **Name everything it touches**: each file by its path, and each workflow, job, script, function,
  input, setting or label by its name, as code.
- **Say what happens in each case** for a change in behavior, grouped by outcome, such as what now
  **fails**, what **warns** and what **passes**. List every case rather than ending with "and so
  on".
- **Give the reason for each choice a reviewer could question**, such as a name, an order, a
  default or a permission.
- **Say how it behaves at the edges**: a missing value, an old base, a bot, an empty list, a
  private repository, and how someone could get around it.
- **Name each doc it changes**, by its title and the section, and what that doc now says.

```markdown
A caller pins a release of these workflows and trusts the version to say when a change can break
it. Until now only the author judged that, so a removed input could ship as a minor release and
turn every caller red. Two commits:

- 👷 `ci(lint)` adds a **lint** job to `.github-pull-request.yml`, named so because the rulesets
  require only a repository's own `lint`, `test` and `build` checks. It runs
  `.github/scripts/workflow-interface.py`, which compares each workflow with a `workflow_call`
  trigger on the base and the head. Start the review with that script.
  - **Fails** on a removed workflow, a removed or newly required input, or a renamed job.
  - **Warns** on a changed input default, since only a reader can tell whether a caller relies on
    it.
  - **Passes** when the pull request is marked breaking, or a description line starts with
    `Not breaking:` and gives a reason, which the run records.
  - The job runs the base's copy of the script, so editing the script cannot loosen the check on
    the same pull request.
- 📝 `docs(versioning)` turns "What Breaks A Caller" in Versioning & Rollout into a table of what
  breaks and what does not, including the rows the check cannot see.

Left out: runner and tool versions, which no file in the diff records.
```

### Validation

Validation is the evidence that the change does what the Summary says, so a reviewer can trust it
without running everything again, and can see what was not checked. Lay it out as bullets, in this
order:

1. **The tests that pin the change.** Name each new or changed test file by its path, with its
   number of tests, and say what each pins down, case by case. A bug fix names the test that fails
   without the fix, and says that you saw it fail.
2. **The checks it passed, by name and with the result**, such as "All 198 tests pass" or "ruff
   and actionlint are clean". Name each check, never "all checks". Run them on the commit that will
   merge: after the last push, run them again or say which commit they ran on.
3. **Runs against real input**, where tests alone do not show it works: a dry run against a real
   branch or repository and what it printed, the steps a reviewer can follow and what each shows,
   and screenshots or clips of a visible change, each described for anyone who can't see it. Take
   secrets and private data out of all of it.
4. **A `Not breaking:` line**, where the
   [breaking-change check](https://github.com/tannergolden/.github/blob/HEAD/docs/distribution/Versioning-&-Rollout.md)
   flags a change that breaks no caller: the line starts `Not breaking:` and gives the reason.
5. **A closing line that starts `Not verified:`**, naming what nobody checked and why, such as a
   run that needs a live token or a platform you do not have, or "Not verified: nothing."

### Risk & Rollback

Risk & Rollback tells the person who merges what could go wrong and what to do if it does. Lay it
out as bullets, in this order:

1. **Who it reaches, and when.** Name the repositories, callers or people the change reaches, and
   the moment it takes effect: when it merges, at the next release, or on the next run of a
   scheduled or manual workflow. A change to a shared workflow or default reaches every repository
   that calls or inherits it.
2. **What could break, and how you would notice.** Name each way it could fail and the sign that
   it did, such as a red check, an error in a run or a missing label. Call out any change to
   dependencies, sign-in, permissions, workflows, or code that handles secrets or private data.
3. **Steps after it merges**: each thing someone does by hand, such as a setting, a migration or a
   run, who does it and in what order, or "No step after it merges."
4. **How to undo it.** Say whether reverting the pull request is enough. Where it is not, name
   what a revert leaves behind, such as a setting applied, a label created, a release published, a
   message sent or data migrated, and how to put each back.

```markdown
## ✅ Validation

- `tests/test_workflow_interface.py`, 17 tests: every breaking and non-breaking case above, the
  title and footer marks, and full runs against a scratch repository, where an unmarked rename
  fails, a `!` title passes and a `Not breaking:` line passes and is recorded.
- All 121 tests pass, and actionlint, zizmor and ruff are clean, on the commit that will merge.
- A dry run against #38 passes. A dry run against #37 flags its new required permissions and
  passes only because its title is marked `!`, as intended.
- Not verified: a run from a fork, which no repository here has.

## 💥 Risk & Rollback

- It reaches every pull request in this repository once it merges, and becomes a required check
  the next time the settings workflow runs.
- A false positive blocks a merge until the pull request adds a `Not breaking:` line; a red
  **lint** check is the sign. It changes a workflow, which runs with `contents: read` and reads the
  description through `env`, never in the script text.
- Steps after it merges: run the settings workflow, so **lint** becomes required.
- To undo it, revert this pull request and run the settings workflow again, which drops **lint**
  from the required checks.
```

A bot's pull request follows the same shapes. The Bot Pull Requests workflow writes only what it
can know from the pull request itself, such as its files, commits, title and checks, and leaves
the rest for the reviewer to add.

---

## 👥 Reviewers & Approvals

- **Zero approvals are required while one maintainer works alone**, so nothing deadlocks: GitHub
  does not let authors approve their own pull requests. The required checks still gate each merge,
  and the author reviews the diff as a reviewer would before merging.
- **One approval or more is required once a second maintainer joins**, with review from code
  owners. [Branch Protection](../operations/Branch-Protection.md) enforces it.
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
- **Say which parts you reviewed**, and ask an expert to review the rest, such as security,
  privacy, accessibility or concurrency.
- **Review an emergency fix for correctness first**, and review it again in full once the emergency
  is over.

Look for these, design first:

- **Design**: does the change belong here, and do its parts fit the rest of the system?
- **Behavior**: does it do what was meant, and does that serve users? Weigh edge cases and
  concurrency, and try visible changes.
- **Complexity**: can a reader understand it fast, and does it build only what is needed?
- **Tests**: would they fail if the code broke?
- **Security**: is each risk the body names handled safely, and did it miss any?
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
- **Push fixes as further commits**, so the reviewer sees what changed, and batch accepted
  suggestions into one commit.
- **Mark a conversation resolved** once it is settled, and ask for another review after a large
  change.
- **Disagree with reasons.** Give the trade-off you weighed and ask what the reviewer weighs
  differently: facts and data outweigh preference. If you still disagree, talk it through, record
  the outcome there, and let the maintainer decide. Never let the pull request stall.
- **Clean up before merging, not later.** Complexity the change adds leaves before it merges,
  because a promised follow-up rarely comes. A wider problem it exposes becomes an issue.

---

## 🔀 Merging

A pull request can merge when its required checks pass, as
[Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md) sets out, and its
required approvals are in. No request for changes or `issue:` comment is open, and every
conversation is resolved. The author merges it, or else a maintainer.

The states a pull request moves through, from its first push to its merge:

```mermaid
stateDiagram-v2
    direction LR
    accTitle: The life of a pull request
    accDescr: A pull request opens as a draft, or ready for review. Marked ready, it waits in review. A request for changes sends it back to the author, and their fixes return it to review. Once its required checks pass, its approvals are in and every conversation is resolved, it is ready to merge, and a further push returns it to review. It then merges, or it may be closed unmerged from review.
    [*] --> Draft
    [*] --> InReview
    Draft --> InReview: Ready for review
    InReview --> ChangesRequested: Request changes
    ChangesRequested --> InReview: Fixes pushed
    InReview --> ReadyToMerge: Checks, approvals, threads
    ReadyToMerge --> InReview: Another push
    ReadyToMerge --> Merged: Squash or merge commit
    InReview --> Closed: Turned down
    Merged --> [*]
    Closed --> [*]
    InReview: In review
    ChangesRequested: Changes requested
    ReadyToMerge: Ready to merge
```

- **Squash and merge a topic branch**, a hotfix included. The default squash message is the pull
  request title alone, with its number, so the commit is one line that links back to the
  description. Its head branch is deleted on merge.
- **Merge a promotion or the back-merge with a merge commit**, never a squash. A long-lived branch
  keeps working after it merges, and a squash would bring its merged commits and conflicts back
  next time. The default merge message is its title, as for a squash, and the title takes the
  `chore` type, since the changes it carries keep their own commits. The repository's settings
  leave its description blank, so write the commit's body in the merge box: what the merge brings,
  such as the pull requests it carries by number, and why now, as
  [Conventional Commits](Conventional-Commits.md#-the-body) sets out, then a `Co-Authored-By:` line
  for each AI that shaped it and your `Signed-off-by:` line last, as for any commit.
  [The Merge Commit's Message](Branching-Strategy-&-Workflow.md#the-merge-commits-message) shows
  one. The rulesets keep its head branch.
- **Merge in the order the pull requests were opened**, oldest first, into each branch, so its
  history lists them in the same order as their numbers. Numbers can skip, since issues and
  discussions draw from the same count and GitHub never reuses one, even once it is deleted: the
  order follows the numbers, and a gap breaks nothing. When the oldest merges, rebase the next onto
  its base if it conflicts, then merge it. A draft is not in the line: it takes its place by its
  number once it is marked ready, and holds back only those opened after it. Nothing merges ahead of
  its turn. A failing pull request takes its fix on its own branch: push the fix to it, or correct
  its title or description, and its checks run again. A promotion has no branch of its own, so the
  checks are built so that it cannot fail on what its topic pull requests already passed: each
  change it carries was judged on the topic pull request that brought it, and a check that judges a
  promotion runs the copy of its script and settings the promotion carries, never the base's. Only
  its title and description are its own, and editing them runs its checks again. If a promotion
  still fails, the fault is in a check: fix the check in a topic pull request into the promotion's
  head branch, which waits its turn behind every older pull request into that branch, and the
  promotion runs its checks again once its head moves.
- **Settle the title and body in the pull request**, never in the merge box, so the pull request
  and its commit say the same thing. The one exception is a merge commit's body, as above. Before
  you merge, read the title as the commit it becomes, and check that the body describes the final
  change, with the template's guidance comments gone.
- **Turn on auto-merge** when all that is left is waiting for checks or approvals, and GitHub
  merges once they pass. Turn it on only for the oldest open pull request into its base, so it
  cannot merge ahead of one opened earlier. Settle the title and body first, because GitHub asks for the commit
  message when you turn it on. A push from someone without write access turns it off.
- **No merge queue**: GitHub offers one only to repositories organizations own. The required checks
  judge each pull request, and the pushes to each long-lived branch check the merged result, as
  [Branch Protection](../operations/Branch-Protection.md) sets out.
- **Undo a merged pull request with Revert**, which opens a pull request that reverts its commit.

---

## 🔗 See Also

- [Conventional Commits](Conventional-Commits.md): the title's format, and the commits on the
  branch.
- [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md): topic branches, stacked
  branches, promotions, and the branch each pull request targets.
- [Branch Protection](../operations/Branch-Protection.md): how the rulesets enforce review and each
  branch's merge method.
- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): the checks a pull
  request must pass.
- [Testing Strategy](Testing-Strategy.md): the tests a change brings.
- [Artificial Intelligence](../introduction/Artificial-Intelligence.md): pull requests written or
  reviewed with AI.

---

<div align="center">

**One change, reviewed with care, kept as one clear commit.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
