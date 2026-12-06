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

It carries out Write For The Next Reader, a principle in
[Guiding Principles](../introduction/Guiding-Principles.md): where the writer's ease and the
reader's differ, the reader wins. Three aims decide the rules below:

- **Tools settle the layout.** A formatter lays out the code and a linter flags likely mistakes, so
  review spends its time on what the code does.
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
4. **The code around your change**, where none of these decides: match the file, then its module or
   package. Where the code has no pattern yet, the author's choice stands.

Consistency breaks a tie, and never outranks a rule. A change follows these rules even where the
code around it does not. Fix old code that breaks them in a pull request of its own, or open an
issue that tracks it.

---

## 📖 Each Language's Guide

Each language follows the style guide its own community publishes, and one formatter that applies
it:

| Language                  | Style guide                                                                                                                                                      | Formatter                                       | Indentation |
| :------------------------ | :--------------------------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------- | :---------- |
| Python                    | [PEP 8](https://peps.python.org/pep-0008/), with [PEP 257](https://peps.python.org/pep-0257/) for docstrings                                                     | Black, or one built to match it, such as Ruff's | 4 spaces    |
| Go                        | [Effective Go](https://go.dev/doc/effective_go) and [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments)                                            | `gofmt`                                         | Tabs        |
| Rust                      | [The Rust Style Guide](https://doc.rust-lang.org/style-guide/), with the [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/naming.html) for names | `rustfmt`                                       | 4 spaces    |
| JavaScript and TypeScript | None official: the formatter, and the linter's recommended rules                                                                                                 | Prettier                                        | 2 spaces    |
| Shell                     | [Google's Shell Style Guide](https://google.github.io/styleguide/shellguide.html)                                                                                | `shfmt`                                         | 2 spaces    |
| YAML and JSON             | None: the formatter's output                                                                                                                                     | Prettier                                        | 2 spaces    |

- **Another language** follows the guide its maintainers publish, or else its community's most
  used one, with a formatter that applies it.
- **JavaScript and TypeScript have no official guide.** TypeScript's
  [Coding Guidelines](https://github.com/microsoft/TypeScript/wiki/Coding-guidelines) are for work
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
  breaks, nobody sets by hand or argues in review.
- **Its settings, where it has any, live in a committed file and stay at its defaults.** Default
  output reads the same in every repository, and every option reopens the argument the formatter
  ends. Change a setting only by a pull request that says why.
- **Format before you commit**: on save in your editor, or with `make format` where the repository
  has that target.
- **`make lint` runs each formatter in check mode, and each linter.** It fails on any file a
  formatter would change, and CI runs the same target.
  [Environment & Technologies](../introduction/Environment-&-Technologies.md) sets out the targets,
  and pins every tool they run.
- **Linters judge the code, and leave layout to the formatter.** Turn off any linter rule about
  layout, which can only disagree with it. Use the language's own linter where it has one, such as
  `go vet` or Clippy. Otherwise pick one in wide use, such as ESLint, Ruff or ShellCheck.
- **Fix what a linter reports, or silence that one finding where it occurs.** Name the rule, say
  why, and keep the scope to the line. Never turn a rule off for a file or a repository because of
  one finding. Where the language allows, use a form that warns once the finding is gone, such as
  Rust's `#[expect]`.
- **A reformat goes in a pull request of its own**, as
  [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out. Once it
  merges, list its commit in `.git-blame-ignore-revs` at the repository's root, and GitHub's blame
  view skips it. `git config blame.ignoreRevsFile .git-blame-ignore-revs` makes your own
  `git blame` skip it too.
- **Generated code says so at its top**, as Go's `// Code generated by <tool>. DO NOT EDIT.` line
  does. Never edit it by hand: change its source, and generate it again.

---

## 🔤 Naming

- **A name says what a thing is or does**, in enough words for a reader who has never seen the
  code, and no more. Name it for its role, not its type: `retry_delay`, not `number`, and
  `unpaid_invoices`, not `list2`.
- **Its length follows its scope.** The further from its declaration a name is read, the more it
  must say. A loop index across three lines may be `i`; a value read across a module needs words.
- **Use the domain's words, and one word for each idea.** Name things as the people who use the
  software do. Keep one term for each idea across the codebase, never `customer` in one module and
  `client` in the next. One kind of call takes one verb, not `fetch`, `get` and `load` by turns.
- **A function that acts is named with a verb, and a value with a noun**: `send_invoice()`,
  `invoice_total`. A function with no side effects may read as the value it returns, where its
  language's guide says so. Go and Rust drop `get` from a getter's name.
- **A boolean reads as a yes-or-no question**: `is_valid`, `has_children`, `can_retry`. Name the
  positive case, `is_enabled` rather than `is_not_disabled`, so no reader has to undo a negation.
- **A name carries its value's unit**: `timeout_seconds`, `max_upload_bytes`, `interval_ms`. A
  value whose type carries its unit, such as a duration, needs none.
- **No abbreviation a newcomer would not know.** Spell words out, `customer_id` rather than
  `cstmr_id`, and never drop letters from inside a word. Abbreviations everyone in the field
  knows, such as `id`, `url` and `http`, stay.
- **No noise.** No prefix that repeats the type, such as `str_name`, unless the language's guide
  asks for one. No words the context already gives: `user.name`, not `user.user_name`. Never name
  a module `util`, `common`, `misc` or `helpers`, which say nothing: name it for what it holds.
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
- **A name a tool fixes keeps its form**, such as `Makefile`, `go.mod` or `Cargo.toml`.
- **Documents follow
  [File Naming & Title Case](Document-Styling-&-Formatting.md#-file-naming--title-case)**, in
  Document Styling & Formatting.

---

## 💭 Comments

- **A comment says why, not what.** The code shows what it does. A comment gives what the code
  cannot: the reason, a constraint, a trade-off, where a value comes from, or the issue a
  workaround avoids. A regular expression or a dense algorithm may also say what it does.
- **Make the code clear before you comment it.** Where code needs a comment to say what it does,
  give it a better name or pull out a function first.
- **A comment changes with its code**, in the same commit. A comment that contradicts its code is
  worse than none.
- **No commented-out code.** Delete it: git keeps every version. Comments carry no change log,
  dates or author names either, because git records who changed each line, and when.

### Documentation Comments

Every public module, type, function and method carries a documentation comment, in the form its
language's tools read. Code that is not public takes one too, where its purpose is not plain from
its name.

- **It opens with one sentence that says what the thing does**, and stands alone as a summary.
- **Then it gives what the signature does not**: what each argument means, what comes back, the
  errors it raises or returns, and any side effects.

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

`make lint` holds every change to its formatters and linters. Review checks what no tool can
judge: whether each name says what it holds, each comment says why, and each function does one
thing.

[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets the labels a
review comment carries. A comment on style takes its label from what it rests on:

- **A break of this standard or the language's guide that the tools missed** is an `issue:`, fixed
  before the merge.
- **A preference that neither sets** is a `nit:` at most, and never holds up the merge.
- **Anything a formatter or linter enforces** is never a review comment: the failing check already
  says it.

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): Write For The Next Reader, the
  principle behind this standard.
- [Environment & Technologies](../introduction/Environment-&-Technologies.md): `make lint`, and the
  pins for every formatter and linter.
- [Repository Hygiene](../operations/Repository-Hygiene.md): `.editorconfig`, and how generated
  files are marked.
- [Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md): review comment
  labels, and why a reformat goes alone.
- [Document Styling & Formatting](Document-Styling-&-Formatting.md): how documents are written and
  named.
- [Error Handling](Error-Handling.md): how errors are raised and worded.
- [Testing Strategy](../distribution/Testing-Strategy.md): how tests are named and written.

The sources behind it:

- [Google Style Guides](https://google.github.io/styleguide/), above all the
  [Python](https://google.github.io/styleguide/pyguide.html),
  [C++](https://google.github.io/styleguide/cppguide.html),
  [TypeScript](https://google.github.io/styleguide/tsguide.html) and
  [Go](https://google.github.io/styleguide/go/) guides: names, comments, TODOs, function length and
  when consistency wins.
- Google's code review pages
  [What To Look For In A Code Review](https://google.github.io/eng-practices/review/reviewer/looking-for.html)
  and
  [The Standard Of Code Review](https://google.github.io/eng-practices/review/reviewer/standard.html):
  style comments and local consistency.
- [PEP 8](https://peps.python.org/pep-0008/), [PEP 257](https://peps.python.org/pep-0257/) and
  [The Import Statement](https://docs.python.org/3/reference/simple_stmts.html#the-import-statement):
  Python's style, docstrings and module names.
- [Effective Go](https://go.dev/doc/effective_go),
  [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments),
  [Go Doc Comments](https://go.dev/doc/comment) and the
  [`go` Command](https://pkg.go.dev/cmd/go): formatting, names, doc comments, test files and
  generated code.
- [The Rust Style Guide](https://doc.rust-lang.org/style-guide/), the Rust API Guidelines on
  [Naming](https://rust-lang.github.io/api-guidelines/naming.html) and
  [Documentation](https://rust-lang.github.io/api-guidelines/documentation.html), and
  [Lint Reasons](https://doc.rust-lang.org/reference/attributes/diagnostics.html#lint-reasons):
  layout, names, documentation and silencing a lint.
- The [Swift API Design Guidelines](https://www.swift.org/documentation/api-design-guidelines/) and
  .NET's
  [General Naming Conventions](https://learn.microsoft.com/en-us/dotnet/standard/design-guidelines/general-naming-conventions)
  and
  [Names Of Type Members](https://learn.microsoft.com/en-us/dotnet/standard/design-guidelines/names-of-type-members):
  names by role, booleans and abbreviations.
- [Why Prettier](https://prettier.io/docs/why-prettier),
  [Option Philosophy](https://prettier.io/docs/option-philosophy),
  [Integrating With Linters](https://prettier.io/docs/integrating-with-linters), ESLint's
  [Deprecation Of Formatting Rules](https://eslint.org/blog/2023/10/deprecating-formatting-rules/)
  and [Black](https://black.readthedocs.io/en/stable/): why a formatter decides layout, with its
  defaults.
- ESLint's [Configure Rules](https://eslint.org/docs/latest/use/configure/rules) and
  [no-magic-numbers](https://eslint.org/docs/latest/rules/no-magic-numbers), and Ruff's
  [Commented-Out Code](https://docs.astral.sh/ruff/rules/commented-out-code/),
  [Magic Value Comparison](https://docs.astral.sh/ruff/rules/magic-value-comparison/) and
  [Blanket noqa](https://docs.astral.sh/ruff/rules/blanket-noqa/): what linters catch, and how a
  finding is silenced.
- The [`shfmt` Manual](https://github.com/mvdan/sh/blob/HEAD/cmd/shfmt/shfmt.1.scd) and Prettier's
  [Configuration File](https://prettier.io/docs/configuration): formatters that read
  `.editorconfig`.
- Kubernetes'
  [API Conventions](https://github.com/kubernetes/community/blob/HEAD/contributors/devel/sig-architecture/api-conventions.md#units),
  [AIP-141](https://google.aip.dev/141) and [AIP-142](https://google.aip.dev/142): units in names.
- Martin Fowler's
  [Replace Magic Literal](https://refactoring.com/catalog/replaceMagicLiteral.html),
  [Replace Nested Conditional With Guard Clauses](https://refactoring.com/catalog/replaceNestedConditionalWithGuardClauses.html)
  and [Ubiquitous Language](https://martinfowler.com/bliki/UbiquitousLanguage.html): named
  literals, early returns and the domain's words.
- The Linux kernel's
  [Coding Style](https://www.kernel.org/doc/html/latest/process/coding-style.html): functions that
  do one thing, and shallow nesting.
- GitHub's
  [Ignore Commits In The Blame View](https://docs.github.com/en/repositories/working-with-files/using-files/viewing-and-understanding-files#ignore-commits-in-the-blame-view)
  and
  [Autolinked References](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/autolinked-references-and-urls):
  a reformat skipped in blame, and the issue a `TODO` names.

---

<div align="center">

**Formatted by a tool, named for the reader, commented with the why.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
