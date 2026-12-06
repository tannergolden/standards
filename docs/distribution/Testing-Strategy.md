<!--
title: '🧪 TESTING STRATEGY'
description: 'What every repository on this account tests, at which size, and how its tests stay fast, reliable and meaningful. Read it before you write, change or review a test, and when one fails.'
type: standard
keywords: [unit test, integration test, end-to-end test, flaky test, mock, code coverage, mutation testing, property-based testing]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🧪 TESTING STRATEGY

<a name="top"></a>

**What to test, at which size, and how tests stay fast, reliable and meaningful.**

_A test is worth what its failures mean._

</div>

---

## 💡 What It Covers

Every repository on this account tests its code as this standard sets out, whoever or whatever
writes the tests. A repository's own documents may set another rule for its own tests, and theirs
then wins. [Never Weaken A Test](#-never-weaken-a-test) is the exception: it holds in every
repository.

Tests let you change code without fear. When they pass, the change works as tested; when one
fails, it points at a real defect, close to the change that caused it. Every rule below serves
three aims:

- **Fast**: the test command answers in minutes, so it runs before every push.
- **Reliable**: a failure means a real defect, and a pass can be trusted.
- **Meaningful**: each test checks a behavior someone relies on, and fails only when that behavior
  breaks.

This standard owns what to test, at which size, and how tests keep those aims. Other standards own
the rest:

- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): where each size of
  test runs in the pipeline, and which checks a merge needs.
- [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md): how review reads a change's
  tests.
- [API Design & Versioning](../technical/API-Design-&-Versioning.md): contract tests between a
  service and the code that calls it.
- [Accessibility](../technical/Accessibility.md): automated accessibility checks.
- [Performance & Reliability](../operations/Performance-&-Reliability.md): load and performance
  tests.
- [Security & Secrets](../operations/Security-&-Secrets.md): security tests and scanners.

---

## 🚀 Running The Tests

The repository's test command runs the tests, the same way on your machine and in continuous
integration (CI). The README lists it, and the `test` job in the repository's workflow runs that
same command, so a person, an agent and the pipeline all run one command, as
[Environment & Technologies](../introduction/Environment-&-Technologies.md#-the-commands-every-repository-lists)
sets out. When your run and the `test` job disagree, the `test` job's result stands. In a Node.js
repository, for example:

```bash
npm test
```

- **While you work, run the narrowest test that covers your change**, and the test command before
  you push.
- **The test command should answer within ten minutes**, on your machine and in CI. A slower suite
  runs less often and catches less, so when it slows, make the slowest tests smaller or run tests
  in parallel.
- **A run that finds no tests fails**, so a broken setup can never pass by checking nothing.

---

## 🚫 Never Weaken A Test

> [!IMPORTANT]
> Never weaken a test to make a change pass. When a test fails, learn why, and fix the code, or the
> test if it is wrong.

Weakening is any edit that lets a test pass without the behavior it checks:

- Skipping it, deleting it, or excluding it from the run, except a flaky test quarantined as
  [Flaky Tests](#-flaky-tests) sets out.
- Loosening an assertion, or widening a tolerance or a timeout until the failure hides.
- Changing its inputs to avoid the failure, or special-casing them in the code.
- Marking it as expected to fail, or adding an automatic retry.
- Recording a snapshot again without reading what changed.

A test still changes when it should:

- **A test changes when its behavior changes on purpose**, and the pull request says so; a
  refactoring or bug fix leaves tests as they are.
- **A test a refactoring breaks checks how the code works, not what it does.** Rewrite it to check
  the behavior via the public interface.
- **A test is deleted only with the behavior it checks, or when another test checks the same
  thing**, and the pull request says which.
- **A wrong test is fixed in a commit of its own**, with the reason in its body. Review then sees
  the fix apart from the change it blocked.

The rule binds AI agents as it binds people;
[Artificial Intelligence](../introduction/Artificial-Intelligence.md) covers how agents work on
this account.

---

## 🧱 Test Sizes

A test's size is what it may use while it runs. Size predicts a test's speed and reliability
better than names such as "unit" or "integration", which mean different things to different
people.

| Size       | What it may use                                                | Usually called            | What it is for                                              |
| :--------- | :------------------------------------------------------------- | :------------------------ | :---------------------------------------------------------- |
| **Small**  | One process, with no network, disk, database or sleep          | Unit test                 | Logic: each rule, edge case and error path                  |
| **Medium** | One machine: other processes, files, and services on localhost | Integration test          | Where code meets what it talks to: queries, formats, wiring |
| **Large**  | Anything, including other machines and a deployed environment  | End-to-end or system test | The journeys that matter most, and configuration            |

- **Write the smallest test that can catch the bug.** Most tests are small, fewer are medium and a
  few are large, so the suite stays fast and each failure points at the code that caused it.
- **Avoid the ice-cream cone**, many large tests over few small ones, **and the hourglass**, many
  small and large tests with few medium ones between. Both are slow, and their failures are hard
  to trace.
- **A large test covers one journey that matters, or one important kind of failure.** It skips the
  cases smaller tests already check. When it fails, it leaves evidence: logs, screenshots and the
  state it saw.
- **Argue less about the ratio than about each test**: whether it is fast, reliable, and fails only
  for useful reasons.

---

## 🎯 What To Test

- **Every behavior you want to keep has a test.** If it matters what the code does, bad input and
  failure included, a test checks it.
- **A change and its tests land in the same pull request**, written by whoever writes the change.
- **Every bug fix lands with a test that fails without the fix.** Write the test first, at the
  smallest size that reproduces the bug, and watch it fail for the bug's reason; then fix the
  code. The test names the bug it guards, so whoever sees it fail knows what came back.
- **Test through the public interface, as callers use the code.** A private function is tested
  through the code that calls it; one that needs tests of its own belongs in a unit of its own.
- **Test behaviors, not functions.** One function often holds several behaviors, and each gets its
  own test.
- **Leave trivial code untested.** An accessor with no logic gains nothing from a test.
- **What exploring finds becomes a test.** A person exploring finds what no one thought to check,
  and each problem gets a test.

---

## 📖 Writing Clear Tests

Tests have no tests of their own: the person reading them is their check. A clear test shows at a
glance what it checks, and why it failed.

- **One behavior to a test, named for it**: the action and the expected outcome, such as "rejects a
  withdrawal from an empty account". A name that needs "and" holds two tests.
- **Arrange, act, assert**: set up, do one thing, then check the result.
- **Everything needed to read the test is in the test.** Repeat a value rather than hide it in
  shared setup. Keep loops and conditionals out: a test with logic needs a test of its own.
- **Check results, not calls.** Assert on what the code returns or changes, not on which functions
  it called on the way.
- **A failure message says what was expected, what happened, and with which input.**
- **Watch every test fail once.** A test you have never seen fail may be unable to. Write it before
  the code (test-driven development), or break the code to see it fail.
- **A test that restates the code checks nothing.** A copy of the code's structure breaks on every
  change and catches no bug.
- **A recorded snapshot is a test.** It is committed and reviewed like code, and recorded again only
  after you read the difference and agree with it. CI never records one, since a first recording
  always passes.
- **Test code meets the same standard as the code it tests**: reviewed, linted and kept clean.

---

## 🎭 Test Doubles

A test double stands in for a real dependency in a test, as a stunt double stands in for an actor.
Prefer them in this order:

| Choice                  | What it is                                                    | Use it                                                                         |
| :---------------------- | :------------------------------------------------------------ | :----------------------------------------------------------------------------- |
| **Real implementation** | The code production runs                                      | Whenever it is fast and deterministic                                          |
| **Fake**                | A working, lightweight version, such as an in-memory database | When the real one is slow or reaches the network                               |
| **Stub**                | Canned answers to calls                                       | To put the code in a state, such as a rare error                               |
| **Mock**                | A double that checks which calls it received                  | Only when the call is the behavior, such as a cache that calls its source once |

- **Double only what a test cannot run for real**: a remote service, the clock, randomness, or
  anything slow or nondeterministic.
- **A fake is tested against the real thing**: the same tests run against both, so the fake cannot
  drift. Contract tests between services belong to
  [API Design & Versioning](../technical/API-Design-&-Versioning.md).
- **When a third-party API has no fake, wrap it in an interface of your own**, and fake that.
- **Never double what the test checks.** An access rule, for example, is tested against the engine
  that enforces it, run locally.
- **Many mocks in one test are a warning**: the test likely restates the code instead of checking a
  result.

---

## 🔁 Repeatable Tests

A repeatable test gives the same result every time it runs on the same code. When a test is not
repeatable, the cause is most often asynchronous waiting, concurrency, or a dependence on the order
tests run in.

- **Hermetic**: a test brings everything it needs, and reaches nothing its size does not allow.
- **Independent**: each test builds the state it needs from scratch, so it passes alone, with
  others, in any order and in parallel.
- **Run in a random order, with the seed reported**, so order dependence shows and can be replayed,
  as with Go's `go test -shuffle=on`.
- **Time comes from a clock the test controls.** Code reads the time through something a test can
  set and freeze. No test depends on the date, time zone or locale it runs in.
- **Random values come from a seed the test sets or reports**, so any failure can be replayed.
- **Wait for the condition, never for a fixed time.** Poll for the state, or take a callback, with a
  timeout; a fixed sleep is slow and flaky.
- **A medium test runs its real dependencies on the same machine**, such as a database in a
  container, never a shared or cloud instance.

---

## 💾 Test Data

- **Each test creates the data it needs**, through the code's own interfaces where it can, and uses
  no data another test made.
- **A test spells out only the values its behavior depends on.** Helpers that build data with
  defaults fill in the rest.
- **Prefer builders to large data files**: when a schema changes, one builder changes instead of
  every file.
- **A large test makes its own data and removes it when it finishes.**
- **Never personal data from production.** Tests use made-up data, or data anonymized as
  [Test Data](../operations/Privacy-&-Data-Handling.md#test-data) in Privacy & Data Handling sets
  out.
- **Never a production credential.** A test's credential reaches only test systems, and is stored as
  [Security & Secrets](../operations/Security-&-Secrets.md) sets out.

---

## 🧯 Flaky Tests

A flaky test both passes and fails on the same code. It is a bug, in the test or in the code it
tests, and it has an owner. Ignore it, and you ignore what it found: a race that fails a test can
fail for users too.

This flowchart shows where a failing test can end up; the steps after it say how to get there.

```mermaid
flowchart LR
    accTitle: Handling a test that may be flaky
    accDescr: A test fails. If it is not flaky, fix the defect it found. If it is flaky but never fails on the base branch, fix your change. If it is also flaky on the base branch, open an issue with an owner and quarantine the test. If it is fixed within a week, it returns to the required run; if not, a reliable test of the same behavior replaces it.
    fail[A test fails] --> flaky{Flaky?}
    flaky -->|No| defect[Fix the defect]
    flaky -->|Yes| base{Flaky on the<br>base branch?}
    base -->|No| change[Fix your change]
    base -->|Yes| issue[Open an issue<br>with an owner]
    issue --> quarantine[Quarantine it]
    quarantine --> week{Fixed within<br>a week?}
    week -->|Yes| back[Return it to<br>the required run]
    week -->|No| replace[Replace it with<br>a reliable test]
```

When a test fails and you suspect it is flaky:

1. **Read the failure.** It is real until shown otherwise, and a re-run is a diagnosis, never a
   fix.
2. **Show it is flaky** by running the test many times on the same commit. Run it in a loop for
   chance and races, alone and in shuffled order for shared state, and with the clock moved for
   time.
3. **Run it on the base branch too.** If it never fails there, your change made it flaky: fix your
   change.
4. **Open an issue** with the failure output, commit and failure rate, owned by default by whoever
   last changed the test or its code.
5. **Quarantine it at once**: move it out of the required run into one that still reports it, and
   link the issue beside the test. Healthy tests then keep their meaning, and work can merge.
6. **Its owner fixes the cause within a week**, in the test or in the code, at the test's full
   strength ([Never Weaken A Test](#-never-weaken-a-test)). When the change that brought the
   flakiness is known and cannot be fixed promptly, revert it.
7. **Prove the fix** by running the test many times in a row without a failure, then return it to
   the required run and close the issue.

Whatever the cause:

- **Quarantine moves a test out of the required run, never out of sight**: flaky tests find real
  bugs.
- **A test still flaky after its week is replaced** by a reliable test of the same behavior, then
  deleted.
- **Run every added or changed test many times before it merges.** Most flaky tests are flaky from
  the day they are written.

---

## 📏 Coverage & Mutation Testing

Coverage shows which lines your tests run, not whether a test checks what they do: a test with no
assertions can cover everything.

- **Read coverage per change, in review.** Look at the lines the change adds that no test runs, and
  judge whether each gap is a risk.
- **Coverage is never a target.** No percentage is required, and no test exists to raise one:
  targets become ceilings, and invite empty tests.
- **Low coverage warns; high coverage proves little**: code a test runs is only as tested as its
  assertions.
- **Mutation testing may show whether the tests check**, run on the changed lines or on critical
  code. It makes small changes to the code, such as turning `>=` into `>`, and runs the tests
  again. A change no test notices shows a missing assertion or test.
- **Read its findings in review rather than chasing a score**, and skip changes that cannot matter,
  such as to a log message.

---

## 🎲 Property-Based Testing & Fuzzing

An example-based test checks the inputs you thought of. A property-based test states a rule that
holds for every input. A tool, such as Hypothesis for Python, then generates inputs to break it,
edge cases included.

- **Where a rule holds for every input, a property-based test should check it.** Two such rules:
  printing a value and parsing it back returns the same value, and a sort returns every element it
  was given, in order.
- **The tool shrinks a failure to a small input**, which becomes a fixed example that runs every
  time, as the bug's regression test.
- **Generated tests replay.** Each reports its seed or its failing input, so no failure in a test
  run is lost.
- **A long generated run happens outside the test command**, and what it finds joins the fixed
  examples.
- **Fuzzing runs code on generated inputs to find crashes**, and suits code that reads untrusted
  input ([Security & Secrets](../operations/Security-&-Secrets.md)).

---

## ✅ When A Change Is Tested

A change is tested when:

- Each behavior it adds or changes has a test at the smallest size that can catch it.
- A bug fix carries a test that failed without the fix.
- Each added or changed test has failed once for the right reason, then passed many runs in a row.
- The test command passes on your machine, and the `test` job passes in CI.
- No test was weakened, and each changed test matches a behavior change the pull request states.
- Each line it adds that no test runs has been read, and is left untested on purpose.

---

## 🔗 See Also

- [Standards Index](../README.md): every standard on this account.
- [Continuous Integration & Delivery](Continuous-Integration-&-Delivery.md): where the tests run in
  the pipeline.
- [Pull Requests & Code Reviews](Pull-Requests-&-Code-Reviews.md): how a change and its tests are
  reviewed.
- [Environment & Technologies](../introduction/Environment-&-Technologies.md): the commands every
  repository lists, the test command among them.
- [Glossary](../references/Glossary.md): the terms these documents use.

---

<div align="center">

**Trust the green, and chase every red.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
