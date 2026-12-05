<!--
title: '📝 DOCUMENT STYLING & FORMATTING'
description: 'The binding specification for documentation styling, from headers and badges to footers.'
type: standard
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 📝 DOCUMENT STYLING & FORMATTING

<a name="top"></a>

**The binding specification for documentation styling, from headers and badges to footers.**

_One visual language. Zero deviation._

</div>

---

## 🎯 Directives & Intent

Our documentation is more than just text; it is a **visual engine** designed for both human readability and Artificial Intelligence ingestion. Every file must follow a predictable, centered header pattern to ensure a premium, unified experience.

### Mandatory Standard

**All newly generated documentation** - whether created by human contributors or AI agents - **MUST** strictly adhere to the styling, formatting, and structural patterns defined in this guide.

- **Approved vocabulary**: Every visual element detailed herein (Headers, Badges, Tables, Alerts, Footers, Diagrams, Interactive Elements) is explicitly approved for use. Use the ones a document needs; none of them is mandatory on its own.
- **Consistency over decoration**: Where you use an element, follow the form defined here rather than inventing a variant. A change to the form belongs in this specification first.

### What Is Enforced Mechanically, And What Is Not

This repository has no configurable style profile and no `docs-style` checker.
What it does have is `self-checks.yml`, which runs `make lint-docs` on every
pull request, every push to `Development` and once a week, so the column below
says where each rule is actually checked, and admits where the answer is
nowhere:

| Rule                              | Checked by                                                                         |
| :-------------------------------- | :--------------------------------------------------------------------------------- |
| Machined indexes match the tree   | `.github/scripts/update-doc-indexes.py`, via `make lint-docs` and `auto-index.yml` |
| Label reference matches registry  | `.github/scripts/update-label-docs.py --check`, via `make lint-docs`               |
| Spelling                          | `typos`, in `ci.yml`, in consuming repositories                                    |
| Links resolve                     | `lychee`, in `ci.yml`, in consuming repositories                                   |
| A drawn block matches its data    | Each kit's check mode, in consuming repositories                                   |
| Frontmatter: form, fields, values | `.github/scripts/check-frontmatter.py`, via `make lint-docs` and `ci.yml`          |
| A description says when to read   | Convention. Upheld by review                                                       |
| No `_` as a space in a filename   | Convention. Upheld by review                                                       |
| Plain words                       | Convention. Upheld by review, and by DOC-003 for agents                            |

Everything else in this specification - the badges, the centered headers, the
taglines, the fully-capped titles - is **convention, followed by hand**. It is
written down so it stays consistent, not because something rejects a document
that departs from it. Where a rule protects meaning rather than appearance, it
is in the table above.

### Core Principles

- **Visual Impact**: Use centered headers and high-contrast badges to create a high-fidelity feel.
- **Artificial Intelligence Optimization**: Keep structures machine-readable while maintaining aesthetic appeal.
- **Standards Enforcement**: Adhere strictly to the defined "these standards" for document composition. The subset a machine can verify is listed above, with the script that verifies it; the rest is upheld by writing it down and following it.

### Plain Words

Write like a sharp person: direct, specific and clear. Stock phrasing marks text as
machine-written and costs the reader's trust, so none of these appears in a document, a commit
message or a pull request:

- **Words**: delve, leverage (as a verb), utilize, robust, comprehensive, streamlined,
  cutting-edge, synergy, paradigm, holistic, actionable, empower, foster, harness, elevate,
  underscore, crucial, vital, notable, importantly, furthermore, moreover, additionally, in
  conclusion, it's worth noting, it's important to remember.
- **Habits**: restating the question before answering it; hollow affirmations ("great question",
  "certainly", "absolutely", "of course", "I'd be happy to"); padding before the point; bullets
  where prose would read better; and language that sounds polished but says nothing specific.

Agents meet this list through DOC-003 in tannergolden/intelligence's universal rules. Nothing
checks it mechanically yet, so it is upheld by review.

---

## 📁 File Naming & Title Case

Documentation names are **Capitalized-Kebab, always** - these are substance rules, upheld by review:

- **Filenames** under `docs/` capitalize every hyphen-separated word - `Branching-Strategy-&-Workflow.md`, like `Example.md` - never `EXAMPLE.md`, never `example.md`, never spaces, never underscores (`RESEARCH_LOG.md` ❌). The conjunction is always the ampersand: write the word `And` as `&` (`Pull-Requests-&-Code-Reviews.md`, never `Pull-Requests-And-Code-Reviews.md`); drop parentheses. Established acronyms keep their casing: `ADR.md`, `CI-CD-Pipelines.md`, `GitHub-Concepts-Recap.md`.
- **Fully upper or fully lower only where the platform requires it**: `README.md` as a directory index, GitHub's community-health and template names (`CONTRIBUTING.md`, `pull_request_template.md`, `ISSUE_TEMPLATE/config.yml`), discussion forms that must match their category slugs, and tool-required names (`_config.yml`). Everything with a free choice of name is Capitalized-Kebab.
- **No `_` as a space, anywhere in the repository**: the checker walks the **entire tree** - scripts, configs, workflows, everything - and rejects any file or directory name with an internal underscore. The only exceptions are names a platform or language fixes: GitHub magic files (`pull_request_template.md`, `CODE_OF_CONDUCT.md`, `ISSUE_TEMPLATE/`), leading-underscore tool names (`_config.yml`, `_typos.toml`, `_layouts/`), and Python modules that must stay importable because module names cannot contain hyphens.
- **Templates take their name - and their nature - from their folder**: in a repository generated from the template, every fill-in document (one carrying bracketed `REPLACE_ME`-style placeholders or either-or choices) lives under `docs/templates/`, and the location **is** the contract - so those files carry no in-file "this is a template" directive beyond `type: template` in their frontmatter, which a copy changes to its own type. They take the template's later fixes only when the owner runs 🔄 Template Sync, and not at all once switched off in `.github/template-sync`; a document made from one is the owner's and is never touched. Files inside `docs/templates/` never contain the word "template" in their name: `Implementation-Plan.md`, not `Implementation-Plan-Template.md`.
- **Titles and H1s are FULLY CAPPED, with `&` as the conjunction**: `📝 DOCUMENT STYLING & FORMATTING` - never the spelled-out word `AND`. The filename stays Capitalized-Kebab while the display title carries the spec's visual weight. (`AGENTS.md` and the AI router files keep their Title-First mixed case.) Unlike the filename rules above, title capping is an **aesthetic** rule and is not machine-checked.
- **Renames ripple**: changing a filename means updating every reference to it across the repository in the same change - raw, `%20`-encoded, and `&amp;`-escaped forms alike.

---

## 🗂️ Machined Indexes

Lists that carry the `AUTO-INDEX` markers are **generated, never hand-maintained**: the distribution hub's category lists and the glossary's index here, and in a repository generated from the golden path template, every folder's file log, which in `docs/adrs/` doubles as the decision index. Lists without markers, the docs-home index and the workflow hub among them, remain hand-curated, and the Distill-Lessons prompt sweeps them for drift. Content between the markers is machine-owned:

```markdown
<!-- AUTO-INDEX:BEGIN dir=<path> style=<list|table|records|log> -->
<!-- AUTO-INDEX:END -->
```

`dir=` is a path under `docs/`, or, written as `.`, `./sub` or `../sibling`, a path from the folder the block sits in: the form that keeps working wherever the file is copied, and in a repository with no `docs/` at all. `exclude=` takes file names or glob patterns.

| Style     | Draws                                                                                                       |
| :-------- | :---------------------------------------------------------------------------------------------------------- |
| `list`    | A bullet list of the documents in `dir`, labelled from their filenames, the title's emoji as a hex entity   |
| `table`   | The same documents as a numbered table, each with its frontmatter description                               |
| `records` | A tracking table of a record shelf: one column per `fields=` key, read from each record's frontmatter       |
| `log`     | A **folder log**: every file and folder directly inside `dir`, folders first, each with its own description |

A folder log describes each entry by what the entry says about itself: a folder by its README's frontmatter description, or, with no README, by the note named after the folder that a vault gives it, a document by its own, a script by its docstring, a form by its `description:`, and anything else by its leading comment. An entry that cannot carry a description, such as an image, keeps the one written in its row, and that cell is the only text inside the markers a person ever writes. `fields=name,on` adds a column for a YAML file's `name:` and for a workflow's triggers, and any other key a column read from each document's frontmatter: `fields=status,date,evidence` is how a folder of decision records logs each one's status, date and evidence.

`.github/scripts/update-doc-indexes.py` regenerates every block from the tree. Run `python3 .github/scripts/update-doc-indexes.py --write` after adding, renaming, or removing a doc, and `--check` to fail on a stale index, so an index need never silently disagree with the tree. `--tree` widens the search from `docs/` to every Markdown file in the repository, which is how a consuming repository runs it: the golden path template ships an `auto-index.yml` stub that calls the reusable `auto-index.yml` here after every push to the default branch, and that workflow proposes whatever changed as one evolving pull request. Never edit between the markers by hand - edit the surrounding prose freely.

---

## 🗂️ Frontmatter Metadata

Every Markdown document MUST open with frontmatter that tells a reader, above all an AI agent, what
the document is before the body is opened: what it covers and when to read it, how to treat it,
which words find it, and whether it still holds. It is **wrapped in an HTML comment**:

```markdown
<!--
title: '📝 DOCUMENT TITLE'
description: 'What this document covers, and when to read it, in one or two specific sentences.'
type: guide
keywords: [search term, another name, acronym]
-->
```

> [!IMPORTANT]
> **Frontmatter is always hidden. Never use `---` fences.** A document fenced
> with `---` renders its metadata as a **visible table at the top of the page**
> on GitHub - the first thing every reader sees is a block of machine
> bookkeeping rather than the document. The comment form is invisible when
> rendered, identical when parsed, and byte-for-byte the same YAML inside.
>
> This is not a preference about neatness. GitHub is where these documents are
> actually read, and a static-site generator that wants `---` fences is a
> generator that can be configured to read the comment form instead. The
> renderer nobody configures wins.

| Field         | Required | Rule                                                                                                                                                                                                                 |
| :------------ | :------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `title`       | Yes      | The document's display title, as its Heading 1 shows it                                                                                                                                                              |
| `description` | Yes      | One or two specific sentences: what the document is, and when to read it. Never the title again, never generic. Every folder log shows it, so each README becomes a map an agent can route by                        |
| `type`        | Yes      | What kind of document this is, from the six below                                                                                                                                                                    |
| `keywords`    | No       | Up to eight lowercase search terms that are not already in the title: other names, acronyms, the words someone would type looking for this document. Subject matter goes here, never into a new field                |
| `status`      | No       | Left out while the document holds. `draft` before it applies, `deprecated` once it should no longer be followed, `archived` when it is kept only as history. An agent reads a document with a status last, if at all |

| `type`      | The document is                                                      | An agent                                  |
| :---------- | :------------------------------------------------------------------- | :---------------------------------------- |
| `index`     | A README that maps its folder                                        | Finds its way from it                     |
| `guide`     | How something works, or how to do something                          | Follows it to do the task                 |
| `standard`  | Rules the reader must follow                                         | Obeys it                                  |
| `reference` | Something to look up: a catalogue, a glossary, a table of values     | Consults it                               |
| `record`    | A dated account: a decision, a research log, a post-mortem, a design | Reads it for the reasoning, at its status |
| `template`  | A fill-in document, to be copied                                     | Copies it, and never follows it as it is  |

**A field one kind of document needs stays on that kind.** A record or a template may add the fields
its kind needs, each defined once in its template: a decision record carries `status` as `Proposed`,
`Accepted`, `Superseded` or `Deprecated`, with its `date` and `evidence`; a research log carries
`verified`, `focus` and `decision`. A folder log can draw them as columns with `fields=`. Every other
type carries the five fields above and no more. A copy of a template changes its `type` to its own.
A field that would only repeat what the path or git already records - the folder, the author, the date
of the last change - is never added.

- **The delimiters are `<!--` and `-->`**, each alone on its own line, opening the file with no
  blank line before them.
- **The body is YAML**, one field to a line, with a list written inline as `[a, b]`. Nothing nests.
- **No `-->` inside the block**, which would terminate the comment early. In practice nothing
  legitimate in a title, description, or keyword contains it.
- **Exemption**: `.github/pull_request_template.md` carries no frontmatter **and no decorative header/footer** - GitHub inserts the template verbatim into every new pull-request body, where frontmatter, badges, and taglines would appear as noise. Only the integrity rules (encoding, prompt hygiene, alt text) apply to it. A Markdown issue template is read the same way and keeps the `---` block GitHub asks of it.
- **Exemption**: files an AI tool loads in its own format - `SKILL.md` and every file in its folder, anything under `.claude/`, `*.agent.md`, `*.instructions.md`, `*.prompt.md`, `*.chatmode.md`, and any agent definition whose `---` block names it - open with the `---` YAML frontmatter their loaders read, **and carry no decorative header/footer**. A loader reads frontmatter only from a `---` fence on the first line, so the comment form would leave the skill without a name or description, and every line is loaded into the agent's context, where a header is cost without meaning. A skill's folder carries no `README.md` for the same reason: it would ship with the skill. Only the integrity rules (encoding, prompt hygiene, alt text) apply to them.
- **Exemption**: an agent instruction file - `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md` - may leave frontmatter out, because its tool loads every line of it into every session, where frontmatter helps nobody find anything. One that carries frontmatter, as the `AGENTS.md` [tannergolden/intelligence](https://github.com/tannergolden/intelligence) delivers does, follows this section.
- **Exemption**: the notes of a vault, a repository of notes such as a BRAIN, open with the hidden frontmatter like every document, **but carry no decorative header, footer or fully-capped title**: an agent reads a note and a search finds it, so its single Heading 1 and its body are the whole page. The vault's `README.md` pages, its root `AGENTS.md` and its community health files follow this specification in full, and a vault may add rules of its own for its notes, such as fields of a kind or the types they use.
- **Exemption**: a test fixture is data, kept exactly as its test needs it; a file `.gitattributes` marks `-text` is data git keeps byte for byte, such as a file waiting at a vault's Inbox until it is sorted, which the repository validator does not read as text either; and a file it marks `linguist-generated` belongs to the generator that writes it.

`.github/scripts/check-frontmatter.py` checks every rule above a machine can: the hidden form, the required
fields, the fields and values allowed, and the keyword limits. Whether a description really says when
to read its document is left to review. `make lint-docs` runs the check here, and `ci.yml` runs it in
every repository as **🗂️ Check Frontmatter**, inside `🧪 Lint, Test & Build`. Its `frontmatter` input
decides what a broken document does there: `enforce` fails the job, `warn` (the default while
repositories adopt this section) reports each problem and passes, `synced` fails the job for a
document Template Sync keeps current in that repository and reports the rest, holding every document
where there is no `.github/template-sync.lock`, and `off` skips the check.

---

## 🧱 Header Composition Matrix

Every primary documentation file (README, major guides) MUST use the following centered header block.

> [!NOTE]
> Artificial Intelligence Documentation (`AGENTS.md`, `CLAUDE.md`, etc.) follows a specialized "Title-First" structure detailed in the [Artificial Intelligence Documentation Structure](#-artificial-intelligence-documentation-structure) section.

### Structure Specification

```markdown
# [Emoji] [Title]

<a name="top"></a>

**[One-line description in bold.]**

_[Tagline in italics.]_

[Badges]
```

| Element               | Specification                         | Description                                                                                                                                                                                                                   |
| :-------------------- | :------------------------------------ | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Lint Suppression**  | `<!-- markdownlint-disable MD041 -->` | Required as the first line after the frontmatter comment, allowing the centered `div` before Heading 1, unless the repository's root `.markdownlint.json` turns MD041 off for every file, as the golden path template's does. |
| **Div Open**          | `<div align="center">`                | Centers all contained elements.                                                                                                                                                                                               |
| **Emoji + Heading 1** | `# 🚀 Feature Name`                   | The primary document title.                                                                                                                                                                                                   |
| **Top Anchor**        | `<a name="top"></a>`                  | Enables the "Back to Top" footer links.                                                                                                                                                                                       |
| **Description**       | `**Bold Text**`                       | **One sentence, on one rendered line.** Aim for 90 characters or fewer, and keep it longer than the tagline beneath it.                                                                                                       |
| **Tagline**           | `_Italicized Text_`                   | **Unique Requirement:** A high-level principle specific to _this_ file. Do not reuse generic taglines.                                                                                                                        |
| **Badges**            | Shields.io Images                     | **Optional.** If a document carries them, the palette and placement rules below apply.                                                                                                                                        |
| **Div Close**         | `</div>`                              | Closes the centered block, after the badges where there are any.                                                                                                                                                              |

> [!NOTE]
> **The description is one line because it is read as a masthead, not as prose.** A
> description that wraps pushes the tagline down, turns the centered block into an
> uneven stack, and reads as a paragraph the eye skips on its way to the content.
> Say what the document is in a single line; the document itself says the rest.

> [!NOTE]
> **A drawn header satisfies this matrix.** A root `README.md` may open with
> the block the [Markdown Kit](https://github.com/tannergolden/markdown) draws between
> `<!-- markdown:header:start -->` and its end marker, in place of the typed
> masthead. The block carries the lint suppression and the top
> anchor itself, and the sheet letters the title, the description and the
> tagline from what GitHub knows about the repository, with its figures ruled
> along the foot. Every rule above about what those three say still binds,
> except the description's length: the sheet's description is the
> repository's description on GitHub, and that runs to
> [about 150 characters over two lines](#the-repository-description).
> [Drawn Pages](#%EF%B8%8F-drawn-pages) says how.

---

## 🎨 Badge Visual Standards

To maintain a consistent visual language, badges must adhere to a strict color palette. We distinguish between **Static** (Black Label) and **Dynamic** (Gold Label) badges.

### Agnostic Configuration

To ensure the repository template remains portable and new documentation does not break when cloned, use the following linking strategies:

- **Static Badges**: Use **Relative Paths** (e.g., `./`, `../../LICENSE`, `../distribution/`) for the link target. This ensures the badge works immediately upon cloning, regardless of the folder name.
- **Dynamic Badges**: Use **Placeholders** for external API calls. Replace `[OWNER]` and `[REPO]` with your actual GitHub details during the project initialization phase.

### Global Parameters

> [!IMPORTANT]
> **Badges are drawn, not fetched.** A badge served from `img.shields.io` is a
> third-party request on every page view, and a dependency on someone else's
> uptime for your README to render. Committed SVGs avoid both. The renderer
> this specification describes is the [Markdown Kit](https://github.com/tannergolden/markdown): a
> repository's stub calls it at `@v1`, lists its badges under `badges:` in
> `.github/markdown.yaml`, and the kit commits the SVGs it draws, the static
> ones into `assets/badges/static/` and the live ones into
> `assets/badges/dynamic/`. Called, never copied, like every other standard
> here.

**Everything the kit can draw is approved for use.** Any style, any icon and
any color token published in the kit's registries may be used in any
document on this account. There is no shorter approved list to consult and no
permission to ask for: if the kit renders it, it is in the vocabulary.

| Vocabulary       | Count | Definitive source                                               |
| :--------------- | ----: | :-------------------------------------------------------------- |
| **Styles**       |     6 | `STYLES` in `src/domain/badges/classic.py`                      |
| **Icons**        |    64 | `ICONS` in `src/domain/palette.py`, or `markdown-kit icons`     |
| **Color tokens** |    64 | `PALETTE` in `src/domain/palette.py`, or `markdown-kit palette` |

Those counts are the ones published at the time of writing, and they are the
weaker statement. **The registries are the source of truth**, so a token or
glyph added to the kit is approved here the moment it ships, without this
document changing. A table copied into prose only goes stale, which is why the
kit prints them, `markdown-kit icons` and `markdown-kit palette`, and why the
numbers above carry a source rather than a list.

Those two commands print every icon and every token with its own name, so
pick by name and copy it. A page drawn in a print carries the styles'
**blueprint twins**, plates lettered in the same prints its sheets are drawn
in; [Drawn Pages](#%EF%B8%8F-drawn-pages) says how the parts fit together.

Three constraints survive that freedom, and only three. Each is semantic
rather than decorative, which is why it is a rule and not a preference:

1. **Documentation headers keep `style: for-the-badge`.** The header matrix
   above is a fixed visual language, and a header in another style breaks the
   uniformity that makes these documents scannable. The other five styles
   exist for surfaces outside that matrix: body rows, dashboards, generated
   reports, tables of many badges.
2. **A gold label obeys the traffic-light rule** (below). A dynamic-health
   badge uses color to carry a status, so its message color is not free.
3. **The four header slots keep their colors** where a header carries the
   conventional set: Role is pink, Context is purple, License is yellow. Those
   are identity, not decoration, and a reader learns them once across every
   repository.

Anything outside those three is yours to choose.

#### Hand-written and third-party badges

Where a badge is not drawn by the kit, it must still take the shape the kit
would give it, so the two sit together in one row:

- `style=for-the-badge` in a document header.
- `labelColor=000000` for a static badge, `labelColor=C0A062` for a
  dynamic-health one.
- `logoColor=white`.

A shields.io hotlink is the discouraged case rather than the forbidden one,
and `badges` will localize an existing one into a committed SVG for you,
keeping its label, message, color and style.

### Linking Strategy

- **Root `README.md`**: relative paths resolve in the views it is read in, so
  a badge there may be referenced relatively.
- **Every other document**: use the absolute raw URL pinned to the default
  branch. GitHub only rewrites relative image paths in its main blob views;
  the pull-request rich diff, the security-policy tab and client-side
  navigation leave them unresolved, so a relative badge renders broken exactly
  where community-health files are most often read.
- **Link targets** stay relative (`./`, `../../LICENSE`), so a badge's
  destination survives a clone or a rename.

### Official Color Palette

Seven tokens carry a fixed meaning. Use these where the badge is saying one of
these things, so the same idea reads the same way in every repository:

| Usage Context              | Token    | Hexadecimal Code | Meaning                                                             |
| :------------------------- | :------- | :--------------- | :------------------------------------------------------------------ |
| **Navigation / Standard**  | `blue`   | `3366FF`         | General documentation, status, or informational links.              |
| **Roles / Specifications** | `pink`   | `FE5196`         | Defining the "Type" of document (e.g., Guide, Specification, Rule). |
| **Security / Critical**    | `red`    | `D73A49`         | Security policies, hardened statuses, or warnings.                  |
| **Context / Technology**   | `purple` | `9C27B0`         | Technical domains, AI context, or specific technologies.            |
| **License / Legal**        | `yellow` | `F1E05A`         | Licensing, legal disclaimers, or compliance.                        |
| **Success / Active**       | `green`  | `2EA043`         | Active maintenance status or passing builds.                        |
| **Dynamic Health**         | `gold`   | `C0A062`         | **REQUIRED** as the label of a live metric.                         |

**The other 57 carry no mandated meaning and are free.** They are tuned to one
saturation and lightness family, and each was checked against every other
token so no two read as the same color, which is what lets any two sit
together without clashing. A raw `#RRGGBB` works anywhere a token does, so the
space of badges is unbounded rather than capped at a list.

### Badge Health Colors (Traffic-Light Rule)

A **dynamic-health** badge (the metallic-gold label) uses color to represent a
**status**, so its message color is restricted to the **traffic-light triad**,
never an arbitrary hue:

- 🟢 **`green` (`2EA043`)** - healthy: passing, active, fresh, high score.
- 🟡 **`yellow` (`F1E05A`)** - degraded: aging, partial, mid score.
- 🔴 **`red` (`D73A49`)** - failing: broken, stale, low score.
- ⚪ **`slate` (`57606A`)** - reserved for an explicit "no status yet" (unknown / not measured), which does not represent a status.

**This one is enforced mechanically.** The Markdown Kit rejects any other hue
on a gold label, resolving the label whether it was written as the token
`gold` or as the raw hex `C0A062`, so a status badge cannot be drawn in a
color that means nothing. It refuses the gold label outright on a badge whose
value is not measured, so gold always means live data. Static badges stay
unconstrained: only status signals are, so green, yellow and red read the
same everywhere they appear.

### Badge Composition, Where Badges Are Used

**Badges are optional.** Most documents in this repository carry none, and that is not a defect - a badge earns its place by saying something a reader could not get from the title. Where a header does carry them, four static badges are the conventional set:

1. **Status / Link Badge**: Indicates status and links to the local root (`./`). (Use **Blue** or **Green**)
2. **Identification Badge**: Defines the document role. (Use **Pink**)
3. **Context Badge**: Defines the domain or layer. (Use **Purple** or **Red**)
4. **License / Legal Badge**: The standard MIT license badge linking to the local license file. (Use **Yellow**)

> [!TIP]
> **Keep badges specific to the document.** A copy-pasted badge set says nothing, which is the usual reason a header full of them is worse than a header with none.
>
> - **Identification Badge**: Must uniquely define the file (e.g., `Role: Specification` vs `Role: Guide`).
> - **Context Badge**: Must reflect the specific technical domain (e.g., `Context: Security` vs `Context: Database`).
> - **Avoid Generics**: Never use generic labels like "Docs" or "Info" that do not distinguish the specific file.
> - **No duplicate badges within a document**: A document must never show the **same badge twice**. A second masthead, or a gallery that re-displays a header badge, is a duplicate. A repeat is only tolerable in an identical context and is discouraged even then, so give each badge a distinct identity or remove the copy. (Badge markdown shown as an _example_ inside a code fence or inline code does not count.)

### Badge Placement (Alignment)

Where a badge sits decides how it is aligned:

- **Header badges are centered.** The centered header block (`<div align="center">`) carries the document's identity badges, exactly as the header matrix specifies.
- **Body badges are left-aligned.** A badge that appears in the document **body** (anywhere after the header) MUST flow with the body text, never wrapped in an `align="center"` container. Left alignment reads as content, not a second masthead. (Centered **diagrams** and screenshots are unaffected; this rule is about badges.)

### Health Dashboards (Root & Community Health Files)

A root `README.md` and the community health files (`CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `SUPPORT.md`, `GOVERNANCE.md`) are the documents where badges most often do earn their place, because a reader arriving there wants operational state at a glance. The convention is a static identity row, then a **dynamic-health row** beneath it. This is a pattern to follow if you want it, not a requirement.

| Category                | Badges                                                                       | Label Style                 | Link Strategy                                                             |
| :---------------------- | :--------------------------------------------------------------------------- | :-------------------------- | :------------------------------------------------------------------------ |
| **Static / Navigation** | Documentation Link, License, Project Status, Role                            | `labelColor=000000` (Black) | **Relative** (`./`)                                                       |
| **Dynamic / Health**    | Continuous Integration Status, Docs-Site Deploy Status, Last Commit Activity | `labelColor=C0A062` (Gold)  | **Repository tabs** (Actions/commits/deployments; init rebrands the URLs) |

**If you build one, these are the rules it follows.** A health dashboard is a
choice, not an obligation - a repository with no badges anywhere is following
this specification correctly.

1. **Root dashboard, live data**: Where the root `README.md` carries a dashboard, prefer **dynamically updating** badges (GitHub Actions build status, CodeQL analysis, last commit date) over static ones. A badge that cannot go red is decoration; the whole value of a dashboard is that it can.
2. **Community health files, best-fit trio**: A community health file that carries dynamic-health badges conventionally carries **three**, chosen to fit that file's subject (contribution gates on `CONTRIBUTING.md`, disclosure posture on `SECURITY.md`, and so on). A file MAY reuse a live top-level badge where it best fits (for example `SECURITY.md` carrying the daily-refreshed OpenSSF Scorecard); the remaining badges are committed **posture** badges: a stable status written by hand rather than a machine-measured metric. A posture badge is static: a black label, with its message in the traffic-light color that fits, never the gold label, which only a measured badge wears. Posture badges live under `assets/badges/static/` like the classification badges and are referenced by their absolute raw URL, so they render in every GitHub view.
3. **Gold label for live data only**: A dynamic health badge uses the **Metallic Gold** (`C0A062`) label color to distinguish live data from everything static. Only a badge whose value is measured wears it: one the Markdown Kit measures, or one another workflow measures and writes with `markdown-kit set`. Its message color is bound by the traffic-light rule above.
4. **Repository Context**: A live badge's link points to the actual Actions or Security tab of the repository; a posture badge links to the same relative root target the file's static badges use.
5. **Ordering (below static, always)**: Dynamic health badges MUST sit on their **own row, below** the static badges, separated by a blank line. A single row must never mix the two kinds: the static identity row (status, role, context, license) comes first, the health row follows on the next row. This holds anywhere both kinds appear together, in the root header and every community health file alike. Blank-line-separated rows are independent, so a static **call-to-action** row (docs-site link, use-this-template) may follow the health row - the no-mixing rule binds within each row. Nothing checks this automatically.

---

## 🖼️ Drawn Pages

One repository on this account draws the parts of a README that used to be
typed: the [Markdown Kit](https://github.com/tannergolden/markdown). It measures the repository or the profile
it sits in, over GitHub's API and git, on a schedule, and commits what it drew
as SVGs. Nothing is fetched when the page is viewed, so a drawn page is up
exactly as long as its repository is, and nothing on it goes stale by hand. It
is consumed the way every other standard here is: a stub in the consuming
repository pins `@v1`, the drawing happens in the kit's own repository, and a
fix lands once.

| Part         | Draws                                                                                | Into                                                 | On the page                                                                                  |
| :----------- | :----------------------------------------------------------------------------------- | :--------------------------------------------------- | :------------------------------------------------------------------------------------------- |
| **Banners**  | The header and the footer, and up to four link buttons under it                      | `assets/banners/`                                    | `<!-- markdown:header:start -->` at the top and `<!-- markdown:footer:start -->` at the foot |
| **Badges**   | A row of static badges, and a row of live ones beneath it                            | `assets/badges/static/` and `assets/badges/dynamic/` | `<!-- markdown:badges:start -->`, under the header                                           |
| **Elements** | The body: a schematic, instruments, milestones, a roster, a certificate and placards | `assets/elements/`                                   | One `<!-- markdown:element:<id>:start -->` pair per element                                  |
| **Trophies** | The case: the tiered trophies, a level card, a next-up card and the achievements     | `assets/trophies/`                                   | `<!-- markdown:trophies:start -->`, wherever the case belongs                                |

Every marker closes with its `:end` twin. **Every repository carries an
`assets/` folder for the kit to draw into, whatever its project**: both
templates ship one with `branding/`, `screenshots/`, `diagrams/` and `html/`,
and the kit makes the folder for each part the first time it draws into it.

### One Page, One Theme

The page has one theme, set once in the stub or in `.github/markdown.yaml`:
`standard` by default, one of the eleven prints (blueprint, the spectrum from
redprint to pinkprint, the Van Dyke brownprint and the blackprint), a print of
the repository's own, or a collection's design for the month. Every part draws
in it, so the header, the badges, the body and the trophy case read as one set
of drawings. `rainbowprint` draws each update in the next colour of the
spectrum, and the whole page changes colour together.

The rules in this specification bind a drawn page as they bind a typed one.
Apart from the description's length, which
[has a rule of its own](#the-repository-description), the drawing changes the
medium and nothing else:

| Rule above    | On a drawn page                                                                                                                                                                                                                                                                                                                                        |
| :------------ | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Header matrix | The header block carries `<!-- markdownlint-disable MD041 -->` and `<a name="top"></a>`. The sheet letters the title (the repository's name), the description (its description on GitHub) and the tagline (`motto` under `banners:` in `.github/markdown.yaml`), and rules the release, stars, forks, open issues, language and licence along the foot |
| Badges        | The identity row sits under the header block, static before dynamic, exactly as above. A page drawn in a print carries **blueprint plates** in that print, and the sheet's figures already show the live state, so a health row is redundant there                                                                                                     |
| Footer        | The footer block is the footer. `closing` under `banners:` is the Document Summary Phrase, unique to the page as always, and the whole sheet links to `#top`, with up to four link buttons under it                                                                                                                                                    |
| Alt text      | Every image the kit writes carries alt text built from what it shows. Never edit it: the next run writes it again                                                                                                                                                                                                                                      |
| Frontmatter   | The frontmatter stays the author's. The kit never touches it                                                                                                                                                                                                                                                                                           |

### The Repository Description

A repository's description on GitHub is the line the sheet letters under its
title, and the line GitHub shows wherever it lists the repository. **Keep it
to about 150 characters, in one sentence, and never past 160.** The sheet
sets the description on at most two lines, split evenly, and the kit cuts one
longer than 160 characters at a word and ends it with an ellipsis. About 150
fills both lines at full size and stays clear of the cut, so the description
is always drawn whole.

That makes it the one exception to the header matrix. A typed masthead holds
its description to a single line of about 90 characters, because a masthead
that wraps reads as a paragraph. The sheet allows two lines and balances
them, so a repository gets the room to say what it does and how. The rule
binds every repository, drawn header or not: the description is written by
hand, and it is the same line wherever GitHub shows it.

### Machine-Owned Blocks

Everything between the kit's markers is **machine-owned**, the way the
`AUTO-INDEX` blocks above are: never edit inside them by hand. Change
`.github/markdown.yaml` and the next run redraws. Move a pair of markers
anywhere on the page and later runs rewrite only what is between them. The
kit keeps a lock, `.github/markdown.lock.json`, remembers what it last
measured, and commits only when something it shows has moved, as one
`chore(markdown)` commit that `github-actions[bot]` both authors and commits,
unless the stub names another author, so a refresh never counts as a person's
contribution. A file it drew and no longer draws is
taken away in the same commit.

The kit also has a **check mode**, which redraws from the lock and fails when
a committed file or a README block differs from what the settings say, with no
token and nothing written. A hand edit inside a block, or settings changed
without a redraw, is caught on the pull request: the kit's README shows
[the stub that runs it](https://github.com/tannergolden/markdown#-checking-a-page).

### One Stub, One Run, One Commit

A repository holds one stub, `.github/workflows/markdown.yml`, which names the
schedule and calls the kit at `@v1`. Every run measures everything, draws every
part, writes the README's blocks and the lock, and commits once, so a run that
GitHub delays or drops loses nothing: the next one catches up. A day on which
nothing the page shows has moved writes nothing. The kit's own README is the
live example.

---

## 🎭 Semantic Emoji Taxonomy

To ensure visual consistency and rapid scanning, use specific emojis to denote the _type_ of content being presented in headers or sections. Do not use emojis randomly.

| Emoji | Semantic Meaning           | Usage Context                                                     |
| :---- | :------------------------- | :---------------------------------------------------------------- |
| 🚀    | **Execution / Deployment** | Quick starts, launch scripts, release notes, run commands.        |
| 🤖    | **AI / Automation**        | Agent configurations, prompts, bot logic, skill indexes.          |
| 🛡️    | **Security / Auth**        | Credentials, secrets, policies, hardening guides, access control. |
| 📦    | **Artifacts / Storage**    | Databases, dependencies, Docker images, manifests, releases.      |
| 📝    | **Documentation**          | Guides, specs, logs, text-heavy resources, formatting rules.      |
| ⚙️    | **Configuration**          | Settings, environment variables, Makefiles, JSON/YAML configs.    |
| 🌿    | **Workflow / Git**         | Branching strategies, Pull Requests, version control, git hooks.  |
| 💡    | **Concepts / Context**     | "About" sections, principles, high-level theory, explanations.    |

---

### Technical Implementation Standards

To ensure 100% portability across diverse editors, terminal environments, and CI runners, all documentation MUST follow these technical encoding rules:

1. **Strict UTF-8 Encoding**: Every file in the repository (excluding binary assets) MUST be saved in **UTF-8 without a Byte Order Mark (BOM)**.
2. **Emoji Portability**:
   - **In Body Text**: Standard UTF-8 emojis are permitted for readability.
   - **In Templates & Critical Headers**: You **MUST** use HTML Hexadecimal Entities (e.g., `&#x1F680;` for 🚀, `&#x1F4DD;` for 📝). This prevents character corruption (mojibake) when documents are processed by scripts or viewed in legacy environments.
   - **Zero-Tolerance for Mojibake**: Corrupted sequences (the `Ã`-prefixed artifacts you get when UTF-8 is read as Latin-1) are prohibited and must be repaired on sight.
3. **No Em Dashes**: The em dash character (U+2014) is prohibited in every file the repository writes: prose, comments, configuration, and commit messages alike. Use a comma, a colon, parentheses, or a spaced hyphen (" - ") instead. In prose it is a convention upheld by review; in a commit message it is mechanical, and the ban runs wider there: `.github/scripts/commit-check.py` rejects U+2013 to U+2015, the en dash and horizontal bar alongside the em dash, because none of the three belongs in a commit subject and a range is harder to get wrong than a single code point. The `no-banned-dashes` rule in `config/commitlint.config.js` covers the same range, so a local run and the required check agree.

---

## 🤖 Artificial Intelligence Documentation Structure

Root Artificial Intelligence router files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.windsurfrules`) follow a specialized structure to optimize AI ingestion while satisfying strict linting rules (`MD041`).

### Core Specifications

1.  **Uniform Header Alignment**: Every documentation file MUST follow the standard header structure to ensure titles are centered.
2.  **Lint Suppression**: The first line after the frontmatter comment MUST be `<!-- markdownlint-disable MD041 -->`, unless the repository's root `.markdownlint.json` turns MD041 off for every file.
3.  **Centered Title**: Heading 1 MUST be positioned inside the `<div align="center">` block.

### Visual Blueprint

```markdown
---
[Body Content]
---

<div align="center">

**Engineered for precision. Governed by logic.**

[↑ Back to Top](#top)

</div>
```

The footer carries the document's closing phrase and nothing else. Machine-readable metadata belongs in the hidden frontmatter comment at the top, where it is already parsed; repeating it in the footer restates the title to a reader who has just finished the document.

---

## 👨‍💻 Developer Experience (DX)

Documentation must be actionable and copy-paste friendly. We remove friction from the engineering workflow.

### Terminal Command Hygiene

**Never** include the leading command prompt (`$`, `>`, or `%`) in code blocks. This prevents users from accidentally copying the prompt, which causes the command to fail when pasted.

**❌ Incorrect:**

```bash
$ npm install
$ make setup
```

**✅ Correct:**

```bash
npm install
make setup
```

### Comment Placement

Place comments on the line **above** the code they describe, or use inline comments for short clarifications. Ensure comments are aligned for readability.

---

## 📊 Diagramming & Visualization

We prioritize **Code-as-Infrastructure** for visuals. Use [Mermaid.js](https://mermaid.js.org) for all workflows, sequence diagrams, and architecture maps. This ensures diagrams are version-controlled and AI-readable.

### Rich Media & Accessibility

- **GIFs & Motion**: For UI interactions or complex CLI flows, prefer short, looped GIFs (under 5MB) over static screenshots.
- **Alt Text**: All images, including badges, MUST have descriptive Alt Text (`![Description](url)`) to ensure accessibility for screen readers and search indexing.

### Workflow Example

```mermaid
graph LR
    A[Start] --> B{Error?}
    B -- Yes --> C[Log Error]
    B -- No --> D[Continue]
    C --> E[End]
    D --> E
```

### Style Requirement

- **Direction**: Left-to-Right (`graph LR`) for workflows; Top-to-Bottom (`graph TD`) for hierarchies.
- **Simplicity**: Avoid complex styling classes; rely on standard geometry for readability.

---

## 🧼 Structural Elements

### Horizontal Rules

Use `---` (three dashes) to separate major sections. Ensure there is a blank line above and below the rule.

### Alerts

Utilize GitHub-style alerts sparingly to highlight critical information:

> [!IMPORTANT]
> Critical architectural requirements.

> [!TIP]
> Helpful patterns or shortcuts.

### Progressive Disclosure (Collapsible Blocks)

To maintain visual cleanliness, any code block, configuration file, or log output **exceeding 20 lines** MUST be wrapped in a collapsible detail tag to prevent scrolling fatigue.

<details>
<summary>Click to view full configuration example</summary>

```json
{
  "key": "value",
  "data": "This is a large data block that should be hidden by default."
}
```

</details>

### Interactive Task Lists

For procedural guides (e.g., Setup, Deployment, Troubleshooting), use GitHub-flavored interactive task lists. This allows users to mentally or physically track their progress through complex operations.

- [ ] Clone the repository
- [ ] Run the setup command
- [ ] Verify environment variables
- [ ] Execute build script

### User Inputs & Interface Elements

Use the HTML `<kbd>` tag to denote keyboard inputs or distinct User Interface buttons. This visual distinction reduces cognitive load.

- **Keyboard Shortcuts**: Press <kbd>Ctrl</kbd> + <kbd>C</kbd> to exit the process.
- **User Interface Elements**: Click the <kbd>Deploy</kbd> button to trigger the workflow.

### Directory Tree Structures

Use `bash` code blocks to render file trees. This preserves spacing and highlights comments for maximum clarity.

```bash
.
├── docs/                    # 📚 Documentation
├── src/                    # 📦 Source Code
└── Makefile                # ⚙️ Task Runner
```

### Code Blocks

Always specify the language for syntax highlighting.

```bash
make setup
```

---

## 🏁 Footer Composition

Every document should conclude with a centered footer providing navigation and attribution. This is the whole block, from the rule above it to the closing tag:

```markdown
---

<div align="center">

**[Document Summary Phrase]**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [the Engineering Team]. Distributed under the terms in [LICENSE](/LICENSE).

</div>
```

**Contextual Uniqueness Rule:**
The **Document Summary Phrase** (bolded in the footer) must be unique to the document. It acts as the "closing argument" or mantra for that specific file. Do not use generic phrases like "End of file" or reuse the same footer across the repository.

**Attribution Line Rule:**
The last line credits the work and points at its licence. The credit, in brackets above, is the one part a page fills in: the Engineering Team, or a person by handle, such as a repository's owner on its root README. Everything after the credit is the same on every page, word for word.

**Licence Clause Rule:**
The clause names no licence. It links to the licence file from the repository root: `Distributed under the terms in [LICENSE](/LICENSE).` A named licence goes stale the day the licence changes, and a relative path, such as `../../LICENSE`, breaks the day the page moves to a folder at another depth, as every seed copied out of a template's `docs/templates/` does. GitHub resolves a link that starts with `/` from the repository root, on whichever branch is shown, so the clause names no repository and holds in a fork, after a rename, and in every repository generated from a template. The link check resolves it the same way through `--root-dir`; [`tests/footer-licence-link.py`](../../../tests/footer-licence-link.py) fails a footer here that names a licence or links any other way, and the golden path template's repository validator holds its own documents to the same clause.

> [!NOTE]
> On a drawn page the footer is the kit's footer block, and `closing` under
> `banners:` in `.github/markdown.yaml` is its summary phrase, unique to the
> page as above.
> See [Drawn Pages](#%EF%B8%8F-drawn-pages).

---

## 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](https://github.com/tannergolden/standards/blob/Development/docs/README.md). If you rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**Standardized for logic. Engineered for scale.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by the Engineering Team. Distributed under the terms in [LICENSE](/LICENSE).

</div>
