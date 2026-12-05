<!--
title: '🗂️ REPOSITORY DATA'
description: 'Rulesets and the label taxonomy applied to a target repository, and the naming contract that keeps branch protection matching.'
type: index
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🗂️ REPOSITORY DATA

<a name="top"></a>

**Configuration applied _to_ a repository, rather than executed _in_ one.**

_Data, not logic._

</div>

---

## 💡 What This Is

Everything else in this repository runs. This folder does not: it is the state a repository is put
into. Rulesets and labels are read from here at the ref they were called at and written to a target
repository through the GitHub API, so nothing is ever copied into a consumer's tree.

That is also the line between this folder and `config/`. Anything **written to** a repository lives
here; anything **read by** a tool during a run lives in `config/`. The labeler rules are read by the
labeler action at run time, so they are configuration, not state.

| File                                         | Applied to                                                                                                                                                                           |
| :------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `rulesets/protect-experimental-branch.json`  | `Experimental`, kept from deletion alone: anyone with write access may push to it or force-push it, except while it is the default branch, when the integration ruleset holds it too |
| `rulesets/protect-integration-branches.json` | Your default branch, plus `Development`                                                                                                                                              |
| `rulesets/protect-promotion-branches.json`   | `Preview` and `Release`                                                                                                                                                              |
| `rulesets/protect-major-tags.json`           | Bare major tags such as `v1`: moved or deleted by GitHub Actions alone, which is the release                                                                                         |
| `rulesets/protect-release-tags.json`         | Full version tags: never moved and never deleted                                                                                                                                     |
| `labels.yml`                                 | The label taxonomy, create-or-update, never pruning                                                                                                                                  |
| `repository-settings.json`                   | Every repository setting with a standard value: the repository object, the Actions policies, the security features and release immutability, one reason per line                     |

> [!NOTE]
> **These do not assume your branch names.** The integration ruleset targets `~DEFAULT_BRANCH`, a
> ref selector GitHub resolves to whatever your default branch is actually called, so `main` is
> covered as surely as `Development`, and it follows the default as a repository moves through its
> phases, from `Experimental` to `Development` and on to `Release` or `Archived`. The named branches
> alongside it are additive and match nothing in a repository that does not have them.

---

## ⚠️ The Check-Name Contract

> [!IMPORTANT]
> A called workflow reports its checks as **`<caller job id> / <job name>`**, not under the job name
> alone. The caller's job id is therefore part of branch protection, and renaming it silently
> detaches every required check that names it.

The rulesets here require four checks:

| Required check                  | Comes from        | Stub job id |
| :------------------------------ | :---------------- | :---------- |
| `ci / 🧪 Lint, Test & Build`    | `ci.yml`          | `ci`        |
| `ci / 📦 Dependency Review`     | `ci.yml`          | `ci`        |
| `secrets / 🔍 Scan for Secrets` | `gitleaks.yml`    | `secrets`   |
| `pr / ✍️ DCO Sign-Off`          | `semantic-pr.yml` | `pr`        |

Each is tied to GitHub Actions by its `integration_id`, 15368, the id of the app that reports
every job's check. A status posted under the same name by anything else, a personal token or
another app, does not satisfy it. Dependency Review runs only on a public repository's pull
requests, and skips everywhere else, which GitHub reports as passing.

So a consuming repository's stub must use exactly those job ids:

```yaml
# .github/workflows/checks.yml - the file name is free; the job ids are not
jobs:
  ci: # <- this id becomes the check-name prefix. Do not rename it.
    uses: tannergolden/standards/.github/workflows/ci.yml@v1
    secrets: inherit
```

A check that never reports is not a check that fails loudly. It is a pull request that waits
forever, which is why the job ids are fixed here rather than left to each repository. It is also
why each stub behind one triggers on `merge_group`: a merge queue waits on every required check for
the merge group as well, and a check that never reports there holds the queue.

---

## 🏷️ Version Tags Are Kept For Good, And Majors Move By Release Alone

Two tag rulesets, one for each kind of tag a release cuts.

**`protect-release-tags.json`** covers `refs/tags/v*.*.*`, meaning full versions such as `v1.4.2`,
with `deletion`, `update` and `non_fast_forward` rules and no bypass. A version is never moved and
never deleted, so what `v1.4.2` resolved yesterday it resolves for as long as the repository exists:
a consumer hit by a bad release pins the one before it, and a changelog's comparison links keep
working. Without the `deletion` rule a version could be deleted and cut again at another commit,
which is a move by another name. `release.yml` prunes superseded release pages, and keeps every tag.

**`protect-major-tags.json`** covers bare majors such as `v1`, with the same three rules and one
bypass: GitHub Actions, the app every `GITHUB_TOKEN` push is made as. A moving major is the entire
mechanism behind pinning `@v1`, so it has to move at each release, and `release.yml` moves it with
the `GITHUB_TOKEN`. A person pushing with a personal access token cannot. Any workflow run in the
repository pushes as GitHub Actions too, though, so whoever can push a workflow file there, or push
to its default branch and dispatch Cut Release, can move a major. Creating a major stays open, because the first
release of a new major line creates its tag.

A pin fixes only the file it names. The actions and workflows that file calls are named at `@v1`, so
they follow the major line whatever the pin.

---

## 🧭 Changing Anything Here

- **A ruleset change reaches every repository it is reapplied to.** Tightening a rule tightens it
  everywhere, and the repositories affected will not be the ones you were thinking about.
- **Renaming a label needs `renamed_from:`.** Without it the old label is orphaned in every
  repository that already carries it, taking its issues and pull requests out of every saved filter.
- **Label descriptions stop at 100 characters, names at 50.** The GitHub API rejects longer ones with
  a 422. [`.github/scripts/sync-labels.sh`](../.github/scripts/sync-labels.sh) validates the whole registry - lengths,
  duplicate names, colour format - **before** its first write, so a bad entry fails the run naming the
  offender instead of half-applying the taxonomy.
- **The sync reads before it writes.** A label already matching its declaration is left alone, so a
  no-op run makes zero API calls and reports `N unchanged`. Anything else in that summary is a real
  difference between the registry and the repository. Run it with `DRY_RUN=true` to see the plan
  first.
- **Every setting carries its reason.** A key added to `repository-settings.json` needs an entry in
  the `_why` block beside its group, and the suite fails without one; a setting deliberately left
  out goes in `_excluded` with the reason. [`.github/scripts/apply-settings.py`](../.github/scripts/apply-settings.py)
  refuses a key it does not know and the handful it never writes, so a typo fails the run naming
  itself rather than quietly applying nothing.
- **A settings change reaches every repository it is reapplied to, and a drift check shows it
  first.** Dispatch 🎯 Apply Standards with `dry-run` on in one repository after editing the file:
  the plan names every line the change would write.
- **The label reference is generated.** `docs/references/Repository-Labels.md` builds its tables from
  this file via [`.github/scripts/update-label-docs.py`](../.github/scripts/update-label-docs.py), which reports
  drift when run with `--check`. Edit the registry and re-run the script; never edit the tables.
- **The nine GitHub stock labels are byte-identical to a new repository's.** `bug`, `documentation`,
  `duplicate`, `enhancement`, `good first issue`, `help wanted`, `invalid`, `question` and `wontfix`
  carry GitHub's own colours and descriptions, emoji-free. Restyling them would make every repository
  show a diff against a stock one for no gain; the `type:` family is where opinions belong.

---

<div align="center">

**State a repository is put into, never a file it has to keep.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
