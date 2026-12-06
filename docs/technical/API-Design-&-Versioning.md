<!--
title: '🔌 API DESIGN & VERSIONING'
description: 'How every API on this account is designed, described, secured, changed and retired. Read it before you design an API, or change or remove anything its callers rely on.'
type: standard
keywords: [rest, openapi, problem details, pagination, idempotency, breaking changes, deprecation, webhooks]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔌 API DESIGN & VERSIONING

<a name="top"></a>

**How every API on this account is designed, described, secured, changed and retired.**

_Write the contract first, and keep it for as long as anyone calls it._

</div>

---

## 💡 What It Covers

Every API on this account follows this standard: any interface that code outside its own service
or package calls. A repository's own documents may set another rule for its own APIs, and theirs
then wins. The rules are written for HTTP APIs and the webhooks they send;
[Other Interfaces](#-other-interfaces) sets what changes for RPC, GraphQL and libraries.

An API is a contract: others build on it, and their code breaks when it changes under them. Every
rule below serves three aims:

- **Predictable**: every API on this account follows the same conventions, so callers learn them
  once.
- **Stable**: code that works against a version keeps working until that version is retired, and
  its callers hear of the date long before.
- **Safe**: each request is checked against the description, and unless public, authenticated and
  authorized for every object it touches.

This standard owns how an API is designed, described, changed and retired. Other standards own the
rest:

- [Releases & Versioning](../distribution/Releases-&-Versioning.md): release numbers, tags and
  notes, and the steps to deprecate anything released.
- [Error Handling](Error-Handling.md): how code raises, logs and recovers from errors. This
  standard sets the error format callers receive.
- [Security & Secrets](../operations/Security-&-Secrets.md): credentials, threat models and secure
  design beyond the API rules here.
- [Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md): which personal data an API
  may collect, return and keep.
- [Testing Strategy](../distribution/Testing-Strategy.md): test sizes, test doubles and the
  `test` check. This standard adds the contract tests.
- [Design & Architecture Decisions](Design-&-Architecture-Decisions.md): the design document an
  API, or its next major version, starts from.

---

## 📐 Design First

**Describe the API in a machine-readable description before you write its code.** For an HTTP API,
the description is an OpenAPI document. The
reference documentation, the contract tests and any generated client are built from it, so none of
them can disagree with the others.

- **The description lives in the repository, beside the code**, as `openapi.yaml`, the name
  OpenAPI recommends. It is the one source of truth: no second copy is kept by hand, in code
  comments or anywhere else.
- **Write it in the newest OpenAPI edition your tools all support.** Its `openapi` field pins the
  edition.
- **Review the contract before the code.** Before you build an API or its next major version, its
  draft description goes in a design document, as
  [Design & Architecture Decisions](Design-&-Architecture-Decisions.md) sets out. Any other change
  to an API changes the description in the pull request's first commit, so review reads the
  contract first.
- **Describe every operation in full**: parameters, bodies, every status code and problem type,
  limits, and an example of each.
- **Publish the reference documentation and the description to everyone allowed to call the API**,
  built from the description in CI.

---

## 🌐 Resources & Methods

**Model the API as resources, the nouns callers act on, and act on them with the HTTP methods as
[RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) defines them.** Callers, caches and proxies
already know what each method means, so the API keeps that meaning.

Choose the method by what the operation does:

| Method   | Use it to                                                | Safe | Idempotent                   |
| :------- | :------------------------------------------------------- | :--- | :--------------------------- |
| `GET`    | Read a resource, or list a collection                    | Yes  | Yes                          |
| `POST`   | Create a resource in a collection, or run an action      | No   | Only with an idempotency key |
| `PUT`    | Create or replace a resource at a URL the caller chooses | No   | Yes                          |
| `PATCH`  | Change some of a resource's fields                       | No   | Only with an idempotency key |
| `DELETE` | Remove a resource                                        | No   | Yes                          |

A safe method changes nothing, so crawlers, caches and browsers may call it freely. An
idempotent method has the same effect however many times it runs, so a client may retry it.

- **Name each collection with a plural noun**, lowercase and hyphenated, after the
  major version: `/v1/purchase-orders/{orderId}`.
- **A `GET` never changes anything**, whatever its parameters.
- **Update with `PATCH` and a JSON Merge Patch (RFC 7396) body**,
  which changes only the fields it names. Under `PUT`, a caller that sends a resource without a
  field you added later erases that field, so adding any field breaks callers.
- **An action that is not a create, read, update or delete is a `POST` to a custom method**, such
  as `POST /v1/orders/{orderId}:cancel`, used only where no standard method fits.
- **Work that outlasts a request answers `202 Accepted`**, with a link to an operation resource the
  caller polls for the status and the result.
- **Send an `ETag` per resource, and honor `If-Match` on writes**: a stale tag gets `412`, so no
  caller overwrites another's change.
- **Keep secrets and personal data out of URLs**, which servers, proxies and browsers log and
  display. Send them in a header or the body.
- **Serve HTTPS only**, never plain HTTP.
- **Name a header of your own without an `X-` prefix**, a convention that causes more problems than
  it solves.

### Status Codes

Use the most specific status code that fits, and the general one of its class, `200`, `400` or
`500`, when in doubt. Never invent a status code, or give one a meaning of your own: the problem
type in the body carries the detail.

| Code  | Name                   | Use it when                                                             |
| :---- | :--------------------- | :---------------------------------------------------------------------- |
| `200` | OK                     | A request succeeded and returns content                                 |
| `201` | Created                | A request created a resource, which the `Location` header names         |
| `202` | Accepted               | The work goes on after the response                                     |
| `204` | No Content             | A request succeeded, with nothing to return                             |
| `400` | Bad Request            | The request is malformed, fails validation or holds an unknown field    |
| `401` | Unauthorized           | Credentials are missing or invalid; `WWW-Authenticate` names the scheme |
| `403` | Forbidden              | The caller is known, but may not do this                                |
| `404` | Not Found              | The resource does not exist, or the caller may not know it exists       |
| `409` | Conflict               | The request conflicts with the resource's state                         |
| `410` | Gone                   | The resource or version was retired, on purpose and for good            |
| `412` | Precondition Failed    | An `If-Match` tag no longer matches the resource                        |
| `413` | Content Too Large      | The request body is larger than the operation allows                    |
| `415` | Unsupported Media Type | The request body is in a format the operation does not accept           |
| `422` | Unprocessable Content  | An idempotency key comes back with a different request                  |
| `429` | Too Many Requests      | The caller passed a rate limit                                          |
| `500` | Internal Server Error  | The service failed, through no fault of the caller                      |
| `503` | Service Unavailable    | The service is overloaded or down for maintenance                       |

---

## 🔤 Fields & Formats

Bodies are JSON, as `application/json` in UTF-8. A response body is always an object, never a bare
array or value, so it can gain fields.

- **Choose one casing for field and query parameter names in each API**, such as `camelCase`, and
  let the linter enforce it.
- **Put the unit in the name of any number that has one**: `timeoutSeconds`, `sizeBytes`.
- **IDs are opaque strings.** The documentation tells callers never to parse an ID or rely on its
  length or format, so both can change.
- **A timestamp is an [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339) string in UTC, with an
  uppercase `Z`**: `2026-12-06T15:30:00Z`. A date without a time is `2026-12-06`. The description
  marks them `format: date-time` and `format: date`.
- **An integer that can exceed `2^53 - 1` is sent as a string.** JSON parsers disagree on larger
  numbers, so callers could misread it.
- **An enum is a string, and the description marks each enum in a response as open or closed.**
  Callers handle values they do not know in an open enum. A closed enum never gains a value within
  a version.
- **A request may send only the enum values the description lists**, even for an open enum.
- **Return only the fields a caller needs and may see**, never a whole record for the client to
  filter: no secret in a `GET`, and personal data only as
  [Privacy & Data Handling](../operations/Privacy-&-Data-Handling.md) allows.

---

## 🧾 Errors

**Every error, from every operation, is a problem details object, as
[RFC 9457](https://www.rfc-editor.org/rfc/rfc9457) defines it.** It is sent as
`application/problem+json`, with the status code that fits. One format lets a caller handle every
error from every API on this account the same way.

```json
{
  "type": "https://api.example.com/problems/invalid-request",
  "title": "The request is not valid",
  "status": 400,
  "detail": "Two fields failed validation.",
  "errors": [
    { "detail": "Must be 1 or more.", "pointer": "#/quantity" },
    { "detail": "Must be a date-time in UTC.", "pointer": "#/deliverBy" }
  ]
}
```

- **`type` is the error's stable code**: an absolute URL for each kind of problem, whose page
  explains it and how to fix it. Callers branch on `type`, never on the text of `title` or
  `detail`.
- **`title` is the same for every error of its type**, and **`detail` explains this one**, written
  to help the caller fix it.
- **`status` matches the response's status code.**
- **A validation error lists each failed field in `errors`**, each with a `detail` and a `pointer`:
  a JSON Pointer to the field.
- **Problem types are part of the contract.** The same failure keeps its `type` and status code for
  the life of a version.
- **Callers ignore members they do not know**, so a problem type can gain members.
- **An error never shows the service's insides**: no stack trace, query, host name or secret.
  [Error Handling](Error-Handling.md) logs those instead.

---

## 📃 Lists & Pagination

**Paginate every list from its first release.** Adding pagination later breaks every caller that
expects the whole list in one response.

- **Use opaque page tokens.** The request takes a page size and a page token, such as `pageSize`
  and `pageToken`, and the response returns `nextPageToken`. Callers pass a token back unchanged
  and never build or parse one, so its format can change.
- **Only a missing `nextPageToken` ends the list.** A page may hold fewer items than asked for, or
  none, before the end.
- **Document a default and a maximum page size.** A request for more than the maximum gets the
  maximum, not an error.
- **Filter and sort only on fields the description lists**, with one syntax per API; reject any
  other field, parameter or operator with `400`.
- **Add a filter or a sort field only when a caller needs it.** Adding one later is compatible,
  but removing one breaks callers.

---

## 🔁 Retries & Rate Limits

A response can be lost after its request took effect, so the caller cannot tell whether it did.
Every operation must be safe to retry.

- **`GET`, `PUT` and `DELETE` must stay idempotent**, as HTTP defines them: a repeat changes
  nothing further.
- **Every `POST` and `PATCH` accepts an `Idempotency-Key` header**: a random value, such as a
  UUID, that the client repeats on each retry.
- **The server stores each key per caller, with a fingerprint of the request and its response**,
  and documents how long it keeps them.
- **A repeat with the same key and request gets the stored response**, and nothing runs twice. The
  same key with a different request gets `422 Unprocessable Content`. A repeat while the first is
  still running gets `409 Conflict`.
- **Clients retry only an idempotent request, or one with an idempotency key**, and wait between
  attempts as [Error Handling](Error-Handling.md) sets out.

Rate limits keep one caller from taking the capacity that every caller shares:

- **Limit each caller's rate of requests, and publish every limit** in the reference
  documentation.
- **A request over a limit gets `429 Too Many Requests`**, with problem details and a `Retry-After`
  header that gives the seconds to wait. An overloaded service answers `503 Service Unavailable`
  the same way.

---

## 🔐 Security

Check every API against the OWASP API Security Top 10.
[Security & Secrets](../operations/Security-&-Secrets.md) sets credentials, threat models, scanning
and secure design.

- **Authenticate every non-public request with a standard scheme**, never your own. An API key
  identifies an application, never a person.
- **Send credentials in a header, such as `Authorization`, never in the URL.**
- **Authorize every object a request touches.** Each operation that takes an ID checks that the
  caller may act on that object; being signed in is not enough. OWASP ranks this flaw first.
- **Authorize each field and each operation as well.** Return and accept only the fields the caller
  may read or change, and deny an operation unless the caller's role grants it.
- **Answer `404` when the caller may not know an object exists**, so the API never confirms it.
- **Make IDs random**, so no one can guess the IDs of objects that are not theirs.
- **Validate every input against the description before acting on it**: type, format, length,
  range and allowed values. Reject an unknown field or an unsupported `Content-Type`, rather than
  ignore it.
- **Bound every request**: a maximum body size, string length, array length and page size.
- **Keep an inventory of every host and version the API runs, and retire each on schedule.** An
  old, unpatched version is a way in.
- **Treat data from other APIs as untrusted input**: validate it, and never follow their redirects
  blindly.

---

## 🔢 Versioning

**Never break a published version.** Within a version, the API changes only in ways that keep every
caller's working code working. A change breaks callers when a request that worked can fail, or a
response can hold something they were not written to handle.

### Changes Within A Version

These changes are compatible, and ship within a version:

- Adding an operation, or an optional parameter, field or request header whose default keeps the
  old behavior.
- Adding a field or a header to a response.
- Adding a value to an open enum, or to an enum used only in requests.

These break callers, and wait for the next major version:

- Removing or renaming an operation, parameter, field, header, enum value or problem type.
- Changing the type, unit or meaning of a field, or the documented format of a value.
- Adding a required input, or making an optional one required.
- Adding validation to an input, or tightening it, such as a shorter maximum length.
- Changing a default value or a default behavior.
- No longer returning a field, or answering the same case with another status code or problem type.
- Adding a value to a closed enum.
- Adding pagination to a list, or lowering a rate limit, page size or other limit callers rely on.
- Changing who may call an operation, or how they authenticate.

**Write callers to accept compatible changes**, and say so in the reference documentation. A caller
ignores unknown fields, and handles unknown values in an open enum. It treats an unknown status
code as the `x00` of its class, such as `400` for an unknown `4xx`.

### Where The Version Goes

- **The major version is the first segment of every path**: `https://api.example.com/v1/orders`.
  Every request names its version, and every log, link and route shows it.
- **Callers see only the major version**: `v1`, never `v1.2`. Compatible changes reach every caller
  of `v1` in place, with no move to make.
- **The description's `info.version` follows Semantic Versioning**, as
  [Releases & Versioning](../distribution/Releases-&-Versioning.md) sets out, and its MAJOR matches
  the path.
- **A preview of a major version runs under its own name**, such as `v2beta`, promises no
  compatibility, and documents when it ends.
- **The next major version is a design decision**, and the version before it keeps running until
  its sunset. Prefer a compatible change to a major version: every caller pays for the move.
- **A security fix or a legal duty may break a published version without the usual notice.** Tell
  each affected caller directly, say why, and keep the break as small as the fix allows.

---

## ⏳ Deprecation & Sunset

Deprecating part of an API tells callers to move off it, and a version's sunset is the date it
stops working. Nothing is removed from a published version, so a deprecated operation or field
keeps working until its version's sunset.
[Releases & Versioning](../distribution/Releases-&-Versioning.md) sets when a deprecation ships and
what its release notes say. An API tells its callers in this order:

1. **Ship the replacement**: the next major version, or the operation or field that takes over,
   with a migration guide that shows how to move.
2. **Mark the old part deprecated**: `deprecated: true` in the description, and a reference note
   that names its replacement.
3. **Send an [RFC 9745](https://www.rfc-editor.org/rfc/rfc9745) `Deprecation` header on responses
   of a deprecated version or operation**, with a `Link` to the migration guide.
4. **Set the version's sunset date, send it in an
   [RFC 8594](https://www.rfc-editor.org/rfc/rfc8594) `Sunset` header on all its responses**, and
   announce it in the changelog.
5. **Track who still calls deprecated parts**, by caller, and tell each one directly before the
   sunset.
6. **Retire the version on its sunset date.** Every request to it then gets `410 Gone`, with
   problem details that link the migration guide.

```http
Deprecation: @1811808000
Link: <https://api.example.com/docs/migrate-to-v2>; rel="deprecation"; type="text/html"
Sunset: Thu, 01 Jun 2028 00:00:00 GMT
```

- **`Deprecation` holds `@` and a time in Unix seconds**, here 1 June 2027. **`Sunset` holds an
  HTTP date, which always ends in `GMT`.**
- **The sunset is never earlier than the deprecation.**
- **A stable version gets at least 12 months between the announcement of its sunset and the
  sunset**, and longer while callers remain. When every caller is code on this account, it may
  retire once usage shows every caller has moved.

The example as a schedule: `v2` ships and `v1` is deprecated on 1 June 2027, and `v1` retires on
1 June 2028.

```mermaid
gantt
    accTitle: Retiring v1 after v2 ships
    accDescr: A schedule from December 2026 to December 2028. Version 1 serves callers until 1 June 2027, when version 2 ships. From then version 1 is deprecated, with its sunset announced, for 12 months while callers move. On 1 June 2028 version 1 retires and answers 410 Gone, while version 2 keeps serving.
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    todayMarker off
    section v1
    Serving                   : 2026-12-01, 2027-06-01
    Deprecated, sunset set    : 2027-06-01, 2028-06-01
    Retired, 410 Gone         : milestone, 2028-06-01, 0d
    section v2
    Serving                   : 2027-06-01, 2028-12-01
```

---

## 🪝 Webhooks

A webhook is the part of an API that calls its callers. When an event happens, the service sends
an HTTP request to a URL the caller registered. Webhooks follow the Standard Webhooks specification,
and every rule above that fits.

- **Describe each event under the description's `webhooks`**, with one schema to each event type,
  such as `order.shipped`. An event's payload follows the same compatibility rules as a response.
- **Sign every delivery as Standard Webhooks sets out**, covering its ID, timestamp and body. Prefer
  its asymmetric scheme, so a receiver verifies with a public key and holds no secret. An
  HMAC-SHA256 secret, where one is used, is unique to the endpoint.
- **Send the ID, the timestamp and the signature in the `webhook-id`, `webhook-timestamp` and
  `webhook-signature` headers.**
- **Accept only HTTPS endpoints, and send from workers cut off from internal networks**, so no
  registered URL reaches your systems.
- **Retry a failed delivery with exponential backoff and jitter, over several days.** Stop when the
  endpoint answers `410 Gone`. When failures persist, disable the endpoint and tell its owner
  another way.

Code on this account that receives webhooks:

- **Registers an endpoint URL with no credential in it**, and trusts a delivery by its signature
  instead.
- **Verifies each signature against the body exactly as it arrived**, before parsing it, and
  compares an HMAC in constant time. It rejects a timestamp outside a short tolerance, which stops
  a replayed delivery.
- **Skips an event ID it has already processed**, because a delivery can arrive more than once.
- **Answers `2xx` at once and does the work afterwards**, from a queue, so slow work never fails a
  delivery.

One delivery, from the event to the work it starts:

```mermaid
sequenceDiagram
    accTitle: One webhook delivery
    accDescr: The sending service posts an event to the receiver, with the webhook-id, webhook-timestamp and webhook-signature headers. The receiver verifies the signature against the raw body, rejects a timestamp outside its tolerance, and skips an event ID it has already processed. It puts the event on a queue and answers 2xx at once. A worker takes the event from the queue and does the work.
    participant S as Sender
    participant R as Receiver
    participant W as Worker
    S->>R: POST event, signed
    Note over R: Verify the raw body's signature
    Note over R: Check timestamp, skip a seen ID
    R->>W: Queue the event
    R-->>S: 2xx at once
    W->>W: Do the work
```

---

## 🧩 Other Interfaces

The rules above hold for every kind of API where they fit. Design first, never break a published
version, deprecate in the open, and test the contract. Each kind adds rules of its own.

### RPC

- **The `.proto` files are the description**, kept in the repository and reviewed before the code.
  A breaking-change checker, such as `buf breaking`, compares them with the last release in CI.
- **Each API is one package that ends in its major version**, such as `example.orders.v1`.
- **Never reuse or renumber a field.** Reserve the number and the name of every field and enum
  value you delete, so no one reuses them.
- **Errors use the canonical gRPC status codes**, with a stable, machine-readable reason in their
  details.

### GraphQL

- **The schema is the description, and it evolves without versions**: you add types and fields,
  and never change one in place.
- **Deprecate a field with `@deprecated(reason: "...")`**, naming its replacement, and remove it
  after the migration window, once unused.
- **Paginate lists with cursor connections.**
- **Limit each operation's depth, breadth and cost**, and charge the cost of each operation against
  its caller's rate limit.

### Libraries

A library follows [Releases & Versioning](../distribution/Releases-&-Versioning.md): Semantic
Versioning, its deprecation steps, and a MAJOR release for any break in its public API.

---

## ✅ Contract Tests & Checks

A contract test checks one side of an API against what the other relies on. These checks keep the
code, description and callers in step:

- **The repository's lint command lints the description against this standard**, with a linter
  such as Spectral: casing, names, documented errors and limits.
- **The lint command also compares the description with the last release, and fails on a breaking
  change**, with a checker such as oasdiff. A breaking change passes only as the next major version.
- **The repository's test command runs the provider contract tests**, which check every response
  and error from the running service against the description.
- **The `lint` and `test` checks run the same commands in CI**, before any change merges.
- **Where this account owns both sides, each caller's contract runs in the provider's CI.** The
  caller records the requests it sends and the response fields it reads, with a tool such as Pact.
  A provider change that would break a caller fails before it merges.
- **A fake of another party's API is checked against the real one on a schedule**, such as daily,
  as [Testing Strategy](../distribution/Testing-Strategy.md) asks of every fake. A failure opens an
  issue to bring the fake back in line, rather than failing every build.

---

## 🔗 See Also

- [Standards Index](../README.md): every standard on this account.
- [Guiding Principles](../introduction/Guiding-Principles.md): why an interface is a contract,
  under Build For The People Who Use It.
- [Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md): the
  `lint` and `test` checks that run these commands.
- [Glossary](../references/Glossary.md): the terms these documents use.

---

<div align="center">

**Describe it first, add without breaking, and retire it in the open.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
