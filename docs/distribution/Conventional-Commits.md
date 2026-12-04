<!--
title: '🌿 CONVENTIONAL COMMITS'
description: 'The commit message standard every repository on these standards follows, including the two places it deliberately diverges from the specification.'
type: standard
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🌿 CONVENTIONAL COMMITS

<a name="top"></a>

**Atomic commits with a stated reason, in a format machines can read and humans can navigate.**

_The diff already records what changed. Only the author can record why._

</div>

---

## 🎯 Strategic Objective

- Produce **Conventional Commits** that carry intent, not just a file list.
- Keep commits **small and single-purpose**, with a clear `type(scope): subject`.
- Encode **what, why, testing and impact**, so release notes and audits are effortless.

Two rules below are **stricter than the Conventional Commits specification**, deliberately, and both are enforced mechanically: the scope is required, and the body is required. Two more sit outside that specification altogether, because they govern **who** a commit is by and **whether it is signed** rather than what it says, and both are conventions rather than gates. Everything else follows the specification as written.

---

### 🧱 Commit Anatomy

```text
<type>(<scope>): <subject>

<body>

<footers>
```

- **Type**: one of `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`, `security`.
- **Scope**: a short identifier for the area changed (`auth`, `api`, `ui`). **REQUIRED, and enforced** by `.github/scripts/commit-check.py`. The specification treats the scope as optional; this standard does not, because `docs: add the seed` repeated across a hundred commits answers "where?" nowhere, while `docs(templates): add the seed` makes the log navigable. Use the area actually touched: `workflows`, `scripts`, `docs`, `deps`, `readme`, `config`, `operations`.
- **Subject**: a brief summary in lowercase, imperative mood. It may begin with an emoji.
- **Body**: **REQUIRED, on every commit, without exception.** One blank line after the subject, wrapped at 72 characters. Full sentences explaining **why** this change, and why this way rather than the obvious alternative.
- **Author**: whoever is writing the commit. An AI is the one exception, recorded as a co-author and never as the author, under **Who The Commit Is By** below.
- **Signature**: every commit is signed, so it lands **Verified** on GitHub. The one exception is a commit `github-actions[bot]` made, under **Every Commit Is Verified** below.
- **Punctuation**: never an em dash (U+2014), in a subject or a body. Use a comma, a colon, parentheses, or a spaced hyphen. The rule is mechanical, encoded in `config/commitlint.config.js`.

---

### 📏 The Body Is Not Optional

A subject-only commit is not a smaller commit. It is an undocumented one.

The diff already records **what** changed, in more detail and more reliably
than any prose could. Nothing except the body records **why**, and the
reasoning is the only part that cannot be recovered later by reading the
code. A commit that omits it has thrown away the one thing it was uniquely
able to preserve.

This binds every commit that lands in a repository on these standards:

| Commit                                                       | Body required                                             |
| :----------------------------------------------------------- | :-------------------------------------------------------- |
| Ordinary human-authored work                                 | Yes                                                       |
| The initial commit written at repository generation          | Yes, and `.github/scripts/init-template.py` writes one    |
| Automated maintenance commits (formatting, dependency bumps) | Yes, from the workflow that opens them                    |
| A squash merge                                               | Yes. The pull request body becomes it, so write that body |
| A revert                                                     | Yes. State what broke, not only what is being undone      |

The only commits exempt are ones no person authored and no person can edit:
merge commits GitHub generates for a merge-queue entry or a web-UI merge.

Where a change is genuinely self-evident, the body still has work to do:
say what you considered and rejected, or what it deliberately does **not**
do. "Obvious" is a property of the author on the day they wrote it, never of
the reader six months later.

---

### ✍️ Who The Commit Is By

**Whoever writes the commit is its author. An AI is the one exception: always a co-author, never the author.**

The first half is barely a rule. Git already records the person making the commit, and that is the right answer: the author is the contributor, whoever that happens to be that day. Not the repository owner by default, not the reviewer, not whoever wrote the surrounding code. Nothing here needs doing to get it right.

**The exception is the part worth writing down**, because it is the one case where the obvious behavior is wrong. An AI agent making the commit must not take the author field. The author is the human contributor it is working with, and the agent is recorded beneath, in the trailer.

| Field             | Who                                                    | Set by                                          |
| :---------------- | :----------------------------------------------------- | :---------------------------------------------- |
| Author            | Whoever is contributing the commit. Never an AI        | Read from `user.name` and `user.email`          |
| `Co-Authored-By:` | Everyone else who contributed, an AI always among them | A trailer in the body, one line per contributor |
| `Signed-off-by:`  | The person certifying the DCO, normally the author     | `git commit -s`, or `--trailer` for an agent    |

**"Always a co-author" is about the slot, not the frequency.** An AI is always credited in the trailer rather than the author field, and the trailer appears only on the commits it actually contributed to. A commit the contributor wrote by hand carries none, even in a session where an agent helped with something else an hour earlier. The trailer records who worked on these changes, not who was in the room.

**Why the author field and not only the trailer.** `git blame`, `git shortlog` and the contributor graph all read the author. An AI in that field puts a tool where a person should be, so the history reports that nobody owns the change and offers nobody to ask about it six months later. The sign-off says the same thing from the other direction: the DCO is a certification a person makes about work they are accountable for, and a process cannot make it. Nothing about the agent's part is lost by moving it, because GitHub reads `Co-Authored-By:` and renders that contributor on the commit and in the contribution graph.

**An agent reads the configured identity. It does not choose one.** `user.name` and `user.email` already resolve to the contributor, per repository or globally, and that resolved value is the author. Read it every time, in every repository:

```bash
git config user.name
git config user.email
```

Never hardcode a name, and never infer one from the repository's history, which answers "who committed most recently" rather than "who is here now". Those are the two ways an agent ends up confidently attributing a commit to the wrong person.

Two answers mean the identity is not usable as an author, and both are a question rather than a guess:

| What comes back | What it means                                                                                                                                |
| :-------------- | :------------------------------------------------------------------------------------------------------------------------------------------- |
| Nothing         | Nobody configured an identity. Ask whose it should be, then set it                                                                           |
| The agent's own | The environment commits as the tool by default. Ask before committing: this is the defect the rule exists to prevent, arriving pre-installed |

> [!WARNING]
> **The second is the common one, not the edge case.** An agent harness routinely ships a global `user.name` and `user.email` of its own, so a repository with no local override commits as the tool without anyone choosing that. Nothing announces it, `git commit` succeeds, and the wrong name is visible only to somebody who thinks to run `git log --format='%an'` afterwards. Check at the start of the first commit in a repository, not after the branch is pushed.

Once the resolved identity is a person, `git commit -s` needs nothing further: the author and the sign-off both come from it. The only thing left to add is the trailer.

Every commit then carries the trailer in its body, above the sign-off:

```text
docs(distribution): 📝 record who a commit is by

The body, wrapped at 72 characters, saying why this change and why this
way rather than the obvious alternative.

Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>
Signed-off-by: Ada Lovelace <00000000+ada@users.noreply.github.com>
```

Where the configured identity cannot be changed, override it per commit, using the contributor's own name and address and not one invented for the purpose. Add the sign-off as an explicit trailer as well, because `-s` signs off as the **committer**, and where the identity cannot be changed the committer is the agent:

```bash
git commit --author='Ada Lovelace <00000000+ada@users.noreply.github.com>' \
  --trailer 'Signed-off-by: Ada Lovelace <00000000+ada@users.noreply.github.com>'
```

> [!WARNING]
> **`git commit -s --author=<you>` signs off as the agent.** `--author` changes the author and nothing else; `-s` reads the committer, which is still the tool's own identity, so the commit carries an AI's sign-off. The ✍️ Commit Messages check rejects an AI author, an AI sign-off, and sign-offs none of which is the author's.

> [!NOTE]
> **Use the contributor's GitHub noreply address, not a personal one.** It is the address the contribution graph resolves, so it credits the right person, and it keeps a private inbox out of a history that is public and permanent. A commit is not redactable: a rewrite replaces the object and leaves the original reachable by SHA for anyone who already has it.

---

### 🔏 Every Commit Is Verified

**Every commit that lands is Verified on GitHub. The one exception is a commit whose committer is `github-actions[bot]`.**

Verified is GitHub's word for a signature it checked: the commit was signed, and the key that signed it is registered as a **signing key** on the account the committer's address belongs to. Anything else fails the rule. **Unverified** covers a commit that was never signed and one signed with a key GitHub does not know, and the two look identical to everyone reading the history, which is who this rule is for: a Verified badge says the person named made this change, and an unbroken run of them says nobody else did.

| Commit                             | Verified                                                                                                                                                                                                                                                                 |
| :--------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Written by a contributor, locally  | Yes. `commit.gpgsign true` signs every commit with the registered key, and nothing further is typed                                                                                                                                                                      |
| Made in GitHub's web interface     | Yes. GitHub signs it                                                                                                                                                                                                                                                     |
| Made by an agent in a session      | Yes. The environment signs what it pushes with a key registered on the agent's own account. With vigilant mode on the contributor's account it reads **Partially verified**, since the signer is the committer and not the author the commit names, and that is expected |
| Committed by `github-actions[bot]` | **No, and not expected to be.** The kits' refresh commits, the formatting sweep, the calibration: every commit a workflow makes                                                                                                                                          |

**Why the bot is the exception.** A workflow could only sign with a private key kept in repository secrets, readable by anything that runs there, and a leaked signing key forges commits as its owner everywhere: the reasoning that keeps the release tags lightweight in `release.yml`. So the drawing kits (banners, badges, trophies and the elements) and every other workflow that commits do so unsigned, authored by the kit's author and committed by the bot, and those commits show Unverified by design. The exemption is by the **committer** field alone. A commit an agent pushes names the contributor as author and the agent as committer, and it is held to the rule like any other.

**`unknown_key` is the common failure, not `unsigned`.** A key registered on GitHub for authentication only, or a key signing on one machine that was registered from another, produces a signed commit that GitHub shows as Unverified with the reason `unknown_key`. Nothing local warns about it, since git signed the commit exactly as asked, and the badge is visible only on GitHub. Register the **public** half under Settings, SSH and GPG keys, as a **Signing key**; every commit that key already signed turns Verified the moment the key is known, with no rewrite. [🙋 What You Do By Hand](../introduction/What-You-Do-By-Hand.md) has the configuration and [🌿 Git Commands](../library/Git-Commands.md#-verified-commit-identity-signing) the walkthrough.

Check any commit from the command line:

```bash
gh api repos/OWNER/REPO/commits/SHA --jq '.commit.verification | {verified, reason}'
```

`{"verified": true, "reason": "valid"}` is the only passing answer. `unsigned` and `unknown_key` are the two reasons this page names; the rest are rarer and all mean the same thing, that the commit is not Verified.

---

### 🎭 Emoji Mapping

Not enforced, and encouraged. One emoji after the colon reads well in a long log:

| Type       | Emoji    | Type       | Emoji    |
| :--------- | :------- | :--------- | :------- |
| `feat`     | ✨ 🆕 🚀 | `ci`       | 🤖 ⚙️ 🕒 |
| `fix`      | 🐛 🩹 🔧 | `chore`    | 🧹 🗂️ 🪛 |
| `docs`     | 📝 📚 📖 | `perf`     | ⚡️ 🏎️ 📈 |
| `style`    | 🎨 💄 🧼 | `test`     | 🧪 🔬 🧫 |
| `refactor` | ♻️ 🧩 🪚 | `build`    | 🏗️ 🧱 📦 |
| `revert`   | ⏪ 🔙 ↩️ | `security` | 🔒 🛡️ 🚨 |

---

### 🧭 When To Commit, And How Big

- **One task per commit.** A pull request holds one goal, and each task toward it is its own commit. Split feature work from refactors and from formatting.
- **Green locally first**, so CI does not fail on something your own machine already knew about. The commands are whatever your project's `Makefile` or task runner defines.
- Prefer several **small commits** over one kitchen-sink commit.

---

### 🚀 The Commit Workflow

1. **Stage** what belongs in this commit, not everything you touched today.
2. **Write the message**: `type(scope): subject`, a blank line, then the body.
3. **Credit whoever contributed**: a `Co-Authored-By:` trailer per additional contributor, an AI included, and only where they contributed to this commit. An AI never takes the author field, and checks what `user.name` resolves to before its first commit.
4. **Sign**: with `commit.gpgsign true` set once, every commit is signed as it is made and lands Verified, under **Every Commit Is Verified** above. Nothing to type per commit.
5. **Sign off**: `git commit -s` adds the `Signed-off-by` trailer. The required **✍️ DCO Sign-Off** check blocks the merge without it. Forgot? `git commit --amend -s --no-edit`, or `git rebase --signoff @{upstream}` for a whole branch. In a session whose git identity is an agent's, `-s` and `--signoff` sign as the agent: add `--trailer 'Signed-off-by: <you>'` instead, and repair a branch with `git rebase --exec "git commit --amend --no-edit --trailer 'Signed-off-by: <you>'" @{upstream}`.
6. **Push**: `git push -u origin HEAD`.
7. **Open a pull request** into `Development`.

> [!NOTE]
> **The rulesets have your back, not a local hook.** This protocol is enforced where it cannot be bypassed: the branch rulesets refuse a direct push to a protected branch, and `semantic-pr.yml` re-checks every commit message and sign-off on the pull request itself. The golden path template ships a `commit-msg` hook that runs the same checks before a commit exists, and its development container switches it on, but a hook you can skip with `--no-verify` is a convenience, not a control.

---

### 🧩 Branch Prefix Maps To Type

| Branch prefix  | Likely `type`              | Example subject                                   |
| :------------- | :------------------------- | :------------------------------------------------ |
| `feat/*`       | `feat`                     | `feat(auth): ✨ add passwordless sign-in`         |
| `fix/*`        | `fix`                      | `fix(payments): 🐛 handle webhook retries`        |
| `hotfix/*`     | `fix!` (breaking) or `fix` | `fix!(api): 🐛 sanitize headers to prevent crash` |
| `docs/*`       | `docs`                     | `docs(readme): 📝 add setup instructions`         |
| `experiment/*` | `feat` or `refactor`       | `refactor(search): ♻️ spike on vector index`      |
| `chore/*`      | `chore` or `refactor`      | `chore(repo): 🔧 align tsconfig across packages`  |

A map, not a rule. `feat` versus `fix` is a judgement about the change, and the branch name is only a hint about it.

---

### ✅ Good And Bad, With The Reason

**Good:**

```text
feat(auth): ✨ add passwordless sign-in via magic links

Motivation: Reduce login friction for mobile-first users. This change introduces
secure, token-masked email links that bypass traditional password entry. Users
experience a safer, faster authentication flow compatible with existing MFA.

The sign-in feature includes:
- Secure token issuance and validation logic.
- Email delivery integration via SendGrid.
- Automated expiry enforcement (15 minutes).
- Integration tests for happy and failure paths.
```

**Bad:**

```text
fix(auth): 🐛 fix login bug
```

Two failures, and the missing body is the worse one. "fix login bug" restates
the type and the scope without adding anything, and the reader is left with a
diff and no account of which bug, how it presented, or why this fix rather
than another. Nothing here survives the moment its author forgets it.

**The same change, written:**

```text
fix(auth): 🐛 accept sign-in tokens issued seconds before a clock skew

Tokens carry an issued-at stamp checked against the server clock. A user
whose device ran marginally ahead produced a token dated in the future,
which the validator rejected as not yet valid, so sign-in failed on
correct credentials and reported nothing useful.

Allows sixty seconds of forward skew rather than syncing clocks, because
the client's clock is not ours to fix and the exposure is bounded by the
same expiry that already applies.
```

---

### 🔗 Where It Is Enforced

- **CI, per pull request**: `semantic-pr.yml` validates the **pull request title**. On a squash merge the title becomes the commit that lands, so this is the gate on what reaches the default branch.
- **CI, per commit**: the same workflow's `✍️ Commit Messages` job validates **every human-authored commit** in the pull request. This covers a repository that merges or rebases instead of squashing, where each message lands on the default branch in its own right. Bot-authored and merge commits are exempt, matching the DCO check exactly.
- **Local, optional**: `config/commitlint.config.js` encodes the same rules for anyone running commitlint in a Node toolchain. It is not required, and nothing in CI depends on it. The CI gate reads commits through the GitHub API instead, because the workflow may run on `pull_request_target` and installing packages from the pull request's own manifest would hand an elevated token to whoever opened it.
- **Changelogs**: `release-notes.yml` parses the resulting history with git-cliff to draft notes automatically.
- **Authorship: nowhere.** `.github/scripts/commit-check.py` reads the message and never the author field, so the rule above is a convention rather than a gate. It is stated here because the failure it prevents is invisible: a commit authored by an agent looks correct in every log that shows only the subject, and the contradiction is visible only to somebody who thinks to run `git log --format='%an'`.
- **Verification: nowhere mechanically.** The shipped rulesets carry no **Require signed commits** rule, and it cannot be switched on as this standard is written: a ruleset refuses an unsigned push whoever made it, so it would refuse every refresh the kits commit to `Development` as `github-actions[bot]`, and a ruleset exempts an actor from all of its rules or from none. Until that changes the rule is upheld the way authorship is, by the badge on the commit and by anyone who looks. `git log --format='%h %cn %G?'` prints `N` beside a commit that carries no signature at all; whether GitHub accepts a signature is a question only GitHub answers, which is why the check above goes through its API.

> [!IMPORTANT]
> **One rule set, six encodings.** The type list is written out in `.github/scripts/commit-check.py`, in `config/commitlint.config.js`, as the `commit-types` default and the title check's `types:` in `semantic-pr.yml`, as the `types` default of `.github/actions/commit-check/action.yml`, and as `TYPES` in the golden path template's `.github/scripts/hooks/commit-msg`, which every repository generated from it carries. Changing one without the others produces a rule nobody enforces, or a message that passes one gate and fails another. `make lint-docs` runs `.github/scripts/check-type-parity.py`, which compares all six and reads the template's copy from `tannergolden/path`; run it before touching any of them.

---

### 🧰 Do And Do Not

**Do**

- Keep the subject imperative and present tense: "add", "fix", "remove".
- Write the **why** in the body. It is required, not encouraged.
- Credit an AI that contributed with a `Co-Authored-By:` trailer.
- Sign every commit. It lands Verified, or the history says nothing about who made it.
- Mark **BREAKING CHANGE** explicitly in a footer.

**Do not**

- Combine unrelated changes into one commit.
- Ship a subject-only commit, however small the change looks.
- Let an AI author a commit. It is always a co-author, never the author.
- Add a `Co-Authored-By:` trailer for an AI that did not contribute to this commit.
- Use an em dash anywhere in the message. The gate rejects it.
- Push a commit that shows Unverified, unless `github-actions[bot]` committed it. A signature GitHub cannot check is no signature.
- Paste secrets, tokens or personal data into a message. History is forever, and a rewrite is not a redaction.

---

### 🆘 Troubleshooting

| Symptom                                | Likely cause                                                                    | Fix                                                                                                                                                                   |
| :------------------------------------- | :------------------------------------------------------------------------------ | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Message check fails on a pull request  | Wrong type or format                                                            | Adjust to `type(scope): subject`; the type list is above                                                                                                              |
| Rejected for a missing scope           | Scope omitted                                                                   | This standard requires it. `docs:` becomes `docs(readme):`                                                                                                            |
| Subject too long or noisy              | Detail in the wrong place                                                       | Keep the subject under 72 characters and move the detail into the body                                                                                                |
| Missing breaking-change notice         | Impact not stated                                                               | Add a `BREAKING CHANGE:` footer with details                                                                                                                          |
| DCO check fails                        | No sign-off trailer                                                             | `git commit --amend -s --no-edit`, or `git rebase --signoff @{upstream}`                                                                                              |
| Commit check rejects the author        | An AI authored or signed off the commit, or no sign-off is the author's         | `git commit --amend --no-edit --author='<you>' --trailer 'Signed-off-by: <you>'`                                                                                      |
| The log shows an agent as the author   | The resolved identity is the tool, usually from a global config the harness set | Set `user.name` and `user.email` to the contributor, then `git commit --amend --reset-author`. Already pushed? Leave it and fix the identity, or rewrite deliberately |
| Em dash rejected                       | Character in the message                                                        | Replace with a comma, a colon, parentheses, or a spaced hyphen                                                                                                        |
| Commit shows Unverified, `unsigned`    | Signing is off in this clone                                                    | `git config --global commit.gpgsign true`, then `git commit --amend --no-edit -S`, or `git rebase --exec 'git commit --amend --no-edit -S' @{upstream}` for a branch  |
| Commit shows Unverified, `unknown_key` | The key that signed it is not registered on GitHub as a signing key             | Add the public key under Settings, SSH and GPG keys, as a Signing key. No rewrite: every commit it signed turns Verified                                              |
| Commit shows Partially verified        | Author and committer differ, and the author has vigilant mode on                | Expected for a commit an agent made in the contributor's name. Nothing to fix                                                                                         |

---

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/v1/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Small commits. Stated reasons.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
