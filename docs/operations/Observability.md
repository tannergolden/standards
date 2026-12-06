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
comes from instrumented code, which emits enough signals that you never add more to explain a
failure. This standard sets those signals, and the alerts, dashboards and health checks built on
them.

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

- **Instrument with [OpenTelemetry](https://opentelemetry.io/docs/what-is-opentelemetry/)**, the
  vendor-neutral standard for all three. Your code calls its API, and the application sets up a
  software development kit (SDK) that does the work. The OpenTelemetry Protocol (OTLP) carries the
  data, so the choice of backend stays out of your code.
- **Check a signal's status before you build on it.** Traces, metrics and logs are stable in the
  OpenTelemetry specification, but each language's SDK has its own status. Take no long-term
  dependency on a signal, API or convention marked Development: it can change or be removed. Treat
  other signals, such as profiles, as optional until your language's SDK marks them stable.
- **Start with instrumentation libraries** for your frameworks and clients: they record each
  request, query and message at the edges of your code. Then instrument your own code for the work
  your users care about.
- **Name everything by the [semantic conventions](https://opentelemetry.io/docs/specs/semconv/)**,
  OpenTelemetry's shared names for operations and their attributes, such as
  `http.response.status_code`. They are the contract between your telemetry and the alerts and
  dashboards that read it: build those on stable conventions only.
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

- **Write structured logs**: every field keeps one name, type and meaning wherever it appears. JSON
  alone does not make a log structured; a stable schema does.
- **Log through your language's usual logging library**, with an OpenTelemetry log bridge that
  passes each record on with its trace context.
- **Write to standard output, or export through OpenTelemetry, never to files the program
  manages.** The platform or the Collector collects, routes and stores the records.

Every record carries these fields:

- **Time**: when the event happened, from a synchronized clock, in UTC. Text formats write it as
  RFC 3339, such as `2026-12-06T15:04:05.123Z`.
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
- **Log security events**, such as sign-ins, failed sign-ins and access-control failures, as the
  [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
  lists them, so an attack leaves a trail.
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
- **Record durations and sizes as histograms, and read percentiles, never only the average.** An
  average hides the slow tail that some users always meet.
- **Measure work that is not a request by its output.** A scheduled job reports when it last
  succeeded, and a pipeline reports the items going in and out, and when it last processed one.
- **Measure each dependency from your side too**: its latency, errors and traffic as your service
  sees them.

### Naming

- **Follow the semantic conventions' naming rules** for every name you add: lowercase, dots between
  namespaces, and `_` between words, as in `http.response.status_code`.
- **Put your own names under your own namespace**, such as your application's name, never under one
  OpenTelemetry defines, and never under `otel`, which it reserves.
- **Give the unit in the instrument's unit field, not in the name**, as a Unified Code for Units of
  Measure (UCUM) code. Measure durations in seconds and sizes in bytes.
- **Leave `_total` off counter names**, as the semantic conventions do: it misleads backends that
  store changes rather than totals.

### Cardinality

**Cardinality is the number of distinct attribute combinations a metric records.** Each one is a
separate time series, stored and paid for, so one careless attribute multiplies the cost.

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

- **Link spans where one operation has many causes**, such as a job that processes a batch of
  messages from many traces.
- **Name a span for the kind of operation, never one instance**: `GET /users/{id}`, not
  `GET /users/314159`. What varies goes in attributes.
- **Set each span's kind**: `SERVER` for a request you handle, `CLIENT` for one you send,
  `PRODUCER` and `CONSUMER` for messages, and `INTERNAL` for in-process work.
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
- **Keep baggage inside your system**: remove it from requests to third parties. Never base a
  security decision on it, since any service on the way can change it.
- **Send trace context to an outside service only when you mean to share traces with it.** Trace
  and span IDs can reveal how your system is built.
- **Protect stored telemetry like the data it describes**: encrypt it in transit, let only those
  who run the service read it, and review that access.

---

## 📟 Alerts

**Software watches the signals, and tells a person only when a person must act.** Whatever you watch
for ends in one of three outputs, and only the first two are alerts:

| Output               | When                                                                   | Example                                                          |
| :------------------- | :--------------------------------------------------------------------- | :--------------------------------------------------------------- |
| **Page**             | Users are hurt, or will be within hours, and a person must act at once | The error budget is burning fast enough to run out in days       |
| **Ticket**           | A person must act within days, but nothing breaks before then          | The error budget is burning slowly, or a disk will fill in weeks |
| **Dashboard or log** | No one needs to act                                                    | A retry that succeeded, or a cache's hit rate                    |

- **Page only on symptoms users feel**, such as errors and slow responses, measured as close to the
  user as you can. Page on a cause only when it is certain and imminent, such as a disk about to
  fill.
- **Every page needs a person to act, and to think.** A page that needs no action is noise, and one
  answered the same way every time is a job to automate.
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
burn rates in Google's
[Site Reliability Engineering workbook](https://sre.google/workbook/alerting-on-slos/). The budget
each one spends depends on the window, and the column below is for the four-week window
[Performance & Reliability](Performance-&-Reliability.md) sets:

| Alert           | Budget spent | Long window | Short window | Burn rate | Notifies |
| :-------------- | -----------: | :---------- | :----------- | --------: | :------- |
| **Fast burn**   |         2.1% | 1 hour      | 5 minutes    |      14.4 | Page     |
| **Steady burn** |         5.4% | 6 hours     | 30 minutes   |         6 | Page     |
| **Slow burn**   |        10.7% | 3 days      | 6 hours      |         1 | Ticket   |

Tune them to your service: one with little traffic or a low objective can need synthetic traffic or
longer windows, as the workbook describes.

### Writing Alerts

- **Probe each user-facing endpoint from outside**, so you hear of an outage that stops the service
  reporting at all.
- **Alert when monitoring stops working**, including when a service's signals stop arriving: silence
  looks the same as health.
- **Keep alert rules and dashboards as code in the repository**, reviewed like any change, and test
  that each rule fires and reaches the right person.
- **Run each alert you add as a ticket first**, and make it a page once it has shown it fires only
  when needed.
- **Fix or delete any alert that fires when no one needs to act.** Each false alarm teaches people
  to ignore the next one.

---

## 📊 Dashboards

**A dashboard is where you start when an alert fires.** Software watches for problems, so no one has
to watch a screen.

- **Give each service one landing dashboard**: its objectives and error budget first, then the
  golden signals, the version running and its dependencies.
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
- **Add a startup check for a service that starts slowly**, rather than loosening liveness: the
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
- **Decide at the root, and let every other span follow its parent**: parent-based sampling, the
  SDK's default. Each trace is then kept or dropped whole.
- **Keep every trace with an error or high latency** by tail sampling in a Collector, which decides
  after seeing the whole trace. A decision at the start cannot know how a trace ends.
- **Set a retention period for each signal, and delete data once it expires.** Keep it as long as
  investigations need it or the law requires, and no longer.
- **Cut cost at the source**: remove signals, charts and alerts nothing reads, and fix
  high-cardinality metrics. Do this before you sample harder or shorten retention.

---

## 📚 Libraries

**A library emits telemetry through the OpenTelemetry API alone, and leaves every choice about it to
the application.**

- **Depend on the API, never the SDK.** Without an SDK, the API does nothing and costs almost
  nothing, so users pay only when they turn telemetry on.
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

The sources behind it:

- OpenTelemetry's [What Is OpenTelemetry](https://opentelemetry.io/docs/what-is-opentelemetry/),
  [Observability Primer](https://opentelemetry.io/docs/concepts/observability-primer/),
  [Signals](https://opentelemetry.io/docs/concepts/signals/),
  [Specification Status](https://opentelemetry.io/docs/specs/status/) and
  [Versioning And Stability](https://opentelemetry.io/docs/specs/otel/versioning-and-stability/):
  what OpenTelemetry is, and what each status promises.
- OpenTelemetry's [Instrumentation](https://opentelemetry.io/docs/concepts/instrumentation/),
  [Libraries](https://opentelemetry.io/docs/concepts/instrumentation/libraries/) and
  [Client Design Principles](https://opentelemetry.io/docs/specs/otel/library-guidelines/):
  instrumenting applications and libraries, and the split between API and SDK.
- The [Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/), with their
  [Naming](https://opentelemetry.io/docs/specs/semconv/general/naming/),
  [Metrics](https://opentelemetry.io/docs/specs/semconv/general/metrics/),
  [Service](https://opentelemetry.io/docs/specs/semconv/resource/service/),
  [Deployment](https://opentelemetry.io/docs/specs/semconv/resource/deployment-environment/),
  [HTTP Spans](https://opentelemetry.io/docs/specs/semconv/http/http-spans/),
  [HTTP Metrics](https://opentelemetry.io/docs/specs/semconv/http/http-metrics/),
  [Recording Errors](https://opentelemetry.io/docs/specs/semconv/general/recording-errors/) and
  [Exceptions](https://opentelemetry.io/docs/specs/semconv/exceptions/) pages: shared names and
  units, the attributes that describe a service, and how errors are recorded.
- OpenTelemetry's [Logs](https://opentelemetry.io/docs/concepts/signals/logs/) concepts, its
  [Logs Data Model](https://opentelemetry.io/docs/specs/otel/logs/data-model/) and
  [Trace Context In Non-OTLP Log Formats](https://opentelemetry.io/docs/specs/otel/compatibility/logging_trace_context/):
  structured logs, levels and trace IDs on each record.
- OpenTelemetry's [Traces](https://opentelemetry.io/docs/concepts/signals/traces/),
  [Tracing API](https://opentelemetry.io/docs/specs/otel/trace/api/),
  [Context Propagation](https://opentelemetry.io/docs/concepts/context-propagation/) and
  [Baggage](https://opentelemetry.io/docs/concepts/signals/baggage/): spans, their names, kinds and
  status, and propagating context safely.
- OpenTelemetry's [Metrics SDK](https://opentelemetry.io/docs/specs/otel/metrics/sdk/): cardinality
  limits and exemplars.
- OpenTelemetry's [Sampling](https://opentelemetry.io/docs/concepts/sampling/),
  [Tracing SDK](https://opentelemetry.io/docs/specs/otel/trace/sdk/) and
  [SDK Environment Variables](https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/):
  head and tail sampling, and the default sampler and propagators.
- OpenTelemetry's [Collector](https://opentelemetry.io/docs/collector/) and
  [Handling Sensitive Data](https://opentelemetry.io/docs/security/handling-sensitive-data/): a
  Collector beside each service, and keeping sensitive data out of telemetry.
- The W3C [Trace Context](https://www.w3.org/TR/trace-context/) Recommendation and the
  [W3C Baggage](https://www.w3.org/TR/baggage/) specification: the propagation headers, and their
  privacy and security considerations.
- Google's Site Reliability Engineering book,
  [Introduction](https://sre.google/sre-book/introduction/) and
  [Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/), and
  its workbook, [Monitoring](https://sre.google/workbook/monitoring/),
  [Alerting On SLOs](https://sre.google/workbook/alerting-on-slos/) and
  [On-Call](https://sre.google/workbook/on-call/): the golden signals, symptoms over causes, pages
  and tickets, and burn-rate alerts.
- OWASP's
  [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html):
  what to log and never log, log injection, and protecting and keeping logs.
- Kubernetes'
  [Liveness, Readiness And Startup Probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/),
  [Configure Liveness, Readiness And Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
  and [Kubernetes API Health Endpoints](https://kubernetes.io/docs/reference/using-api/health-checks/):
  what liveness, readiness and startup checks are for, and how they answer.
- Prometheus's [Metric And Label Naming](https://prometheus.io/docs/practices/naming/),
  [Instrumentation Practices](https://prometheus.io/docs/practices/instrumentation/) and
  [Alerting Practices](https://prometheus.io/docs/practices/alerting/): base units, cardinality,
  batch jobs and monitoring the monitoring.
- DORA's
  [Monitoring And Observability](https://dora.dev/capabilities/monitoring-and-observability/):
  symptom-based alerts, how alerts reach people, and separate business dashboards.
- [The Twelve-Factor App: Logs](https://12factor.net/logs): logs as an event stream on standard
  output.
- [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339.html): timestamps, and why UTC.

---

<div align="center">

**Know what broke, and why, before users have to tell you.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
