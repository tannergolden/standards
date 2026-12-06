<!--
title: '🌐 TIME, MONEY & TEXT'
description: 'How code on this account stores, computes, compares and shows instants, local times, durations, money, units, text and anything formatted by locale. Read it before you write or review code that handles any of them.'
type: standard
keywords: [time zone, utc, monotonic clock, currency, unicode, internationalization, localization, i18n]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🌐 TIME, MONEY & TEXT

<a name="top"></a>

**How code stores, computes and shows times, money, units and text for people.**

_Keep each value exact inside, and local only where a person reads it._

</div>

---

## 💡 What It Covers

Every repository on this account handles these values as this standard sets out, in every language
it uses. A repository's own documents may set another rule for its own files, and theirs then wins.

It covers how code stores, computes, compares and shows values whose meaning depends on a clock,
a time zone, a currency, a unit, a character encoding or a language. These values look plain, so
mistakes in them pass review and surface later, on another machine, in another zone or in another
language. The standard carries out Build For The People Who Use It, from
[Guiding Principles](../introduction/Guiding-Principles.md).

Other standards own the rest, and [See Also](#-see-also) links each one: how these values travel
in an API, timestamps in logs, how names carry units, tests with a fixed clock, input validation,
the language of a page, and how documents write dates.

Plain statements bind, and
[How The Rules Are Worded](Document-Styling-&-Formatting.md#how-the-rules-are-worded) sets out
must, should and may.

---

## ⏰ Instants & Local Times

**Store an instant in UTC, and keep a local time with the time zone it belongs to.** An instant is
one moment everywhere, such as when a payment cleared. A local time is what a wall clock shows, such
as 9:00 am in Paris, and its instant depends on that place's rules.

This flow shows the form each kind of time value takes, as the rules below and under
[Clocks & Durations](#-clocks--durations) set out:

```mermaid
flowchart LR
  accTitle: The form each kind of time value takes
  accDescr: A time value takes one of four forms. How long something took is a monotonic clock reading. A day with no time is a date. One moment everywhere is a UTC instant. A future or recurring local event is its local date and time with an IANA time zone name, from which its UTC instant is worked out when needed.
  A{What does it record?} -->|How long something took| B[Monotonic reading]
  A -->|A day with no time| C[Date]
  A -->|One moment everywhere| D[UTC instant]
  A -->|A future or recurring local event| E[Local time + IANA zone]
  E -->|Worked out when needed| D
```

### Instants

- **Store, compare and compute instants in UTC**, and convert one to local time only to show it to a
  person.
- **Use a type that holds an instant**, never a date and time with no zone or offset: such a value
  cannot be placed on the timeline. In PostgreSQL that is `timestamp with time zone`, which stores
  UTC.
- **Name the time zone in every conversion.** Never rely on the default zone of the machine the code
  runs on: a server's zone is not its users', and it differs between a laptop, CI and production.
- **Write an instant as RFC 3339 in UTC** in data that leaves the code, as
  [API Design & Versioning](API-Design-&-Versioning.md) and
  [Observability](../operations/Observability.md) set out.

### Future & Recurring Events

- **Keep a future or recurring local event as its local date and time plus an IANA time zone
  name**, such as `Europe/Paris`. Never keep only a fixed offset such as `+01:00`, or an
  abbreviation such as `CET`, which many zones share.
- **Zone rules change by government decision**, at unpredictable times, so an offset worked out
  in advance can be wrong on the day. The zone name lets code apply the rules in force when it
  computes.
- **Compute its UTC instant from its local time and zone**, and recompute any stored copy when the
  time zone database changes.
- **Write it as one string with [RFC 9557](https://www.rfc-editor.org/rfc/rfc9557)**:
  `2026-12-06T15:30:00+01:00[Europe/Paris]` adds the zone name to RFC 3339.
- **Keep the time zone database current**, as a dependency like any other, under
  [Dependency Management](../operations/Dependency-Management.md).
- **Let each person choose their zone from a list of IANA names**, shown by city or region, and
  keep it with their profile. Never guess it from an offset, which many zones share.

### Dates & Calendar Arithmetic

- **Keep a date with no time, such as a birthday, as a date.** Stored as midnight UTC, it shows as
  the day before in the Americas.
- **Do calendar arithmetic on local dates and times, in the event's zone.** "One day later" or
  "every Monday at 9:00 am" follows the calendar, so a day across a daylight saving change lasts 23
  or 25 hours.
- **Do elapsed-time arithmetic on instants**: 24 hours, or a 30-minute session, is the same length
  on every day of the year.
- **Decide what a skipped or repeated local time means.** When clocks spring forward, some local
  times never happen; when they fall back, some happen twice. Libraries resolve each case
  differently, so choose the rule, and test both cases.

---

## ⌛ Clocks & Durations

**Tell the time with the wall clock, and measure time with the monotonic clock.** The wall clock
jumps when it is synchronized or set by hand. A monotonic clock never goes backward, and only the
difference between two readings has meaning.

- **Measure every elapsed time with the monotonic clock**: a timeout, a deadline, a retry delay, a
  rate limit or how long a call took. Examples are Python's `time.monotonic()`, Java's
  `System.nanoTime()`, and Go's `time.Since`, which uses the monotonic reading.
- **Never store or send a monotonic reading.** Its starting point is arbitrary and differs between
  processes and machines, so it means nothing outside the process that read it.
- **Hold a duration in a duration type**, such as Go's `time.Duration`, or a number named with its
  unit, as [Code Style & Naming](Code-Style-&-Naming.md) sets out.
- **Read the current time through a clock the code is given**, never through a global call deep in
  the logic, so a test can fix it as [Testing Strategy](../distribution/Testing-Strategy.md) sets
  out. Java's `Clock` and an injected function that returns the time both do this.

---

## 💰 Money

**Money is exact: never binary floating point.** Most decimal fractions, such as 0.1, have no exact
binary form, so in Python `0.1 + 0.2` gives `0.30000000000000004`, and sums drift by a cent at a
time.

- **Hold an amount in integer minor units or a decimal type**: 1099 cents for 10.99 US dollars, or
  Python's `Decimal`.
- **Build a decimal from a string or an integer, never from a float.** Java's `new BigDecimal(0.1)`
  holds `0.1000000000000000055511151231257827021181583404541015625`, not the 0.1 that
  `new BigDecimal("0.1")` holds.
- **Keep every amount together with its ISO 4217 currency code**, such as `EUR` or `JPY`, in one
  type or one record.
- **Take a currency's decimal places from ISO 4217, never assume two**: the yen has none, the euro
  two, the Bahraini dinar three.
- **Convert between currencies only on purpose**, at a stated rate, and never add amounts in
  different currencies without it.
- **Keep full precision through a calculation, then round once**, where the business rule says,
  with the rounding mode it names, such as half-even or half-up. Write the rule beside the code.
- **Split an amount so the parts sum to the whole**: 10.03 in two is 5.02 and 5.01, the extra cent
  placed by a stated rule.

How an API sends an amount belongs to [API Design & Versioning](API-Design-&-Versioning.md).

---

## 📏 Units & Quantities

**Every quantity carries its unit, and code converts it once, at the boundary.** A number with no
unit gets read in the wrong one: NASA traced the loss of the Mars Climate Orbiter to a failed
translation of English units into metric ones in ground software.

- **Give a quantity its unit in its type or its name**, as
  [Code Style & Naming](Code-Style-&-Naming.md) sets out for names.
- **Convert to one unit for each kind of quantity where data enters**, and back where it leaves.
  Inside, code never mixes units, and never compares or adds values in different ones.
- **Prefer a type that carries the unit over a bare number**, such as a duration type, so a mismatch
  fails in the build or a test.

---

## 🔤 Text & Encoding

**Decode bytes to text where they enter, work with text inside, and encode it where it leaves.**
Text has no meaning as bytes until you know the encoding, and a wrong guess corrupts it without an
error. This sequence shows where text changes form on its way through the code:

```mermaid
sequenceDiagram
  accTitle: Where text is decoded and encoded
  accDescr: Bytes arrive from a file, a socket or a database at the boundary. If they are valid UTF-8, the boundary decodes them and passes text to the code; if not, it reports an error. The code compares, counts and changes only text. On the way out, the boundary encodes the text as UTF-8 and writes the bytes.
  participant S as File, socket or database
  participant B as Boundary
  participant C as Code
  S->>B: Bytes
  alt Valid UTF-8
    B->>C: Text, decoded
  else Invalid sequence
    B->>C: An error to report
  end
  C->>C: Compare, count and change text
  C->>B: Text
  B->>S: Bytes, encoded as UTF-8
```

- **Use UTF-8 for every file, stream, database and protocol you control**, and name the encoding
  every time you read or write text. A default encoding depends on the machine, and differs between
  them.
- **Decode strictly where the bytes are data**: invalid UTF-8 is an error to report. Replace a bad
  sequence with U+FFFD only in text shown to a person, and never drop it in silence.
- **Count, cut and select text a person sees by grapheme cluster**, one character to a reader, as
  [UAX #29](https://www.unicode.org/reports/tr29/) defines it.

The length of a string depends on what you count:

| Unit             | What it counts                                                                   | Use it for                                                        |
| :--------------- | :------------------------------------------------------------------------------- | :---------------------------------------------------------------- |
| Byte             | Storage: UTF-8 takes one to four bytes for each code point                       | A limit of storage or the wire, cut only between characters       |
| Code unit        | What `length` gives in Java and JavaScript: one or two for each code point       | Indexes into those languages' strings, never a limit for people   |
| Code point       | Each Unicode code point, so `é` may be one or two                                | A rule defined over code points, such as an allowed character set |
| Grapheme cluster | What a reader sees as one character, such as `é` or an emoji joined from several | Counting, truncating and selecting text for people                |

- **Normalize text a person typed before you compare, search or key by it.** The same text can be
  stored as different code points, such as `é` as one or as `e` plus an accent, and only matches
  once both sides are in one form. Use NFC, as [UAX #15](https://www.unicode.org/reports/tr15/)
  defines it, by default.
- **Use the compatibility forms, NFKC and NFKD, only where a specification asks**: they erase
  distinctions that carry meaning.
- **Match without case by case folding, never by lowercasing.** Case folding treats `ß` as `ss`,
  as Python's `str.casefold()` does.
- **Change the case of an identifier, a key or a protocol word without a locale.** In a Turkish
  locale, Java's `"TITLE".toLowerCase()` gives `tıtle` with a dotless i, while
  `toLowerCase(Locale.ROOT)` gives `title`.
- **Sort text for people by the reader's locale**, with the Unicode Collation Algorithm, never by
  code point: Swedish sorts `ä` after `z`, and German sorts it as `a` or `ae`.

Validating input and encoding output for HTML, SQL or a shell belong to
[Security & Secrets](../operations/Security-&-Secrets.md).

---

## 🌍 Languages & Locales

**Store and send values in one fixed form, and format them for the reader's locale only to show
them.** A locale is a language and region, such as `de-DE`, named by a BCP 47 language tag.

- **Keep every string a user sees in a message catalog** once a product ships in more than one
  language, each looked up by a stable ID. No text for users is built in code.
- **Write each message as a whole sentence with named placeholders**, never joined from pieces.
  Word order differs between languages, and a translator can move a placeholder but not code.
- **Choose plural forms inside the message, by the language's plural rules** from Unicode CLDR,
  never by `count == 1` in code. CLDR names six forms, zero, one, two, few, many and other, and a
  language may use only one.
- **Use a message format built for this**, such as ICU MessageFormat, with each plural or select
  choice holding whole sentences.
- **Format numbers, dates, times and money with the platform's formatter for the reader's locale.**
  The number 123456.789 reads `123.456,79 €` as euros in German and `￥123,457` as yen in
  Japanese.
- **Pass the locale to every call that formats, parses or compares**, never relying on the machine's
  default locale.
- **Keep machine text free of locale**: data, files, logs and protocols use one form, such as RFC
  3339 and a `.` decimal point.

[Accessibility](Accessibility.md) owns marking a page's language, and
[Document Styling & Formatting](Document-Styling-&-Formatting.md#numbers-dates--times) owns how
documents write dates.

---

## ✅ Checks

What a tool can check, a tool checks:

- **A linter flags a date and time made with no zone**, such as Ruff's `DTZ` rules for Python,
  where the language has one.
- **Tests turn a warning about a missing encoding into an error**, such as Python's
  `EncodingWarning`, where the language has one.

Tests cover the cases these values fail on, with the clock, zone and locale fixed by each test:

- **Time**: a local time skipped and one repeated by a daylight saving change, a zone whose offset
  is not a whole hour, such as `Asia/Kolkata` at `+05:30`, and a date shown in a zone to the west.
- **Money**: a currency with no minor unit, such as `JPY`, one with three, such as `BHD`, an amount
  split into parts, and a rounding tie.
- **Text**: a combining accent, an emoji made of several code points, invalid UTF-8, and a string
  cut at its length limit.
- **Locales**: a language with more than two plural forms, and a locale with a comma as its decimal
  separator.

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): Build For The People Who Use It, the
  principle this standard carries out.
- [API Design & Versioning](API-Design-&-Versioning.md): how timestamps, amounts and other fields
  travel in an API.
- [Code Style & Naming](Code-Style-&-Naming.md): how a name carries its value's unit.
- [Testing Strategy](../distribution/Testing-Strategy.md): repeatable tests, with a clock, zone and
  locale the test controls.
- [Observability](../operations/Observability.md): the time and units on logs and metrics.
- [Security & Secrets](../operations/Security-&-Secrets.md): validating input and encoding output.
- [Accessibility](Accessibility.md): the language of a page, and of text for people.
- [Dependency Management](../operations/Dependency-Management.md): keeping the time zone database
  current, like any dependency.
- [Document Styling & Formatting](Document-Styling-&-Formatting.md): dates, times and encoding in
  documents.
- [Glossary](../references/Glossary.md): the terms this standard uses.

---

<div align="center">

**UTC and UTF-8 inside, the reader's locale at the edge.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
