<!--
title: '🏷️ RELEASING THESE STANDARDS'
description: 'How this repository releases itself with 🏷️ Cut Release: choosing the version, what each guard refuses, what a run publishes and prunes, what consumers see, and what a new major involves. Read it before moving v1.'
type: guide
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🏷️ RELEASING THESE STANDARDS

<a name="top"></a>

**How a merged change here becomes the code every repository pinned to `@v1` runs.**

_Merge first. Move the major second._

</div>

---

## 💡 What A Release Does

**🏷️ Cut Release** ([`release.yml`](../../.github/workflows/release.yml)) is the same workflow other
repositories call from a stub; dispatched here, it releases these standards. One run checks the
version and the commit, tags `vX.Y.Z`, force-moves `vX` onto it, publishes the release page, and
prunes the release pages the new one superseded. Afterwards the repository carries `v1`, every version
ever cut, and the newest version's release page.

Every repository pinned to `@v1` then runs the new code on its next workflow run. Nothing on their
side changes or asks first, which is why the workflow's header calls it the most consequential one
here, and why it refuses so much.

```mermaid
graph LR
    A[Merged to Development] --> B[Self Checks green]
    B --> C[Dispatch Cut Release]
    C --> D{Every guard passes?}
    D -- No --> E[Refused, nothing tagged]
    D -- Yes --> F[Tag vX.Y.Z, move v1]
    F --> G[Publish the release page]
    G --> H[Prune superseded release pages]
```

---

## 🔢 Choosing The Version

Nothing computes the version here: you type it into the dispatch form.

- **Patch or minor**, by the commits since the last release:
  [Releases & Versioning](Releases-&-Versioning.md#-versioning-policy-semver) maps each commit type
  to its bump.
- **A breaking change waits for the next major.** The workflow's header names three: renaming a
  required check, removing an input, and changing a default in a way that alters behaviour. The three
  required checks, and the stub job ids they hang on, are fixed in
  [The Check-Name Contract](../../data/README.md#%EF%B8%8F-the-check-name-contract).
- **It must move forward.** The version is `vX.Y.Z`, not yet tagged, and newer than the newest
  published version, compared as numbers, so `v1.10.0` follows `v1.9.0`.

---

## 🚀 Cutting One

- [ ] The change is merged to the default branch, `Development`, and 🚦 Self Checks is green on that
      commit.
- [ ] Every input or output an action gained or lost is mirrored in its forwarder under
      [`actions/`](../../actions/README.md). Nothing checks this for you.
- [ ] Open **Actions → 🏷️ Cut Release → Run workflow**, leave the branch on `Development`, set
      `version` to `vX.Y.Z`, and leave `move-major` on.
- [ ] Read the run summary: the version cut, and `v1` now pointing at it.
- [ ] Only now merge a change to [the golden path template](https://github.com/tannergolden/path)
      that needs this release, such as a stub passing a new input. A repository is generated from
      the template's default branch, so one merged before `v1` moves starts with failing checks.

One release runs at a time: a second dispatch waits for the first to finish.

> [!WARNING]
> **Leave `move-major` on.** With it off, the version is tagged and published but `v1` stays where it
> was, and the prune still runs. It keeps only the newest release page, so it deletes the page `v1`
> stands on. Every tag stays, so `v1` still resolves, but no release page describes it.

---

## 🛡️ What The Run Refuses

A refusal tags nothing: every guard runs before the first tag is written.

| Guard               | Refuses when                                                                                                                                                  | What to do                                                  |
| :------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------ | :---------------------------------------------------------- |
| Version format      | `version` is not `vX.Y.Z`                                                                                                                                     | Type it again                                               |
| Already tagged      | The tag exists. A published version is immutable                                                                                                              | Cut the next patch                                          |
| Release line        | The default branch cannot be resolved, or the commit is not on it. Checked by ancestry, so the branch's name does not matter                                  | Merge first, then dispatch against `Development`            |
| Forward only        | The published releases cannot be read, or the version is not newer than the newest of them                                                                    | Pick a newer version; a read failure is worth a rerun       |
| Internal references | A workflow or action here names `tannergolden/standards/.github/actions/<name>@`, or an old `actions/<name>@` address, with no `action.yml` at this commit    | Add the action, or fix the reference                        |
| Documents stay      | A Markdown file the last release of this major published is gone at this commit. Every repository links here at `blob/v1/`, so it would break when `v1` moves | Keep a short page at the old path that links to the new one |

The step after them, **🧪 Verify The Release Candidate**, proves the `required-files` and
`check-command` a calling stub passes. A dispatch here passes neither, and the step says so and moves
on: the proof for these standards is 🚦 Self Checks.

---

## 📦 What It Publishes

- **Two lightweight tags**, `vX.Y.Z` and the force-moved `v1`. A lightweight tag has no tag object to
  sign, so what GitHub verifies is the commit, and no signing key sits in the repository's secrets.
- **A warning annotation**, `Major tag moved`, saying every repository pinned to `@v1` runs this code
  on its next workflow run.
- **The release page**, titled with the version and marked latest. GitHub writes its notes, and
  [`.github/release.yml`](../../.github/release.yml) sorts the pull requests by their labels: breaking
  changes under `semver: major`, then deprecations, security, features, bug fixes, performance,
  documentation and dependencies, with everything else under Maintenance & Other.

---

## 🧹 What It Prunes

After the release, the `prune` job calls
[`prune-releases.yml`](../../.github/workflows/prune-releases.yml) at `@v1`, by its full name, with
`keep: 1`, `delete-tags: false` and `dry-run: false`:

- Every published release page but the newest by publish date is deleted. Drafts and prereleases are
  left alone.
- No tag is deleted. `protect-release-tags.json` refuses the deletion of any `vX.Y.Z` besides, so a
  pin to a full version lasts for good and is the one to roll back to
  ([Consuming These Standards](../../README.md#-consuming-these-standards)).

A calling stub can keep every page as well with `keep-versions`; a dispatch here has no such input,
so these standards always prune their pages.

---

## 📣 What Consumers See

- **A minor or a patch** reaches every stub pinned to `@v1` on its next run, and nothing in their tree
  changes. A stub pinned to an earlier version keeps resolving to it, because no version tag is ever
  deleted.
- **A new major moves no pin.** `@v1` keeps resolving to the last v1 release. A repository that runs
  ⬆️ Standards Version ([`standards-version.yml`](../../.github/workflows/standards-version.yml))
  reads this repository's latest release, and when its major is newer than the stalest pin in the
  repository's stubs, opens one issue that lists each stub and its pin. It never opens a second issue
  for the same major, and changes no file.

---

## 🔭 Releasing A New Major

What the workflows do today decides what a `v2.0.0` involves:

- **The major moved is the version's own.** Cutting `v2.0.0` creates `v2` and leaves `v1` where it
  was, so every caller on `@v1` keeps running the last v1 release.
- **The prune then takes the last v1 release page**, because it keeps only the newest page. Every v1
  tag stays, the bare `v1` among them.
- **The v1 line closes.** The forward-only guard compares against the newest published version, so
  once `v2.0.0` exists Cut Release refuses every `v1.x`.
- **Every first-party reference here names `@v1`**: each workflow's actions and `release.yml`'s
  prune. Once `v2` exists `v1` stops moving, so a v2 that keeps those references runs v1's actions.
- **The forwarders go.** [ADR-0001](../adrs/ADR-0001-Actions-And-Scripts-Live-In-Github.md) deletes
  `actions/` at the next major, and drops it from 🚦 Self Checks and from the release's reference
  check.
- **So may the forwarding pages.** The documents guard compares only within a major, so `v2.0.0` may
  drop a page kept at a document's old path. Links naming `blob/v1/` keep reading the v1 line.

### 🧾 What Waits For v2

A change that would break a caller pinned to `@v1` waits here, so it is made once, together, rather
than forgotten. Each was held back from v1 on purpose:

| Change                                                                                           | Why it waits                                                                                                     |
| :----------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------- |
| Delete the forwarders under `actions/`                                                           | A caller of an old address fails the day they go                                                                 |
| Pin each first-party reference inside a release to that release's commit, not `@v1`              | A release would then run its own actions, but the rewrite changes what every tag holds and how a release is cut  |
| Make `frontmatter: 'synced'` the CI default, in place of `warn`                                  | A default that starts failing builds is a behaviour change for every caller that set nothing                     |
| Drop `issues: write` from the secret scan's job, which nothing uses                              | Every v1 stub grants it, and their stub check fails a grant wider than the job declares                          |
| Publish through a draft, attaching the archive before publishing, and set `releases.immutable`   | A release published by hand would then ship without its archive, since the attach step runs after publishing     |
| Move the Node.js default from `22.x` to `24.x`; Node.js 22 reaches its end of life on 2027-04-30 | Every caller that set no version moves a major; if v2 is not out by then, move it in a minor with a release note |

The golden path template's next major holds these, and a repository moves to it by changing `ref:`
in its 🔄 Template Sync stub:

| Change                                                                                                                                                           | Why it waits                                                                                                     |
| :--------------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------- |
| Move each repository's own CI commands out of `checks.yml`, into a file only the owner edits                                                                     | Every generated repository's `ci` job would lose the commands it was given until its owner moved them            |
| Ship the vulnerability issue form as a seed a private repository copies, not a synced file of the public template                                                | Dropping it from the list deletes it, at the next sync, from every private repository that uses it as its intake |
| Move the stubs from `@v1` of the standards to `@v2`                                                                                                              | It is the standards' own major, and the template releases its stubs when they move                               |
| Stop granting `issues: write` to the secret scan, with the standards' v2                                                                                         | The scan's job declares it through v1, and a stub that grants less than a job declares fails at startup          |
| Fail the rules `validate-repository.py` added within v1, which warn there: tests, workflow triggers and schedules, composite action pins and a committed `.beam` | Each fails a repository that was green, so within v1 they warn a generated repository and fail only the template |
| Ship the nine `README.md` files under `docs/` as seeds, not synced files                                                                                         | Switching their lines off stops the template's later edits to them reaching any repository that kept them        |

---

## 🔗 See Also

- [Working On These Standards](../introduction/Working-On-These-Standards.md), for everything before
  the merge.
- [Releases & Versioning](Releases-&-Versioning.md), the release standard for every repository.
- [Reusable Workflows](../../.github/workflows/README.md#pruning-and-release), for the stub another
  repository consumed by tag uses to call the same workflow.

---

<div align="center">

**One dispatch moves every pin. Make it the right one.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
