<!--
title: '🧰 ENVIRONMENT & TECHNOLOGIES'
description: 'The local environment every repository on this account gives a contributor: the commands it lists, pinned runtimes, frozen installs, dev containers, Git and configuration. Read it before you set up a machine or a repository, or change how one installs, checks or runs.'
type: standard
keywords: [package scripts, toolchain, version pinning, lockfile, dev container, wsl, sha-256]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧰 ENVIRONMENT & TECHNOLOGIES

<a name="top"></a>

**What a machine needs for any repository on this account, and the commands that run it.**

_The same pins and the same commands give the same result on every machine._

</div>

---

## 💡 What It Covers

This standard sets the local environment every repository on this account gives a contributor, and
the commands that run it. A repository's own documents may set another rule for its own files, and
theirs then wins.

Every rule below serves three aims:

- **A clean clone works.** It installs from its lockfile with the ecosystem's frozen install, and
  passes its tests with the commands its README lists, on any supported machine.
- **Everyone runs the same command.** A person, an agent and CI run the commands the README lists,
  so a result on one holds on the others.
- **Nothing drifts.** Every runtime, tool and dependency comes from a committed pin, so every
  machine runs the same versions.

---

## 🚀 Getting Started

Every repository's README starts a contributor with the same steps: clone it, then run the setup
and test commands it lists.

```bash
git clone <repository-url>
cd <repository>
<setup-command>
<test-command>
```

In a Node.js repository, for example, those are `npm ci` and `npm test`. The README lists every
command, as [The Commands Every Repository Lists](#-the-commands-every-repository-lists) sets out,
and names anything the repository needs beyond the list below, such as a container runtime, with
how to get it.

### What Your Machine Needs

- **macOS or Linux, or Windows through WSL 2** (the Windows Subsystem for Linux). On Windows, clone
  each repository inside the Linux file system, such as under `~`, never under `/mnt/c`, where
  Linux tools run slower.
- **Git 2.47 or later**, because every repository on this account uses SHA-256 object IDs, as
  [Git For SHA-256 Repositories](#-git-for-sha-256-repositories) explains.
- **A tool that installs each runtime from its pin**: a version manager such as asdf or mise, or uv
  for Python. A dev container, run locally or in Codespaces, may stand in for all of them.
- **Any editor.** The repository carries the settings that matter in `.editorconfig` and
  `.gitattributes`, as [Repository Hygiene](../operations/Repository-Hygiene.md) sets out.

---

## 🌿 Git For SHA-256 Repositories

Every repository on this account uses SHA-256 object IDs, so every machine that works on one runs
**Git 2.47 or later**:

- **Git 2.47 is the first release that reads `init.defaultObjectFormat`**, the setting that makes
  each repository you start SHA-256. An earlier Git ignores it, and starts a SHA-1 repository.
- **GitHub needs Git 2.30 or later to work with a SHA-256 repository**, and 2.41 or later to clone
  an empty one.
- **Git cannot push or fetch between a SHA-1 and a SHA-256 repository.** A clone or a fork keeps
  the object format of its source.
- **Every other Git tool you use supports SHA-256 too**, such as an editor's Git integration or
  libgit2.
- **A script that reads object IDs accepts 64 hexadecimal characters, not only 40**, and asks Git
  for the format rather than guess it.

Check your Git, and the repository's format, from inside a clone:

```bash
git --version
git rev-parse --show-object-format
```

The second prints `sha256`. [Git Commands](../references/Git-Commands.md) holds the commands that
install and configure Git, and that create a SHA-256 repository.

---

## 🎯 The Commands Every Repository Lists

Every repository's README lists the commands that set it up, check it and run it, and its
`AGENTS.md` lists the same. Each command does the same job in every repository:

- **Setup** installs what the other commands need from the pins: the runtime from its pin file, the
  dependencies through the ecosystem's frozen install of the lockfile, and any git hooks.
- **Lint** runs every static check on the repository's code: formatters in check mode, linters and
  type checks. It changes no file. The
  [document checks](../technical/Document-Styling-&-Formatting.md#-checking-a-document) run only in
  `.github`'s Prose Lint workflow, never here, as
  [Universal Workflows](../distribution/Universal-Workflows.md#lint-test--build) sets out.
- **Test** runs the tests that [Testing Strategy](../distribution/Testing-Strategy.md) asks for.
- **Build** builds what the repository ships.
- **Run**, where something runs, starts it on this machine with the local services it needs.

Each is the ecosystem's own command. Where the ecosystem has a script runner, such as the `scripts`
in `package.json`, the command is a script run through it, such as `npm run lint`. Otherwise it is
the language's standard command, such as `go test ./...`, or the tool itself. A repository may list
more commands of its own, such as one that fixes what lint reports.

A Node.js repository, for example, keeps its commands as scripts in `package.json`. Its README
lists `npm ci`, `npm run lint`, `npm test`, `npm run build` and `npm run dev`:

```json
{
  "scripts": {
    "lint": "prettier --check src && eslint src && tsc --noEmit",
    "test": "vitest run",
    "build": "vite build",
    "dev": "vite",
    "format": "prettier --write src"
  }
}
```

### How Every Command Behaves

- **No command prompts.** Each runs to the end with no input, not even a password, so CI and agents
  can run it.
- **A command exits non-zero when a step fails**, and hides no failure: no `|| true`, and no
  `continue-on-error` on the workflow step that runs it.
- **Setup is idempotent**: running it again succeeds and changes nothing already in place.
- **Commands stay thin.** Each calls the ecosystem's own tool or one script, so the logic lives
  where those tools expect it.
- **A script runner's inline commands are POSIX shell**, since a runner such as npm runs them with
  `/bin/sh`, which is not always bash: bash-only code goes in a `#!/usr/bin/env bash` script.
- **The README lists each command the workflow runs**, written so it can be copied and run.

### The Same Commands Everywhere

A person, an agent and CI run the same commands. GitHub Actions is the one place a check is
defined: the repository's own workflow runs its `lint`, `test` and `build` jobs, each with the
setup steps, then the command the README lists. It calls those commands, and never copies what they
do into steps of its own. The workflow is the source of truth: when a run on your machine and CI
disagree, CI's result counts.

The checks every repository shares, such as the secret scan, run from `.github` through the
repository's callers, as [Universal Workflows](../distribution/Universal-Workflows.md) sets out. No
command deploys, and nothing deploys from a workstation: deploys run only from CI.
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md) owns the
workflows and the deploys, and [Artificial Intelligence](Artificial-Intelligence.md) covers how an
agent works in a repository.

---

## 📌 Pinned Versions

Each runtime is pinned in a committed file that local tools and CI both read, and each dependency
in a committed lockfile:

| Ecosystem | Runtime pin                      | Lockfile            | Frozen install                          |
| :-------- | :------------------------------- | :------------------ | :-------------------------------------- |
| Node.js   | `.nvmrc` or `.tool-versions`     | `package-lock.json` | `npm ci`                                |
| Python    | `.python-version`                | `uv.lock`           | `uv sync --locked`                      |
| Go        | The `toolchain` line in `go.mod` | `go.sum`            | `go mod download`, then `go mod verify` |
| Rust      | `rust-toolchain.toml`            | `Cargo.lock`        | `cargo build --locked`                  |

- **A repository with more than one runtime pins them all in `.tool-versions`**, which asdf and
  mise read on a workstation and in CI.
- **A frozen install takes the lockfile as it is**, and fails when the lockfile and the manifest
  disagree, rather than rewrite either. Go needs no flag: a build stops with an error rather than
  change `go.mod` (`-mod=readonly`, its default without a vendor folder).
- **The tools the commands run are pinned too.** A linter or formatter is a locked development
  dependency, or comes from the pin file or the dev container's image, never a global install.
- **A runtime comes from its pin**, never from a download by hand or the system's own package,
  whose version moves without you.
- **Every pin moves only by a reviewed pull request**, from an updater or a check by hand, as
  [Dependency Management](../operations/Dependency-Management.md#-keeping-dependencies-current) sets
  out.

---

## 🐳 Dev Containers

A repository has a dev container where setup needs more than the pinned runtimes, such as a system
library or a service. A repository people open in Codespaces, or that a cloud agent works on, has
one too. Its `.devcontainer/devcontainer.json` follows this shape:

```json
{
  "image": "<image>:<tag>@sha256:<digest>",
  "features": {
    "ghcr.io/devcontainers/features/<feature>:1": {}
  },
  "postCreateCommand": "<frozen-install-command>",
  "secrets": {
    "<SECRET_NAME>": {
      "description": "<What it is for, and where to get one>"
    }
  }
}
```

- **The image is pinned by its digest**, after a tag that says what it is. A tag can move to
  another image; a digest cannot.
- **Each Feature, a shareable unit of install code, takes its major tag**, such as `:1`.
  `devcontainer-lock.json`, beside `devcontainer.json`, is committed: it records the exact version
  and checksum of every Feature.
- **`postCreateCommand` runs the ecosystem's frozen install**, such as `npm ci`, so the container
  sets up the way a workstation does. Git hooks, if the repository has any, are installed by that
  install or by a step the README lists.
- **The file names the secrets the container needs, never their values.** The `secrets` property
  lists each with a description, and each person sets its value in their own Codespaces settings.

---

## 🔐 Configuration & Secrets

Configuration comes from environment variables, so one build runs unchanged on a workstation, in CI
and in production.

- **`.env.example` is committed.** It lists every variable the code reads, each with a safe
  development value or a placeholder. Copy it to `.env`, and fill in your own values.
- **`.env` holds your own values for your own machine**, and never a production secret.
- **Every other secret lives where
  [Where A Secret Lives](../operations/Security-&-Secrets.md#where-a-secret-lives) sets out**, never
  in a committed file.

The `.gitignore` keeps every `.env` file out of the repository, all but the example:

```gitignore
.env
.env.*
!.env.example
```

---

## ✅ Checking A Repository

A repository meets this standard when its README lists the setup, lint, test and build commands
its workflow runs, and the run command where something runs. A clean clone then passes this run,
with the setup and test commands from the README, on a machine with only what
[Getting Started](#-getting-started) lists:

```bash
<setup-command>
<setup-command>
<test-command>
git status --short
```

Both runs of the setup command succeed, and the test command passes. The last command prints
nothing: the run changed no tracked file, and left no file that `.gitignore` misses.

---

## 🧯 Troubleshooting

| Symptom                                                                | Likely cause                                             | Fix                                                                       |
| :--------------------------------------------------------------------- | :------------------------------------------------------- | :------------------------------------------------------------------------ |
| A check passes on your machine and fails in CI, or the reverse         | A tool came from outside the pins                        | Run the setup command again, then compare the tool's version with its pin |
| The frozen install stops with an error                                 | The manifest changed without its lockfile                | Update the lockfile with the package manager, and commit the two together |
| A command passes on your machine and fails in CI, at the same versions | The README's command differs from what the workflow runs | Make the README match the workflow, whose result counts                   |
| A clone or fetch of a repository on this account fails                 | Git, or another Git tool, cannot read SHA-256            | Update it, and check with `git --version`                                 |
| Installs and builds run slowly on Windows                              | The repository sits under `/mnt/c`                       | Clone it again inside the Linux file system, such as under `~`            |

---

## 🔗 See Also

- [Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md): how CI
  runs these commands, and where deploys run.
- [Universal Workflows](../distribution/Universal-Workflows.md): the checks every repository calls
  from `.github`, and the lint, test and build it keeps.
- [Dependency Management](../operations/Dependency-Management.md): choosing dependencies, and
  keeping every pin current.
- [Security & Secrets](../operations/Security-&-Secrets.md): secret managers, OIDC, and what to do
  when a secret leaks.
- [Git Commands](../references/Git-Commands.md): installing and configuring Git, and SHA-256
  repositories.
- [Repository Hygiene](../operations/Repository-Hygiene.md): `.editorconfig`, `.gitattributes` and
  what a repository ignores.
- [Testing Strategy](../distribution/Testing-Strategy.md): what the test command runs.
- [Artificial Intelligence](Artificial-Intelligence.md): how agents work in a
  repository.

---

<div align="center">

**A clean clone, a frozen install, a passing test.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
