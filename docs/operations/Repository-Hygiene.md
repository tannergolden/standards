<!--
title: '🧩 REPOSITORY HYGIENE'
description: 'Practices that keep the repository clean and healthy over time.'
type: standard
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🧩 REPOSITORY HYGIENE

<a name="top"></a>

**Maintaining a zero-noise engineering canvas through structural discipline.**

_Structured layout. Clean history. Zero-noise philosophy._

</div>

---

## 🎯 Our Strategic Intent

A clean repository is a fast repository. We prioritize organization and automation to ensure that contributors spend their time solving problems rather than fighting technical drift or cluttered environments.

- **Predictability**: Every file has a designated home.
- **Consistency**: Branching, naming, and commit styles are non-negotiable.
- **Noise Reduction**: We aggressively exclude binaries, build artifacts, and transient state from the source of truth.

---

## 🏗️ Standard Repository Topology

We adhere to a standardized structure so that any developer - or agent - can navigate the project within seconds of cloning. This is the shipped layout, a starting point rather than a rule: a repository generated from the template may delete, hide or reshape any of its folders, as its own [Your Layout](https://github.com/tannergolden/path/blob/HEAD/.github/template-sync.md#-your-layout) section says. Add `src/`, `tests/`, `packages/`, `benchmarks/`, and `examples/` as your project grows (all five are pre-reserved in the template's layout):

```txt
/ (repo root)
├── .devcontainer/         # The development container
├── .github/
│   ├── actions/           # Composite actions, one folder each: action.yml and its README
│   ├── scripts/           # The repository's own checks, and the helpers its actions ship
│   ├── workflows/         # Stubs and the repository's own workflows; here, the reusable ones too
│   ├── CODEOWNERS         # Read only from the owning repo
│   ├── dependabot.yml     # Keeps every pinned action current. Read only from the owning repo
│   └── release.yml        # How GitHub groups a release's generated notes
├── assets/                # branding/, diagrams/, html/ and screenshots/ to start
├── docs/                  # The seven folders these standards keep, and templates/
└── README.md, LICENSE, .editorconfig, .env.example, .gitattributes, .gitignore, .markdownlint.json
```

Editor settings and extensions are each project's own choice, so the template ships no `.vscode/`. A
project that shares some adds them itself, and the template's `.gitignore` lets in only the files
a team shares, such as `settings.json` and `extensions.json`, and keeps every personal one out.

`docs/` keeps the same seven folders as these standards: `introduction/`, `distribution/`,
`technical/`, `operations/`, `references/`, `library/` and `adrs/`, each arriving with a
`README.md` that says what belongs in it, so every repository's documents read the same way.

Every folder lists its files in a `README.md`, whose log the indexer draws. These standards add
three root folders the golden path template does not need: `config/` for tool configuration read **by** a tool
during a run, `data/` for the rulesets, labels and settings written **to** a repository, and,
until v2, `actions/`, whose forwarders keep each action's old address working
([ADR-0001](../adrs/ADR-0001-Actions-And-Scripts-Live-In-Github.md)).

> [!IMPORTANT]
> **One script home, two kinds of caller.** Every helper lives in `.github/scripts/`, whether a human invokes it (Makefile targets, `npm test`, session hooks) or only a workflow does, in which case it is shipped and invoked by the composite action that wraps it. The distinction that matters is the caller rather than the folder: anything a human or a build file invokes must keep a stable path, because those callers live in your repository and nothing updates them for you - while a helper reached only through an action can move freely, since the action that ships it moves with it.

---

## 📌 The Root Manifest - Why Each Root File Is Root-Locked

The root is deliberately minimal: everything relocatable already lives in `config/` (prettier, commitlint, git-cliff, typos, lychee, labeler, zizmor). Each remaining root file is pinned there by a mechanical constraint - do not "tidy" these into folders:

| Root file                                                               | Locked by                                                                                                                                                                                                                                                             |
| :---------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `README.md`, `LICENSE`                                                  | GitHub renders both from the root; licensing detection requires it.                                                                                                                                                                                                   |
| `Makefile`, `package.json`, `package-lock.json`                         | Build-tool discovery (`make`, npm) starts at the root; both are stable anchors everything else may reference.                                                                                                                                                         |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.windsurfrules` | Every AI tool discovers its instruction file at the repository root.                                                                                                                                                                                                  |
| `.gitignore`, `.gitattributes`                                          | Git resolves both from the tree root.                                                                                                                                                                                                                                 |
| `.editorconfig`                                                         | Editors search upward and stop at `root = true` - must sit at the top. This repository's copy, and its `.markdownlint.json`, match the golden path template's byte for byte: `make check-config` compares them, inside `make lint-docs`.                              |
| `.nvmrc`                                                                | `nvm`/`fnm` and `setup-node` read it from the root by convention.                                                                                                                                                                                                     |
| `.npmrc`                                                                | npm reads project config only from the package root.                                                                                                                                                                                                                  |
| `profile/`                                                              | GitHub renders the account profile only from a root-level `profile/` in an owner's `.github` home repository - content for that account's `.github` home repository only; a repository generated from the template has no use for it, and `init-template` removes it. |

> [!NOTE]
> **One agent file, kept by the hub.** This account's repositories keep their instructions for AI agents in a
> root `AGENTS.md` alone: the universal rules between its markers, kept current by the stub from
> [tannergolden/intelligence](https://github.com/tannergolden/intelligence), and the repository's own around them.
> None ships a `CLAUDE.md`, because Claude Code skips `AGENTS.md` beside one unless its settings say otherwise.

---

## 🧱 The Mandatory Root Layer

Every fork or new project seeded from this standards-based repository must maintain these core artifacts to remain compliant with our delivery standards, `assets/` aside: the template ships it as a starting place, and a repository may hide it as `.assets/` or delete it.

| File              | Purpose                               | Why it Matters                                                                                                                                                                                |
| :---------------- | :------------------------------------ | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **`README.md`**   | First contact and navigation.         | Orients new contributors instantly.                                                                                                                                                           |
| **`LICENSE`**     | Legal governance.                     | Defines how the code can be consumed.                                                                                                                                                         |
| **`SECURITY.md`** | Responsibility disclosure.            | Provides a path for ethical vulnerability reporting.                                                                                                                                          |
| **`CODEOWNERS`**  | Review accountability.                | Ensures changes are routed to the right experts.                                                                                                                                              |
| **`.gitignore`**  | Noise cancellation.                   | Prevents secrets and artifacts from leaking into Git.                                                                                                                                         |
| **`assets/`**     | A home for what presents the project. | The template ships it, whatever the project: it starts with `branding/`, `screenshots/`, `diagrams/` and `html/`, and the Markdown Kit makes a folder there for each part of a page it draws. |

---

## 🔤 Naming & Structural Conventions

| Asset Category      | Naming Convention              | Example                          |
| :------------------ | :----------------------------- | :------------------------------- |
| **Source & Config** | Kebab-case (all lowercase)     | `user-profile.ts`, `data-layer/` |
| **YAML Files**      | `.yaml`, per the YAML spec     | `Bug-Report.yaml`                |
| **Test Files**      | Mirror source + `.test` suffix | `user-profile.test.ts`           |
| **Docs (`docs/`)**  | Capitalized-Kebab              | `Repository-Hygiene.md`          |
| **Env Templates**   | Suffix with `.example`         | `.env.example`                   |
| **Branches**        | `type/short-descriptive-slug`  | `feat/auth-magic-links`          |

> [!NOTE]
> Documentation uses Capitalized-Kebab names (every hyphen-separated word capitalized, never spaces or underscores) - the binding spec is [Document Styling & Formatting](../technical/interface/Document-Styling-&-Formatting.md). Everything executable or importable stays kebab-case, with one interpreter exception: a Python file that must be importable uses snake_case, the language's own convention, because a module name cannot contain a hyphen. YAML files take `.yaml`, the extension the specification itself recommends, `.yml` being a leftover from the three-character limit on DOS. Names the platform fixes are the exception and cannot move at all: `FUNDING.yml`, `dependabot.yml`, and `ISSUE_TEMPLATE/config.yml` are read under that spelling and no other. This binds new files rather than mandating a sweep, so the existing `.yml` workflows stay as they are; GitHub Actions reads both extensions, so they are free to move whenever one is being edited anyway.

---

## 🤖 Automated Enforcement (Hooks)

The golden path template ships its git hooks in `.github/scripts/hooks/`, and git runs them once a clone points at that folder. Its development container does that for you; anywhere else, run:

```bash
git config core.hooksPath .github/scripts/hooks
```

- **Commit-msg**: Checks the header follows [&#x1F33F; Conventional Commits](../distribution/Conventional-Commits.md) and the message carries a `Signed-off-by:` trailer.
- **Pre-commit**: Runs gitleaks over the staged changes when gitleaks is installed, and does nothing when it is not.
- **CI is the authority**: A hook runs only in a clone that turned it on, and `--no-verify` skips it, so the required checks run every rule again on the pull request and block the merge when one fails.

---

## 🔐 The Zero-Leakage Policy

- **Environment Isolation**: Local secrets MUST live in `.env.local` (Git-ignored).
- **Template Baseline**: Supply only non-sensitive placeholders in `.env.example`.
- **Secret Scanning**: Our CI pipeline will fail any PR containing confirmed credentials or tokens.

> [!CAUTION]
> If a secret is committed, it is considered compromised. Revoke the key immediately, rotate it, and follow the [Troubleshooting](Troubleshooting.md) guide for cleanup.

---

## 🔄 Ongoing Maintenance Schedule

| Cadence      | Action                                  | Responsibility                                          |
| :----------- | :-------------------------------------- | :------------------------------------------------------ |
| **On merge** | Delete merged head branches.            | GitHub setting: **Automatically delete head branches**. |
| **Weekly**   | Triage open issues and label staleness. | Automated (`governance.yml`).                           |
| **Monthly**  | Prune unused artifacts.                 | Maintainer.                                             |

---

## 📄 The Copyright Year Is Fixed At Generation

**REQUIRED.** A repository's `LICENSE` carries the year it was generated, and
that year never changes afterwards. Nothing rolls it, on a schedule or
otherwise.

`init-template` stamps it once, replacing the template's own year with the
year the new repository was created, in the same substitution that writes the
new owner's name. From that moment it is a fact about the repository, not a
setting to maintain.

This is deliberate, and it is the opposite of a common habit:

- **A copyright notice records when a work was published**, not what today's
  date is. Advancing it every January states something untrue about a project
  that has not been republished.
- **The year in a notice does not set or extend the term.** Copyright runs
  from actual creation or publication as a matter of fact. Rolling the year
  buys nothing and costs a pull request, a review, and a commit in every
  repository, twice a year, forever.
- **A year that moves is a year nobody can trust.** If it always says the
  current year, it tells a reader nothing they could not get from a calendar.

If a project genuinely is republished with substantial new work and you want
that reflected, widen it to a range by hand once: `Copyright (c) 2026-2029
<holder>`. That is an editorial decision about the work, and it belongs to a
person rather than a cron.

> [!IMPORTANT]
> Keep `Copyright (c) <4-digit year> <holder>` intact as a contiguous string
> in any template. That exact shape is what generation matches to restamp. A
> `[year]` placeholder does not match and would survive, unreplaced, into
> every repository generated from it.

---

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/v1/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Structured for speed. Tidy for scale.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
