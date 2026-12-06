<!--
title: '📜 DESIGN & ARCHITECTURE DECISIONS'
description: 'How a significant change is proposed in a design document before code, and how each architecture decision is recorded, numbered and superseded. Read it before you start a change whose design is unclear, or make a decision that is hard to reverse.'
type: standard
keywords: [adr, architecture decision record, design doc, rfc, decision log, c4 model, architecture diagram, mermaid]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📜 DESIGN & ARCHITECTURE DECISIONS

<a name="top"></a>

**How a design is proposed before code, and how each architecture decision is recorded.**

_Settle the design on paper, where a change of mind costs a sentence._

</div>

---

## 💡 What It Covers

This standard owns the documents that carry design on this account:

- **A design document** proposes how to build something before the code exists: the problem, the
  options and the trade-offs between them. Some teams call it an RFC, for request for comments.
- **An architecture decision record (ADR)** keeps one significant decision: what was decided, why,
  and what follows from it.

A design explores, and a record decides. Each significant decision a design settles goes in a
record of its own, which links back to the design for detail. Many decisions need no design first,
but every significant one needs a record.

Both live in the repository beside the code they shape, so they are reviewed by pull request and
versioned with it. A reader who meets a decision without its reason can only accept it blindly or
reverse it blindly, and either can harm the project. A design reviewed before code finds its
problems while they are still cheap to fix.

These rules bind every repository on this account, and carry out the principle Write For The Next
Reader in [Guiding Principles](../introduction/Guiding-Principles.md). A repository's own documents
may set another rule for its own files, and theirs then wins. A decision that binds every
repository on this account is a change to a standard in this repository, which gives its reasons.

---

## 🧭 What Is Architecturally Significant

A decision is architecturally significant when it is hard or costly to reverse, or when it shapes
any of these:

- **Structure**: how the system divides into parts, and how the parts connect.
- **Quality attributes**: security, privacy, performance, reliability or accessibility.
- **Dependencies**: a library, service or platform the system relies on, above all one you do not
  control.
- **Interfaces**: an API, event, file format or schema that other code or people build on.
- **Construction techniques**: a language, framework, build tool or way of working the project
  commits to.

A decision also counts when it cuts across many parts of the system, such as how errors are logged.
So does one the project has never made before, or one that carries high value or high risk.

A decision you can reverse in one small pull request, which nothing else depends on, needs no
record. Its commit message says why, as
[Conventional Commits](../distribution/Conventional-Commits.md) sets out. When you are unsure,
write the record. A decision without its reason gets argued again.

---

## 📝 Design Documents

### When A Change Needs One

Write a design document before the code when the right design is not clear, and a wrong choice
would cost more than the writing. It pays when:

- You are unsure of the design, and time spent deciding saves rework later.
- The design is contested, and the people it affects need to agree before work starts.
- The change is architecturally significant, or adds or changes an interface others build on, as
  [API Design & Versioning](API-Design-&-Versioning.md) sets out.
- It touches security, privacy or another concern that review should check before any code exists.
- The change is too large for one pull request, so its parts need a plan they share.

Skip it when the design has no real alternatives. A document that says only how you will build
something, with no trade-offs to weigh, is better written as the code itself. A prototype may come
first when it answers a question faster than writing does, since "I tried it out and it works" is
strong evidence. Link it from the design.

### What It Holds

Shape it to the problem, but cover these sections, in this order. Keep it as short as the problem
allows: one to three pages for a contained change, and about twenty at most for a large project.
Past that, split the problem.

| Section                  | What it holds                                                                                                                                | Needed                                     |
| :----------------------- | :------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------- |
| Context and scope        | The facts a reviewer needs: what exists, what is being built, and why. Links to the issue, and to earlier designs and records                | Always                                     |
| Goals and non-goals      | What the design must achieve, and what it could reasonably aim for but does not. A non-goal is never a goal negated, such as "never crashes" | Always                                     |
| Design                   | An overview, then the detail: a system context diagram, and the interfaces and data the design adds or changes                               | Always                                     |
| Alternatives considered  | Each other design that could meet the goals, its trade-offs, and why the chosen design meets the goals better                                | Always                                     |
| Cross-cutting concerns   | How the design affects security, privacy, accessibility, observability and reliability, and how it handles each                              | Always, even to say a concern is untouched |
| Rollout and rollback     | How the change reaches users or data, in steps where it can, and how you undo it                                                             | When it reaches users or stored data       |
| Risks and open questions | What could go wrong, and what limits the harm. What is still unknown, and how you will find out                                              | Always                                     |
| Decisions                | A link to each decision record the design settles                                                                                            | Once accepted                              |

Sketch an interface or a schema only as far as the design's trade-offs need it. Leave out code,
unless the design rests on an algorithm the project has not used before. Each cross-cutting concern
has its own standard: [Security & Secrets](../operations/Security-&-Secrets.md),
[Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md),
[Accessibility](Accessibility.md), [Observability](../operations/Observability.md) and
[Performance & Reliability](../operations/Performance-&-Reliability.md).

### Where It Lives

- **In `docs/technical/designs/`**, named for what it designs in Capitalized-Kebab, such as
  `docs/technical/designs/Order-Export.md`.
- **It is a `record`.** Its frontmatter carries `status` and `date` with the same values and
  meaning as a decision record's, set out below.

### Keeping It True

- **Until the design ships, keep it true.** When building it changes the plan, change the design in
  the same pull request.
- **Once it ships, it stays as written.** A later change is a decision record or a design of its
  own that links back, and the original gains a link forward to it.
- **A design replaced or retired** becomes `Superseded` or `Deprecated`, as a decision record does.

---

## 📒 Architecture Decision Records

### One Decision To A Record

- **Each record holds one decision.** A decision made in phases, such as a stopgap and then a
  lasting fix, takes a record for each phase.
- **Keep it to a page or two, with the decision first.** Detail belongs in a design document, which
  the record links, and the record still makes sense without it.
- **Write it for a developer who joins later**: full sentences, the active voice, and the decision
  stated as fact, "We use ...", never "we should".
- **Say how sure you are.** A decision made with low confidence says so, and what would change it.

### When To Write One

- **Write the record when you make the decision**, while the reasons are fresh. Propose it in a pull
  request of its own before you build on it, or add it to the pull request where you decide.
- **The pull request that carries a decision out links its record**, so the change and its reason
  can each be found from the other.
- **A design document's decisions** are recorded in its pull request, and accepted with it.
- **A past decision nobody wrote down** gets a record when you find it. Its Context section says
  when the decision was made, if you know.
- **Anyone may propose a record**, and whoever opens its pull request answers its review.

### Where Records Live

- **In `docs/adrs/`**, one file to a record, in the repository whose code it governs. A decision
  that governs more than one repository lives in the one that owns what they share, and the others
  link it.
- **Named `ADR-<number>-<Title>.md`**: the number in four digits, then the decision as
  [Document Styling's file naming](Document-Styling-&-Formatting.md#-file-naming--title-case) sets
  out, such as `ADR-0001-Record-Architecture-Decisions.md`.
- **Numbered in order from `0001`**, and never renumbered or reused. When two pull requests take the
  same number, the second to merge takes the next free one.
- **Titled with the decision**, not the question, short enough to read in a folder listing. Its
  Heading 1 is `📄 ADR-<number>:` and the title in capitals.
- **Indexed by the folder's listing.** The folder is the repository's decision log: the numbers keep
  the order, and the titles say what was decided. A list of the records with their status is kept
  only as a generated block, never by hand.

### Status & Date

Every record carries `type: record`, a `status` and a `date` in its frontmatter, as
[Document Styling's frontmatter](Document-Styling-&-Formatting.md#-frontmatter-metadata) fixes them.

| `status`     | Means                                                               | Set                                                       |
| :----------- | :------------------------------------------------------------------ | :-------------------------------------------------------- |
| `Proposed`   | Under review in an open pull request, and not yet in force          | When the pull request opens                               |
| `Accepted`   | Agreed, and in force                                                | As the last change before the pull request merges         |
| `Superseded` | Replaced by a later record that answers the same question           | In the pull request that merges its replacement           |
| `Deprecated` | No longer in force, with nothing in its place: the question is gone | In the pull request that retires what the record governed |

The `date` is the day the decision was accepted, as `YYYY-MM-DD`, or the day it was proposed while
its pull request is open. A later status leaves the date alone, so it keeps saying when the
decision was made.

### Changing A Decision

An accepted record never changes: a later record supersedes it. In one pull request:

1. **Write the record that replaces it**, with the next free number. Its Context section names the
   record it replaces, and what changed.
2. **Set the old record's `status` to `Superseded`**, and open its Decision section with a link to
   its replacement:

   ```markdown
   > [!IMPORTANT]
   > Superseded by [ADR-0012](ADR-0012-<Title>.md), which <what it decided instead>.
   ```

3. **Leave the old record where it is**, under its number, as the history of what governed the
   work, and for how long.

A record that changes part of an earlier decision supersedes all of it, and restates the part that
still holds. Each question then has one record in force. A decision retired with nothing in its
place becomes `Deprecated`. Its Decision section opens with the same alert, saying why and linking
the change that retired it. After a record is accepted, only its status, that alert, and fixes that
keep its meaning, such as a moved link, ever change.

### The Skeleton

Copy this into `docs/adrs/`, replace every placeholder, and fill in every section.

```markdown
<!--
title: '📄 ADR-<number>: <THE DECISION, IN CAPITALS>'
description: '<The decision and its main reason, in one or two sentences.> Read it before you change <what it governs>.'
type: record
status: 'Proposed'
date: '<YYYY-MM-DD>'
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📄 ADR-<number>: <THE DECISION, IN CAPITALS>

<a name="top"></a>

**<The decision, in one sentence.>**

_<The principle behind it, in fewer words.>_

</div>

---

## 📌 Decision

<What you decided, in full sentences: "We use ...". What it covers, and what it leaves out.>

Confidence: <high, medium or low>, because <what you know, and what would change your mind>.

---

## 💡 Context

<The problem and the forces at play, as facts: the requirements, the constraints, and the guiding
principle the decision serves or departs from. Link the issue, the design document, and any record
this one supersedes or builds on.>

---

## 🔀 Options Considered

### <The Chosen Option>

<What it is, in a sentence or two.>

- Good, because <a reason>.
- Bad, because <a cost>.

### <Another Option>

<What it is, in a sentence or two.>

- Good, because <a reason>.
- Bad, because <the cost that ruled it out>.

---

## 🧾 Consequences

- <What becomes easier, and what becomes harder.>
- <The work the decision starts, and the decisions it leads to.>

---

## ✅ Confirmation

<How you will know the decision is followed: a check, a test or a review question. What would
reopen it: a change in its context, a measure crossing a line, or a date.>

---

<div align="center">

**<A closing line that belongs to this decision alone.>**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
```

---

## 📐 Architecture Diagrams

### Which Diagrams To Draw

Draw a system at the levels of the C4 model, each zooming into one part of the level above. Draw
only the levels that add something:

- **System context**: the system as one box, with the people who use it and the systems it talks
  to. Draw one for every system.
- **Container**: the applications and data stores inside the system, and how they talk to each
  other. Draw one when the system has more than one.
- **Component**: the parts inside one container. Draw one only where a design or a reader needs it.
- **Code**: classes, functions and tables. Never draw one by hand: tools generate it on demand, and
  a hand-drawn one falls out of date as the code changes.

Where the order of calls matters, a design may add a diagram of the parts at run time, such as a
Mermaid sequence diagram.

### How To Draw Them

Draw each in Mermaid, as
[Document Styling's diagram rules](Document-Styling-&-Formatting.md#diagrams) set out. Each carries
`accTitle` and `accDescr` and a sentence before it, and no rule lives only in the diagram. Then
follow the C4 notation, so the diagram reads without a narrative:

- **One level to a diagram.** Its `accTitle` and the sentence before it give the level and the
  scope, such as "System context of the order service".
- **Every element named, with its type and a short description**: person, software system,
  container or component, and the technology of each container and component.
- **Every arrow one way, and labeled with what it does**, such as "Sends receipts through", never
  "Uses". An arrow between containers names its protocol, such as HTTPS.
- **Every abbreviation spelled out**, in the diagram or in the text beside it.
- **A flowchart, not Mermaid's C4 syntax**, which places shapes in the order its statements are
  written rather than laying them out.

This system context diagram shows a hypothetical order service. A customer orders through it, and
it relies on outside systems to charge cards and send receipts.

```mermaid
flowchart LR
    accTitle: System context of a hypothetical order service
    accDescr: A customer places and tracks orders in the order service on the web. The order service charges cards through an outside payment provider, and sends receipts through an outside email service.
    customer["Customer<br>[Person]<br>Buys from the shop"]
    service["Order service<br>[Software system]<br>Takes and tracks orders"]
    payments["Payment provider<br>[Outside software system]<br>Charges cards"]
    mail["Email service<br>[Outside software system]<br>Delivers email"]
    customer -->|Places and tracks orders on the web| service
    service -->|Charges cards through its API| payments
    service -->|Sends receipts through| mail
```

### Where Diagrams Live

- **A diagram of the system as built** lives in the document that describes the system. It changes
  in the pull request that changes what it shows.
- **A diagram in a design or a record** shows the design as proposed, and stays as it was, like the
  rest of the document.

---

## 🔍 Reviewing Designs & Decisions

A design document or a decision record is reviewed as a pull request, as
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out. A design
is reviewed in a pull request of its own, before the code that builds it.

1. **Open it as a draft**, and shape it with the people who know the problem best.
2. **Seek advice from everyone the decision affects**, and from someone who knows its area.
   Answer each piece of advice in the document, whether you take it or not.
3. **Mark it ready for review.** Reviewers read the whole document before they comment.
4. **Merge it once its review is done**, before the code that builds on it. Its last change sets
   `status` to `Accepted` and `date` to that day.

A proposal turned down is never merged. Close its pull request with the reason in a comment. Where
the question will come back, record the decision not to do it, with the proposal among its options.

### What A Reviewer Checks

Review the reasoning before the writing, and send back a document that fails any of these:

- **The problem earns its place**: it is significant, and stated as facts.
- **Every option is real**: each could work here, at least two are compared, and none a reader would
  expect is missing. An option made up to lose is no option.
- **The reasons hold**: the chosen option solves the problem, and each reason traces back to a goal
  or a force in the context.
- **The costs are written down**: the bad consequences beside the good, the long-term ones included.
- **There is evidence it works**: a prototype, a measurement, or experience someone vouches for.
- **The cross-cutting concerns are handled**, since review is where a missed one is caught.
- **It says how it will be checked**, and what would reopen the question.

### Records In Later Reviews

Accepted records bind later work, so read the ones that govern what you change before you change
it. A reviewer who finds a change that goes against an accepted record links the record. The change
then follows it, unless the pull request brings a record that supersedes it. Code that predates a
record is brought in line as it is touched, or through an issue of its own.

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): Write For The Next Reader, the
  principle this standard carries out.
- [Document Styling & Formatting](Document-Styling-&-Formatting.md): the frontmatter, file names and
  diagram rules every design and record follows.
- [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md): how a design or a
  record is reviewed and merged.
- [API Design & Versioning](API-Design-&-Versioning.md): the rules for an interface a design adds or
  changes.

The sources behind it:

- [Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions),
  by Michael Nygard: the record's form, numbering and superseding, and what makes a decision
  significant.
- [Architecture Decision Record](https://martinfowler.com/bliki/ArchitectureDecisionRecord.html),
  by Martin Fowler: one short record to a decision, its confidence, and where records live.
- [Scaling The Practice Of Architecture, Conversationally](https://martinfowler.com/articles/scaling-architecture-conversationally.html),
  by Andrew Harmel-Law: seeking advice from everyone a decision affects, and answering it.
- [Architectural Decision Records](https://adr.github.io/) and its [MADR](https://adr.github.io/madr/)
  template: the terms, and the sections of a record.
- Olaf Zimmermann's
  [Architectural Significance Criteria](https://ozimmer.ch/practices/2020/09/24/ASRTestECSADecisions.html),
  [Definition Of Done For Architectural Decisions](https://www.ozimmer.ch/practices/2020/05/22/ADDefinitionOfDone.html),
  [How To Create ADRs](https://www.ozimmer.ch/practices/2023/04/03/ADRCreation.html) and
  [How To Review ADRs](https://www.ozimmer.ch/practices/2023/04/05/ADRReview.html).
- [Maintain An Architecture Decision Record](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record),
  from Microsoft's Azure Well-Architected Framework: an append-only log of decisions.
- [Architectural Decision Record Process](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html),
  from AWS Prescriptive Guidance: proposing, reviewing and accepting a record, and using it in code
  review.
- [Design Docs At Google](https://www.industrialempathy.com/posts/design-docs-at-google/), by Malte
  Ubl: when to write a design document, what it holds, and how it is reviewed.
- [Companies Using RFCs Or Design Docs And Examples Of These](https://blog.pragmaticengineer.com/rfcs-and-design-docs/),
  by Gergely Orosz: design documents, which some teams call RFCs, with examples from many companies.
- [The C4 Model](https://c4model.com/), by Simon Brown: its
  [Diagrams](https://c4model.com/diagrams) and [Notation](https://c4model.com/diagrams/notation).
- Mermaid's [Flowchart Syntax](https://mermaid.js.org/syntax/flowchart.html),
  [C4 Diagrams](https://mermaid.js.org/syntax/c4.html) and
  [Accessibility Options](https://mermaid.js.org/config/accessibility.html).

---

<div align="center">

**Every decision keeps its reasons, even after it is replaced.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
