<!--
title: '🙋 WHAT YOU DO BY HAND'
description: 'Every step automation cannot take for you, in the order you meet them, from generating a repository to signing a commit.'
type: guide
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🙋 WHAT YOU DO BY HAND

<a name="top"></a>

**The short list of things only a person can do.**

_Everything else is already wired._

</div>

---

## 🎯 Our Strategic Intent

Almost everything here happens without you: workflows arrive by link, settings and rulesets are written by a dispatch, indexes regenerate themselves. What remains is the handful of acts that need a human - because they need a credential no workflow may hold, a decision no file can make, or a judgement about your project that no template can guess.

This is that list, in the order you meet it. If a step is not here, you should not be doing it by hand.

---

## 1️⃣ At Generation

| Step                      | Why it is yours                                                                                                                                                                                                 |
| :------------------------ | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Choose the visibility** | The toggle is on the generate form and defaults to public. It cannot be changed later without consequences - **7️⃣ When It Goes Public** lists them.                                                             |
| **Choose the name**       | It becomes the licence holder line, the documentation footers, and the initial commit subject.                                                                                                                  |
| **Write the description** | It becomes the About line on GitHub and the line a drawn header letters under the title. Keep it to [about 150 characters](../technical/interface/Document-Styling-&-Formatting.md#the-repository-description). |

> [!WARNING]
> **Visibility is the one irreversible-feeling choice.** A repository made public later publishes every commit and every past Actions log with it. Check the toggle before you click.

Initialisation then runs on its own: it rewrites the template author's identity to yours, stamps the licence year to the current year, deletes its own sentinel and every file only the template needs, deletes the vulnerability issue form when the repository is public, since every issue there is public, and rewrites the first commit into a Conventional Commit describing what arrived. **You do nothing** - but delete a workflow file the run names as only the template's: GitHub lets the workflow token change nothing under `.github/workflows/`, so initialisation leaves it there for you. The golden path template has none.

---

## 2️⃣ The Automation App

<a name="the-automation-app"></a>

Five shared workflows need more than the built-in `GITHUB_TOKEN` can ever have: 🎯 Apply Standards writes settings and rulesets, and 🖌️ Code Style Formatter, 🗂️ Machined Indexes, 🔄 Template Sync and 🦾 Automate Dependabot push workflow files, open pull requests whose checks run, or approve one. A GitHub App gives each of their jobs a token that lasts an hour and acts as the App, not as you. Making it is yours, once:

1. **Create it**: Settings → Developer settings → GitHub Apps → **New GitHub App**. Any name and homepage URL will do. Untick **Webhook → Active**, since nothing listens. Under **Repository permissions**, set **Administration**, **Contents**, **Pull requests** and **Workflows** to **Read and write**; leave every account permission at _No access_, and keep **Only on this account**.
2. **Make its key**: on the App's page, note the **App ID** and click **Generate a private key**. The `.pem` file downloads once; keep it nowhere but the secrets below.
3. **Install it**: **Install App** → your account → **Only select repositories**, and pick every repository that holds a stub, a private template 🔄 Template Sync reads included. Add each repository you generate later.
4. **Hand each repository both halves**: under Settings → Secrets and variables → Actions, a **variable** named `BOT_APP_ID` holding the App ID, and a **secret** named `BOT_APP_PRIVATE_KEY` holding the whole `.pem` file. For 🦾 Automate Dependabot, add the same secret under **Dependabot** as well: a run Dependabot starts reads no other secret.
5. **Pass both from each stub**: `app-id: ${{ vars.BOT_APP_ID }}` under `with:` and `BOT_APP_PRIVATE_KEY: ${{ secrets.BOT_APP_PRIVATE_KEY }}` under `secrets:`, as the header of each workflow shows.

What each workflow does with the App, and what a half-configured App does: [🔐 Security & Secrets → The Automation App](../operations/Security-&-Secrets.md#-the-automation-app).

> [!WARNING]
> **A configured App that cannot mint fails the job.** A key GitHub refuses, or an App not installed on the repository, stops the run with an error that names the fix. It never falls back to the personal tokens below, so a broken App cannot hide behind them.

> [!NOTE]
> **🧭 Standards Drift, in `tannergolden/standards` itself, needs the App too.** Its weekly check reads the settings and rulesets of every repository the App is installed on, with a token narrowed to read, so that repository holds the same `BOT_APP_ID` variable and `BOT_APP_PRIVATE_KEY` secret. Without them the check skips with a notice.

### Without the App: the admin token

Without the App, two of the three 🎯 Apply Standards jobs need a personal access token instead, a credential the built-in `GITHUB_TOKEN` can never have. Making it is yours, once:

| Field                      | Value                                                          |
| :------------------------- | :------------------------------------------------------------- |
| **Token name**             | `apply-standards`                                              |
| **Expiration**             | 7 days                                                         |
| **Repository access**      | _All repositories_                                             |
| **Repository permissions** | **Administration: Read and write** and **Contents: Read-only** |

Then add it to each repository that holds the stub, as a secret named exactly `ADMIN_TOKEN`. _All repositories_ is what lets one token serve every one of them, including repositories you generate later.

The full form, the paste-ready description, and why each value is what it is: [🛡️ Branch Protection → Creating the `ADMIN_TOKEN`](../operations/Branch-Protection.md#-creating-the-admin_token).

> [!IMPORTANT]
> **`Contents: Read` is not optional on a private repository.** Before writing a ruleset the run checks that every status check it will require is actually declared by a workflow here. Reading those files needs no permission when the repository is public and needs `Contents: Read` when it is not - without it the check sees nothing, assumes the worst, and refuses to apply.

---

## 3️⃣ Apply the Standards

Dispatch **🎯 Apply Standards** from the Actions tab. Settings first, protection second - a wrong setting is a checkbox, a wrong ruleset blocks every merge.

1. Run it with `apply-settings: true` and `dry-run` left **on**. Read the plan in the job summary.
2. Run it again with `dry-run` **off**.
3. Repeat for `apply-rulesets: true`.

> [!TIP]
> **The dispatch form resets its toggles if you change the branch dropdown afterwards.** Set the branch first, the toggles last, or you will get a dry run you did not ask for. The summary always states which it was.

A healthy repository re-planned in dry run reports `0 change(s)` and writes nothing. Anything else is real drift, and `fail-on-drift: true` turns that dry run into a check that fails on it, which a scheduled dispatch can run for you. What each setting is and why: [⚙️ Repository Settings](../operations/Repository-Settings.md).

---

## 4️⃣ Make CI Real

**CI is green from the first commit, and checks none of your code until you do this.** `checks.yml` ships with two commands that check the repository's own files: `lint-command` runs `.github/scripts/validate-repository.py`, which parses every YAML and JSON file, checks that every workflow `uses:` is pinned, and finds stray whitespace and CRLF, and `test-command` runs the tests of the scripts under `.github/scripts/`.

Open `.github/workflows/checks.yml` and give it your project's real commands as it gains them, with `build-command` once it builds. Keep at least one: the `ci` job fails when lint, test and build all resolve to nothing, because a check that checks nothing would report green to branch protection and protect nothing.

---

## 5️⃣ Sign Your Commits

Verified commits are a repository standard, and signing is inherently local - the key must never leave your machine.

```bash
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_signing_ed25519.pub
git config --global commit.gpgsign true
```

Then register the **public** half on GitHub as a **Signing key** (Settings → SSH and GPG keys). Full walkthrough: [🌿 Git Commands](../library/Git-Commands.md).

> [!CAUTION]
> **An authentication key and a signing key are different registrations of the same file.** A key registered only for authentication will sign commits that GitHub then shows as Unverified. Register it under _Signing keys_ as well.
>
> **Check the global config, not just the repository.** A `user.signingkey` set in one clone does not exist in the next one, and a placeholder left in the global config (`YOUR_GPG_KEY_ID`) fails every signing attempt with a confusing error.

---

## 6️⃣ The Rest of the First Five Minutes

| Step                                               | Notes                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| :------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Create the long-lived branches**                 | Create `Experimental`, `Preview` and `Release` from `Development`, then make `Experimental` the default branch (Settings → General → Default branch). Nothing automates either, and the default moves by hand again at each later phase, as [Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md) sets out. A small repository released by tag can skip this and stay on `Development` alone: [the simple mode](../distribution/Branching-Strategy-&-Workflow.md#-the-simple-mode). |
| **Confirm `CODEOWNERS`**                           | The golden path template ships every rule commented out, because a rule naming an owner without write access is a GitHub error. Uncomment and name a real owner.                                                                                                                                                                                                                                                                                                                                                |
| **Fill in the README**                             | A template that keeps its README to itself, as the golden path does, leaves you one that initialisation wrote from its `docs/templates/Project-README.md`, with your repository's name and description: replace each `[bracket]`. Any other template's README describes the template, not your project: replace it.                                                                                                                                                                                             |
| **Keep the account `.github` repository public**   | Only for private repositories: GitHub will not serve inherited community health files from a private `.github`.                                                                                                                                                                                                                                                                                                                                                                                                 |
| **Add a `BOT_ACCESS_TOKEN`, only without the App** | So 🔄 Template Sync can update the stubs under `.github/workflows/`, and fetch a private template. With neither the App nor this token those files wait, named in an issue. See [🔄 Template Sync](../distribution/automation/Template-Sync.md#-tokens).                                                                                                                                                                                                                                                        |

Optional hardening you may want later - environment protection, an action allowlist - is listed with the reasoning in [⚙️ Repository Settings → Deliberately Manual](../operations/Repository-Settings.md).

---

## 7️⃣ When It Goes Public

<a name="going-public"></a>

Making a private repository public is one click, and it publishes more than the code. Do these first, in this order:

| Step                                    | Why it is yours                                                                                                                                                                                                                                         |
| :-------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Scan the whole history**              | Every commit becomes public, a secret deleted in a later one included. Dispatch 🚦 Checks: a dispatched secret scan reads the whole history, where a push reads only itself. Rotate anything it finds, since removing the commit does not take it back. |
| **Read the Actions logs**               | Every past run's log becomes readable by anyone. Delete the runs, and their artifacts, that you would not publish.                                                                                                                                      |
| **Check the licence**                   | The golden path template ships MIT. A proprietary licence you swapped in since does not belong on a public repository.                                                                                                                                  |
| **Delete the vulnerability issue form** | Every issue on a public repository is public, so a report filed through `.github/ISSUE_TEMPLATE/Vulnerability-Report.yaml` is published the moment it is filed. Initialisation deletes the form only from a repository that is public when generated.   |
| **Re-run 🎯 Apply Standards**           | Private vulnerability reporting, secret scanning, the fork pull request approval rule and the Actions event policy exist only on a public repository, so the settings skipped them until now.                                                           |

The golden path template's validator fails a public repository that still carries the vulnerability issue form, which is usually the first sign the rest of this list is due. CodeQL and dependency review, which skip a private repository, start on their own.

---

## 🚫 What You Never Do By Hand

Reach for these and you are fighting the automation, not using it:

- **Editing a workflow stub's `permissions:` or `uses:` ref.** The ceiling is verified against the release; changing it usually breaks the run at startup, with no log.
- **Copying a standard into your repository.** Follow it by link, or it goes stale the moment you paste it.
- **Updating the licence year.** It is the year of generation, and it stays there.
- **Copying the template's fixes over by hand, or editing `.github/template-sync.lock`.** Run 🔄 Template Sync when you want them: it carries every fix as a pull request; to keep a file as yours, put a `#` in front of it in `.github/template-sync`.
- **Applying rulesets or settings through the GitHub UI.** Dispatch the workflow so the repository and the published set agree.

---

### 🔗 See also

> [!TIP]
> [🛡️ Branch Protection](../operations/Branch-Protection.md) for the token and the rulesets, [⚙️ Repository Settings](../operations/Repository-Settings.md) for what gets written, [🌿 Git Commands](../library/Git-Commands.md) for signing.

---

<div align="center">

**A short list, on purpose.**

[↑ Back to Top](#top)

</div>
