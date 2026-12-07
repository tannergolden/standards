<!--
title: '🎨 CODE STYLE & NAMING'
description: 'How code in every repository on this account is formatted, linted, named and commented, and the style guide and formatter each language follows. Read it before you write or review code, or set up a formatter or linter.'
type: standard
keywords: [coding conventions, style guide, formatter, linter, naming conventions, camelcase, doc comments, magic numbers]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🎨 CODE STYLE & NAMING

<a name="top"></a>

**How code on this account is formatted, named and commented, in every language.**

_Tools settle the layout, so names and comments can carry the meaning._

</div>

---

## 💡 What It Covers

This standard sets how code reads in every repository on this account: its layout, its names and
its comments. It covers all code, tests and scripts included, whoever or whatever writes it. A
repository's own documents may set another rule for its own files, and theirs then wins.

It applies Write For The Next Reader, from
[Guiding Principles](../introduction/Guiding-Principles.md): the reader's ease wins over the
writer's. Three aims decide its rules:

- **Tools settle the layout.** A formatter lays out the code and a linter flags likely mistakes, so
  review can look at what the code does.
- **Names and comments carry what the code cannot**: what each thing is for, and why the code does
  what it does.
- **A codebase reads as one**, so a reader learns its patterns once.

[Error Handling](Error-Handling.md) sets how errors are raised and worded, and
[Testing Strategy](../distribution/Testing-Strategy.md) sets how tests are named.

### Which Rule Wins

Where rules meet, the first of these that decides a question settles it:

1. **The formatter's output**, for anything about layout. PEP 8 and Black, for one, set different
   line lengths, and Black's wins, because its output is what the checks hold code to.
2. **This standard**, in every language.
3. **The language's own guide**, for what this standard leaves to it: casing, acronyms, idioms and
   the form of documentation comments.
4. **The code around your change**, where none of these decides: the file, then its package.
   With no pattern, the author chooses.

Consistency breaks a tie, and never outranks a rule. A change follows these rules even where the
code around it does not. Fix old code that breaks them in a pull request of its own, or open an
issue that tracks it.

---

## 📖 Each Language's Guide

Each language follows the style guide its own community publishes, and one formatter that applies
it:

| Language                  | Style guide                                                                                                  | Formatter                                       | Indentation |
| :------------------------ | :----------------------------------------------------------------------------------------------------------- | :---------------------------------------------- | :---------- |
| Python                    | [PEP 8](https://peps.python.org/pep-0008/), with [PEP 257](https://peps.python.org/pep-0257/) for docstrings | Black, or one built to match it, such as Ruff's | 4 spaces    |
| Go                        | Effective Go and Go Code Review Comments                                                                     | `gofmt`                                         | Tabs        |
| Rust                      | The Rust Style Guide, with the Rust API Guidelines for names                                                 | `rustfmt`                                       | 4 spaces    |
| JavaScript and TypeScript | None official: the formatter, and the linter's recommended rules                                             | Prettier                                        | 2 spaces    |
| Shell                     | Google's Shell Style Guide                                                                                   | `shfmt`                                         | 2 spaces    |
| YAML and JSON             | None: the formatter's output                                                                                 | Prettier                                        | 2 spaces    |

- **Another language** follows the guide its maintainers publish, or else its community's most
  used one, with a formatter that applies it.
- **JavaScript and TypeScript have no official guide.** TypeScript's Coding Guidelines are for work
  on its compiler, and say so. Prettier's output and ESLint's recommended rules, with
  typescript-eslint for TypeScript, stand in for one, with the names under [Casing](#casing).
- **Markdown follows [Document Styling & Formatting](Document-Styling-&-Formatting.md)**, which
  sets its own checks.
- **Each language's section in `.editorconfig` sets the indentation above**, so an editor writes
  what the formatter keeps. Prettier and `shfmt` take their indentation from it, unless their own
  settings say otherwise. [Repository Hygiene](../operations/Repository-Hygiene.md) holds the file.

---

## 📐 Formatting & Linting

A **formatter** rewrites code into one standard layout. A **linter** reads code for likely
mistakes, unused code and risky constructs. Both run on every change, so layout never reaches
review.

- **One formatter lays out each language.** What it decides, such as indentation, spacing and line
  breaks, nobody sets by hand.
- **Its settings live in a committed file and stay at its defaults**, apart from the indentation
  `.editorconfig` sets. Default output reads the same in every repository, and every option
  reopens the argument the formatter ends. Change one only in a pull request that says why.
- **Format before you commit**: on save in your editor, or by running the formatter yourself.
- **The repository's lint command runs each formatter in check mode, and each linter, on its
  code.** It fails on any file a formatter would change, and the `lint` check in CI runs the same
  command. [Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md)
  sets out the check, and
  [Environment & Technologies](../introduction/Environment-&-Technologies.md) pins every tool it
  runs. Documents are checked by `.github`'s Prose Lint alone, never by this command.
- **Linters judge the code, and leave layout to the formatter.** Turn off any linter rule about
  layout, which can only disagree with it. Use the language's own linter where it has one, such as
  `go vet` or Clippy. Otherwise pick one in wide use, such as ESLint, Ruff or ShellCheck.
- **Fix what a linter reports, or silence that one finding where it occurs.** Name the rule, say
  why, and scope it to the line. Never turn a rule off for a whole file or repository over one
  finding. Prefer a form that warns once the finding is gone, such as Rust's `#[expect]`.
- **A reformat goes in a pull request of its own**, as
  [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out. Once it
  merges, list its commit in `.git-blame-ignore-revs` at the repository's root, and GitHub's blame
  view skips it. `git config blame.ignoreRevsFile .git-blame-ignore-revs` makes your own
  `git blame` skip it too.
- **Generated code says so at its top**, like Go's `// Code generated by <tool>. DO NOT EDIT.`
  line. Regenerate it; never edit it by hand.

---

## 🔤 Naming

- **A name says what a thing is or does**, in enough words for a reader who has never seen the
  code, and no more. Name it for its role, not its type: `retry_delay`, not `number`, and
  `unpaid_invoices`, not `list2`.
- **Its length follows its scope.** The further from its declaration a name is read, the more it
  must say. A loop index across three lines may be `i`; a value read across a module needs words.
- **Use the domain's words, and one word for each idea.** Name things as the people who use the
  software do. Keep one term for each idea, never `customer` in one module and `client` in the
  next. One kind of call takes one verb, not `fetch`, `get` and `load` by turns.
- **A function that acts is named with a verb, and a value with a noun**: `send_invoice()`,
  `invoice_total`. A function with no side effects may read as the value it returns, where its
  language's guide says so. Go and Rust drop `get` from a getter's name.
- **A boolean reads as a yes-or-no question**: `is_valid`, `has_children`, `can_retry`. Name the
  positive case, `is_enabled` rather than `is_not_disabled`, so no reader has to undo a negation.
- **A name carries its value's unit**: `timeout_seconds`, `max_upload_bytes`, `interval_ms`. A
  value typed as a duration needs none.
- **No abbreviation a newcomer would not know.** Spell words out, `customer_id` rather than
  `cstmr_id`, and never drop letters from inside a word. Abbreviations everyone in the field
  knows, such as `id`, `url` and `http`, stay.
- **No noise.** No type prefix, such as `str_name`, unless its language asks for one. No words the
  context gives: `user.name`, not `user.user_name`. Never name a module `util`, `common`, `misc` or
  `helpers`, which say nothing: name it for what it holds.
- **Names and comments are in English.**

### Casing

Each name takes the casing its language expects, so its form tells a reader what kind of thing it
names:

| Language                  | Types and classes | Functions and variables | Constants                                        | Files and modules                                             |
| :------------------------ | :---------------- | :---------------------- | :----------------------------------------------- | :------------------------------------------------------------ |
| Python                    | `CapWords`        | `snake_case`            | `UPPER_SNAKE_CASE`                               | Short and lowercase, `_` only where it helps                  |
| Go                        | `MixedCaps`       | `mixedCaps`             | `MixedCaps` or `mixedCaps`, never all capitals   | A package is one lowercase word, and a file may use `_`       |
| Rust                      | `UpperCamelCase`  | `snake_case`            | `SCREAMING_SNAKE_CASE`                           | `snake_case`                                                  |
| JavaScript and TypeScript | `UpperCamelCase`  | `lowerCamelCase`        | `CONSTANT_CASE`                                  | Lowercase, words joined by `-` or `_`, one way per repository |
| Shell                     | No types          | `snake_case`            | `UPPER_SNAKE_CASE`, as are environment variables | Lowercase, words joined by `_`                                |

- **In Go, the first letter exports a name**: `MixedCaps` is visible outside its package and
  `mixedCaps` is not, whatever kind of thing it names.
- **Acronyms follow the language too.** Go keeps each in one case, as in `ServeHTTP` and `appID`,
  and so does Python in class names, as in `HTTPServerError`. Rust and Google's TypeScript guide
  treat one as a word: `Uuid`, `loadHttpUrl`.

### Files & Folders

- **Code files and folders take the form their language expects**, because many languages read a
  file's name as a name in the code. Python imports a module by a name that must be an identifier,
  so its files join words with `_`, never `-`.
- **Some endings carry meaning, so use them only for it.** Go builds a file ending in `_test.go`
  only for its tests, and one ending in `_linux.go` only for Linux. A test file takes the name
  pattern its test runner looks for.
- **A name a tool fixes keeps its form**, such as `package.json`, `go.mod` or `Cargo.toml`.
- **Documents follow
  [File Naming & Title Case](Document-Styling-&-Formatting.md#-file-naming--title-case)**, in
  Document Styling & Formatting.

---

## 💭 Comments

- **A comment says why, not what.** The code shows what it does. A comment gives what the code
  cannot: the reason, a constraint, a trade-off, a value's source, or the issue a workaround
  avoids. A regular expression or a dense algorithm may also say what it does.
- **Make the code clear before you comment it.** Where code needs a comment to say what it does,
  rename it or pull out a function first.
- **A comment changes with its code**, in the same commit. A comment that contradicts its code is
  worse than none.
- **No commented-out code.** Delete it: git keeps every version. Comments carry no change log,
  dates or author names either, because git records who changed each line, and when.

### Documentation Comments

Every public module, type, function and method carries a documentation comment, in the form its
language's tools read. Code that is not public takes one too, where its purpose is not plain from
its name.

- **It opens with one sentence that says what the thing does**, and stands alone as a summary.
- **Then it gives what the signature does not**: what each argument means, the result, the errors
  it raises or returns, and any side effects.

Each language has its own form:

- **Python**: a docstring, as PEP 257 sets out.
- **Go**: a `//` comment right above the declaration, whose first sentence starts with its name.
- **Rust**: a `///` comment, with `# Errors` and `# Panics` sections where they apply.
- **JavaScript and TypeScript**: a `/** */` JSDoc comment.
- **Shell**: a comment above each function that is not both short and plain.

### TODO Comments

A `TODO` marks work left undone. It names the issue that tracks it, where the context and the
follow-up live:

```python
# TODO(#123): Retry once the payments API accepts idempotency keys.
```

- **`#123` is an issue in the same repository.** For one in another, write
  `<owner>/<repo>#<number>`, the form GitHub uses for references.
- **A `TODO` without an issue is done in the change**, or gets its issue first.
- **`TODO` is the only marker**, never `FIXME`, `XXX` or `HACK`, so one search finds them all.

---

## 🧩 Functions & Control Flow

- **A function does one thing**, at one level of detail, and its name says what. No line count
  decides its size. Past about 40 lines, look for a part to pull out into a named function, where
  that makes the code clearer.
- **Handle special cases first, and return early**, so the main path runs down the page at the
  left edge, with no `else` after a `return`:

  ```python
  # Nested: the work sits three levels deep, behind every check.
  def ship(order):
      if order is not None:
          if order.is_paid:
              if order.items:
                  dispatch(order)


  # Early returns: each special case leaves first, and the work reads at the left.
  def ship(order):
      if order is None:
          return
      if not order.is_paid:
          return
      if not order.items:
          return
      dispatch(order)
  ```

- **Keep nesting shallow.** Past three levels of indentation inside a function, return early, or
  move the inner block into a function of its own.
- **A literal says what it means.** Give a number or a string a named constant, defined once, when
  its meaning is not plain where it stands: `MAX_LOGIN_ATTEMPTS`, `STANDARD_GRAVITY`. Values whose
  role is plain, such as 0, 1 or an empty string, stay as they are.
- **A call reads without its definition.** Pass a named argument, an options object, an enum or a
  named constant, not a bare `True` or `800` whose meaning lives in the signature. Write
  `resize(image, width=800, keep_ratio=True)`, not `resize(image, 800, True)`.
- **A file holds one idea, and is named for it.** Keep it focused enough that a reader can tell
  which file holds a piece of code, and small enough to find it there. No line count decides when
  to split it.

---

## ✅ Checking Code

The `lint` check holds every change to its formatters and linters. Review checks what no tool can
judge: whether each name says what it holds, each comment says why, and each function does one
thing. [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets how a
review comment on style is labeled, and leaves to the checks what a tool enforces.

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): Write For The Next Reader, the
  principle behind this standard.
- [Environment & Technologies](../introduction/Environment-&-Technologies.md): the pins for every
  formatter and linter.
- [Continuous Integration & Delivery](../distribution/Continuous-Integration-&-Delivery.md): the
  `lint` check, and the workflow that runs it.
- [Repository Hygiene](../operations/Repository-Hygiene.md): `.editorconfig`, and how generated
  files are marked.
- [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md): review comment
  labels, and why a reformat goes alone.
- [Document Styling & Formatting](Document-Styling-&-Formatting.md): how documents are written and
  named.
- [Error Handling](Error-Handling.md): how errors are raised and worded.
- [Testing Strategy](../distribution/Testing-Strategy.md): how tests are named and written.

---

<div align="center">

**Formatted by a tool, named for the reader, commented with the why.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
