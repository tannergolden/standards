<!--
title: '🕒 AUTOMATION SCHEDULES'
description: 'The recommended cadence for every scheduled workflow, and why the schedule lives in your repository rather than this one.'
type: reference
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🕒 AUTOMATION SCHEDULES

<a name="top"></a>

**A predictable cadence for repository maintenance.**

_Staggered, off-peak, and yours to change._

</div>

---

## ⚠️ The Schedule Is Not Set Here

Every workflow **published** here is **reusable**: it declares `on: workflow_call`, so it carries
no cron of its own and cannot fire on its own. (`release.yml` also keeps the `workflow_dispatch` this
repository cuts its own versions with; that is a button, not a schedule.) Four files in that
directory are local to this repository rather than published - `self-checks.yml`,
`intelligence-sync.yml` and `standards-drift.yml`, which carry the three crons that actually fire
here and are listed below with the rest, and `self-dependabot.yml`, which runs on Dependabot's pull
requests and has no schedule.

**The `schedule:` block lives in your stub, in your repository.** That is the only place GitHub
looks. The table below is the recommended cadence that the template repositories' stubs and the example
in each workflow header already use, not a setting you inherit. Change a cron in your stub and it changes,
with nothing to sync back here.

---

## 🚦 Recommended Cadence

| Workflow, job                            | Recommended (UTC) | Why that slot                                                                 |
| :--------------------------------------- | :---------------- | :---------------------------------------------------------------------------- |
| `markdown.yml` (kit)                     | Daily, 00:00      | The Markdown Kit's README, nightly so a holiday's set lands on its day        |
| `verify-stubs.yml` (template)            | Weekly, Mon 01:00 | Clears a stub check that was only waiting on a release                        |
| `standards-drift.yml` (local)            | Weekly, Mon 01:00 | Every repository the App reaches, against the standard, read-only             |
| `scorecard.yml` (template)               | Weekly, Mon 02:00 | The OpenSSF Scorecard score, an hour clear of the sweep                       |
| `checks.yml`, weekly sweep               | Weekly, Mon 03:00 | CodeQL and the secret scan over code nothing touched                          |
| `governance.yml`                         | Weekly, Mon 04:00 | Start-of-week triage, stale sweep, locking, labels                            |
| `self-checks.yml` (local)                | Weekly, Mon 04:00 | This repository's own gate, so a moving upstream is caught                    |
| `release.yml`, `notes`                   | Weekly, Mon 05:00 | One evolving draft, refreshed before the week opens                           |
| `maintenance.yml`, `prune`, `prune-runs` | Weekly, Mon 06:00 | Housekeeping, after the jobs that create the runs                             |
| `lifecycle.yml`, `standards`             | Weekly, Mon 07:00 | Last of the weekly sweep, and it usually does nothing                         |
| `intelligence-sync.yml` (local)          | Weekly, Mon 08:00 | The hub's rules for AI agents, after the sweep, on an hour of its own         |
| `research-freshness.yml` (local)         | Weekly, Mon 09:00 | Research past its three months, after the hub's sync                          |
| `offline-sources.yml` (vault)            | Weekly, Mon 10:00 | The vault's offline sources against Kiwix, after the research check           |
| `alignment.yml` (account)                | Weekly, Mon 11:00 | The account's stubs and response times against the golden path's, last of all |

Everything else is **event driven** and needs no schedule:

| Trigger                                                     | Workflows                                                                      |
| :---------------------------------------------------------- | :----------------------------------------------------------------------------- |
| Push and pull request                                       | `checks.yml`, `auto-format.yml`, `verify-stubs.yml`                            |
| Push to the default branch                                  | `auto-index.yml`, which proposes its result as a pull request                  |
| Pull request, issue, comment                                | `semantic-pr.yml` and `governance.yml`; `dependabot-automerge.yml` on PRs only |
| A merge group, in a merge queue                             | `checks.yml` and `semantic-pr.yml`: the required checks                        |
| A watched workflow finishing on the default branch          | `ci-failure-alert.yml`                                                         |
| Release published                                           | `release.yml` - the `publish` job                                              |
| Push to a preview branch                                    | `preview-deploy.yml`                                                           |
| Manual dispatch only                                        | `apply-standards.yml`; the `package`, `prune`, `prune-drafts` tasks            |
| Manual dispatch only, by choice                             | `template-sync.yml` - the `sync` job, in every repository but `path`           |
| Repository generated                                        | `lifecycle.yml` - the `init` job, once                                         |
| Pull request, and push to the default branch, in a template | `template-sync.yml` - the `check` job on the template's own list               |

> [!NOTE]
> **Template sync is dispatch-only on purpose, too.** Whether a repository takes its template's
> fixes at all is its owner's decision, so nothing proposes them unasked: the owner runs
> 🔄 Template Sync when they want them, and a repository whose owner never does is never changed.
> Giving it a schedule would turn an offer into a pull request that waits to be refused.

> [!NOTE]
> **Deleting a release is dispatch-only on purpose, a draft or a published one.** Each deletes
> releases, and a destructive action nobody chose to run is a different risk from a tidy-up nobody
> notices; a published release is also the changelog for its version, and carries its assets. Each
> is a `task` choice in a dispatch form, `prune-drafts` in `maintenance.yml` and `prune` in
> `release.yml`, and no schedule or release event can reach either - give one a trigger and you
> have removed that distinction.

---

## 🧭 The On-The-Hour Rule

Every recurring cron fires at minute `00`, never a jittered minute, and each one takes a distinct
off-peak hour. When you add or retune a schedule: keep the minute at `00`, pick an hour that
suits the job, stagger it clear of the others, and record it above. Two crons can share a workflow
file - each job checks `github.event.schedule` for the cron that fired, so a file carrying more
than one schedule routes each cron to the job that asked for it.

The staggering is not superstition. Several of these call the same API surface, and starting them
together means competing for the same rate limit at the same instant.

---

## 🛡️ Nothing Scheduled Pushes To A Protected Branch

Workflows that produce changes propose them as a pull request and merge through the same gates as a
human change. That covers `auto-format.yml` and `auto-index.yml`.
`release-notes.yml` is the one exception in form rather than principle: it maintains a single
evolving **draft** release, which publishes nothing until somebody presses publish.

---

## ⏳ The 60-Day Platform Clock

GitHub **automatically disables every scheduled workflow in a public repository after 60 days
without repository activity**, with one warning email first.

A repository running `dependabot-automerge.yml` usually stays alive on its own, since a monthly
dependency pull request merging on green CI counts as activity. One that genuinely goes cold will
have its crons stopped until somebody re-enables them from the Actions tab.

This is platform behaviour, not something these standards configure, and no setting here can opt out
of it.

---

## 🔄 Where The Truth Lives

The `schedule` block in **your** stub is the source of truth for when anything runs. This page is a
convenience summary of the recommended cadence; live history is in your repository's **Actions**
tab.

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](../../README.md). If you
> rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Predictable cadence. Set where it runs, not where it is written.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
