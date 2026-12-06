<!--
title: '♿ ACCESSIBILITY'
description: 'What every interface on this account must do so people with disabilities can use it: web pages and apps, command-line tools, and generated images and charts. Read it before you design, build, review or test anything people use.'
type: standard
keywords: [a11y, wcag, screen reader, aria, color contrast, keyboard navigation, no_color, assistive technology]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# ♿ ACCESSIBILITY

<a name="top"></a>

**The bar every interface on this account meets, and how to build and test for it.**

_If someone cannot use it, it does not work._

</div>

---

## 💡 What It Covers

Every interface on this account meets this standard, whoever or whatever builds it: web pages and
apps, command-line tools, and output a program makes for people, such as images and charts. A
repository's own documents may set another rule for its own files, and theirs then wins, with one
exception: a repository may raise [the bar](#-the-bar), never lower it.

Accessibility means people with disabilities can perceive, understand, navigate and use what you
build, however they do it: a screen reader, a keyboard alone, magnification, voice control or
captions. It helps everyone, from captions in a loud room to contrast in bright sun.

- **Build it in from the first design.** Contrast, focus, reading order and targets are set in
  design, and a barrier found early is cheaper to fix.
- **Accessibility is everyone's job**: whoever designs, writes, reviews or tests an interface
  checks it as they go.
- **Fix a barrier in the code that causes it.** An overlay, a widget added to a page to repair it
  as it runs, never replaces the fix.

This standard owns the accessibility of what people use. Other standards own the rest:

- [Document Styling & Formatting](Document-Styling-&-Formatting.md): documents, with their
  headings, links, alt text, motion and diagrams.
- [Testing Strategy](../distribution/Testing-Strategy.md): how every test is written and run.
  [Testing](#-testing) below adds what accessibility needs.
- [Code Style & Naming](Code-Style-&-Naming.md): how code is written and linted.
- [API Design & Versioning](API-Design-&-Versioning.md): the shape of what an interface returns
  to people.
- [Repository Labels](../references/Repository-Labels.md): the `type: accessibility` label, and how
  triage sets priority.

---

## 🎯 The Bar

**Every interface meets [WCAG 2.2](https://www.w3.org/TR/WCAG22/) at level AA**: each success
criterion at levels A and AA. W3C advises using WCAG 2.2, and content that meets it also meets
WCAG 2.1 and 2.0.

- **The bar covers whole pages and whole processes.** Each layout a page takes at each screen size
  meets it, and a sign-up or a checkout with one failing step fails as a whole.
- **Software outside a browser meets the same criteria**, applied as
  [WCAG2ICT](https://www.w3.org/TR/wcag2ict-22/) explains: most apply unchanged or with small
  changes.
- **Level AAA as a whole is never required of a product.** W3C advises against it, since some
  content cannot meet every AAA criterion. Individual AAA criteria are welcome where they fit.
- **The edition changes only by a change to this standard.** Drafts of later guidelines may inform
  a design, but never replace this bar.

**The rules below bind as written, even where they ask more than AA.** Each of these asks more than
WCAG 2.2 AA does on the same point:

| Rule                                                   | Section                                          | What WCAG 2.2 asks                                                                 |
| :----------------------------------------------------- | :----------------------------------------------- | :--------------------------------------------------------------------------------- |
| Every page has headings that outline it                | [Native Elements First](#native-elements-first)  | Headings that describe their topic; Section Headings (2.4.10) is AAA               |
| A link in a paragraph is marked by more than its color | [Color & Contrast](#color--contrast)             | Use of Color (1.4.1) accepts a 3:1 difference in lightness from the text around it |
| No image of text, except in a logo                     | [Text Alternatives](#text-alternatives)          | Images of Text (1.4.5) also allows one the person can restyle; 1.4.9 is AAA        |
| Every video should have a transcript                   | [Captions & Transcripts](#captions--transcripts) | Media Alternative (Prerecorded) (1.2.8) is AAA                                     |
| Motion follows the reduced-motion setting              | [Motion & Flashing](#motion--flashing)           | Animation from Interactions (2.3.3) is AAA                                         |
| Nothing flashes more than three times in one second    | [Motion & Flashing](#motion--flashing)           | Flashes below set thresholds (2.3.1); Three Flashes (2.3.2) is AAA                 |
| The controls used most should be 44 by 44 pixels       | [Pointers & Targets](#pointers--targets)         | 24 by 24 pixels (2.5.8); Target Size (Enhanced) (2.5.5) is AAA                     |
| A failed form lists its errors at the top, with focus  | [Forms & Errors](#forms--errors)                 | Each error identified and described in text (3.3.1, 3.3.3)                         |
| No puzzle in signing in, object recognition included   | [Signing In](#signing-in)                        | Accessible Authentication (Minimum) (3.3.8) exempts it; 3.3.9 is AAA               |
| A way in that needs no memory test                     | [Signing In](#signing-in)                        | 3.3.8 also accepts help with the test, such as paste and password managers         |

### Legal Duties

This standard is engineering practice, not legal advice. Laws in many countries require accessible
websites, apps and digital services, and most of them build on WCAG: W3C keeps a list of them,
Web Accessibility Laws & Policies. W3C intends WCAG 2.2 to serve
any policy that asks for WCAG 2.0 or 2.1. A law may add duties beyond WCAG, such as a published
accessibility statement or a way to report barriers. Before a project serves the public, check
which laws apply where its users are, and what they add.

---

## 🌐 Web Pages & Apps

These practices prevent the most common failures. W3C's Understanding WCAG 2.2 explains each
criterion and its exceptions.

### Native Elements First

- **Use the HTML element made for the job**: `<button>` for an action, `<a href>` for a link,
  headings and lists for structure, and `<nav>` and `<main>` for regions. The browser gives each its
  keyboard behavior and the name, role and state assistive technology reads.
- **Add ARIA only where no native element fits**, and then build the matching pattern from W3C's
  ARIA Authoring Practices Guide, keyboard behavior included. A role is a promise: `role="button"`
  makes a `<div>` announce itself as a button, but its focus and keys are yours to write. Wrong ARIA
  does more harm than none.
- **Every control has a name that contains its visible label**, so a person using voice control
  can say what they see. An icon-only button is named for what it does, such as "Search", never for
  what it shows.
- **Every page has a language, a descriptive title, headings that outline it, and a way past
  repeated blocks, such as a skip link.**
- **Announce a change that happens without a page load.** A status such as "Saved" or "No results"
  goes in a live region, such as `role="status"`, so assistive technology reads it without moving
  focus.

### Keyboard & Focus

- **Everything works from a keyboard alone**, with no trap: a person can reach, use and leave every
  control with the keys its pattern expects, such as <kbd>Tab</kbd>, <kbd>Enter</kbd>,
  <kbd>Space</kbd>, the arrow keys and <kbd>Escape</kbd>.
- **Focus moves in reading order.** Order the source as the page reads, and never use a positive
  `tabindex`, which breaks that order.
- **Focus is always visible**: keep the browser's focus indicator, or replace it with one at 3:1
  contrast against adjacent colors.
- **Focus is never entirely hidden by your content**, such as a sticky header, cookie banner or chat
  panel. `scroll-padding` can fix it.
- **A modal dialog takes focus on opening, and keeps it until it closes.** <kbd>Escape</kbd> closes
  it, returning focus to the control that opened it.
- **Content that appears on hover or focus**, such as a tooltip, can be dismissed without moving
  the pointer, stays while the pointer moves onto it, and stays until it is dismissed.

### Color & Contrast

- **Text contrasts with its background at 4.5:1 or more**, or 3:1 for large text: 18 point, or 14
  point in bold, about 24 and 18.5 CSS pixels.
- **Controls, focus indicators, and the parts of a graphic needed to understand it contrast at
  3:1** with the colors next to them.
- **Color never carries meaning alone.** An error also says "Error", a required field says
  "required", and a link in a paragraph is marked by more than its color, such as an underline.
- **Check every theme you ship, light and dark.** It should also stay usable in forced colors, where
  the person's palette replaces yours.

### Text Alternatives

- **Every image, icon and graphic that carries meaning has a text alternative**, written as
  [Images & Media](Document-Styling-&-Formatting.md#images--media) sets out for documents.
- **Text is text**, never an image of text, except in a logo.
- **A chart or diagram also gives its data or a full description in text**, as
  [Images & Charts](#-images--charts) sets out.

### Captions & Transcripts

- **Recorded video with sound has captions, and live video with sound has live captions.**
  Captions carry the words, say who is speaking, and note the sounds that matter.
- **A person checks automatic captions against the audio before publishing.** Unchecked, they drop
  words and can reverse the meaning.
- **Recorded video describes what only the picture shows**, in narration or audio description; a
  silent video may use a transcript.
- **Recorded audio alone, such as a podcast, has a transcript.** Every video should have one that
  also describes what is shown, which serves people who are both deaf and blind.
- **Nothing plays sound by itself for more than three seconds** without a control to pause it or
  turn it down.

### Resizing, Zoom & Reflow

- **Text resizes to 200% losing nothing**, and nothing blocks zoom: no `user-scalable=no` or
  `maximum-scale` below 2 in the viewport.
- **Content reflows at 320 CSS pixels wide**, a 1280-pixel window zoomed to 400%, with no scrolling
  in two directions. Content that needs two dimensions, such as a map or a data table, is exempt.
- **Text survives wider spacing**: line height and paragraph, letter and word spacing at WCAG's Text
  Spacing values lose nothing.
- **Text and its containers should be sized in relative units**, such as `em`, so a person's text
  size setting applies.
- **The interface works in both orientations**, unless one is essential, as for a piano keyboard.

### Motion & Flashing

- **Motion follows the reduced-motion setting.** When `prefers-reduced-motion` is `reduce`, replace
  motion such as parallax, zooming and sliding with a fade, or remove it. For people with
  vestibular disorders, motion can bring on nausea and migraine headaches.
- **Anything that moves, blinks or scrolls by itself for more than five seconds**, beside other
  content, has a control to pause, stop or hide it. So does content that updates by itself.
- **Nothing flashes more than three times in any one second.**

### Pointers & Targets

- **Targets are at least 24 by 24 CSS pixels**, or spaced so that a 24-pixel circle centered on
  each touches no other target or circle. WCAG's Target Size (Minimum) criterion sets out the
  exceptions, such as a link in a sentence.
- **The controls people use most should be 44 by 44 CSS pixels**, where the layout allows.
- **Anything done by dragging also works with single taps or clicks**, such as arrow buttons beside
  a list that can be sorted.
- **A gesture that follows a path or uses two fingers has a single-pointer alternative.** An action
  runs when the pointer is released, so a person can slide off it to cancel.

### Forms & Errors

- **Every field has a visible label tied to it in code**, with `<label for>`, and placeholder text
  never stands in for one. Related choices, such as radio buttons, sit in a `<fieldset>` with a
  `<legend>`.
- **Say what a field needs before the person fills it in**, such as a format, and mark required
  fields in words.
- **A field about the person names its purpose with `autocomplete`**, such as `email` or
  `street-address`, so the browser can fill it in.
- **An error names the field, and says what is wrong and how to fix it, in text.** Show it beside
  the field, and in a list at the top of the form with a link to each field. When a submission
  fails, move focus to that list.
- **Never make a person enter again what they gave earlier in the same process**: fill it in, or
  offer it to pick.
- **A submission that commits money, signs an agreement or deletes data** can be checked and
  corrected before it is final, or undone.
- **A time limit warns before it runs out and lets the person extend it**, or turn it off, unless it
  is essential.

### Signing In

- **No step of signing in or recovering an account rests on a memory test or a puzzle**, unless
  the step offers another way. Recalling a password, typing a code by hand and solving a puzzle are
  all such tests.
- **Let browsers and password managers fill every field, never block paste**: give each its
  `autocomplete`, such as `current-password`.
- **Take a one-time code in one field that accepts it pasted whole.**
- **Offer a way in that needs no memory test**, such as a passkey or an emailed link.
  [Security & Secrets](../operations/Security-&-Secrets.md) owns how sign-in stays secure.
- **A password field should offer to show what was typed.**

---

## 💻 Command-Line Tools

A terminal gives a screen reader little more than lines of text: no markup says what is a heading,
a table or a control. [WCAG2ICT](https://www.w3.org/TR/wcag2ict-22/) applies the bar to
command-line tools, and research with developers who use screen readers found the barriers these
rules remove.

### Color In The Terminal

- **Color never carries meaning alone.** Say it in words as well: `error:`, `warning:`, `passed`,
  `failed`.
- **Honor `NO_COLOR`.** When it is set to any non-empty value, add no ANSI color. A flag or the
  tool's configuration may turn it back on.
- **Turn color off on any stream that is not a terminal, and when `TERM` is `dumb`**, and offer a
  `--no-color` flag.
- **Leave the background to the terminal**, and color text with the basic ANSI colors, which the
  person's terminal theme can remap. Their theme, not your code, then decides the contrast.

### Output A Screen Reader Can Follow

- **No animation by default.** A spinner or a bar redrawn in place reaches a screen reader as a
  stream of symbols. Report progress in plain lines instead, such as `Downloaded 3 of 10 files`.
- **Animation may be a setting a person turns on**, and it never runs when output is not a
  terminal.
- **Say what happened, briefly, even on success.** A command that ends in silence leaves a person
  who cannot see the screen unsure whether it worked. A `--quiet` flag may silence it for scripts.
- **Put one fact on a line, with its label**, such as `Status: merged`, and give the outcome in
  words.
- **Give every table or long listing a plain form**: `--plain` for one record to a line, and
  `--json` for its structure. Never draw a table or a box in line-drawing characters as its only
  form.
- **Use symbols and emoji beside words, never in place of them.** A screen reader reads them by
  name, or not as intended.
- **Every prompt has a flag or argument that answers it**, and the tool never prompts when input is
  not a terminal. A prompt asks a plain question: a menu redrawn in place is hard to follow by ear.
- **A full-screen terminal program moves the cursor to the selected item.** A highlight bar alone
  can leave a screen reader behind.
- **Error messages read well aloud**: plain words that say what went wrong and what to do next,
  never a raw regular expression.
- **Full documentation lives in the repository's Markdown too**, as `--help` and man pages reach a
  screen reader as unstructured text.

---

## 📊 Images & Charts

Output a program makes for people, such as a chart, a diagram or a generated page, meets the bar of
the interface that shows it. A page a program publishes, such as a report, is a web page, and meets
[Web Pages & Apps](#-web-pages--apps) in full.

- **Every image a program publishes carries a text alternative**: a short one that gives its point,
  and for a chart or diagram, a long one with its data, as a table or as text beside it.
- **State the point in the text around it**, such as "Sign-ups doubled in March", so no one has to
  read it from the picture.
- **Color never tells series apart alone.** Label each line or bar directly, or add shapes or
  patterns.
- **Each line, bar or marker a reader needs contrasts at 3:1** with what is next to it, and text in
  the chart at 4.5:1.
- **Labels, legends and values stay text** where the format allows, as in SVG, never pixels.
- **An API that returns an image, a chart or media for people also returns its text alternative**,
  and text for people carries its language, so every interface that shows them can meet this bar.
  [API Design & Versioning](API-Design-&-Versioning.md) owns the shape of the response.

---

## ✅ Testing

[Testing Strategy](../distribution/Testing-Strategy.md) owns how tests are written and run; this
section adds what accessibility needs. Tools find only part of the failures and people find the
rest, so every interface gets each check below that applies to it.

> [!IMPORTANT]
> A passing automated check shows only that the tool found nothing. It never proves an interface
> meets the bar.

| Check                      | When                                                      | What it finds                                                                                  |
| :------------------------- | :-------------------------------------------------------- | :--------------------------------------------------------------------------------------------- |
| **Automated checks**       | In the `lint` and `test` checks, so on every pull request | What code alone shows: missing names, labels and alternatives, low text contrast, invalid ARIA |
| **Keyboard pass**          | Every change to how something is used                     | Controls out of reach, traps, and focus that is lost, hidden or out of order                   |
| **Zoom and settings pass** | Every change to layout, text or motion                    | Content lost at 200% text or 320 pixels wide, ignored settings, low contrast in a theme        |
| **Screen reader pass**     | Every component or flow you add, and every major change   | Names, roles, states and announcements that are missing, wrong or confusing                    |
| **User research**          | While each main flow is designed and built                | Whether people with disabilities can finish the task, and what slows them down                 |

### Automated Checks

- **Run an accessibility engine, such as axe-core, over every page and state in the browser
  tests**, and turn on the accessibility rules of the project's linter where it has them.
- **They run in the repository's lint and test commands**, which the `lint` and `test` checks in
  continuous integration (CI) run too, so you and CI run the same checks, and a failure fails CI.
- **Tools miss what needs judgment**: whether alt text is right, whether the focus order makes
  sense, whether a widget works by keyboard, whether captions are accurate. They can also be wrong.
- **Never turn off an accessibility rule to make a change pass**: Testing Strategy forbids
  weakening any test.

### Manual Passes

- **Keyboard**: put the mouse away, and finish each task with the keyboard alone, watching focus at
  every step.
- **Zoom and settings**: zoom to 200% and 400%, narrow to 320 pixels, and try reduced motion, forced
  colors and each theme you ship.
- **Screen reader**: use a desktop screen reader and a mobile one, such as NVDA and VoiceOver. Read
  every element, move by headings and landmarks, and fill in and submit every form.
- **Learn a screen reader's basic commands before you test with it**, so a failure you report is
  the interface's, not yours.
- **Command-line tools**: run each command with `NO_COLOR` set, piped to a file, and with a screen
  reader reading the terminal.
- **Anyone can start with W3C's A First Review Of Web Accessibility** on any page; a page can pass
  it yet hold serious barriers.

### Research With People

- **Include people with disabilities and assistive technology users in user research**, from early
  designs on, and cover their costs.
- **Their use finds barriers a conformance check misses.** Never take one person's needs as
  everyone's.
- **Before a website or app first goes public, evaluate it against every WCAG 2.2 AA criterion**,
  following W3C's [WCAG-EM](https://www.w3.org/TR/WCAG-EM/). Where the project can pay for one, an
  independent audit should do it.

---

## 📣 Reports & Fixes

- **Anyone can report a barrier** with the Accessibility Report issue form. The account's
  [`.github` repository](https://github.com/tannergolden/.github) serves it, with an accessibility
  page that says what happens next, to every repository that has none of its own.
- **A repository that sets its own issue forms includes an accessibility report**, as GitHub then
  serves none of the account's.
- **A barrier is a bug, never a feature request.** Triage sets its priority by what it stops a
  person from doing, as [Repository Labels](../references/Repository-Labels.md) sets out.
- **Accessibility work carries the `type: accessibility` label**: the form sets it on a report, and
  a fix's author on the pull request.
- **A fix lands with a test that fails without it**, wherever a tool can check the barrier, as
  Testing Strategy sets for every bug fix.
- **Answer the person who reported it**, and offer a way around the barrier while the fix waits,
  where there is one.
- **Every published website or app links an accessibility statement on every page**: its standard,
  known barriers and how to report one.

---

## 🔗 See Also

- [Standards Index](../README.md): every standard on this account.
- [Guiding Principles](../introduction/Guiding-Principles.md): why this account builds for the
  people who use its work.
- [Glossary](../references/Glossary.md): the terms these standards use.

---

<div align="center">

**Works for everyone, or it is not finished.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
