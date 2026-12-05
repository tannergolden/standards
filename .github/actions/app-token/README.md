<!--
title: '🔑 GITHUB APP TOKEN'
description: 'Mints a GitHub App installation token when an App is configured, and hands on the personal access token when not.'
type: index
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔑 GITHUB APP TOKEN

<a name="top"></a>

**GitHub App Token, called with `uses:` at the step level.**

_One `uses:` line, one job done._

</div>

---

## 💡 What This Folder Is For

[`action.yml`](action.yml) is the `app-token` composite action: mints a GitHub App installation token when an App is configured, and hands on the personal access token when not. Another repository calls it as `tannergolden/standards/.github/actions/app-token@v1`, and this repository's own drift check as `./.github/actions/app-token`. Its inputs and outputs are documented in `action.yml` itself.

Every workflow here that once read `BOT_ACCESS_TOKEN` or `ADMIN_TOKEN` now starts each job that needs one with this step, and reads the token from its output:

| The caller configured                                                               | The output                                          |
| :---------------------------------------------------------------------------------- | :-------------------------------------------------- |
| `app-id` and `private-key`                                                          | An installation token minted from the App           |
| Neither, or only one of them (which warns)                                          | The `token` input, the personal access token        |
| Nothing at all                                                                      | Empty, so the job's own fallback applies            |
| `app-id` and `private-key`, but GitHub refuses the key, or the App is not installed | The step fails, naming the fix. It never falls back |

Which App permissions each workflow needs, and how to create and install the App: [🔐 Security & Secrets → The Automation App](../../../docs/operations/Security-&-Secrets.md#-the-automation-app).

---

## 📝 File Log

<!-- AUTO-INDEX:BEGIN dir=. style=log -->

| Entry                      | Purpose                                                                                                           |
| :------------------------- | :---------------------------------------------------------------------------------------------------------------- |
| [`action.yml`](action.yml) | Mints a GitHub App installation token when an App is configured, and hands on the personal access token when not. |
| [`README.md`](README.md)   | This file.                                                                                                        |

<!-- AUTO-INDEX:END -->

---

<div align="center">

**If it ships a file, it lives here.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
