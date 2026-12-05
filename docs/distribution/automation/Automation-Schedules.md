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

Every workflow here is **reusable**: it declares `on: workflow_call`, so it carries no cron of its
own and cannot fire on its own. (`release.yml` also keeps the `workflow_dispatch` this repository
cuts its own versions with; that is a button, not a schedule.) Nothing runs in this repository on a
schedule, a push or a pull request: the workflows directory holds the published set and nothing
else.

**The `schedule:` block lives in your stub, in your repository.** That is the only place GitHub
looks. The table below is the recommended cadence, the one the example in each workflow's header
uses, not a setting you inherit. Change a cron in your stub and it changes, with nothing to sync back
here.

---

## 🚦 Recommended Cadence

| Workflow, job                       | Recommended (UTC) | Why that slot                                                           |
| :---------------------------------- | :---------------- | :---------------------------------------------------------------------- |
| `markdown.yml` (template)           | Daily, 00:00      | The Markdown Kit redraws the README's images overnight                  |
| `scorecard.yml` (template)          | Weekly, Mon 02:00 | The OpenSSF Scorecard score, an hour clear of the sweep                 |
| `checks.yml`, weekly sweep          | Weekly, Mon 03:00 | CodeQL and the secret scan over code nothing touched                    |
| `governance.yml`                    | Weekly, Mon 04:00 | Start-of-week triage, stale sweep, locking, labels                      |
| `release.yml`, `notes`              | Weekly, Mon 05:00 | One evolving draft, refreshed before the week opens                     |
| `maintenance.yml`, `prune`          | Weekly, Mon 06:00 | Housekeeping, after the jobs that create the runs                       |
| `intelligence-sync.yml` (hub)       | Weekly, Mon 06:23 | The hub's rules for AI agents. The hub writes this stub, minute and all |
| `lifecycle.yml`, `standards`        | Weekly, Mon 07:00 | Last of the weekly sweep, and it usually does nothing                   |
| `verify-stubs.yml` (template)       | Daily, 07:15      | Clears a stale "waiting on a release" the day the release lands         |
| `prune-runs.yml`                    | Weekly, Mon 08:00 | Run history, once the morning's runs have finished                      |
| `research-freshness.yml` (template) | Weekly, Mon 09:00 | Research past its three months                                          |
| `offline-sources.yml` (vault)       | Weekly, Mon 10:00 | The vault's offline sources against Kiwix, after the research check     |
| `template-sync.yml`, `sync`         | Weekly, Mon 11:00 | The template's latest release, proposed once the week's sweep is done   |
| `intelligence-pin.yml` (dotfiles)   | Weekly, Mon 12:00 | The machines' pin of the hub's rules, after the repositories' sync      |

The template's stubs ship these slots, with one exception: its `prune-runs.yml` fires on Mondays at
06:30, half an hour after `maintenance.yml`, rather than at 08:00.

Everything else is **event driven** and needs no schedule:

| Trigger                                                     | Workflows                                                                                              |
| :---------------------------------------------------------- | :----------------------------------------------------------------------------------------------------- |
| Push and pull request                                       | `checks.yml`; `verify-stubs.yml` when a workflow changes                                               |
| Push to the default branch                                  | `auto-format.yml` and `auto-index.yml`, each proposing its result as a pull request                    |
| Pull request, issue, comment                                | `semantic-pr.yml` and `governance.yml`; `dependabot-automerge.yml` on PRs only                         |
| A merge group, in a merge queue                             | `checks.yml` and `semantic-pr.yml`: the required checks                                                |
| A watched workflow finishing on the default branch          | `ci-failure-alert.yml`                                                                                 |
| Release published                                           | `release.yml` - the `publish` job                                                                      |
| Push to a preview branch                                    | `preview-deploy.yml`                                                                                   |
| Manual dispatch only                                        | `apply-standards.yml`, `cut-release.yml` in the template; the `package`, `prune`, `prune-drafts` tasks |
| Repository generated                                        | `lifecycle.yml` - the `init` job, once                                                                 |
| Pull request, and push to the default branch, in a template | `template-sync.yml` - the `check` job on the template's own list                                       |

> [!NOTE]
> **Template sync proposes, and never changes anything itself.** Once a week, and whenever the
> owner runs 🔄 Template Sync, it offers the template's latest release as one pull request. Whether
> a repository takes its template's fixes is its owner's decision: nothing lands until they merge
> it, and an owner who wants the offer only when they ask deletes the `schedule:` from the stub.

> [!NOTE]
> **Deleting a release is dispatch-only on purpose, a draft or a published one.** Each deletes
> releases, and a destructive action nobody chose to run is a different risk from a tidy-up nobody
> notices; a published release is also the changelog for its version, and carries its assets. Each
> is a `task` choice in a dispatch form, `prune-drafts` in `maintenance.yml` and `prune` in
> `release.yml`, and no schedule or release event can reach either - give one a trigger and you
> have removed that distinction.

---

## 🧭 The On-The-Hour Rule

Every recurring cron in a stub these standards publish fires at minute `00`, on an off-peak hour
no other one takes: the example in each workflow's header does, and a test holds them to it. Three
schedules that ship beside them sit off that grid: the hub writes its sync stub at 06:23, the
template's own stub check runs daily at 07:15, and the template ships `prune-runs.yml` at 06:30.
When you add or retune a schedule: pick an hour that suits the job, stagger it clear of the
others, and record it above. Two crons can share a workflow file - each job checks
`github.event.schedule` for the cron that fired, so a file carrying more than one schedule routes
each cron to the job that asked for it.

> [!CAUTION]
> GitHub names the start of every hour as a time of high load for scheduled runs: a run can start
> late then, and under enough load a queued run is dropped. Its advice is to schedule at another
> minute of the hour
> ([the `schedule` event](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)).
> Firing on the hour keeps the timetable easy to read, at that cost. A run that must not be missed
> is safer off the hour, and nothing here stops you from moving yours.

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
