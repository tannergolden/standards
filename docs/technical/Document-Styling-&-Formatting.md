<!--
title: '📝 DOCUMENT STYLING & FORMATTING'
description: 'How every Markdown document on this account is written, named, laid out and checked. Read it before you write, review or restyle a document.'
type: standard
keywords: [markdown, style guide, plain language, frontmatter, accessibility, alt text, readme, docs as code]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 📝 DOCUMENT STYLING & FORMATTING

<a name="top"></a>

**How every document on this account is written, named and laid out.**

_Say it plainly, say it once, and put it where the reader looks._

</div>

---

## 💡 What It Covers

Every Markdown document in every repository on this account follows this standard, whoever or
whatever writes it: READMEs, all of `docs/`, community health files and templates. A
repository's own documents may set another rule for its own files, and theirs then wins.

Three aims decide every rule below:

- **The reader finds what they came for, fast.** The point comes first, and documents share one
  shape, so nothing is learned twice.
- **Every reader can use it**: on a phone, in dark mode, through a screen reader, or as an AI agent
  reading the source.
- **It stays true without upkeep.** Each fact lives in one place, and nothing in the text dates by
  itself.

### How The Rules Are Worded

Most rules here are plain statements, such as "every code block names its language", and each one
binds. Where a rule needs a word for how strongly it binds, it uses one of these, in lowercase:

| Word                | Means                                                                       |
| :------------------ | :-------------------------------------------------------------------------- |
| **must**, **never** | A rule, as binding as a plain statement. A document that breaks it is wrong |
| **should**          | The default. Depart from it only for a reason you would give in review      |
| **may**             | A choice. Either way is right                                               |

### Files A Tool Reads First

Some files are read by a tool before a person, so they keep the tool's format. They depart from the
frontmatter, header and footer below as this table says, and follow every other rule here.

| File                                                                                                                                                                       | Frontmatter                       | Header and footer                                                                 |
| :------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------- | :-------------------------------------------------------------------------------- |
| The pull request template                                                                                                                                                  | None                              | None: GitHub pastes it into every new pull request                                |
| An issue template written in Markdown                                                                                                                                      | The `---` block GitHub reads      | None                                                                              |
| A file an AI tool loads, such as a skill's `SKILL.md` and the rest of its folder, anything under `.claude/`, and `*.agent.md`, `*.instructions.md` and `*.prompt.md` files | The `---` block its loader reads  | None: every line of it costs the agent context                                    |
| An agent instruction file: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` or `.github/copilot-instructions.md`                                                                      | None needed                       | As [Artificial Intelligence](../introduction/Artificial-Intelligence.md) sets out |
| A note in a notes repository                                                                                                                                               | Hidden, as below                  | None, and a Heading 1 in the note's own case                                      |
| Data: a test fixture, or a file `.gitattributes` marks `-text` or `linguist-generated`                                                                                     | Left exactly as its tool needs it | Left exactly as its tool needs it                                                 |

A notes repository's `README.md` pages and its community health files follow this standard in full,
and its root `AGENTS.md` follows
[Artificial Intelligence](../introduction/Artificial-Intelligence.md#-agent-instruction-files). The
repository may add rules of its own for its notes, such as the fields and types they carry.

---

## 🪶 Writing

### Write For The Reader

- **Know who reads it and what they came to do**, and write for that.
- **Put the point first**: the answer, the rule or the command, then the reasons, so a reader who
  stops early still has what they came for.
- **Give each document one job.** A tutorial teaches by doing, a guide gets a task done, a reference
  is looked up, and an explanation says why. Mixed together, each hinders the others (Diátaxis), so
  a standard states its rules and links the guide that walks through them.
- **Talk to the reader**: "you", the active voice and the present tense. Start each step with its
  verb: "Run `npm ci`."
- **One idea to a sentence**, in fewer than 26 words, and one topic to a paragraph of a few
  sentences.
- **Be specific**: name the file, the command, the setting and the number.
- **Define a term at first use**, or link the [Glossary](../references/Glossary.md). Spell out an
  abbreviation at first use, unless all readers know it, such as API or URL.
- **Use "they"** for a person whose pronouns you do not know.

### Plain Words

Write like a sharp person: direct, specific and clear. Choose the everyday word, and cut every word
that does no work. Stock phrasing marks text as machine-written and costs the reader's trust, so
none of these appears in a document, a commit message or a pull request:

- **Words**: delve, leverage (as a verb), utilize, robust, comprehensive, streamlined,
  cutting-edge, synergy, paradigm, holistic, actionable, empower, foster, harness, elevate,
  underscore, crucial, vital, notable, importantly, furthermore, moreover, additionally, in
  conclusion, it's worth noting, it's important to remember.
- **Habits**: restating the question before answering it; hollow affirmations ("great question",
  "certainly", "absolutely", "of course", "I'd be happy to"); padding before the point; bullets
  where prose would read better; and polished language that says nothing specific.

### Inclusive Words

- **Name what a thing does**: allowlist and denylist, primary and replica, main, placeholder, and a
  quick check, never a sanity check.
- **Address everyone**: "everyone" or "folks", never "guys".
- **Never call a step simple, easy or quick**, or do it simply, easily or quickly. A reader who is
  stuck hears that they should not be.

### Writing That Stays True

- **Say it once, and link to it.** A fact copied into two places disagrees with itself the day one
  of them changes. The owner of a fact is the one document, file or tool that defines it.
- **Leave out what dates**: counts, version numbers, and words such as new, now, currently, latest,
  soon and recently. Only release notes, which carry their date, use them. Where a version matters,
  pin it in the file that sets it, and link there.
- **Describe what a thing does** before where it sits in a menu, which moves more often.
- **A change and the documents it affects land in the same pull request.**
- **Research carries the date it was last checked**, and is checked again before anything new rests
  on it.

### Numbers, Dates & Times

- **Dates**: `6 December 2026` in prose and ISO 8601, `2026-12-06`, in data and names. Never
  `12/6/2026`, which reads two ways.
- **Times of day**: the 12-hour form with am or pm, `3:30 pm`, with a time zone where readers span
  more than one.
- **No em dash** (U+2014), anywhere: use a comma, a colon, parentheses or a spaced hyphen ( - ).

---

## 📇 Frontmatter Metadata

Every Markdown document opens with frontmatter that tells a reader, above all an AI agent, what the
document is before the body is read: what it covers and when to read it, how to treat it, which
words find it, and whether it still holds. It is wrapped in an HTML comment:

```markdown
<!--
title: '📝 DOCUMENT TITLE'
description: 'What this document covers, and when to read it, in one or two specific sentences.'
type: guide
keywords: [search term, another name, acronym]
-->
```

**Never fence it with `---`.** GitHub renders a `---` block as a table at the top of the page, so
the first thing every reader sees is bookkeeping. The comment is invisible on GitHub, and the YAML
inside it is the same.

| Field         | Required | Rule                                                                                                                                                                                           |
| :------------ | :------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `title`       | Yes      | The document's title, exactly as its Heading 1 shows it                                                                                                                                        |
| `description` | Yes      | One or two specific sentences: what the document is, and when to read it. Never the title again, and never generic                                                                             |
| `type`        | Yes      | What kind of document this is, from the table below                                                                                                                                            |
| `keywords`    | No       | Up to eight lowercase search terms the title lacks: other names, abbreviations, the words someone would type looking for it                                                                    |
| `status`      | No       | Left out while the document holds. `draft` before it applies, `deprecated` once it should no longer be followed, `archived` when it is kept only as history. An agent reads it last, if at all |

| `type`      | The document is                                                     | A reader                                  |
| :---------- | :------------------------------------------------------------------ | :---------------------------------------- |
| `index`     | A README that maps its folder                                       | Finds their way from it                   |
| `guide`     | How something works, or how to do something                         | Follows it to do the task                 |
| `standard`  | Rules the reader must follow                                        | Obeys it                                  |
| `reference` | Something to look up: a catalog, a glossary, a table of values      | Consults it                               |
| `record`    | A dated account: a decision, a research log, a postmortem, a design | Reads it for the reasoning, at its status |
| `template`  | A fill-in document, to be copied                                    | Copies it, and never follows it as it is  |

- **The delimiters are `<!--` and `-->`**, each alone on its line, with `<!--` on the file's first
  line.
- **The body is YAML**, one field to a line, strings in single quotes and lists inline as `[a, b]`.
  Nothing nests, and nothing inside contains `-->`, which would end the comment early.
- **A field one kind of document needs stays on that kind.** A record or a template may add the
  fields its kind needs, each defined once in its template: a decision record carries its `status`
  as `Proposed`, `Accepted`, `Rejected`, `Superseded` or `Deprecated`, with its `date`; a research
  log carries the date it was `verified`. A copy of a template changes its `type` to its own.
- **No field repeats what the path or git already records**: the folder, the author or the date of
  the last change.

---

## 📁 File Naming & Title Case

- **Names under `docs/` are Capitalized-Kebab**: every hyphen-separated word capitalized, as in
  `Branching-Strategy-&-Workflow.md`. Never spaces, never underscores, never all capitals and never
  all lowercase.
- **`&` stands for "and"** in names, titles and headings: `Pull-Requests-&-Code-Reviews.md`. Other
  punctuation is dropped. Quote a path that holds `&` in a shell, or the shell runs it in the
  background.
- **Abbreviations keep their case**: `ADR.md`, `CI-CD-Pipelines.md`, `GitHub-Concepts-Recap.md`.
- **A name a platform or tool fixes keeps its form**: `README.md`, `CONTRIBUTING.md`,
  `CODE_OF_CONDUCT.md`, `pull_request_template.md`, `ISSUE_TEMPLATE/`, `AGENTS.md`, `_config.yml`,
  and a Python module, which cannot hold a hyphen. Outside those, no name anywhere in a repository
  uses `_` as a space.
- **A fill-in document lives in `docs/templates/`**, carries `type: template`, and never has
  "template" in its name: `Implementation-Plan.md`.
- **The title and Heading 1 are in capitals**: `🔒 BRANCH PROTECTION`. An agent instruction file uses
  mixed case: `🤖 Agent Instructions`.
- **Every repository's `docs/README.md`, the index of its documentation, is titled
  `📚 DOCUMENTATION`** in its frontmatter and its Heading 1. The same title in every repository
  lets a reader find the index wherever they are, and keeps documents uniform across repositories.
- **Capitals stop at the title**: no sentence is written in them, and they never mark emphasis.
- **Every other heading capitalizes each word**: `## 🚀 Quick Start`, `### Writing That Stays True`.
- **A rename updates every link to it in the same change**, in every form: as written,
  `%20`-encoded, `%26`-encoded and `&amp;`-escaped.

---

## 🧱 Header Composition

Every document opens with this centered block, after its frontmatter:

```markdown
<!-- markdownlint-disable MD041 -->

<div align="center">

# 🚀 DOCUMENT TITLE

<a name="top"></a>

**One sentence that says what the document is.**

_A principle that belongs to this document alone._

</div>

---
```

| Element                    | Rule                                                                                                                      |
| :------------------------- | :------------------------------------------------------------------------------------------------------------------------ |
| **The lint suppression**   | Lets the block come before Heading 1. Left out where the repository's markdownlint settings turn MD041 off for every file |
| **`<div align="center">`** | Centers the block: GitHub strips inline styles and keeps `align`                                                          |
| **Heading 1**              | One emoji, then the title in capitals. It is the document's only Heading 1                                                |
| **The top anchor**         | Where the footer's link returns to. It is a `name` anchor, because GitHub strips `id`                                     |
| **The description**        | Bold, one sentence on one rendered line: about 90 characters at most, and longer than the tagline                         |
| **The tagline**            | Italic: a principle of this document, which no other document could carry                                                 |

- **The description and the tagline end in a full stop.** Without one, markdownlint's MD036 takes a
  line of bold or italic text for a heading.
- **The description stays on one line**: one that wraps turns the centered block into an uneven
  stack the eye skips.
- **No document carries badges.**

---

## 🏁 Footer Composition

Every document ends with this block, from the rule above it to the closing tag:

```markdown
---

<div align="center">

**A closing line that belongs to this document alone.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
```

- **The closing line** is the document's point in a few words, unique to it, and ends in a full
  stop. Never "End of file".
- **The credit line** is the same on every page.
- **Only the root README states the rights**, after the credit: `All rights reserved.` where the
  repository has no license, or `Distributed under the terms in [LICENSE](/LICENSE).` where it has
  one. A link that starts with `/` resolves from the repository root on any branch, in a fork and
  after a rename. Other documents carry the credit alone, so a change of license touches one file.
- **An agent instruction file** ends with the closing line and the link back to the top, and no
  credit.

---

## 🧩 Markdown Elements

### Headings

- **One Heading 1**, in the header. Sections start at Heading 2, and no level is skipped: a Heading
  4 sits under a Heading 3.
- **A `---` rule comes before every Heading 2**, with a blank line above and below it.
- **Each Heading 2 starts with one emoji**, chosen for its meaning, and headings below it carry
  none. A screen reader reads the emoji's name aloud, so one is the limit, and it never stands in
  for a word. The same meaning takes the same emoji in every document:

  | Emoji | For a section about                         |
  | :---- | :------------------------------------------ |
  | 💡    | What a thing is, and why it exists          |
  | 🚀    | Getting started, running or releasing       |
  | 🧭    | Scope, and where to go next                 |
  | 📦    | What a folder or package holds              |
  | 🔧    | Settings and configuration                  |
  | 🌿    | Branches, commits and the rest of git       |
  | ✅    | Checks, and what done looks like            |
  | 🚫    | What not to do                              |
  | 🔐    | Security, secrets and access                |
  | 🤖    | AI and automation                           |
  | 🧯    | Troubleshooting and recovery                |
  | 🔗    | Links to other documents: always `See Also` |

- **Every heading is unique in its document**, so its anchor is too. GitHub makes the anchor by
  lowercasing the heading, dropping punctuation and emoji, and turning each space into a hyphen:
  `## 🚀 Quick Start` becomes `#-quick-start`. An emoji written with the variation selector U+FE0F,
  such as ⚙️ or 🛠️, leaves `%EF%B8%8F` in the anchor, so a heading others link to uses an
  emoji without one.
- **No table of contents is kept by hand.** GitHub draws one from the headings, and one kept by hand
  goes stale.
- **Renaming a heading breaks every link to its anchor.** Search for the old anchor first.

### Links

- **Link text says where the link goes**, read on its own:
  [Branch Protection](../operations/Branch-Protection.md), never "click here", "this page" or a
  bare address. Two links with the same text go to the same place.
- **Inside a repository, link relatively**: `../operations/Branch-Protection.md`. It works on every
  branch, in a fork and after a rename.
- **Into another repository, link with `blob/HEAD/`**, which follows that repository's default
  branch: `https://github.com/tannergolden/.github/blob/HEAD/README.md`. Pin a tag or a commit only
  when the link must never move.
- **Link outside rarely**: only where the reader needs the source a rule adopts, and only to a
  permanent, versioned address, such as an RFC, a W3C Recommendation or a versioned specification.
  Otherwise name it in words; for GitHub, name the menu path instead.
- **See Also links related documents only**, never a list of outside sources, which goes stale.
- **Never link or name a private repository** in a public one.

### Code

- **Every code block names its language**: `bash` for commands, the file's own language for its
  contents (`yaml`, `json`, `python`), and `text` for output and for trees of files. Never `txt`,
  which GitHub highlights as an ad-blocking filter list.
- **A command carries no prompt** (`$`, `>` or `%`), so it can be copied and run as it is. Its
  output goes in a block of its own, below it.
- **A value to replace is a placeholder in angle brackets**, `<branch-name>`, kept inside code, and
  the text says what goes there.
- **Inline code marks what is typed or read literally**: a file, a path, a command, a key, a value.
  It never marks emphasis.
- **A comment goes on the line above the code it explains.**

### Lists & Tables

- **A numbered list for steps in order**, a bulleted list for everything else, and a table when each
  item has the same three or more attributes. A one-column table is a list, and a list has at least
  two items.
- **List items share one form**: all sentences, or all fragments.
- **A table has a header row**, its first column names the row, and text aligns left, numbers right.
  No layout tables, and no empty cells.
- **A task list (`- [ ]`) in a file cannot be ticked.** GitHub draws its boxes disabled there, and
  lets a reader tick them only in an issue, a pull request or a comment, so a task list in a file is
  a checklist to copy into one of those.

### Short Last Lines

A document is judged as GitHub renders it, not as its source reads. The source wraps at about 100
characters, but the page wraps at the reader's width, so read the rendered page, in the file view
or the pull request's rich diff, before it merges.

- **No paragraph or list item ends on a last line of one to six words** at desktop width. Tighten
  it to lose that line, or lengthen it a little so the last line carries weight, never with filler
  or by dropping a needed fact.
- **A list item that runs a few words past one line is tightened to fit on one.**

### Alerts

GitHub draws five alerts. Use one only where a reader who missed it would be worse off: one or two
in a document, never two in a row, and never inside another element, where GitHub cannot draw it.

| Alert          | For                                            |
| :------------- | :--------------------------------------------- |
| `[!NOTE]`      | What a reader should know, even while skimming |
| `[!TIP]`       | A better or easier way to do something         |
| `[!IMPORTANT]` | What a reader needs to succeed                 |
| `[!WARNING]`   | What needs attention now, to avoid a problem   |
| `[!CAUTION]`   | The risk or the harm of an action              |

### Collapsed Sections

A `<details>` block may hold long output, a full configuration or detail most readers skip. Its
`<summary>` says what is inside, and a blank line after it lets the Markdown inside render. Never
collapse a step a reader must follow, or a rule.

### Keys & Interface Labels

- **Keys in `<kbd>`**, one to a key: <kbd>Ctrl</kbd>+<kbd>C</kbd>.
- **Labels in an interface in bold**, a path through them with `>`: **Settings > Rules >
  Rulesets**.

### Images & Media

- **Every image carries alt text** that says what the image tells the reader here, not that it is an
  image. An image that adds nothing takes empty alt text, `![](...)`, so a screen reader skips it.
- **A chart, a diagram or a screenshot that says more than a sentence can** keeps its alt text short
  and is described in full beside it.
- **Text stays text.** A screenshot never holds the only copy of a command, a setting or an error.
- **An image reads in light and dark mode**: a `<picture>` with a source for
  `prefers-color-scheme: dark`, or one that works on both.
- **Nothing moves for more than five seconds, and nothing flashes more than three times a second.**
  An animation stops within five seconds, or the steps are shown as still images.
- **Images live in the repository**, under `assets/` or beside their document: SVG for drawings and
  diagrams, PNG or WebP for screenshots, and JPEG or WebP for photographs.

### Diagrams

- **Draw one only where a reader would otherwise build the picture in their head**, such as a
  process that branches or loops, or the states a thing moves through. Keep to a few in a document,
  and never redraw a table or a short list.
- **Draw diagrams in Mermaid**, in a `mermaid` code block, so GitHub renders them and git can diff
  them.
- **Choose the type that fits the content**: `flowchart` for a process, `sequenceDiagram` for an
  exchange between parties, `stateDiagram-v2` for states, `gitGraph` for branches and merges,
  `timeline` or `gantt` for a schedule, `quadrantChart` for two axes and `pie` for a proportion.
  Never `mindmap`, which cannot carry `accTitle` and `accDescr`.
- **Every diagram carries `accTitle` and `accDescr`**, and a sentence before it says what it shows.
  A rule never lives only in a diagram.
- **Flows run left to right (`flowchart LR`), hierarchies top down (`flowchart TD`)**, with the
  standard shapes and no styling of their own.
- **A formula goes in a `math` code block**, which GitHub renders from LaTeX, rather than in a
  diagram or an image.

### Generated Blocks

A block between a generator's markers, such as an index a script writes, belongs to its generator:
change its source and generate it again. Never edit inside the markers by hand; the text around them
is free.

---

## 🔣 Characters & Encoding

- **UTF-8 without a byte order mark**, with LF line endings, one newline at the end of the file and
  no space at the end of a line. A line break inside a paragraph is `<br />`, never two trailing
  spaces, which no one can see.
- **Emoji and symbols as characters**, never HTML entities, which no reader of the source can read.
- **No invisible characters**: no zero-width space, and no bidirectional control, which can make
  text display in a different order than it runs. A zero-width joiner belongs only inside an emoji.
- **Text decoded with the wrong encoding is fixed on sight**: `Ã©` for é, `â€™` for ’.

---

## ✅ Checking A Document

What a tool can check, a tool checks. Before a document merges, it passes:

| Tool         | Checks                                                                                                                                  |
| :----------- | :-------------------------------------------------------------------------------------------------------------------------------------- |
| Prettier     | The formatting. `proseWrap` stays at `preserve`, so every line keeps its wrapping                                                       |
| markdownlint | The structure: headings, lists and code blocks. Line length (MD013) and inline HTML (MD033) are off, for the centered header and footer |
| lychee       | Every link and anchor, resolving `/` from the repository root                                                                           |
| typos        | The spelling                                                                                                                            |
| Vale         | Optionally, the plain words                                                                                                             |

A person checks the rest in review, reading the document rendered in the rich preview of the pull
request's changed files: that the description says when to read it, that the writing is plain, that
no paragraph or list item ends on a short last line, that the closing line belongs to it alone, and
that every claim still holds.

---

## 🔗 See Also

- [Documentation](../README.md): every standard on this account.
- [Artificial Intelligence](../introduction/Artificial-Intelligence.md): how an agent instruction
  file is laid out.
- [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md): how a change to
  a document is reviewed.
- [Glossary](../references/Glossary.md): the terms these documents use.

---

<div align="center">

**Written once, read by everyone after.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
