<!--
title: '🌿 BRANCHING STRATEGY & WORKFLOW'
description: 'The quad-tier branching model, the default branch for each phase of a repository, the simple mode a small repository can run instead, and the workflow for moving code to production.'
type: standard
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🌿 BRANCHING STRATEGY & WORKFLOW

<a name="top"></a>

**Architecting the path from local development to production stability.**

_Linear integration. Intentional promotion. Zero-downtime philosophy._

</div>

---

## 🎯 Our Strategic Model

We use a quad-tier long-lived branch architecture to isolate work-in-progress from user-facing environments. This structure follows a lineal promotion path: `Experimental` (the stable base) → `Development` → `Preview` → `Release`. This ensures that each stage of the lifecycle has a dedicated environment for validation. A repository generated from the template starts with `Development`, the template's own default branch; the other three are created from it on Day 0 (see [What You Do By Hand](../introduction/What-You-Do-By-Hand.md)), and `Experimental` is made the default branch.

> [!IMPORTANT]
> **The default branch follows the repository's phase: `Experimental` until it is ready for its in-development phase, then `Development`, then `Release` once the project is completed, or `Archived` once it is no longer maintained.** All day-to-day integration must target the default branch, so before the in-development phase, read `Experimental` wherever this page names `Development` as the branch to start from, rebase on or open a pull request against. Direct pushes to long-lived branches are strictly prohibited, with two exceptions: `Experimental` once it is no longer the default, and the one last push that creates `Archived`.

<strong>🌿 The Default Branch, Phase By Phase</strong>

| Phase              | When                                                                                       | Default branch | Where changes go                                                                      |
| ------------------ | ------------------------------------------------------------------------------------------ | -------------- | ------------------------------------------------------------------------------------- |
| **Experimental**   | From Day 0 until the repository is ready for development                                   | `Experimental` | Into `Experimental`; nothing is promoted to `Preview` or `Release` yet                |
| **In development** | From then until the project is completed or no longer maintained                           | `Development`  | Into `Development`, then up one tier at a time: `Development` → `Preview` → `Release` |
| **Completed**      | Once the project is complete and needs little maintenance; for good, unless it is archived | `Release`      | The occasional fix, into `Release` through a pull request                             |
| **Archived**       | Once the repository is no longer maintained, or is deprecated                              | `Archived`     | Nowhere: `Archived` holds the last changes, and every other branch is deleted         |

Each change of default branch is made by hand, in the repository's settings (Settings → General → Default branch). No workflow makes it: [`apply-settings.py`](../../.github/scripts/apply-settings.py) refuses `default_branch`, because the rulesets stand on it, and each move changes which branch the integration ruleset covers, as the Branch Protection notes below explain.

1. **Into development**: open a pull request from `Experimental` into `Development`, so `Development` starts from everything built so far, then make `Development` the default. The default never moves back to `Experimental`.
2. **Completed**: make `Release` the default. It stays there unless the repository is archived.
3. **Archived**: push the most up-to-date changes to a new `Archived` branch, one last time; make `Archived` the default; then delete every other branch.
4. **Opened back up**: an archived repository goes back to `Development`. Create `Development` again from `Archived` and make it the default, then create the other long-lived branches from it, as on Day 0.

---

## 🌱 The Simple Mode

**A repository that ships by tag, with one maintainer or a few and no environment to stage in, can run on one long-lived branch.** `Development` stays the default for its whole working life: every topic branch opens its pull request against it, and each release is a tag cut from it, with 🏷️ Cut Release or the project's own release workflow. Nothing else changes. The same rulesets protect the default branch and the tags, and the ones written for `Experimental`, `Preview` and `Release` name branches that do not exist, so they wait, doing nothing, until those branches are created. No workflow needs editing: every stub runs on whichever long-lived branch is the default.

| Choose                  | When                                                                                                       |
| :---------------------- | :--------------------------------------------------------------------------------------------------------- |
| **The simple mode**     | A library, a tool or a kit consumed by tag, a solo project, or no preview environment to deploy to         |
| **The quad-tier model** | Users on a release line, a preview environment to validate in, or more than a few people merging each week |

On Day 0, the simple mode skips creating `Experimental`, `Preview` and `Release`, and `Development` stays the default branch the template gave it. **Moving to the quad-tier model later** is that step, taken at any time: create the three from `Development`, which stays the default, because a repository already in development never goes back to `Experimental`. Once the project is complete or archived, the last two rows of the phase table apply in either mode: create `Release`, or `Archived`, from `Development`, and make it the default.

---

## 🏗️ Branch Architecture

<strong>🧱 Branch Types (what they're for)</strong>

| Branch                                           | Purpose                                                                       | Who writes                                                                         | How it changes                                                                                            | Deploy target       |
| ------------------------------------------------ | ----------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ------------------- |
| **`Experimental`** (Default while experimental)  | Where work lands until the in-development phase; then the stable base         | Via PR while it is the default; then anyone with write access, force-push included | Merges topic branches while it is the default; then integration from upstream or core architecture shifts | Sandbox             |
| **`Development`** (Default while in development) | High-velocity integration line                                                | Nobody directly (via PR only)                                                      | **Promoted** from `Experimental`; Merges topic branches                                                   | Default environment |
| **`Preview`**                                    | Staging for validation and UAT                                                | Nobody directly (via PR only)                                                      | **Promoted** from `Development`; critical fix PRs allowed                                                 | Preview environment |
| **`Release`** (Default once completed)           | Production line; tagged versions                                              | Nobody directly (via PR only)                                                      | **Promoted** from `Preview`; emergency hotfix PRs allowed, and every fix once completed                   | Production          |
| **`Archived`** (Default once archived)           | The last state of a repository no longer maintained; the only branch it keeps | The owner, once: the last push before it becomes the default                       | Created from the most up-to-date changes when the repository is archived                                  | None                |
| `feat/*`                                         | New work (feature flags encouraged)                                           | Authors of the feature                                                             | Rebase/merge with `Development` until ready; then PR → `Development`                                      | None                |
| `fix/*`                                          | Fixes for issues discovered pre-release                                       | Authors of the fix                                                                 | PR → `Development` (or `Preview` if needed)                                                               | None                |
| `hotfix/*`                                       | Emergency production fixes                                                    | Release managers + owners                                                          | PR → `Release` (then back-merge)                                                                          | Production          |
| `experiment/*`                                   | Prototypes/spikes                                                             | Authors                                                                            | PR → `Development` (guarded behind flags)                                                                 | None                |

---

<strong>🔀 Naming & Commit Style</strong>

- Branch names: `<type>/<topic>`, where the type is a
  [Conventional Commits](Conventional-Commits.md) type, such as
  `feat/sign-in-page`, `fix/login-redirect` or `docs/setup-guide`, or
  `hotfix/<topic>` for an emergency fix to `Release` and `experiment/<topic>`
  for a spike. The topic is a few words in kebab-case. A prefix states what the
  work **is**, which is why no tool or vendor name belongs in the list.
- Every branch but the long-lived ones follows it, a person's and an agent's
  alike. `Experimental`, `Development`, `Preview` and `Release` keep their
  names, and so does `Archived`, the one branch an archived repository keeps.
- One goal per branch: the branch, and the pull request it becomes, holds one
  goal with a commit per task, as
  [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md#-what-one-pull-request-holds)
  sets out.
- One exception, and it is compatibility rather than convention: an automated
  coding tool that opens a pull request names the branch after itself, does not
  read this standard, and offers no setting to change it. Those prefixes are
  accepted through a separate `agent-prefixes` input so the convention above
  stays about intent. Failing such a branch would punish the author for their
  tool's naming, and renaming it by hand breaks the tool's own tracking.
- Conventional Commits (for readable history & automated notes):
  `feat(auth): add passwordless sign-in`, `fix(payments): handle webhook retries`, `chore(deps): bump firebase`.

---

<strong>🧭 Allowed Flows (what can merge where)</strong>

| From           | To             | Allowed? | Notes                                                          |
| -------------- | -------------- | :------: | -------------------------------------------------------------- |
| `<type>/*`     | `Experimental` |    ✅    | Any topic branch, while `Experimental` is the default (via PR) |
| `feat/*`       | `Development`  |    ✅    | Primary path for new work (via PR)                             |
| `fix/*`        | `Development`  |    ✅    | Usual fix path (via PR)                                        |
| `fix/*`        | `Preview`      |    ⚠️    | Only if needed to unblock a release candidate                  |
| `experiment/*` | `Development`  |    ✅    | Keep behind feature flags                                      |
| `Experimental` | `Development`  |    ✅    | **Promotion** / Base sync via PR                               |
| `Development`  | `Preview`      |    ✅    | **Promotion** via PR after checks                              |
| `Preview`      | `Release`      |    ✅    | **Promotion** with approval; tag after                         |
| `hotfix/*`     | `Release`      |    ✅    | Emergency only; back-merge required                            |
| `fix/*`        | `Release`      |    ✅    | Once the repository is completed: its fixes (via PR)           |
| `Release`      | `Preview`      |    🔁    | Optional back-merge if diverged                                |
| `Release`      | `Development`  |    🔁    | **Required** after hotfix or tag                               |
| `Preview`      | `Development`  |    🔁    | Back-merge after release as needed                             |

Legend: ✅ allowed • ⚠️ restricted • 🔁 back-merge

---

<strong>🗺️ Lifecycle Diagram (high-level)</strong>

```mermaid
flowchart LR
    subgraph "Topic Branches (people and agents alike)"
        F[feat/*]
        B[fix/*]
        D[docs/*]
    end

    subgraph "Protected Environments"
        Exp[Experimental]
        Dev[Development]
        Prev[Preview]
        Rel[Release]
    end

    F -- "PR" --> Dev
    B -- "PR" --> Dev
    D -- "PR" --> Dev
    Exp -- "Promotion PR" --> Dev
    Dev -- "Promotion PR" --> Prev
    Prev -- "Authorized Promotion" --> Rel
    Rel -- "Back-merge" --> Dev
```

The diagram shows a repository in development. Before that phase, topic branches open their pull requests against `Experimental`.

---

<strong>✅ Branch Protection (the shipped ruleset)</strong>

| Rule                                                | Experimental  | Development |  Preview  |  Release  |
| --------------------------------------------------- | :-----------: | :---------: | :-------: | :-------: |
| Require PR before merge (squash-only)               |      ❌       |     ✅      |    ✅     |    ✅     |
| Required checks (build, dependencies, secrets, DCO) |      ❌       |     ✅      |    ✅     |    ✅     |
| Restrict pushes (no direct push, no deletion)       | deletion only |     ✅      |    ✅     |    ✅     |
| Restrict force-push (see note)                      |  open to all  | owner-only  |    ✅     |    ✅     |
| Required reviews                                    |      n/a      |  0 shipped  | 0 shipped | 0 shipped |

> [!NOTE]
> **Force-push is open on `Experimental` and owner-only on `Development`.** `Preview` and `Release` are force-push-immutable for everyone. `Experimental` has a ruleset of its own that blocks only its deletion, so anyone with write access can push to it directly or force-push it, and nothing there waits on a check; its work reaches `Development` only through a pull request that every check gates. On `Development` force-push is blocked for everyone **except the repository owner** (the integration ruleset grants the Repository-admin role a full ruleset bypass - which, among other things, permits the force-push), which is what lets the owner normalize the generation root commit at Day 0. See [Branch Protection](../operations/Branch-Protection.md) for the shipped rulesets.

> [!NOTE]
> **The integration ruleset follows the default branch.** It targets `~DEFAULT_BRANCH` as well as `Development`, so whichever branch is the default takes changes only through pull requests that pass the required checks. While `Experimental` is the default, that holds it too, and only the repository owner can push to it directly or force-push it; once `Development` is the default, `Experimental` is held by its own ruleset alone, as the table shows. `Archived` is held the same way once it is the default, which is why its last changes are pushed before the switch. Archiving also has to clear a ruleset: `protect-promotion-branches.json` lets no one delete `Preview` or `Release`, the owner included, so the owner removes that ruleset before deleting them, and applies it again if the repository opens back up.

> [!NOTE]
> **Why 0 reviews ship**: solo maintainers and automation PRs (dependency bumps, the formatting sweep) must never deadlock - CI still gates every merge. **Recommended hardening as the team grows**: raise required reviews to ≥1 (code owners for risky changes on `Preview`, release-manager approval on `Release`), require branches to be up to date with the base, and enable signed commits.

> [!TIP]
> Keep local commands and CI identical to avoid "works on my machine". Whatever your project runs for lint, test and build, CI should invoke exactly that, which is why `ci.yml` takes the commands rather than assuming them.

---

<strong>🚦 Everyday Developer Flow</strong>

Until the in-development phase, use `Experimental` wherever these steps say `Development`. Once the repository is completed, a fix branches from `Release` and targets it.

### 1. The Starting Line

```bash
git switch Development && git pull --ff-only
git switch -c feat/topic-name
```

### 2. High-Frequency Integration

Keep your topic branch fresh by rebasing on `Development` regularly. This minimizes conflict debt.

```bash
git fetch origin
git rebase origin/Development
git push --force-with-lease
```

### 3. The PR Process

> [!TIP]
> Use **Squash Merges** for all PRs into `Development`. This collapses your working history into a single, high-signal commit that follows [Conventional Commits](https://www.conventionalcommits.org).

### 4. Stacking A Branch On Unmerged Work

Branch from `Development` unless the next goal needs code that is still in review. Then branch from that branch, and open the pull request with the parent branch as its base, so it shows only the new goal's commits. Once the parent squash-merges, its commits reach `Development` as one new commit, so move the child onto `Development` before going on:

```bash
git fetch origin
git rebase --onto origin/Development <last-parent-commit> <child-branch>
git push --force-with-lease
```

`<last-parent-commit>` is the parent branch's last commit, the one the child was built on. Then make sure the child's pull request targets `Development`.

---

<strong>🚢 Promotion & Tagging</strong>

Promotion runs while the repository is in development, and changes move up one tier at a time:

1. **Promotion**: Move `Development` → `Preview` via PR.
2. **Validation**: Perform QA and E2E checks on the Preview URL.
3. **Delivery**: Promote `Preview` → `Release`.
4. **Versioning**: Create an annotated tag (e.g., `v1.2.0`) and generate the release notes.
5. **Synchronization**: Back-merge `Release` into `Development`.

---

<strong>🔧 Hotfix Protocol (production incident)</strong>

1. Create `hotfix/<ticket>` from `Release`.
2. Minimal fix; add tests; open PR → `Release`.
3. After merge, **tag patch** (e.g., `v1.2.1`) and **back-merge** into `Development` (and `Preview` if needed).
4. Consider a follow-up `refactor/` branch if the change was rushed.

> [!CAUTION]
> Don't batch unrelated fixes in a hotfix PR. Keep scope tiny to minimize blast radius and simplify rollback.

---

<strong>🧨 Conflict & Divergence Handling</strong>

- Prefer **rebase** to keep topic branches linear: `git rebase origin/Development` → fix → `git push --force-with-lease`.
- After release, if `Preview` diverged, **back-merge** from `Release` or re-promote `Development → Preview`.

---

<strong>🧰 Useful Commands (copy/paste)</strong>

### Topic Branch Synchronization

```bash
git fetch origin
git rebase origin/Development
git push --force-with-lease
```

### Opening a Pull Request

Open a Pull Request targeting the default branch: `Experimental` before the in-development phase, `Development` while the repository is in development, and `Release` once it is completed. Ensure the description links to relevant issues and clearly states the risk profile.

---

<strong>🧪 Quality Gates (what must be green)</strong>

- **Lint**: `make lint` (Prettier check) passes.
- **Tests**: `make test` passes.
- **Build**: `make build` succeeds.
- **Security**: CodeQL analysis, Gitleaks secret scan, and Dependency Review report no new findings.
- **Hygiene**: the PR title follows Conventional Commits; spell check and link check are clean.

---

<strong>❓ Frequently Asked Questions (FAQ)</strong>

- **Why does the default branch move during a repository's life?**
  The default is where pull requests land, so it follows the phase. Before the in-development phase nothing is ready to promote, so work stays on `Experimental`. In development, `Development` gives safer integration and simpler PR targeting, while promotions make `Release` stable and auditable. A completed project's few fixes go straight to `Release`, and an archived one keeps only `Archived`.

- **When can I merge to `Preview` directly?**
  Rarely - only critical fixes to unblock a release candidate.

- **Do we allow merge commits?**
  No - squash is the **only** merge method. The rulesets allow nothing else on the four protected branches, and 🎯 Apply Standards, run with its settings job, disables merge commits and rebase-merges repository-wide, so the option never even appears in the merge button.

---

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/v1/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Branching for velocity. Merging for integrity.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
