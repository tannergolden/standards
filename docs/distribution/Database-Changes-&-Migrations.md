<!--
title: '💽 DATABASE CHANGES & MIGRATIONS'
description: 'How every repository on this account changes the schema and data of a data store, from writing a migration to running it in each environment. Read it before you change a schema, move data, or review a change that does.'
type: standard
keywords: [schema migration, data migration, expand and contract, parallel change, backfill, database refactoring, ddl, zero downtime]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 💽 DATABASE CHANGES & MIGRATIONS

<a name="top"></a>

**How every repository on this account changes a schema and the data inside it.**

_Change data in steps the running release can always read._

</div>

---

## 💡 What It Covers

Every repository on this account that owns a data store follows this standard: a database, or any
other store whose shape its code relies on. A repository's own documents may set another rule for
its own files, and theirs then wins.

A **migration** is a file in the repository that changes a data store in one step. A **schema
migration** changes its structure: tables, columns, indexes, constraints, views. A **data
migration** changes what it holds, such as a backfill that copies values into a column. A
**destructive change** is one the running code cannot survive, such as a drop, a rename or a
tighter constraint.

DORA's research finds database changes a common source of risk and delay in deploys. Every rule
below serves three aims:

- **Every change is recorded**: the repository and the store itself both say which migrations ran.
- **Nothing stops for a change**: each step works with the release that runs and the one that comes
  next, so deploys need no downtime.
- **Every change has a way back**, chosen before it ships.

This standard owns how a migration is written, run, tested and undone. Other standards own the rest:

- [Releases & Versioning](Releases-&-Versioning.md): when to roll back a release, and that a data
  change ships in steps.
- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): the pipeline, the
  environments and feature flags.
- [Testing Strategy](Testing-Strategy.md): test sizes, and how each test builds its data.
- [Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md): personal data, the data
  inventory, and which data may be used to test.
- [Performance & Reliability](../operations/Performance-&-Reliability.md): backups, restore tests
  and recovery objectives.
- [Design & Architecture Decisions](../technical/Design-&-Architecture-Decisions.md): the design
  document and record a significant data model change needs.

---

## 🔢 Versioned Migrations

**Every change to a schema, and to data the code relies on, is a migration in the repository.** It
merges by pull request beside the code that needs it, and nothing changes a shared store any other
way: no schema editor, and no SQL typed into a console.

- **One migration tool to each data store** applies the migrations in order, and records in a table
  inside the store which ones ran. Any store can then say which version it is at.
- **A unique identifier sets each migration's order.** Let the tool's generator pick one, such as a
  timestamp, so branches rarely collide.
- **Two migrations that claim the same place fail the check**, as many tools refuse a duplicate
  version or a forked history.
- **Each migration makes one small change**, which is quicker to review, time and undo, and is named
  for it: `add_verified_at_to_users`.
- **Read the SQL each migration runs.** A generator may write a rename as a drop and an add, which
  loses the column's data.
- **Never edit a migration once it has run anywhere but your own machine.** Write another migration
  that makes the correction. Many tools keep a checksum of each migration they ran, and stop when
  one changed.
- **A repeatable migration is the exception**: one that recreates a view or a stored procedure
  whole, which the tool reruns whenever its file changes. It must be safe to run any number of
  times.
- **Squash old migrations only with the tool's own method**, once every database has run the
  migrations the squashed one replaces.

---

## 🪜 Changes In Steps

**Never make a change that breaks the running release.** During a deploy, and after a rollback, the
previous release runs against the schema as it is. Break each destructive change into steps that
each keep it working: the Parallel Change pattern, also called expand and contract. Renaming a
column, for example, takes three steps over several releases:

1. **Expand.** Add the replacement column beside the old one, optional or with a default, so the
   running release never notices it. The release that ships it writes both columns and reads the
   old.
2. **Migrate.** Once that release runs everywhere, backfill the old values into the replacement, as
   [Data Migrations](#-data-migrations) sets out, and check that none is left. Only then does a
   release read the replacement, still writing both, so the release before it keeps working.
3. **Contract.** Once no release you might roll back to reads the old column, a release stops
   writing it. A later release drops it.

The timeline below shows that rename as five releases, each of which can roll back to the one
before:

```mermaid
timeline
    accTitle: Renaming a column in five releases
    accDescr: Expand comes first. Release 1 adds the replacement column, and its code writes both columns and reads the old one. Migrate follows. Release 2 backfills the replacement in batches and checks it, and release 3 reads the replacement while still writing both. Contract comes last. Release 4 stops writing the old column, and release 5 drops it.
    section Expand
        Release 1 : Add the replacement column : Write both, read the old
    section Migrate
        Release 2 : Backfill in batches, then check
        Release 3 : Read the replacement, write both
    section Contract
        Release 4 : Stop writing the old column
        Release 5 : Drop the old column
```

- **A destructive step never ships with the code that stops needing it**: the release before may
  still run, or return by a rollback.
- **Never rename or retype a column or table that running code reads.** Add its
  replacement, copy, then drop the old one, as above.
- **Tighten a constraint in steps too**: fix the rows that break it, make the code obey it, then add
  it.
- **Each step reaches `Release` in its own release**, since everything on `Development` is promoted
  together, as [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md#-promotion) sets
  out. A feature flag may hold the switch to the replacement within a release.

---

## 🚧 Keeping Live Tables Open

**A migration on a table in use must not lock it for longer than its users can wait.** Many schema
changes take a lock that blocks every write, or even every read, until they finish. Some rewrite the
whole table and its indexes while they hold it.

- **Know what each statement locks and rewrites** before it runs on a table in use: your database's
  documentation says.
- **Choose the form that keeps the table open.** In PostgreSQL, for example, build an index
  `CONCURRENTLY`, and add a constraint `NOT VALID`, then validate it in a migration of its own.
- **Avoid a rewrite**: rather than change a column's type, add a column of the type you want, and
  backfill it.
- **Set a short lock timeout, and retry.** A statement waiting for a lock holds its place in the
  queue, and the queries behind it wait too. PostgreSQL sets no lock timeout by default.
- **Each migration finishes within a few minutes** on data of production's size; longer work runs as
  a [background job](#-data-migrations).
- **Each migration runs in one transaction where the database allows it**, so a failure leaves
  nothing half done. A statement that cannot run in one, such as a concurrent index build, gets a
  migration of its own.

---

## 🚚 Data Migrations

- **Keep data changes apart from schema changes**, each in a migration of its own, since they fail,
  take time and undo differently.
- **Make every data migration safe to run again**: select only rows not yet done, so a stopped run
  picks up where it left off.
- **Work in batches**, each committed on its own, so each lock stays short and a failure loses one
  batch.
- **A backfill too long for a deploy runs as a background job** the pipeline ships and starts, and
  the next step waits for it to finish.
- **Use the schema as it stood when the migration was written.** A migration that imports the
  application's own models fails later, when the models change and an empty database replays it.
- **Fix bad data with a migration too**, never with SQL run by hand, so the fix is reviewed,
  recorded and repeatable.
- **Reference data the code needs ships as a migration**, such as a list of countries. Sample data
  for development and tests lives apart, never runs in production, and is synthetic, as
  [Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md#test-data) sets out.
- **A migration that adds or moves personal data** updates the
  [data inventory](../operations/Privacy-&-Data-Handling.md#the-data-inventory) in the same pull
  request.

---

## 🚀 Running Migrations

**Only the pipeline runs a migration against a shared environment.** The deploy job runs it from the
release's own artifact, with that environment's configuration, through the same steps in `Preview`
and in `Release`. Nobody runs one from a laptop or a console, as
[Deploy Only From The Pipeline](Continuous-Integration-&-Delivery.md#deploy-only-from-the-pipeline)
asks for every deploy.

- **Migrate once for each deploy, as its own step, before the code that needs it starts.** Never
  migrate as each instance starts up, where instances race to apply the same change.
- **A failed migration stops the deploy**: the code that needs it never starts, and the previous
  release keeps running.
- **`Preview` runs every migration before `Release` does**, through the same steps, so the deploy
  there rehearses the one to production.
- **A hotfix skips `Preview`**, so a migration in one is rehearsed against a production-like copy
  before it merges.
- **The tool must apply a migration ordered before one it already ran.** A hotfix's migration
  reaches `Release` first, older ones follow from `Development`, and some tools skip those by
  default.
- **Migrations run with a credential of their own** that may change the schema. The application's
  credential only reads and writes data, as
  [Security & Secrets](../operations/Security-&-Secrets.md) asks of every credential.
- **A change made by hand during an incident** to stop harm is recorded, then made permanent as a
  migration, as
  [Mitigate First](../operations/Incident-Response-&-Postmortems.md#mitigate-first) sets out.
- **Every person and every CI run gets a database of their own**, built by the same migrations;
  the commands the repository's README lists bring yours up.

---

## ✅ Testing Migrations

- **The repository's test command builds its database from empty by running every migration**, so
  one that fails on an empty database fails the `test` check.
- **The check fails when the code's model and the migrations disagree**, where the tool can tell.
- **Test each data migration on old-shaped data**, including the rows that break it: nulls,
  duplicates and rows a constraint rejects.
- **Rehearse on data of production's size and shape** before a migration reaches `Release`: time it,
  and watch what it locks. Use synthetic data at that volume, or data anonymized as
  [Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md#test-data) allows, never a raw
  copy of production.
- **A reviewer reads the migration as closely as the code**: the SQL it runs, the step it belongs
  to, what it locks and its way back.
  [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md) sets how a change is reviewed.

---

## 🧯 The Way Back

**Roll back the code, never the schema.** Because each step works with the release before it, a
rollback deploys the previous release again, as
[Releases & Versioning](Releases-&-Versioning.md#-rolling-back) sets out, and the schema stays.
Correct a bad migration with another one that goes forward.

- **Each migration states its way back**, in its own file: a down step that restores the schema
  without loss, or a mark that it cannot be undone, so the tool refuses to run it backwards.
- **A down step restores the schema, never the data.** Rows a migration deleted or overwrote come
  back only from a backup.
- **Before a step that destroys data, confirm the store can be restored to the moment before it**:
  a recent backup that restores, or point-in-time recovery, as
  [Performance & Reliability](../operations/Performance-&-Reliability.md) sets out.
- **Run a risky migration as a planned incident**, with its roles and its timeline, as
  [Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md) sets out.

---

## 🧩 Shared Schemas

**A schema that other code reads is a contract.** Each change to it can break code its owner cannot
see or deploy, so prefer one owner for each data store. Other services then reach its data through
the owner's API, never its tables.

Where others do read the tables directly, such as another service, a report or an analytics feed:

- **Change the schema as you would a published API**, keeping every reader's queries working, as
  [API Design & Versioning](../technical/API-Design-&-Versioning.md) sets out.
- **Give the contract step a transition period** long enough for every reader to move; a view with
  the old name can bridge it.
- **Tell every reader before a destructive step**, with the date it lands.
- **Record the decision**, since a schema others build on is an interface, as
  [Design & Architecture Decisions](../technical/Design-&-Architecture-Decisions.md) sets out.

---

## 🔗 See Also

- [Standards Index](../README.md): every standard on this account.
- [Releases & Versioning](Releases-&-Versioning.md): rolling back a release, and data changes in
  steps.
- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): the pipeline and the
  environments every migration runs through.
- [Branching Strategy & Workflow](Branching-Strategy-&-Workflow.md): how a change is promoted, and
  hotfixes.
- [Testing Strategy](Testing-Strategy.md): test sizes, and test data.
- [Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md): the data inventory, and data
  allowed in tests.
- [Performance & Reliability](../operations/Performance-&-Reliability.md): backups and restore
  tests.
- [Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md): running a
  risky change, and responding when one fails.
- [API Design & Versioning](../technical/API-Design-&-Versioning.md): which changes break callers.

---

<div align="center">

**Every schema change ships forward, in steps, with its way back.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
