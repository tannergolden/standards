<!--
title: '🧰 ENVIRONMENT & TECHNOLOGIES'
description: 'The local environment every repository on this account gives a contributor: the make targets, pinned runtimes, frozen installs, dev containers, Git and configuration. Read it before you set up a machine or a repository, or change how one installs, checks or runs.'
type: standard
keywords: [makefile, make targets, toolchain, version pinning, lockfile, dev container, wsl, sha-256]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧰 ENVIRONMENT & TECHNOLOGIES

<a name="top"></a>

**What a machine needs for any repository on this account, and the targets that run it.**

_The same pins and the same commands give the same result on every machine._

</div>

---

## 💡 What It Covers

This standard sets the local environment every repository on this account gives a contributor, and
the `make` targets that run it. A repository's own documents may set another rule for its own
files, and theirs then wins.

Every rule below serves three aims:

- **A clean clone works in two commands.** `make setup` installs everything from the pins, and
  `make test` passes, on any machine this standard supports.
- **Everyone runs the same command.** A person, an agent and CI run the same targets, so a result
  on one holds on the others.
- **Nothing drifts.** Every runtime, tool and dependency comes from a committed pin, so every
  machine runs the same versions.

---

## 🚀 Getting Started

Every repository's README starts a contributor with the same steps:

```bash
git clone <repository-url>
cd <repository>
make setup
make test
```

Run `make` alone to list every target. A repository that needs more than the list below, such as a
container runtime, names it in its README. `make setup` checks for it, and stops with a message
that says what is missing and how to get it.

### What Your Machine Needs

- **macOS or Linux, or Windows through WSL 2** (the Windows Subsystem for Linux). On Windows, clone
  each repository inside the Linux file system, such as under `~`, never under `/mnt/c`, where
  Linux tools run slower.
- **Git 2.41 or later**, because every repository on this account uses SHA-256 object IDs, as
  [Git For SHA-256 Repositories](#-git-for-sha-256-repositories) explains.
- **GNU Make.** The older release that macOS ships is enough, because every Makefile works with it.
- **A tool that installs each runtime from its pin**: a version manager such as asdf or mise, or uv
  for Python. A dev container, run locally or in Codespaces, may stand in for all of them.
- **Any editor.** The repository carries the settings that matter in `.editorconfig` and
  `.gitattributes`, as [Repository Hygiene](../operations/Repository-Hygiene.md) sets out.

---

## 🌿 Git For SHA-256 Repositories

Every repository on this account uses SHA-256 object IDs, so every machine that works on one runs
**Git 2.41 or later**:

- **GitHub needs Git 2.30 or later to work with a SHA-256 repository**, and 2.41 or later to clone
  an empty one.
- **Git cannot push or fetch between a SHA-1 and a SHA-256 repository.** A clone or a fork keeps
  the object format of its source.
- **Every other Git tool you use on a repository supports SHA-256 too**: an editor's Git
  integration, a desktop client or a library such as libgit2.
- **A script that reads object IDs accepts 64 hexadecimal characters**, not only 40. It asks Git
  for the format, and never guesses it from an ID's length.

Check your Git, and the repository's format, from inside a clone:

```bash
git --version
git rev-parse --show-object-format
```

The second prints `sha256`. [Git Commands](../references/Git-Commands.md) holds the commands that
install and configure Git, and that create a SHA-256 repository.

---

## 🎯 The Make Targets

Every repository runs through `make`, and each target means the same in every one:

- **`help`** lists every target with one line on what it does. It is the default goal, so `make`
  alone runs it.
- **`setup`** installs what the other targets need, from the pins: the runtimes, the locked
  dependencies and any git hooks the repository uses.
- **`lint`** runs every static check: formatters in check mode, linters, type checks and the
  [document checks](../technical/Document-Styling-&-Formatting.md#-checking-a-document). It
  changes no file.
- **`test`** runs the tests that [Testing Strategy](../distribution/Testing-Strategy.md) asks for.
- **`build`** builds what the repository ships.
- **`dev`**, where something runs, starts it on this machine with the local services it needs.

A repository may add targets of its own, such as `format` to fix what `lint` reports.

### How Every Target Behaves

- **Every target is declared `.PHONY`**, so a file or folder with its name never stops it. Without
  that line, a `build` folder makes `make build` report it is up to date and exit zero, running
  nothing.
- **No target prompts.** Each runs to the end with no input, not even a password, so CI and agents
  can run it.
- **A target exits non-zero when a step fails**, and hides no failure: no `-` before a recipe line,
  and no `|| true`.
- **`setup` is idempotent**: running it again succeeds and changes nothing already in place.
- **Recipes stay thin.** Each line calls the ecosystem's own tool or one script, so the logic lives
  where those tools expect it.
- **Recipes are POSIX shell.** Make runs each line with `/bin/sh`, which is not bash on every
  system, so bash-only code goes in a script that starts with `#!/usr/bin/env bash`.
- **Recipes work with the older GNU Make that macOS ships**, so they use nothing a later release
  added, such as `.ONESHELL`, `.SHELLFLAGS`, `!=` or `$(file ...)`.

The top of each Makefile sets the default goal and declares each of its targets phony:

```make
.DEFAULT_GOAL := help
.PHONY: help setup lint test build dev
```

### The Same Targets Everywhere

A person, an agent and CI run the same targets. CI calls `make setup`, `make lint`, `make test` and
`make build`, and never copies what they do. No target deploys, and nothing deploys from a
workstation: deploys run only from CI.
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md) owns
both, and [Artificial Intelligence](Artificial-Intelligence.md) covers how an agent
works in a repository.

---

## 📌 Pinned Versions

Every runtime is pinned in one committed file that local tools and CI both read. Every dependency
is pinned in a committed lockfile, and every install from it is frozen:

| Ecosystem | Runtime pin                      | Lockfile            | Frozen install                          |
| :-------- | :------------------------------- | :------------------ | :-------------------------------------- |
| Node.js   | `.nvmrc` or `.tool-versions`     | `package-lock.json` | `npm ci`                                |
| Python    | `.python-version`                | `uv.lock`           | `uv sync --locked`                      |
| Go        | The `toolchain` line in `go.mod` | `go.sum`            | `go mod download`, then `go mod verify` |
| Rust      | `rust-toolchain.toml`            | `Cargo.lock`        | `cargo build --locked`                  |

- **A repository with more than one runtime pins them together in `.tool-versions`.** Version
  managers such as asdf and mise read it, on a workstation and in CI alike.
- **A frozen install takes the lockfile as it is**, and fails when the lockfile and the manifest
  disagree, rather than rewrite either. Go needs no flag: a build stops with an error rather than
  change `go.mod` (`-mod=readonly`, its default without a vendor folder).
- **The tools the targets run are pinned too.** A linter or formatter is a locked development
  dependency, or comes from the pin file or the dev container's image, never a global install.
- **A runtime comes from its pin**, never from a download by hand or the system's own package,
  whose version moves without you.
- **Every pin moves only by a reviewed pull request.** An updater proposes each update where one
  reads the pin, and a monthly check by hand moves the rest.
  [Dependency Management](../operations/Dependency-Management.md) chooses the dependencies and their
  updaters, and names the pins no updater reads.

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
  "postCreateCommand": "make setup",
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
- **`postCreateCommand` runs `make setup`**, so the container sets up the way a workstation does.
- **The file names the secrets the container needs, never their values.** The `secrets` property
  lists each with a description, and each person sets its value in their own Codespaces settings.

---

## 🔐 Configuration & Secrets

Configuration comes from the environment. The code reads its settings from environment variables,
so one build runs on a workstation, in CI and in production unchanged.

- **`.env.example` is committed.** It lists every variable the code reads, each with a safe
  development value or a placeholder. Copy it to `.env`, and fill in your own values.
- **`.env` holds your own values for your own machine**, and never a production secret.
- **Secrets reach a running app from a secret manager at run time**, never from a committed file.
  CI reaches a cloud by OpenID Connect (OIDC), never with a long-lived key.
  [Security & Secrets](../operations/Security-&-Secrets.md) owns how secrets are handled.

The `.gitignore` keeps every `.env` file out of the repository, all but the example:

```gitignore
.env
.env.*
!.env.example
```

---

## ✅ Checking A Repository

A repository meets this standard when a clean clone passes this run, on a machine with only what
[Getting Started](#-getting-started) lists:

```bash
make
make setup
make setup
make test
git status --short
```

`make` lists the targets, both runs of `make setup` succeed, and `make test` passes. The last
command prints nothing: the run changed no tracked file, and left no file that `.gitignore` misses.

---

## 🧯 Troubleshooting

| Symptom                                                        | Likely cause                                                  | Fix                                                                       |
| :------------------------------------------------------------- | :------------------------------------------------------------ | :------------------------------------------------------------------------ |
| A check passes on your machine and fails in CI, or the reverse | A tool came from outside the pins                             | Run `make setup`, then compare the tool's version with its pin            |
| The frozen install stops with an error                         | The manifest changed without its lockfile                     | Update the lockfile with the package manager, and commit the two together |
| `make build` says it is up to date and runs nothing            | `build` is missing from `.PHONY`, and a `build` folder exists | Add the target to `.PHONY`                                                |
| `make` stops with `missing separator`                          | A recipe line starts with spaces                              | Start each recipe line with a tab                                         |
| A clone or fetch of a repository on this account fails         | Git, or another Git tool, cannot read SHA-256                 | Update it, and check with `git --version`                                 |
| Installs and builds run slowly on Windows                      | The repository sits under `/mnt/c`                            | Clone it again inside the Linux file system, such as under `~`            |

---

## 🔗 See Also

- [Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md): how CI
  runs these targets, and where deploys run.
- [Dependency Management](../operations/Dependency-Management.md): choosing dependencies, and
  keeping every pin current.
- [Security & Secrets](../operations/Security-&-Secrets.md): secret managers, OIDC, and what to do
  when a secret leaks.
- [Git Commands](../references/Git-Commands.md): installing and configuring Git, and SHA-256
  repositories.
- [Repository Hygiene](../operations/Repository-Hygiene.md): `.editorconfig`, `.gitattributes` and
  what a repository ignores.
- [Testing Strategy](../distribution/Testing-Strategy.md): what `make test` runs.
- [Artificial Intelligence](Artificial-Intelligence.md): how agents work in a
  repository.

The sources behind it:

- [Continuous Integration](https://martinfowler.com/articles/continuousIntegration.html), by Martin
  Fowler: one command from a clean machine to a running system.
- [Scripts To Rule Them All](https://github.blog/engineering/scripts-to-rule-them-all/): the same
  entry points in every project.
- [POSIX `make`](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/make.html) and the
  [GNU Make release notes](https://cgit.git.savannah.gnu.org/cgit/make.git/plain/NEWS): phony targets,
  errors, and what each release added.
- [Debian Policy on scripts](https://www.debian.org/doc/debian-policy/ch-files.html#scripts): what
  `/bin/sh` promises, and when a script names bash.
- [Command Line Interface Guidelines](https://clig.dev/): exit codes, prompts and idempotence.
- [The Twelve-Factor App: Config](https://12factor.net/config): configuration in the environment.
- [About Repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/about-repositories):
  SHA-256 repositories on GitHub.
- [`npm ci`](https://docs.npmjs.com/cli/commands/npm-ci),
  [Locking And Syncing](https://docs.astral.sh/uv/concepts/projects/sync/) in uv, the
  [Go Modules Reference](https://go.dev/ref/mod), [Go Toolchains](https://go.dev/doc/toolchain),
  [`cargo build`](https://doc.rust-lang.org/cargo/commands/cargo-build.html) and
  [rustup Overrides](https://rust-lang.github.io/rustup/overrides.html): pins and frozen installs.
- The [`devcontainer.json` Reference](https://containers.dev/implementors/json_reference/), the
  [Dev Container Lockfile](https://github.com/devcontainers/spec/blob/HEAD/docs/specs/devcontainer-lockfile.md),
  [Pin Base Image Versions](https://docs.docker.com/build/building/best-practices/#pin-base-image-versions)
  and
  [Specifying Recommended Secrets](https://docs.github.com/en/codespaces/setting-up-your-project-for-codespaces/configuring-dev-containers/specifying-recommended-secrets-for-a-repository):
  the dev container.
- [OpenID Connect](https://docs.github.com/en/actions/concepts/security/openid-connect): how CI
  reaches a cloud without a long-lived key.
- [Comparing WSL Versions](https://learn.microsoft.com/en-us/windows/wsl/compare-versions) and
  [Working Across File Systems](https://learn.microsoft.com/en-us/windows/wsl/filesystems): WSL 2,
  and where to keep the files.

---

<div align="center">

**A clean clone, two commands, a passing test.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
