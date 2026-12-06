<!--
title: '🔭 OBSERVABILITY'
description: 'How software on this account reports what it is doing: the logs, metrics and traces it emits, and the alerts, dashboards and health checks built on them. Read it before you instrument code, add an alert or build a dashboard.'
type: standard
keywords: [monitoring, telemetry, opentelemetry, logging, metrics, tracing, alerting, health checks]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔭 OBSERVABILITY

<a name="top"></a>

**The signals running software emits, and the alerts and dashboards built on them.**

_Record enough to explain any failure, and page only for what users feel._

</div>

---

## 💡 What It Covers

Every repository on this account whose software runs follows this standard: a service, a worker, a
scheduled job, or a library used inside one. A repository's own documents may set another rule for
its own files, and theirs then wins.

**Observability is how well you can tell what a system is doing, and why, from the outside.** It
comes from code that emits enough signals to explain any failure without adding more. This standard
sets those signals, and the alerts, dashboards and health checks built on them.

- [Performance & Reliability](Performance-&-Reliability.md) sets each service's objectives and error
  budget, and this standard alerts on them.
- [Incident Response & Postmortems](Incident-Response-&-Postmortems.md) takes over once an alert
  finds an incident.
- [Error Handling](../technical/Error-Handling.md) decides where an error is handled, and this
  standard sets how it is recorded.

---

## 📡 Signals & OpenTelemetry

Running software reports on itself through three signals, and each answers its own question:

| Signal      | Records                                                             | Use it to                                      |
| :---------- | :------------------------------------------------------------------ | :--------------------------------------------- |
| **Metrics** | Numbers aggregated over time, such as request counts and durations  | Alert, and see trends and how big a problem is |
| **Traces**  | One request's path through every service it touches, as timed spans | Find where a request failed or spent its time  |
| **Logs**    | Timestamped records of single events, with their details            | Learn what happened in one event, and why      |

- **Instrument with OpenTelemetry**, the vendor-neutral standard for all three. Code calls its API,
  and the app sets up a software development kit (SDK) to do the work. The OpenTelemetry Protocol
  (OTLP) carries the data, so code names no backend.
- **Check a signal's status before you build on it.** The OpenTelemetry specification marks the
  traces, metrics and logs APIs stable, but each language's SDK has its own status. Take no
  long-term dependency on a signal, API or convention marked Development: it can change or be
  removed. Treat other signals, such as profiles, as optional until your language's SDK marks them
  stable.
- **Start with instrumentation libraries** for your frameworks and clients: they record each
  request, query and message at the edges of your code. Then instrument your own code for the work
  your users care about.
- **Name everything by the semantic conventions**, OpenTelemetry's shared names for operations and
  attributes, such as `http.response.status_code`. Alerts and dashboards depend on them, so build
  those on stable conventions only.
- **Describe the service on every signal** with resource attributes, which say what emitted it:
  `service.name`, `service.version` and `deployment.environment.name`. Set them once at startup,
  such as through `OTEL_SERVICE_NAME` and `OTEL_RESOURCE_ATTRIBUTES`. The version ties any change in
  a signal to the release that caused it.
- **Connect the signals.** Every log record written inside a span carries that span's trace and
  span IDs. Record exemplars too, sample measurements that link a metric to the traces behind it,
  where your SDK and backend support them.
- **Export to an OpenTelemetry Collector running beside the service**: it receives the data, then
  batches, retries, encrypts and filters it before it leaves. Sending straight to a backend is
  enough in development or at small scale.
- **Telemetry never harms the work it observes**: when export fails or a buffer fills, drop data
  rather than block, crash or fill the disk.
- **Test your instrumentation** with your SDK's in-memory exporter, asserting on the spans, metrics
  and logs your code emits. OpenTelemetry's API never throws, so only a test shows a mistake in your
  instrumentation.

---

## 🪵 Logs

**A log record describes one event, in fields a program can query.**

- **Write structured logs**, with a stable schema: every field keeps one name, type and meaning
  everywhere. JSON alone is not enough.
- **Log through your language's usual logging library**, with an OpenTelemetry log bridge that
  forwards each record and its trace context.
- **Log to standard output or through OpenTelemetry, never to files of your own.** The platform or
  Collector stores and routes them.

Every record carries these fields:

- **Time**: when the event happened, from a synchronized clock, in UTC. In text, write it as RFC
  3339, such as `2026-12-06T15:04:05.123Z`.
- **Level**: one of the levels below.
- **Message**: a fixed text that says what happened, such as `payment declined`. Values that vary
  go in attributes, never into the text.
- **Trace context**: the `trace_id` and `span_id` of the span it was written in, if any, so a log
  line leads to its trace.
- **Attributes**: the event's details, named by the semantic conventions where one fits.
- **Resource**: the service's name, version and environment, as set above.

Use OpenTelemetry's levels, with the meaning its logs data model gives each:

| Level   | Means                                                        | Use it for                                                       |
| :------ | :----------------------------------------------------------- | :--------------------------------------------------------------- |
| `TRACE` | A fine-grained debugging event                               | Step-by-step detail while you debug                              |
| `DEBUG` | A debugging event                                            | Detail for diagnosing a problem                                  |
| `INFO`  | An event happened                                            | Milestones, such as a start, a stop or a finished job            |
| `WARN`  | Not an error, but more important than an informational event | A problem the code recovered from, such as an attempt it retried |
| `ERROR` | Something went wrong                                         | A failure the code could not recover from                        |
| `FATAL` | A fatal error, such as a crash                               | A failure the process cannot survive, logged as it stops         |

- **Keep `TRACE` and `DEBUG` off in production** unless you are investigating, and make the level a
  setting you change without a release.
- **Log an error once, with its context, where it is handled**, as
  [Error Handling](../technical/Error-Handling.md) sets out.
- **Log the security events the OWASP Logging Cheat Sheet lists**, such as successful and failed
  sign-ins, so attacks leave a trail.
- **Count in a metric whatever an alert needs**, rather than search logs for it: logs arrive later
  than metrics.

---

## 📈 Metrics

**Measure every service by the four golden signals.** If you can measure only four things about a
system users rely on, measure these:

| Signal         | Measures                                                                           | Record it as                                                          |
| :------------- | :--------------------------------------------------------------------------------- | :-------------------------------------------------------------------- |
| **Latency**    | How long requests take, with failed ones measured apart from successful ones       | A histogram of durations, in seconds                                  |
| **Traffic**    | How much demand the service is handling                                            | Requests per second, or the unit that fits, such as messages          |
| **Errors**     | How many requests fail: with an error, with a wrong answer, or too slowly to count | A count of failed requests, by `error.type`                           |
| **Saturation** | How full the service is, in its most constrained resource                          | That resource's use against its limit, such as memory or queue length |

- **Use the semantic conventions' metrics where they exist.** For HTTP, the
  `http.server.request.duration` histogram, with `error.type` on failures, gives latency, traffic
  and errors from one instrument.
- **Record durations and sizes as histograms, and read percentiles, never only the average**, which
  hides the slow tail.
- **Measure work that is not a request by its output.** A scheduled job reports when it last
  succeeded, and a pipeline reports the items going in and out, and when it last processed one.
- **Measure each dependency from your side too**: its latency, errors and traffic as your service
  sees them.

### Naming

- **Name what you add by the semantic conventions' rules**: lowercase, dots between namespaces, and
  `_` between words.
- **Put your own names under your own namespace**, such as your application's name, never under one
  OpenTelemetry defines, and never under `otel`, which it reserves.
- **Give the unit in its own field, not the name**, as a Unified Code for Units of Measure code:
  seconds for durations, bytes for sizes.
- **Leave `_total` off counter names**, as the semantic conventions do: it misleads backends that
  store changes rather than totals.

### Cardinality

**Cardinality is the number of distinct attribute combinations a metric records.** Each combination
is a separate time series that is stored and paid for, so one careless attribute multiplies the
cost.

- **Never put an unbounded value in a metric attribute**: no user ID, email address, request ID,
  full URL or raw path. Use a bounded value instead, such as the route template `/users/{id}` in
  `http.route`.
- **Keep detail with many values on spans and logs**, which store each event on its own.
- **Treat a series marked `otel.metric.overflow` as a bug.** OpenTelemetry SDKs cap each metric's
  combinations, and fold the rest into that series, which loses the attributes an alert filters on.

---

## 🧵 Traces

**A trace follows one request through every service it touches.** Each step is a span: a named,
timed operation with a kind, a status and attributes, linked to the span that called it.

**Propagate trace context across every hop**, calls between services and messages through a queue
alike, with [W3C Trace Context](https://www.w3.org/TR/trace-context/). OpenTelemetry's default
propagators, `tracecontext` and `baggage`, do this, so keep them. The `traceparent` header carries
the context:

```text
traceparent: 00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01
```

After the version, `00`, comes the trace ID, which every span in the trace shares, then the caller's
span ID. The last field holds flags: `01` means the caller might have recorded the trace.

One trace crosses a call and a queue like this, each hop passing on the same trace ID:

```mermaid
sequenceDiagram
    accTitle: One trace across a call and a queue
    accDescr: A client sends a request to the API service at the public edge, which starts a fresh trace with a server span. The API calls the orders service with a traceparent header that carries the trace ID and the API's client span ID, and the orders service records a server span in the same trace. The orders service puts a message on the queue with a traceparent of its own producer span. A worker takes the message and records a consumer span, still in the same trace.
    participant C as Client
    participant A as API
    participant O as Orders
    participant Q as Queue
    participant W as Worker
    C->>A: Request
    Note over A: New trace, SERVER span
    A->>O: Call, with traceparent
    Note over O: SERVER span, same trace
    O->>Q: Message, with traceparent
    Q->>W: Message delivered
    Note over W: CONSUMER span, same trace
```

- **Link spans where one operation has many causes**, such as a job that processes a batch of
  messages from many traces.
- **Name a span for the kind of operation, never one instance**: `GET /users/{id}`, not
  `GET /users/314159`. What varies goes in attributes.
- **Set each span's kind**: `SERVER` for a request you handle, `CLIENT` for one you send,
  `PRODUCER` and `CONSUMER` for messages, and `INTERNAL` for work that stays inside the process.
- **Leave the status unset when an operation succeeds, and set `Error` when it fails**, with
  `error.type` naming the error. An HTTP server span stays unset for a 4xx response, the caller's
  error, and is set to `Error` for a 5xx.
- **Record an exception once, as a log record in the span's context**, not as a span event, which
  the semantic conventions deprecate. A failure the code recovered from, such as by a retry, leaves
  the status unset.

---

## 🔐 Keeping Telemetry Safe

**Telemetry is copied, stored and read far from the code that wrote it, so treat it as data that
can leak.**

- **Never put a secret in any signal**: no password, token, key, session ID or connection string in
  a log, span, metric or baggage. [Security & Secrets](Security-&-Secrets.md) owns secrets, and what
  to do when one leaks.
- **Never put personal data in any signal**, except an account ID or a security event's source
  address, where an event must be tied to a person.
  [Privacy & Data Handling](Privacy-&-Data-Handling.md) defines personal data, and sets how a log
  that holds such an identifier is kept.
- **Review what each instrumentation library records**, and drop or reduce anything that can hold
  either, in the SDK or the Collector. For example, the HTTP server conventions record the client's
  address and the URL's query string.
- **Record untrusted input only as an attribute's value, never in the message**, and cap its length,
  so no one can forge a log line.
- **Distrust trace context from outside your system.** At a public edge, start a fresh trace for any
  caller you do not trust. Otherwise a caller can flood your tracing, run up its cost or forge IDs
  that corrupt it.
- **Keep baggage inside your system**, out of calls to third parties, and never base a security
  decision on it: any hop can change it.
- **Send trace context to an outside service only when you mean to share traces with it.** Its IDs
  can reveal how your system is built.
- **Protect stored telemetry like the data it describes**: encrypt it in transit, let only the
  service's operators read it, and review that access.

---

## 📟 Alerts

**Software watches signals, and tells a person only when one must act.** Each rule has one of three
outputs; only the first two are alerts:

| Output               | When                                                                   | Example                                                          |
| :------------------- | :--------------------------------------------------------------------- | :--------------------------------------------------------------- |
| **Page**             | Users are hurt, or will be within hours, and a person must act at once | The error budget is burning fast enough to run out in days       |
| **Ticket**           | A person must act within days, but nothing breaks before then          | The error budget is burning slowly, or a disk will fill in weeks |
| **Dashboard or log** | No one needs to act                                                    | A retry that succeeded, or a cache's hit rate                    |

- **Page only on symptoms users feel**, such as errors and slow responses, measured as close to the
  user as you can. Page on a cause only when it is certain and imminent, such as a disk about to
  fill.
- **Every page needs a person to think and act.** A page needing no action is noise, and one with a
  fixed answer is work to automate.
- **Every alert links its runbook and the dashboard to start from.**
  [Incident Response & Postmortems](Incident-Response-&-Postmortems.md) sets what a runbook holds,
  and how to run the incident a page uncovers.
- **Send each page to the person on call, never to a shared inbox or channel**, where everyone
  assumes someone else has it.

### Alerting On Service Level Objectives

**Page on how fast a service spends its error budget, not on a raw error rate.**
[Performance & Reliability](Performance-&-Reliability.md) sets each service's service level
objective (SLO) and its error budget: the failures the objective allows over its window. The burn
rate is how fast the service spends that budget: at a burn rate of 1, the budget lasts exactly the
window.

Alert when the burn rate passes a threshold over both a long window and a short one. The long window
shows the spend matters, and the short one ends the alert within minutes of recovery. Start from the
burn rates in Google's Site Reliability Engineering workbook. The budget
each one spends depends on the window, and the column below is for the four-week window
[Performance & Reliability](Performance-&-Reliability.md) sets:

| Alert           | Budget spent | Long window | Short window | Burn rate | Notifies |
| :-------------- | -----------: | :---------- | :----------- | --------: | :------- |
| **Fast burn**   |         2.1% | 1 hour      | 5 minutes    |      14.4 | Page     |
| **Steady burn** |         5.4% | 6 hours     | 30 minutes   |         6 | Page     |
| **Slow burn**   |        10.7% | 3 days      | 6 hours      |         1 | Ticket   |

The budget each alert spends, and the burn rate an outage reaches, follow from the objective:

```math
\text{burn rate} = \frac{\text{error rate}}{1 - \text{objective}}
\qquad
\text{budget spent} = \text{burn rate} \times \frac{\text{long window}}{\text{objective's window}}
```

For the fast burn, 14.4 times 1 hour over the 672 hours of four weeks spends 2.1% of the budget. A
full outage has an error rate of 1, so below an objective of about 93% it never reaches 14.4.

Tune them to your service, as the workbook describes. One with little traffic can need synthetic
traffic or longer windows.

### Writing Alerts

- **Probe each user-facing endpoint from outside**, so you hear of an outage that stops the service
  reporting at all.
- **Alert when monitoring stops working**, including when a service's signals stop arriving: silence
  looks the same as health.
- **Keep alert rules and dashboards as code**, reviewed like any change, and test
  that each rule fires and reaches the right person.
- **Run each alert you add as a ticket first**, and make it a page once it has shown it fires only
  when needed.
- **Fix or delete any alert that fires when no one needs to act.** Each false alarm teaches people
  to ignore the next one.

---

## 📊 Dashboards

**A dashboard is where you start when an alert fires.** Software watches for problems, so no one has
to watch a screen.

- **Give each service a landing dashboard**: objectives and error budget, then the golden signals,
  the running version and dependencies.
- **Mark each release and configuration change on the charts**, so a change in behavior leads to the
  change that caused it.
- **Keep business figures, such as sign-ups and revenue, on dashboards of their own**, apart from
  service health.
- **Build a dashboard when a question needs one**, rather than polish one that tries to show
  everything.

---

## 🩺 Health Checks

**A health check tells the platform running a service, such as Kubernetes, whether to restart it or
send it traffic.** Give each check its own path, such as `/livez` and `/readyz`:

| Check         | Answers                        | On failure, the platform                    | Checks dependencies                |
| :------------ | :----------------------------- | :------------------------------------------ | :--------------------------------- |
| **Liveness**  | Can the process make progress? | Restarts it                                 | Never                              |
| **Readiness** | Can it take requests?          | Sends it no traffic until it passes         | Yes, those it cannot serve without |
| **Startup**   | Has it finished starting?      | Restarts it once the time to start runs out | Never                              |

- **Keep liveness to the process itself**, such as a check for a deadlock.
- **Let readiness check the dependencies the service cannot work without**, so traffic reaches only
  copies that can serve it.
- **Add a startup check for a slow-starting service**, rather than loosening liveness: the
  platform holds the other checks until it passes.
- **Answer with an HTTP status code**, where 200 to 399 means healthy.
- **Keep each check fast and cheap**, since the platform calls it over and over.
- **A health check steers restarts and traffic, and never replaces an alert.**

> [!CAUTION]
> A liveness check that fails when a dependency does, or under load, makes the platform restart
> copies that could still serve. Their traffic moves to the rest, which can then fail in turn.

---

## 💰 Sampling, Retention & Cost

**Keep the telemetry that answers questions, for as long as it does, and no longer.**

- **Sample traces, never metrics.** Metrics count every request, so alerts see every error whatever
  share of traces you keep.
- **Keep every trace while traffic is light**, and sample once storing them all costs more than they
  are worth.
- **Decide at the root, and let other spans follow their parent**: parent-based sampling, the SDK
  default, keeps or drops whole traces.
- **Keep every trace with an error or high latency** by tail sampling in a Collector, which decides
  after seeing the whole trace. A decision at the start cannot know how a trace ends.
- **Set a retention period for each signal, and delete data once it expires.** Keep it only as long
  as investigations or the law need it.
- **Cut cost at the source**: remove signals, charts and alerts nothing reads, and fix
  high-cardinality metrics. Do this before you sample harder or keep data for less time.

---

## 📚 Libraries

**A library emits telemetry through the OpenTelemetry API alone, and leaves every choice about it to
the application.**

- **Depend on the API, never the SDK.** Without an SDK, the API does nothing and costs almost
  nothing until users turn telemetry on.
- **Configure nothing global**: no exporter, sampler or provider. Take a provider from the
  application, or use the global one it set.
- **Name the tracer, meter and logger after the library, with its version**, so users can tell
  where its telemetry came from.
- **Trace public operations that do I/O, or take long and can fail**, and handlers of requests and
  messages, by the semantic conventions. Skip calls an instrumentation library already traces.
- **Record an error only when it leaves the library**, never one the library handles itself.

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): never hide a failure, and aim for the
  reliability users need.
- [Performance & Reliability](Performance-&-Reliability.md): objectives and error budgets.
- [Incident Response & Postmortems](Incident-Response-&-Postmortems.md): responding to what an alert
  finds, and runbooks.
- [Error Handling](../technical/Error-Handling.md): where an error is handled, and what its log
  entry holds.
- [Security & Secrets](Security-&-Secrets.md): keeping secrets out of every signal.
- [Privacy & Data Handling](Privacy-&-Data-Handling.md): what counts as personal data.
- [Glossary](../references/Glossary.md): the terms this standard uses.

---

<div align="center">

**Know what broke, and why, before users have to tell you.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
