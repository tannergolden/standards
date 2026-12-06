<!--
title: '🔏 PRIVACY & DATA HANDLING'
description: 'How every repository on this account collects, uses, protects, keeps, shares and deletes data, personal data above all. Read it before you design or change anything that touches personal data, and the moment any of it leaks.'
type: standard
keywords: [personal data, pii, gdpr, data retention, data classification, anonymization, dpia, data breach]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔏 PRIVACY & DATA HANDLING

<a name="top"></a>

**How every repository on this account collects, uses, protects, keeps and deletes data.**

_Behind every record is a person who trusted you with it._

</div>

---

## 💡 What It Covers

Every repository on this account follows this standard, and so does everyone who works in one. It
covers how data is known, collected, used, protected, kept, shared and deleted, and personal data
above all. It states engineering practice, not legal advice: where a law that applies to your work
asks for more, do what the law asks.

**Personal data** is any information about a person who can be identified from it, directly or by
combining it with other information. Names, email addresses, account IDs, IP addresses, cookie IDs,
locations, photos and voice recordings are all personal data. So is anything linked to them. Here
it means data about the people your software serves or handles: users, customers, visitors, staff
and anyone in a data set. Your own name and no-reply address in a commit follow
[Conventional Commits](../distribution/Conventional-Commits.md).

These aims shape every rule below:

- **Know what you hold.** Every kind of personal data has an inventory entry with its class,
  purpose, home and lifetime.
- **Hold as little as each purpose needs, for no longer than it needs it.**
- **Protect what you hold**, and let people see, correct, take and delete what is theirs.
- **Be ready for a breach**, able to say within hours what was exposed and whose it was.

This standard carries out the principle Secure And Private By Default, from
[Guiding Principles](../introduction/Guiding-Principles.md).

---

## 🔍 Know Your Data

You cannot protect, minimize or delete data you cannot find.

### The Data Inventory

Every repository whose code collects, stores, sends or deletes personal data keeps a data inventory
in `docs/operations/Data-Inventory.md` (type `reference`). It has a row for each kind of personal
data it holds, and a table of the third parties that receive any, as
[Third Parties](#-third-parties) sets out. A change that adds, moves, shares or stops using personal
data updates the inventory in the same pull request.

Each row records:

| Field         | What it records                                                  | Example                                          |
| :------------ | :--------------------------------------------------------------- | :----------------------------------------------- |
| **Data**      | The kind of data, as specific as a field                         | Email address                                    |
| **Class**     | Its class, from [Classifying Data](#classifying-data)            | Confidential                                     |
| **People**    | Whose data it is                                                 | Account holders                                  |
| **Purpose**   | Why it is held, and its legal basis where a law asks for one     | Signing in, and sending receipts                 |
| **Source**    | Where it comes from                                              | The person, when they sign up                    |
| **Stored in** | Every place it lives, logs and backups included, and the country | The accounts database and its backups, in the EU |
| **Access**    | Who and what can read it                                         | The account service, and support staff           |
| **Kept for**  | How long, and what deletes it                                    | Until the account closes, by the nightly purge   |

- **Draw how it flows** wherever it passes between systems or to a third party. One data flow
  diagram can serve both the inventory and the threat model that
  [Security & Secrets](Security-&-Secrets.md) asks for.
- **You should mark personal fields in the code**, where each one is defined, with a schema
  annotation or a type that wraps the value. Tools can then find each one to export or delete it,
  and keep it out of logs.

### Classifying Data

Every piece of data takes the class that matches the harm its disclosure could do. The classes
above Public follow the impact levels of NIST's FIPS 199: limited, serious and severe.

| Class            | Harm if disclosed | Holds                                                                                                                                                                                                                                                                                           | Handling                                                                                                                                                                                                      |
| :--------------- | :---------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Public**       | None              | Published pages, documentation and open source code                                                                                                                                                                                                                                             | Anyone may read it, and only its owners may change it                                                                                                                                                         |
| **Internal**     | Limited           | Designs, plans and metrics that hold no personal data                                                                                                                                                                                                                                           | Open to the people and tools working on the project                                                                                                                                                           |
| **Confidential** | Serious           | All personal data that is not Restricted, pseudonymized data included                                                                                                                                                                                                                           | Protected as [Protecting Personal Data](#-protecting-personal-data) sets out                                                                                                                                  |
| **Restricted**   | Severe            | Health, genetic and biometric data; racial or ethnic origin, political opinions, religious or philosophical beliefs, union membership, sex life and sexual orientation; criminal records; children's data; government ID numbers; bank and card numbers; precise location; credentials and keys | As Confidential, plus kept apart under keys of its own and open only to named people. Its personal data is assessed before use, as [Assessing High-Risk Processing](#assessing-high-risk-processing) sets out |

- **Personal data is Confidential at the least**, even what a person chose to make public: it is
  still about them, and they can withdraw it.
- **A data set takes the class of its most sensitive field, and combining can raise it**: many
  records together, fields that identify someone only when joined, or a list whose very purpose is
  sensitive.
- **Every copy keeps the class.** A backup, an export, a cache or a copy in a spreadsheet is
  protected like the original.

---

## 🎯 Collect, Use & Keep Only What You Need

### Collect Only What A Purpose Needs

- **Name the purpose before you collect.** Each kind of personal data serves a purpose stated before
  the code that collects it is written. "It might be useful later" is not a purpose.
- **Collect the least that does the job**: nothing, if the purpose allows. Otherwise collect
  counts, aggregates or coarse values, such as a year of birth rather than a date, or a city rather
  than a precise location.
- **Offer set choices rather than free text** where you can. They are more accurate, and gather
  nothing you did not ask for.
- **Keep what is optional optional.** A feature that needs more data, like location, asks when the
  person turns it on, and uses it only there.
- **Separate who from what.** Where a step needs to tell people apart but not know who they are,
  give it a random identifier, and keep the key that links the two in a separate store under its own
  access control.
- **An API returns only the fields a caller needs, and never carries personal data in a URL**, as
  [API Design & Versioning](../technical/API-Design-&-Versioning.md) sets out.

### Use It Only For Its Purpose

- **Another use is another purpose.** Before data serves a purpose it was not collected for, weigh
  how the two connect, what people would expect, how sensitive the data is and what could follow.
  If they fit, update the inventory and the privacy notice first. If not, the data is not used for
  it unless the person agrees.
- **Copying data is a use too.** Production data copied into a test, a demo or a spreadsheet serves
  a purpose it was never collected for.

### Keep It Only As Long As Its Purpose Lasts

A record of personal data moves through these states, from the day it is collected to the day it
is gone:

```mermaid
stateDiagram-v2
    accTitle: The life of a record of personal data
    accDescr: A record is collected for a named purpose and is then in use. A dispute over it puts it on hold, restricted, until the hold is lifted and it returns to use. When its retention period ends, or the person asks, it is deleted or anonymized. A record kept only for a legal duty is archived, and deleted when the duty ends.
    direction LR
    state "In use" as InUse
    [*] --> InUse: Collected
    InUse --> Restricted: Disputed
    Restricted --> InUse: Hold lifted
    InUse --> Archived: Legal duty only
    Archived --> Deleted: Duty ends
    InUse --> Deleted: Period ends or asked
    InUse --> Anonymized: Period ends
    Deleted --> [*]
    Anonymized --> [*]
```

- **Every kind of personal data has a retention period**, set by its purpose and recorded in the
  inventory with the reason for its length.
- **Deletion runs by itself.** A scheduled job deletes or anonymizes data whose period has ended,
  and records each run as proof.
- **Expiry and deletion requests share one code path**, so both reach the same places.
- **Deletion reaches every copy**: replicas, caches, search indexes, files, exports, logs, backups
  and third parties.
- **Logs and backups keep data only as long as their own purpose needs**, each with a retention
  period in the inventory.
- **Data in a backup stays beyond use until the backup expires** on its fixed schedule. It is never
  read for another purpose, and a restored backup re-applies every deletion made since it was taken
  before anything reads it.
- **Data kept only for a legal duty is archived**, readable only by those who answer for that duty,
  and deleted when it ends.
- **Test that deletion works**: deleted data cannot be found or recovered, and anonymized data
  cannot be traced back to anyone.

---

## 🧱 Privacy By Design & By Default

### Designing For Privacy

- **Decide how a design treats personal data before you build it**: which data, why, where it
  flows, who sees it, how long it stays and how it is deleted. The design document answers these,
  as [Design & Architecture Decisions](../technical/Design-&-Architecture-Decisions.md) sets out.
- **Choosing a service, a library or a vendor is design too**, and answers the same questions.
- **Prefer designs that need less data**: on-device processing, storing aggregates, and keeping
  identifiers apart from what they describe.
- **Systems already running meet this standard too.** Review each one against it, and close the
  gaps you find, the greatest risk first.

### Private By Default

- **The default is the most private setting**: optional data uncollected, sharing and tracking off,
  and the shortest retention.
- **Nothing a person adds is shown to everyone until they choose to show it.**

### Notice & Consent

- **Tell people what you collect, why, how long you keep it and who else receives it**, in plain
  words, before you collect it. The privacy notice matches the inventory, and a change to what the
  code does with personal data updates the notice before the change ships.
- **Where a purpose rests on consent, ask for it for that purpose alone**, with nothing ticked in
  advance. Record who agreed, when, and to which notice. Withdrawing takes no more effort than
  agreeing, and stops that use everywhere.

### Assessing High-Risk Processing

Before you build processing likely to put people at high risk, assess its impact on them. These
signs point to high risk:

- Scoring or profiling people
- Automated decisions with legal or similarly significant effects on them
- Monitoring or tracking people systematically, by place or by behavior
- Restricted data
- Data about many people
- Matching or combining data sets
- Data about children, or about others less able to protect themselves
- Innovative technology, AI included
- Processing that can stop someone using a service or exercising a right

Two of these together make an assessment due, and so does one that could seriously harm people.
When unsure, assess.

The assessment covers at least:

- What the processing does, and why.
- Why it needs this data, and why less would not do.
- The risks to the people whose data it is: how likely each one is, and how severe.
- The measures that reduce each risk.

Write it into the design document before the code, and review it whenever the processing or its
risks change. If it leaves a high risk you cannot reduce, the processing does not go ahead.

---

## 🔐 Protecting Personal Data

[Security & Secrets](Security-&-Secrets.md) sets how systems, secrets and access are secured.
Personal data adds these rules:

- **Encrypt it in transit** on every connection, inside your own network as much as outside it.
- **Encrypt it at rest** in every store, backup and export, with its keys kept apart from the data.
- **Grant access by least privilege**: each person and service reaches only the records and fields
  its task needs, for as long as it lasts.
- **Record every time someone who runs or supports a system reads or changes personal data in
  it**: who, which records, when and why. Keep that record tamper-evident, readable by few,
  reviewed, and deleted on its schedule.
- **Test these measures regularly**, and restore from a backup to prove you can.

---

## 🚫 Where Personal Data Never Goes

**Personal data never goes into a repository, a log, an error message, analytics, a test fixture or
an AI prompt**, apart from the log identifiers below. Each of these is copied, kept and read far
from the systems built to protect it, by people with no need to see it.

- **A repository**: Git keeps every commit, and every clone and fork keeps its own copy. Its
  issues, pull requests, wikis and attachments count too. Treat personal data that lands there as a
  breach, as [When Personal Data Is Breached](#-when-personal-data-is-breached) sets out. Remove it
  from history: on a long-lived branch the owner does that, as
  [Branch Protection](Branch-Protection.md) sets out. Then ask GitHub Support to help remove the
  copies GitHub still holds, since a rewrite reaches no copy already made.
- **A log, a trace or a metric**: it records what happened, never the data it happened to, such as a
  name, a contact detail, a message or a payment detail. Only an identifier that ties an event to a
  person may appear: an account ID, or the source address of a security event. These are still
  personal data, so every log holding one has restricted access, a retention period, and deletion
  that reaches it. [Observability](Observability.md) sets how logs, traces and metrics are written.
- **An error message**: it names the problem, never the data, such as the address that failed or
  the contents of a record. An error report sent to a tracking service is a log sent to a third
  party, so scrub it before it leaves.
- **Analytics**: it counts what people do, never who does it. It holds no account ID, contact
  detail, IP address or identifier that follows a person between visits, and is never joined with
  data that does. A session recording never captures what people type.
- **A test fixture, seed data or a demo**: these use synthetic data, as [Test Data](#test-data)
  sets out.
- **An AI prompt**, whether you write it or an agent builds it while you work: what goes in can be
  kept where you cannot delete it. A product feature that sends a person's data to a model is
  processing like any other, with an inventory entry, an agreement with the model's provider, and
  an assessment where one is due.
  [Artificial Intelligence](../introduction/Artificial-Intelligence.md) sets what an AI tool may
  read.

### Test Data

Tests, development and demos use synthetic data, made up for the purpose. Personal data from
production stays in production, apart from every development and test environment.
[Testing Strategy](../distribution/Testing-Strategy.md) sets how each test builds its data.

Make synthetic data plainly fake, so no one takes it for a real person's. Use names such as
`FIRSTNAME1 LASTNAME2`, and the values reserved for examples, which belong to no one:

| Kind                             | Reserved values                                                                       | Reserved by |
| :------------------------------- | :------------------------------------------------------------------------------------ | :---------- |
| Domain names and email addresses | `example.com`, `example.net` and `example.org`, and names under `.example` or `.test` | RFC 2606    |
| IPv4 addresses                   | `192.0.2.0/24`, `198.51.100.0/24` and `203.0.113.0/24`                                | RFC 5737    |
| IPv6 addresses                   | `2001:db8::/32`                                                                       | RFC 3849    |

Where a test needs data that behaves like real data, it may use properly anonymized data, never
pseudonymized data:

- **Properly anonymized** means no one can identify a person from it, alone or with other data, by
  any means reasonably likely to be used. Anonymize inside production, then test it as a motivated
  intruder would: try to single out a record, or link it to another source.
- **Removing names and IDs is never enough.** Dates, places and rare values identify people in
  combination. Some data, such as biometrics, cannot readily be anonymized, and stays personal data.

> [!CAUTION]
> Pseudonymized data is still personal data. Replacing names with codes, or hashing or encrypting
> them, leaves a way back to the person through the key or the data around them.

---

## 🙋 People's Rights Over Their Data

Build every system so people can see, correct, take and delete their data, and stop a use of it.
Plan for this in the first design: each right needs every store of personal data, logs and third
parties included, to be searchable by the person's identifier.

| Right           | What the person can do                                                                               | What you build                                                                                                                         |
| :-------------- | :--------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------- |
| **Access**      | See all the data you hold about them, with why, where it came from, who receives it and for how long | A page that shows it all, and a download where it is large                                                                             |
| **Correction**  | Fix what is wrong, and complete what is missing                                                      | Editing in their account, passed on to every copy and third party                                                                      |
| **Deletion**    | Have their data deleted                                                                              | Account deletion that reaches every store, backup and third party, as [retention](#keep-it-only-as-long-as-its-purpose-lasts) sets out |
| **Export**      | Take the data they gave you, to keep or to move elsewhere                                            | A download in a structured, machine-readable format, such as JSON or CSV                                                               |
| **Objection**   | Stop one use of their data, such as marketing, and keep the rest                                     | A switch for that use, which every process honors                                                                                      |
| **Restriction** | Freeze their data while a dispute is settled                                                         | A hold that keeps the data but stops every other use until it is lifted                                                                |

- **Build these into the product where you can**, so a request needs no manual work and leaves no
  extra copies.
- **Check who is asking** before you act, through their sign-in where they have one, and ask for no
  more than you need to be sure.
- **Answer without undue delay, and within a month.**
- **Record each request and what you did**, without copying the data it concerned.
- **Pass each correction, deletion and restriction on** to every third party that received the
  data.
- **A copy or an export never harms others**: leave out other people's data that the person could
  not already see.

---

## 🤝 Third Parties

A third party processes personal data for you whenever your systems send it some: a host, an email
or payment provider, an error tracker, a support desk or an AI model provider. Before any personal
data reaches one:

1. **List it in the data inventory**: what it receives and why, where it stores and processes the
   data (the country included), the sub-processors it uses, where its agreement is, and how a
   deletion reaches it.
2. **Have a written agreement in force** that binds it to:
   - process the data only on your documented instructions;
   - keep the data confidential, and secure it;
   - use a sub-processor only with your approval, under the same terms;
   - help you answer people's requests, and meet your duties for security, breaches and impact
     assessments;
   - tell you of a breach without undue delay;
   - delete or return the data when the service ends; and
   - show you that it complies, audits included.
3. **Send it only what its task needs**, pseudonymized where the task allows.

- **A vendor's standard data processing agreement may serve**, when it covers every term above.
- **A library or SDK that sends data to its vendor makes that vendor a third party.** Find out what
  each one sends, and to whom, before you add it.
  [Dependency Management](Dependency-Management.md) sets how a dependency is chosen.
- **Review a third party when its terms or sub-processors change.** When you stop using it, end its
  access and have it delete its copy.

---

## 🧯 When Personal Data Is Breached

A personal data breach is a security failure that destroys, loses or alters personal data, or
discloses it or lets someone reach it without the right to. It is a security incident, handled as
[Incident Response & Postmortems](Incident-Response-&-Postmortems.md) sets out, with the notice
duties below.

### Who Is Told, And When

| Who is told                                                                          | Condition                                           | By when                                                                                                   |
| :----------------------------------------------------------------------------------- | :-------------------------------------------------- | :-------------------------------------------------------------------------------------------------------- |
| **The regulator** that oversees your processing, such as a data protection authority | Unless the breach is unlikely to put anyone at risk | Without undue delay, and within 72 hours of becoming aware. A later notice gives the reason for the delay |
| **The people affected**                                                              | If the breach is likely to put them at high risk    | Without undue delay, in plain words                                                                       |
| **The organization you process the data for**, if you do                             | Always                                              | Without undue delay                                                                                       |

- **The clock starts on awareness**: reasonable certainty that personal data was compromised. Record
  that moment in the timeline.
- **The owner decides who is told**, from the facts engineering supplies, and the communications
  lead sends each notice.
- **A notice can go out in parts as facts arrive**, and never waits for all of them.
- **Encrypted data whose key stayed safe may need no notice at all**, only the record: one more
  reason to keep keys apart from the data.

### What Engineering Supplies

1. **Raise it at once.** Declare an incident once personal data may have been exposed, and start a
   short investigation to confirm it.
2. **Scope it within hours**: which data and which classes, whose data, about how many people and
   records, from when to when, and whether it was encrypted with its key safe. The inventory, the
   access records and the logs exist to answer these.
3. **Say what it may mean and what was done**: its likely effects, measures taken, and how those
   affected can protect themselves.
4. **Record every breach, notified or not**, in its postmortem: facts, effects and remedy, by
   category and count, never by person.
5. **Hold every third party to the same.** Its agreement makes it tell you of a breach without
   undue delay.

---

## ✅ Checking A Change

A reviewer of a change that touches personal data checks that:

- every kind of personal data it adds or moves is in the inventory, with its class, purpose and
  retention;
- it collects only what each purpose needs, and its defaults are the most private;
- deletion reaches every place it stores data, backups and third parties included;
- nothing that [Where Personal Data Never Goes](#-where-personal-data-never-goes) keeps out reaches
  a log, an error message, analytics, a fixture, a prompt or the diff;
- a high-risk change carries an impact assessment in its design document;
- every third party it adds has an inventory entry and an agreement; and
- the privacy notice still matches what the code does.

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): Secure And Private By Default, the
  principle this standard carries out.
- [Security & Secrets](Security-&-Secrets.md): how systems, secrets and access are secured, and
  threat models.
- [Observability](Observability.md): how logs, traces and metrics are written.
- [Incident Response & Postmortems](Incident-Response-&-Postmortems.md): how a breach is handled as
  an incident, and its postmortem.
- [Testing Strategy](../distribution/Testing-Strategy.md): how each test builds the data it needs.
- [Artificial Intelligence](../introduction/Artificial-Intelligence.md): what an AI tool may read.
- [API Design & Versioning](../technical/API-Design-&-Versioning.md): how an API is shaped.
- [Design & Architecture Decisions](../technical/Design-&-Architecture-Decisions.md): the design
  document that answers for personal data before code exists.
- [Branch Protection](Branch-Protection.md): rewriting history to remove what must not stay.
- [Dependency Management](Dependency-Management.md): how a dependency is chosen.
- [Glossary](../references/Glossary.md): the terms these documents use.

---

<div align="center">

**Know it, need it, guard it, then let it go.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
