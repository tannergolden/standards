<!--
title: '🌟 GUIDING PRINCIPLES'
description: 'The principles behind every standard on this account: each rule, why it holds, and the standards that carry it out. Read it first, and again when no standard covers your case.'
type: standard
keywords: [engineering principles, values, rationale, dora metrics, small batches, secure by default, error budget, blameless]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🌟 GUIDING PRINCIPLES

<a name="top"></a>

**The principles behind every standard on this account, and the reason each one holds.**

_Know why a rule exists, and you will know what to do where none does._

</div>

---

## 💡 What They Are For

Every standard on this account rests on the principles below. Each one is a rule in a sentence or
two, the reason it holds, and the standards that carry it out. Those standards hold the detail, so
nothing here repeats their rules.

- **Read the principles before the standards**, so every rule you meet there has its reason.
- **Decide a case no standard covers** by the principle it touches, and name that principle in the
  pull request.
- **When a rule seems to work against its principle**, follow the rule, and propose a change to the
  standard by pull request.
- **Plain statements bind** here as in every standard, and
  [How The Rules Are Worded](../technical/Document-Styling-&-Formatting.md#how-the-rules-are-worded)
  sets out must, should and may.

The principles and the standards built on them bind every repository on this account, so what you
learn in one holds in all. A repository's own documents may set another rule for its own files,
and theirs then wins. Each principle changes when the evidence behind it does.

---

## 🚀 Delivering Change

### Ship Small Changes Often

**Make each pull request one self-contained change, as small as a working change can be, and merge
often, so no topic branch lives long.** Small changes get closer review, fewer bugs and clean
rollbacks. DORA, Google Cloud's research program on software delivery, links small batches to
better delivery and organizational performance. That matters more as code gets cheaper to write
than to review.

Carried out in [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md),
which sets the size, and
[Branching Strategy & Workflow](../distribution/Branching-Strategy-&-Workflow.md).

### Let Tools Check Every Change

**Automate every check a tool can make, and run the same checks on your machine and in continuous
integration (CI) before a change merges.** People are most error-prone on repetitive tasks, which
tools do the same way every time. Problems are cheapest to fix the moment they appear, before
anyone builds on them. Repetitive manual work also grows until it crowds out engineering.

Carried out in
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md) and
[Testing Strategy](../distribution/Testing-Strategy.md).
[Environment & Technologies](Environment-&-Technologies.md) gives every repository the same
commands, and [Branch Protection](../operations/Branch-Protection.md) makes the checks required.

### Make Every Build Repeatable

**Build each artifact once, from version control with every tool and dependency pinned, and ship
the artifact you tested.** A build that depends on whatever a machine had installed that day
cannot be repeated or audited, and a pinned build lets anyone check a release against its source.
Promote the one tested artifact through every environment rather than build it again, so what you
tested is what ships. DORA and Continuous Delivery agree: build packages only once, and use the same
packages in every environment.

Carried out in
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md),
[Releases & Versioning](../distribution/Releases-&-Versioning.md) and
[Dependency Management](../operations/Dependency-Management.md).

### Measure Speed And Stability Together

**Measure delivery with the metrics DORA defines: change lead time, deployment frequency, failed
deployment recovery time, change fail rate and deployment rework rate.** Use them per application
or service to choose what to improve, never as a target or a ranking. DORA finds that speed and
stability are not trade-offs: the metrics move together, and top performers do well on all of
them. A measure made into a target gets gamed, and stops measuring.

Carried out in
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md).

---

## 🔐 Building In Safety

### Secure And Private By Default

**Make the safe setting the default, and give every person, token and tool only the access its work
needs. Collect, keep and share only the personal data a purpose needs.** A safe default protects
everyone who never changes it. Access never granted cannot be abused, and data never collected
cannot leak. Security built in from the start costs less than security added at the end, which
often means a redesign.

Carried out in [Security & Secrets](../operations/Security-&-Secrets.md),
[Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md),
[Branch Protection](../operations/Branch-Protection.md) and
[Repository Settings](../operations/Repository-Settings.md).

### Treat Dependencies As Your Own Code

**Add a dependency only when it earns its place, then pin it and keep it current: you ship every
line of it.** A dependency runs with your code's access, so its flaws and compromises become yours.
Pinning keeps a compromised release out of your build until you choose it, and updating closes
known flaws before they are used against you.

Carried out in [Dependency Management](../operations/Dependency-Management.md).

---

## 🧯 Planning For Failure

### Never Hide A Failure

**Never let an error pass silently, and instrument every running system to see when it fails, and
why.** An unseen failure grows until users find it. Observability lets you ask why a system fails
without knowing its inner workings, from the traces, metrics and logs it emits.

Carried out in [Error Handling](../technical/Error-Handling.md) and
[Observability](../operations/Observability.md).

### Keep A Fast Way Back

**Know how you will undo a change before you ship it, and keep that way back fast and tested.**
Some changes fail however careful the work, which is why DORA measures how fast you recover. Small,
reversible changes limit the harm and shorten the way back. Common ways back are a previous release
to restore, a flag to switch off, and schema changes made in backward-compatible steps.

Carried out in [Releases & Versioning](../distribution/Releases-&-Versioning.md),
[Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md) and
[Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md).

### Aim For The Reliability Users Need

**Set each service's reliability target from what its users notice, below 100%, and spend the room
it leaves on change.** Perfect reliability is impossible, more than users notice, and paid for in
speed and cost. An error budget, the failure a target allows, turns the choice between reliability
and speed into data: while budget remains, releases continue.

Carried out in [Performance & Reliability](../operations/Performance-&-Reliability.md) and
[Observability](../operations/Observability.md).

### Learn From Failure Without Blame

**When something fails, find what in the system let it happen and fix that, without blaming
anyone.** Where failure brings blame, people stop reporting it, and the same failure returns. You
cannot fix people, but you can fix the systems and processes that let a mistake through. DORA finds
that a high-trust culture, where failure leads to inquiry, predicts better delivery.

Carried out in [Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md).

---

## 🤝 Building For People

### Build For The People Who Use It

**Judge each change by what it does for the people and programs that use it. Make it usable by
everyone, and never break what they rely on without warning.** Software is worth what it does for
users, and DORA finds that user-focused teams perform better. Accessible design includes people
with disabilities and helps everyone else. An interface is a contract others build on and expect
to keep working.

Carried out in [Accessibility](../technical/Accessibility.md),
[API Design & Versioning](../technical/API-Design-&-Versioning.md) and
[Releases & Versioning](../distribution/Releases-&-Versioning.md).

### Write For The Next Reader

**Write code, commits and documents for the person or agent who reads them next, with no more
complexity than the problem needs. Record why each decision was made, where that reader will
look.** Code is read much more often than it is written, and every line is one more to read, test
and secure. A decision recorded without its reason leaves the next person to accept or reverse it
blindly. DORA finds that good documentation amplifies the benefit of every technical practice it
studied.

Carried out in [Code Style & Naming](../technical/Code-Style-&-Naming.md),
[Document Styling & Formatting](../technical/Document-Styling-&-Formatting.md),
[Conventional Commits](../distribution/Conventional-Commits.md),
[Design & Architecture Decisions](../technical/Design-&-Architecture-Decisions.md), which records
each decision's reason, and [Repository Hygiene](../operations/Repository-Hygiene.md).

### A Person Answers For Every Change

**A person answers for every change, and for all an AI produces for it: only a person can take
responsibility for what ships.**

**Every tool that writes to a repository follows the same standards as a person.** That covers a
bot such as Dependabot, a workflow, an action and a script, in each commit, branch, pull request,
label, comment, release and tag it makes. Configure each tool to meet the standards. Where a tool
has no setting for a rule, as Dependabot has none for its pull request description or its
sign-off, a shared workflow or the person reviewing brings its work in line before it merges, and
the person who merges answers for it. The history, the checks and the release notes read every
change the same way, so one tool let off a rule breaks them for everyone.

Carried out in [Artificial Intelligence](Artificial-Intelligence.md), and for tools in
[Conventional Commits](../distribution/Conventional-Commits.md),
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) and
[Dependency Management](../operations/Dependency-Management.md).

---

## 🔗 See Also

- [Standards Index](../README.md): every standard on this account.
- [Glossary](../references/Glossary.md): the terms these principles use.

---

<div align="center">

**Ship small, build safe, plan for failure, and build for people.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
