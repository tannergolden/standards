<!--
title: '📚 DOCUMENTATION'
description: 'Every standard and reference in this repository, grouped by the part of the work it covers, with what each one covers and where to start for a task. Read it to find the document you need.'
type: index
keywords: [table of contents, documentation map, where to start, engineering practices, best practices]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📚 DOCUMENTATION

<a name="top"></a>

**Every standard and reference in this repository, and what each one covers.**

_Find the rule before you need it._

</div>

---

## 💡 How To Read These

Each standard sets how every repository on this account works, and gives the reason for each rule.

- **They bind every repository on this account.** A repository's own documents may set another rule
  for its own files, and theirs then wins, unless the standard says its rule holds in every
  repository.
- **Must and never are rules, should is the default, and may is a choice**, as
  [Document Styling & Formatting](technical/Document-Styling-&-Formatting.md#how-the-rules-are-worded)
  sets out.
- **Follow a standard by linking to it, never by copying it**, so a correction made here reaches
  every repository at once.
- **[Guiding Principles](introduction/Guiding-Principles.md) comes first.** Every other rule rests
  on it, and it decides a case no standard covers.

---

## 🧭 Where To Start

| To                                  | Read                                                                                                                                                                                                                                                                                |
| :---------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Set up a machine                    | [Environment & Technologies](introduction/Environment-&-Technologies.md), then [Git Commands](references/Git-Commands.md)                                                                                                                                                           |
| Start a repository                  | [Repository Settings](operations/Repository-Settings.md), [Branch Protection](operations/Branch-Protection.md), [Repository Hygiene](operations/Repository-Hygiene.md) and [Repository Labels](references/Repository-Labels.md)                                                     |
| Design a feature or an interface    | [Design & Architecture Decisions](technical/Design-&-Architecture-Decisions.md), [API Design & Versioning](technical/API-Design-&-Versioning.md) and [Accessibility](technical/Accessibility.md)                                                                                    |
| Make a change                       | [Branching Strategy & Workflow](distribution/Branching-Strategy-&-Workflow.md), [Conventional Commits](distribution/Conventional-Commits.md), [Testing Strategy](distribution/Testing-Strategy.md) and [Pull Requests & Code Reviews](distribution/Pull-Requests-&-Code-Reviews.md) |
| Change a schema or its data         | [Database Changes & Migrations](distribution/Database-Changes-&-Migrations.md)                                                                                                                                                                                                      |
| Add or change a workflow            | [Continuous Integration & Delivery](distribution/Continuous-Integration-&-Delivery.md), then [Universal Workflows](distribution/Universal-Workflows.md)                                                                                                                             |
| Ship a change                       | [Continuous Integration & Delivery](distribution/Continuous-Integration-&-Delivery.md), then [Releases & Versioning](distribution/Releases-&-Versioning.md)                                                                                                                         |
| Launch or run a service             | [Observability](operations/Observability.md), then [Performance & Reliability](operations/Performance-&-Reliability.md)                                                                                                                                                             |
| Handle personal data                | [Privacy & Data Handling](operations/Privacy-&-Data-Handling.md)                                                                                                                                                                                                                    |
| Use an AI tool or agent             | [Artificial Intelligence](introduction/Artificial-Intelligence.md)                                                                                                                                                                                                                  |
| Answer an outage or a vulnerability | [Incident Response & Postmortems](operations/Incident-Response-&-Postmortems.md) and [Security & Secrets](operations/Security-&-Secrets.md)                                                                                                                                         |

---

## 🌱 Introduction

Why the standards are as they are, and what every repository assumes.

| Document                                                                 | Covers                                                                                                                                     |
| :----------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------------------------------------- |
| [Guiding Principles](introduction/Guiding-Principles.md)                 | The principles behind every standard, why each holds, and the standards that carry it out                                                  |
| [Environment & Technologies](introduction/Environment-&-Technologies.md) | The commands each repository lists, pinned runtimes, frozen installs, dev containers, configuration and Git version every repository needs |
| [Artificial Intelligence](introduction/Artificial-Intelligence.md)       | Who answers for an AI's work, how it is credited, how agents work safely, agent instruction files, and products built on one               |

---

## 🌿 Distribution

How a change moves from a branch to a release.

| Document                                                                               | Covers                                                                                                                  |
| :------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------- |
| [Branching Strategy & Workflow](distribution/Branching-Strategy-&-Workflow.md)         | The long-lived branches, the default branch in each phase, and how topic branches, promotions and hotfixes move work    |
| [Conventional Commits](distribution/Conventional-Commits.md)                           | How a commit is titled, explained, credited, signed off and signed                                                      |
| [Testing Strategy](distribution/Testing-Strategy.md)                                   | What is tested, at which size, and how tests stay fast, reliable and meaningful                                         |
| [Pull Requests & Code Reviews](distribution/Pull-Requests-&-Code-Reviews.md)           | How a change is sized, opened, described, reviewed and merged                                                           |
| [Continuous Integration & Delivery](distribution/Continuous-Integration-&-Delivery.md) | How each change is checked, built once, promoted and deployed only through its pipeline                                 |
| [Universal Workflows](distribution/Universal-Workflows.md)                             | Which workflows every repository calls from the `.github` repository, which it keeps for itself, and the rules for each |
| [Database Changes & Migrations](distribution/Database-Changes-&-Migrations.md)         | How a schema or its data changes, from writing a migration to running it in each environment                            |
| [Releases & Versioning](distribution/Releases-&-Versioning.md)                         | How a release is numbered, tagged, described, shipped and rolled back                                                   |

---

## 📐 Technical

How code, interfaces, documents and decisions are written.

| Document                                                                        | Covers                                                                                        |
| :------------------------------------------------------------------------------ | :-------------------------------------------------------------------------------------------- |
| [Code Style & Naming](technical/Code-Style-&-Naming.md)                         | How code is formatted, linted, named and commented, and the style guide each language follows |
| [Error Handling](technical/Error-Handling.md)                                   | How code detects, reports and recovers from errors                                            |
| [Time, Money & Text](technical/Time-Money-&-Text.md)                            | How code stores, computes and shows times, money, units, text and locale formats              |
| [Design & Architecture Decisions](technical/Design-&-Architecture-Decisions.md) | A design document before code, and how each architecture decision is recorded and superseded  |
| [API Design & Versioning](technical/API-Design-&-Versioning.md)                 | How an API is designed, described, secured, changed and retired, its webhooks included        |
| [Accessibility](technical/Accessibility.md)                                     | What every interface must do so people with disabilities can use it                           |
| [Document Styling & Formatting](technical/Document-Styling-&-Formatting.md)     | How every Markdown document is written, named, laid out and checked                           |

---

## 🔧 Operations

How a repository is set up, protected, kept, secured and run.

| Document                                                                         | Covers                                                                                           |
| :------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------- |
| [Repository Settings](operations/Repository-Settings.md)                         | The settings every repository carries, from its description to merging, security and Actions     |
| [Branch Protection](operations/Branch-Protection.md)                             | The rulesets that hold the long-lived branches and release tags, and who may bypass them         |
| [Repository Hygiene](operations/Repository-Hygiene.md)                           | What a repository holds at its root, what it never commits, and how it is cleaned up             |
| [Dependency Management](operations/Dependency-Management.md)                     | How a dependency is chosen, added, updated, audited and removed                                  |
| [Security & Secrets](operations/Security-&-Secrets.md)                           | Secrets, access, scanning, secure design and vulnerability reports                               |
| [Privacy & Data Handling](operations/Privacy-&-Data-Handling.md)                 | How data, personal data above all, is collected, used, protected, kept, shared and deleted       |
| [Observability](operations/Observability.md)                                     | The logs, metrics and traces running software emits, and the alerts and dashboards built on them |
| [Performance & Reliability](operations/Performance-&-Reliability.md)             | How fast and how dependable running software must be, and how backups and recovery are proven    |
| [Incident Response & Postmortems](operations/Incident-Response-&-Postmortems.md) | How an incident is declared, run and closed, then learned from in a blameless postmortem         |

---

## 📖 References

What to look up while you work.

| Document                                             | Covers                                                                                    |
| :--------------------------------------------------- | :---------------------------------------------------------------------------------------- |
| [Git Commands](references/Git-Commands.md)           | The Git commands behind the branching, commit and release standards, and when to use each |
| [Repository Labels](references/Repository-Labels.md) | The labels every repository carries, and when to apply each                               |
| [Glossary](references/Glossary.md)                   | The terms and abbreviations these standards use, and what each means                      |

---

## 🔗 See Also

- [Engineering Standards](../README.md): this repository's front page, with where to ask and the
  rights reserved.
- The account's [`.github` repository](https://github.com/tannergolden/.github): the community
  health files every repository shares, and the universal workflows every repository calls.

---

<div align="center">

**Every rule, one link away.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
