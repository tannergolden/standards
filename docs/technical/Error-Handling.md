<!--
title: '🚨 ERROR HANDLING'
description: 'How code on this account detects, reports and recovers from errors: input checks, passing errors on, messages, timeouts, retries, cleanup and exit codes. Read it before you write or review code that can fail.'
type: standard
keywords: [exceptions, input validation, retries, exponential backoff, timeouts, circuit breaker, idempotency, exit codes]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🚨 ERROR HANDLING

<a name="top"></a>

**How code on this account detects, reports and recovers from errors.**

_Every error reaches someone who can act on it._

</div>

---

## 💡 What It Covers

Every repository on this account handles errors as this standard sets out, in every language it
uses. A repository's own documents may set another rule for its own files, and theirs then wins.

It covers how code finds an error, passes it on, reports it and recovers from it. It carries out
the principle Never Hide A Failure in [Guiding Principles](../introduction/Guiding-Principles.md).
The standards under [See Also](#-see-also) own the topics around it: logging, HTTP API errors,
system-wide resilience, security, personal data, tests and incidents.

Plain statements bind, and
[How The Rules Are Worded](Document-Styling-&-Formatting.md#how-the-rules-are-worded) sets out
must, should and may.

---

## 🛑 Fail Fast

**Find an error where it starts, and stop the work it spoils.** Code that carries on past a
problem fails later, far from the cause, where the failure takes days to trace. Code that fails at
once, and visibly, points at the cause.

- **Validate input at every boundary**: a request, a command-line argument, a file, an environment
  variable, a queue message or a reply from another service. Data from your own services and your
  own database is input too.
- **Reject invalid input with an error that names the field and the rule it broke.** Never carry on
  with data that is only partly valid.
- **Parse input once, at the boundary, into a type that can hold only valid values.** Code inside
  then trusts what it receives, and never checks it again.
- **Check configuration when the program starts.** A missing or invalid setting stops the start,
  with an error that names the setting and where it was read. Never hide a missing value behind a
  default.
- **Keep in production every check the code relies on**, as ordinary code that raises an error.
  Never make it an assertion the runtime can remove, as Python drops `assert` under `-O`.

[Security & Secrets](../operations/Security-&-Secrets.md) sets out what each check looks for, and
why validation never replaces output encoding or a parameterized query.

---

## 🐛 Expected Failures & Bugs

Every error is one of two kinds, and code handles each one the way its language intends:

| Kind                 | What it is                                                             | Examples                                                            | What the code does                                                                 |
| :------------------- | :--------------------------------------------------------------------- | :------------------------------------------------------------------ | :--------------------------------------------------------------------------------- |
| **Expected failure** | A failure the operation's contract allows, which a caller can plan for | Invalid input, a missing file, a refused permission, a timeout      | Returns or raises it, as the contract documents, and lets the caller decide        |
| **Bug**              | A broken assumption: the program is in a state nobody planned for      | An index out of range, a null where none can be, a failed invariant | Ends the unit of work, reports it with its stack trace, and gets fixed in the code |

- **Never try to recover from a bug.** The state it leaves cannot be trusted, so carrying on turns
  one failure into stranger ones. End the request, the job or the process it spoiled, and let the
  [handler at the top](#one-handler-at-the-top) report it.
- **Return an expected failure to the caller, rather than ending the program.** The caller can
  retry, ask the user or give up, and a library that crashes takes that choice away from all of
  them.
- **Stop where carrying on could do harm**, such as after a broken invariant that guards money,
  access or stored data.
- **Where state can change between a check and the act, act and handle the failure.** Checking
  first races: a file or a record can change between the two.

### Errors Are Part Of The Contract

- **Document the errors a public function returns**, and when it panics or throws.
- **Define error types by what callers need to tell apart**, such as not found, conflict or
  unavailable, never by where the error was raised.
- **Test an error by its type or its code, never by its message**, which can be reworded in any
  release.
- **Never signal failure with an ordinary value**, such as -1, null or an empty string, which a
  caller can mistake for data. Return an error the caller has to look at.

### In Each Language

Each language on this account has its own way to do the same things:

| Language                   | Expected failure                               | Bug                                                                        | Add context, keep the cause                                  | Cleanup                         |
| :------------------------- | :--------------------------------------------- | :------------------------------------------------------------------------- | :----------------------------------------------------------- | :------------------------------ |
| **Go**                     | Return an `error` as the last result           | `panic`, never for an expected failure                                     | `fmt.Errorf("load config: %w", err)`                         | `defer`                         |
| **Rust**                   | Return a `Result`, and pass it up with `?`     | `panic!`, or `expect("<why it should hold>")` rather than `unwrap()`       | `map_err` into your own error, whose `source()` is the cause | `Drop`, as a value leaves scope |
| **Python**                 | Raise a subclass of `Exception`                | Let it propagate; use `assert` only as a debugging aid, as `-O` removes it | `raise ConfigError("load config") from err`, or `add_note()` | `with`, or `try` and `finally`  |
| **JavaScript, TypeScript** | Throw an `Error`, or reject a promise with one | Let it propagate, and never resume after `uncaughtException`               | `new Error("load config", { cause: err })`                   | `try` and `finally`             |

Code tells errors apart with `errors.Is` and `errors.AsType` in Go, a `match` in Rust, and an
`except` clause naming the class in Python. JavaScript uses `instanceof`, or Node's `error.code`.
A catch-all in Python names `Exception`, because a bare `except:` also catches
<kbd>Ctrl</kbd>+<kbd>C</kbd> and `sys.exit()`. In TypeScript, treat a caught value as `unknown`
until checked, because any value can be thrown.

---

## 🔁 Passing An Error On

### Never Swallow An Error

**Every error is handled or passed on, never dropped.** An empty `catch`, an `except` that passes,
an error assigned to `_` and a promise nobody awaits all lose the failure. The bug behind it then
shows up somewhere else, with no trail back.

- **Catch only what you can handle**, by its type. Catch everything only in the
  [handler at the top](#one-handler-at-the-top), which reports what got through.
- **Keep a `try` block to the lines that raise what it catches**, so it cannot catch a bug by
  accident.
- **Where ignoring an error is right, ignore that one error alone, and say why** in a comment above
  it. Ignoring "not found" when you delete a file is one example.
- **Wait for every task you start, and collect its errors**: await every promise, and wait for
  every thread, goroutine and async task. By default, Node.js ends the process on a promise
  rejection nobody handles.

### Add Context And Keep The Cause

**When you pass an error on, add what this layer was doing, and keep the original as its cause.**
The message then reads from the outermost operation down to the root cause:

```text
load settings: open settings.toml: no such file or directory
```

- **Add what the inner error lacks**: the operation, and the values that identify it, such as a
  record's ID. Never repeat what it already says, such as the path a file error carries.
- **Keep the original error inside yours**, with its type and stack trace, as the table above
  shows. Never replace it with one that drops them.
- **Expose an inner error only where callers may rely on it.** In Go, wrapping with `%w` makes the
  inner error part of your API. Where it is an implementation detail, such as your database
  driver's error, format it with `%v`.
- **In Go and Rust, an error message is lowercase with no closing full stop**, because it is
  printed after other context.

### Handle It Once, Where Someone Can Act

**Handle each error once, in the layer that can decide what happens next**: retry, take another
path, ask the user, or fail the request. The layers below add context and pass it on.

- **Log an error where it is handled, never in every layer it passes through.** A layer that logs
  an error and returns it fills the log with copies of one failure, most without the context the
  top adds.
- **[Observability](../operations/Observability.md) sets how the entry is written**: its fields,
  its level and where it goes.

### One Handler At The Top

**Every program, request handler, job and worker has one handler at its top, for whatever got
through.** It logs the error with its stack trace and a reference, such as the request's ID. It
shows the user a plain message with that reference, and ends that unit of work.

- **After an uncaught error, carry on only where the runtime isolates the failed work**, as Go's
  HTTP server does for one request. Otherwise clean up and exit.
- **A batch of independent items carries on past a failed item**, records the failure, and reports
  the whole run as failed at the end.

---

## 💬 Error Messages

Every error has two readers. The user needs to know what to do next, and the operator needs enough
to find the cause without reproducing it.

### What The User Sees

- **Say what went wrong and how to fix it**, in the user's words: "This postal code has seven
  digits; enter five or nine."
- **Keep what the user entered**, so they correct it rather than start again.
- **Stay neutral**: say what to do, never what the user did wrong, and make no jokes.
- **Show nothing internal**: no stack trace, exception name, query, file path, host name or
  version. These help an attacker more than they help the user.
- **For a failure the user cannot fix, say whether trying again later can help**, and give the
  reference that support can look up.
- **Where telling two failures apart helps an attacker, show one message for both**, such as for an
  unknown account and a wrong password.
- **A form shows its errors as [Accessibility](Accessibility.md) sets out.**

### What The Operator Logs

- **Log enough to find the cause**: what was attempted, the identifiers involved, the whole chain of
  causes and, for a bug, the stack trace.
- **Carry the reference the user saw**, so support can find the entry.
- **Give each kind of error a stable code**, kept when its message is reworded, and document the
  codes callers may rely on.

### What Neither Holds

**No error message or log entry holds a secret or personal data.**
[Security & Secrets](../operations/Security-&-Secrets.md) sets out what counts as a secret, and
[Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md) what counts as personal data.

- **Check what an error carries before it leaves the code that built it.** Errors often echo
  input, and a rejected value, a header or a URL can hold a secret or personal data.
- **Remove or mask such a value where the error is built**, rather than counting on a later step
  to catch it.

### Errors From An HTTP API

An HTTP API reports every error in one documented format, RFC 9457 problem details, as
[API Design & Versioning](API-Design-&-Versioning.md) sets out.

---

## 🌐 Calls Across A Network

A call to another process can fail, hang, or succeed without telling you. These rules hold for
every such call, to a service, a database, a cache or a queue, whatever library makes it.

### A Timeout On Every Call

- **Give every call a timeout to connect and a timeout for the whole request.** Many clients wait
  forever by default: Go's `http.Get` has no timeout, and gRPC sets no deadline.
- **Set the timeout from the dependency's measured latency.** To time out one call in a thousand,
  use its 99.9th percentile, with room for network distance. Too long a timeout holds threads and
  connections while the dependency is down, and too short a one fails calls that would succeed.
- **Give each request one deadline, and pass what is left of it to every call it makes.** Go
  carries it in a `context.Context`, and JavaScript in an `AbortSignal`. No layer then works for a
  caller that has given up.
- **Check the time left before costly work**, and stop once the deadline has passed.

### Retry Only What Can Succeed

A **transient failure** passes on its own, such as a dropped connection or a busy server, so a
retry often succeeds. Retrying any other failure adds load, and fails again.

- **Retry only a transient failure**: a timeout, a dropped connection, or a `408`, `429`, `500`,
  `502`, `503` or `504` response. An error the dependency marks as retryable counts too. Never
  retry a failed validation, a refused permission or a missing resource.
- **Wait between attempts with capped exponential backoff and full jitter.** Each wait is a random
  time between zero and a delay that doubles with each attempt, up to a cap. Without jitter,
  clients that failed together retry together.
- **Wait at least as long as a `Retry-After` header asks.**
- **Cap the attempts, such as at three in all, and keep them inside the caller's deadline.** Never
  retry forever.
- **Retry in one layer only.** Retries multiply across layers: three layers that each make four
  attempts send 64 to the bottom.
- **Keep a retry budget for the whole client**, such as retries capped at a tenth of requests.
  Retries then cannot bury a failing dependency.
- **Never retry an error that says the dependency is overloaded and asks for no retry.** Pass it
  up.
- **Log each failed attempt below error level, and only the final failure as an error.** Count
  retries too: a rising retry rate is often the first sign of a failing dependency.
- **Move a queued message that fails its last attempt to a dead-letter queue**, where it waits for
  a person rather than being lost.

### Make Retries Safe

**An operation is idempotent when doing it twice has the same effect as doing it once.** A timeout
or a dropped connection does not mean the work failed: the server may have done it and lost only
the reply.

- **Make every operation a retry can repeat idempotent.** In HTTP, reads, `PUT` and `DELETE` are
  idempotent by definition, and `POST` is not.
- **Make a create or a payment idempotent with a key the caller sends.** The server stores the key
  with the result in the same transaction, answers a repeat with that result, and rejects a repeat
  whose parameters differ.
- **Never retry a non-idempotent call automatically**, unless you can tell that the first attempt
  was never applied.
- **A consumer of a queue handles a message that arrives twice.**

> [!CAUTION]
> A retry repeats the whole operation. Without idempotency, a retried payment can charge a card
> twice.

### Circuit Breakers

**Put a circuit breaker around a dependency whose failures can last**, so calls to it fail at once
instead of waiting on it:

| State         | Calls                                                          | Changes when                                                  |
| :------------ | :------------------------------------------------------------- | :------------------------------------------------------------ |
| **Closed**    | Go through, and the breaker counts failures over a time window | Failures pass a threshold, and it opens                       |
| **Open**      | Fail at once, without reaching the dependency                  | A cooling-off period ends, and it goes half-open              |
| **Half-open** | A few trial calls go through                                   | Enough succeed and it closes, or one fails and it opens again |

- **Report every change of state**, so an open breaker gets noticed.
- **Keep one breaker for each independent dependency**, such as each shard or region, so one
  failure does not block the parts that work.
- **Stop retrying while the breaker is open.**
- **Test the open state like any other path.** A breaker adds a mode the system rarely enters, and
  a path that rarely runs is the one that breaks.
- **Never put a breaker around local work**, such as a lookup in memory, where it only adds cost.

### Degrade Gracefully

**Where a feature can work without a failed dependency, serve less and say so.** Hide the panel
that needs it, or serve cached data marked as such. Where it cannot, fail with a clear error, never
a wrong answer.

- **Never fall back to a path that loads the system already struggling**, such as reading straight
  from a database when its cache fails.
- **Make the main path more reliable before you add a fallback.** A fallback that runs only in an
  outage is rarely tested, and often fails when it is needed.
- **Run any fallback you keep regularly, in production**, so you know it works.
- **Alert when a service enters a degraded mode**, so it does not stay there unseen.

Load shedding, capacity and reliability targets belong to
[Performance & Reliability](../operations/Performance-&-Reliability.md).

---

## 🧹 Cleanup That Always Runs

**Release what you acquire on every path out, the error paths included**: files, locks,
connections, transactions and temporary files. Use your language's construct from
[In Each Language](#in-each-language), or `trap` in a shell script.

- **Leave no half-done change behind.** Put related writes in one transaction, or undo the steps
  already taken. Write a file under a temporary name in the same directory, then rename it over
  the target. A reader sees the old file or its replacement, never part of either.
- **Never let cleanup hide the error in flight.** A `return`, `break` or `continue` inside `finally`
  discards it, and so does an error raised from cleanup. Where cleanup fails too, report both.
- **Check the error from closing a file you wrote**: a failed write can surface only there.
- **End a process by returning from `main`, after cleanup has run.** Go's `os.Exit` and `log.Fatal`
  skip deferred functions, and Rust's `std::process::exit` skips destructors. In Node.js, set
  `process.exitCode`, because `process.exit()` can cut off output still being written.
- **Give cleanup a time limit, and expect to start where cleanup never ran.** A process can be
  killed at any point, so the next run finds and clears what the last one left.

---

## 💻 Command-Line Tools

- **Write results to standard output, and every error, warning and progress message to standard
  error**, so a pipe carries only data.
- **Exit 0 on success and non-zero on failure.** Use 1 for a failure and 2 for wrong usage, such
  as an unknown flag, as Unix programs generally do. Document any other code a caller may test.
- **Keep your own exit codes below 126.** Shells report 126 and 127 for a command that cannot run,
  and codes above 128 for one a signal ended.
- **When some items fail, finish the rest and still exit non-zero**, reporting each failure as it
  happens.
- **Report an expected error in one line**: what failed, then what to do, such as
  `cannot write report.csv: permission denied; make the folder writable`.
- **Show a stack trace only for a bug**, with where to report it. Put further detail behind a
  verbose flag or in a file.
- **Exit promptly on <kbd>Ctrl</kbd>+<kbd>C</kbd>**, and say so before any cleanup starts.
- **A script that runs a tool tests for success, exit status 0**, never for one failure code,
  unless the tool documents that code.

### Shell Scripts

A shell carries on past a failed command unless told to stop. Start every bash script with these
lines, and replace `<cleanup>` with the commands that undo what the script sets up:

```bash
#!/usr/bin/env bash
set -euo pipefail
trap '<cleanup>' EXIT
```

- **`-e` stops the script at a failed command, and `-u` at the use of an unset variable.**
  `-o pipefail` makes a pipeline fail when any command in it fails, not only its last.
- **Never count on `-e` inside a condition**, where it ignores a failure. A condition is the test
  of an `if`, `while` or `until`, a command after `!`, or one before `&&` or `||`.
- **`trap '<cleanup>' EXIT` runs the cleanup when the script exits**, a stop by `-e` included.
- **A script for `/bin/sh` starts with `set -eu`**, and adds `-o pipefail` only where that shell
  supports it.

---

## ✅ Checking Error Handling

- **Let the tools find ignored errors.** Turn on the checks your compiler and linters offer for an
  ignored error, an empty handler and a catch-all, so `make lint` fails on them. Rust already
  warns on an unused `Result`.
- **Test every failure path you handle**, driven by a stub that fails, times out or returns bad
  data, as [Testing Strategy](../distribution/Testing-Strategy.md) sets out. Retries, an open
  breaker and a fallback are failure paths too.

In review, ask of every change that can fail:

- Is each error handled or passed on, once, with its cause?
- Does each call across a network have a timeout, and is each retried operation idempotent?
- Could any message or log entry show a secret, personal data or an internal detail?
- Does cleanup run on every path out?

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): Never Hide A Failure, the principle
  this standard carries out.
- [Observability](../operations/Observability.md): how errors are logged, traced and alerted on.
- [API Design & Versioning](API-Design-&-Versioning.md): the error format of an HTTP API.
- [Performance & Reliability](../operations/Performance-&-Reliability.md): resilience across a
  whole system, such as load shedding and capacity.
- [Security & Secrets](../operations/Security-&-Secrets.md): the secrets no error may carry.
- [Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md): the personal data no error
  may carry.
- [Testing Strategy](../distribution/Testing-Strategy.md): how failure paths are tested.
- [Incident Response & Postmortems](../operations/Incident-Response-&-Postmortems.md): what happens
  when a failure reaches users.
- [Glossary](../references/Glossary.md): the terms this standard uses.

The sources behind it:

- Amazon Builders' Library:
  [Timeouts, Retries And Backoff With Jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/),
  [Avoiding Fallback In Distributed Systems](https://aws.amazon.com/builders-library/avoiding-fallback-in-distributed-systems/)
  and
  [Making Retries Safe With Idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-apis/).
- [Exponential Backoff And Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/),
  from the AWS Architecture Blog, and the AWS SDKs'
  [Retry Behavior](https://docs.aws.amazon.com/sdkref/latest/guide/feature-retry-behavior.html):
  full jitter, and a retry budget kept as a token bucket.
- Google's Site Reliability Engineering book:
  [Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/) and
  [Handling Overload](https://sre.google/sre-book/handling-overload/); and gRPC's
  [Deadlines](https://grpc.io/docs/guides/deadlines/).
- Microsoft's cloud design patterns: [Retry](https://learn.microsoft.com/en-us/azure/architecture/patterns/retry),
  [Circuit Breaker](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)
  and [Transient Fault Handling](https://learn.microsoft.com/en-us/azure/architecture/best-practices/transient-faults).
- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html): idempotent methods, `Retry-After` and
  `503`; [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html): `429`; and
  [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html): problem details.
- Go: [Working With Errors](https://go.dev/blog/go1.13-errors), the
  [`errors` package](https://pkg.go.dev/errors), [Effective Go](https://go.dev/doc/effective_go),
  [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments) and Google's
  [Go Style Best Practices](https://google.github.io/styleguide/go/best-practices).
- Rust: [Error Handling](https://doc.rust-lang.org/book/ch09-00-error-handling.html), chapter 9 of
  the Rust book, and [`std::error::Error`](https://doc.rust-lang.org/std/error/trait.Error.html).
- Python: [Errors And Exceptions](https://docs.python.org/3/tutorial/errors.html),
  [Built-in Exceptions](https://docs.python.org/3/library/exceptions.html),
  [PEP 8](https://peps.python.org/pep-0008/) and [PEP 20](https://peps.python.org/pep-0020/).
- JavaScript: MDN's [`Error` `cause`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Error/cause)
  and [`try...catch`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/try...catch),
  and the Node.js [Errors](https://nodejs.org/api/errors.html) and
  [Process](https://nodejs.org/api/process.html) documentation.
- OWASP's [Error Handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html),
  [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html),
  [Input Validation](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
  and [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
  cheat sheets, and MITRE's
  [CWE-209](https://cwe.mitre.org/data/definitions/209.html) and
  [CWE-390](https://cwe.mitre.org/data/definitions/390.html).
- [Command Line Interface Guidelines](https://clig.dev/) and POSIX.1-2024's
  [Shell Command Language](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html)
  and [Utility Description Defaults](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap01.html).
- [Fail Fast](https://martinfowler.com/ieeeSoftware/failFast.pdf), by Jim Shore, and
  [Parse, Don't Validate](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/),
  by Alexis King.
- Google's [Writing Helpful Error Messages](https://developers.google.com/tech-writing/error-messages)
  and Nielsen Norman Group's
  [Error-Message Guidelines](https://www.nngroup.com/articles/error-message-guidelines/).
- [Don't Just Check Errors, Handle Them Gracefully](https://dave.cheney.net/2016/04/27/dont-just-check-errors-handle-them-gracefully),
  by Dave Cheney: handle each error once.

---

<div align="center">

**Fail early, keep the cause, and handle it once.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
