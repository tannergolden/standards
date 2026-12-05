<!--
title: '🔄 TEMPLATE SYNC'
description: 'How a repository generated from a template takes its later fixes when its owner runs the sync: what syncs, how an owner opts out, how conflicts are kept, and what it never does.'
type: guide
-->

<!-- markdownlint-disable MD041 -->
<div align="center">

# 🔄 TEMPLATE SYNC

<a name="top"></a>

**A generated repository that can take the template's later fixes, whenever its owner wants them.**

_On request. Per file. Merged, never overwritten. Every choice yours._

</div>

---

## 💡 What It Does

"Use this template" hands over a copy and then forgets it. Every fix the template gets afterwards -
a workflow stub, a repository script, a seeded document - would stay in the template. Template sync
carries those fixes into a generated repository as **one evolving pull request**, merged with
whatever the owner has changed, and only for the paths the owner leaves it.

> [!IMPORTANT]
> **It runs only when the owner runs it.** The stub has no schedule: the sync starts when somebody
> dispatches **🔄 Template Sync** from the Actions tab, and at no other time. A repository whose
> owner never does is never offered a change, let alone given one - the template's fixes wait,
> released and tagged, until they are wanted.

Four pieces make it up, and each has exactly one author:

| Piece                       | Where                                                                  | Written by                                                      |
| :-------------------------- | :--------------------------------------------------------------------- | :-------------------------------------------------------------- |
| The `🔄 Template Sync` stub | `.github/workflows/template-sync.yml`                                  | The template; yours to edit or delete like any stub             |
| The list                    | `.github/template-sync`                                                | The template's defaults, then your choices                      |
| The lock                    | `.github/template-sync.lock`                                           | Initialisation first, then the sync. Never edited by hand       |
| The engine                  | `.github/scripts/template-sync.py` and `templatesync/` beside it, here | These standards, called through `.github/actions/template-sync` |

The engine is called, never copied, like every other piece of logic here: a fix to how syncing works
reaches every repository pinned to `@v1` on its next run.

---

## 🔁 One Sync, Step By Step

1. You dispatch **🔄 Template Sync** from the Actions tab, and the stub calls the reusable workflow.
   Nothing else starts it. Nothing runs before initialisation has finished either: a repository
   still carrying `.github/TEMPLATE_INIT` is left alone.
2. The template is fetched at the major it follows - `v1` by default - as a bare clone outside your
   working tree, so nothing of it can be committed by accident. The sync is worked out on the branch
   it will be proposed against: the default branch, or the stub's `base:`.
3. `.github/template-sync` is redrawn from the template's latest list, keeping every choice you made.
4. Every path the list keeps current is decided on its own, by a three-way merge between the
   template's version when the file last synced, the template's version now, and yours.
5. The result is committed to `chore/template-sync` and proposed as one pull request, labeled
   `automated`. A later run rewrites that branch from your default branch and refreshes the pull
   request's title and description, so a squash merge records the run it merges.
6. One issue, **🔄 Template sync is waiting on you**, stays open while any file waits on you, and
   closes itself on the first run that finds nothing does.

---

## 📋 The List: `.github/template-sync`

The file names **every path the template ships**, in `.gitignore` syntax, read by git's own matcher:

```gitignore
# --- Kept current ---------------------------------------------------------
/.github/workflows/checks.yml
/docs/templates/ADR.md

# --- Yours: seeded once, never synced ------------------------------------
#/README.md
#/LICENSE

# --- Only ever in the template -------------------------------------------
#/.github/TEMPLATE_INIT

# --- Your rules ----------------------------------------------------------
!/docs/templates/**
```

| You want                                             | Do this                                                   |
| :--------------------------------------------------- | :-------------------------------------------------------- |
| To keep a file as your own                           | Put a `#` in front of its line: `#/docs/templates/ADR.md` |
| To keep your lines in a file, and take the rest      | Add `# keep mine: /path/to/file` under **Your rules**     |
| The template to update it again                      | Take the `#` away                                         |
| To stop a whole folder                               | Add `!/docs/templates/**` under **Your rules**            |
| To have a file the template left to you kept current | Take the `#` away from its line                           |
| To stop syncing altogether                           | Delete `.github/workflows/template-sync.yml`              |

How the file is read:

- **A line naming a path keeps it current. `#/path` - a hash with no space - leaves it alone.** A
  line starting `# ` is a note.
- **Your rules come last and win.** Anything you write that the template did not - a pattern, a
  negation, a note of your own - moves under **Your rules** on the next sync and stays there.
- **A deleted line reads as switched off**, and the next sync writes it back with a `#`, so the file
  always shows everything the template ships.
- **The last match wins**, exactly as in a `.gitignore`. Start every pattern with `/`, or it matches
  that name in every folder.
- **A new file the template adds arrives as a new line** in the same pull request as the file itself,
  so nothing lands unannounced.
- **What the template keeps for itself never arrives.** A file named under
  `# --- Only ever in the template` - the sentinel, a contract only the template is held to - was
  deleted by initialisation and has no baseline here, so no sync offers it. Its line stays,
  switched off: take the `#` away and the next sync adds it. A workflow file is the one exception:
  GitHub lets the workflow token change nothing under `.github/workflows/`, so initialisation leaves
  it in place, names it, and you delete it. No sync touches it while its line is off.
- **A README the template keeps for itself gives way to yours.** A template whose README describes
  the template names `/README.md` under that heading. Initialisation deletes it and writes your
  repository's own in its place, from the seed in `docs/templates/Project-README.md`, titled with
  your repository's name and described by its description on GitHub. Its line stays switched off and
  it has no baseline here, so no sync offers the template's README back or reads yours as a conflict.
- **On a public repository the vulnerability issue form goes too.** Every issue on a public
  repository is public, so initialisation deletes `.github/ISSUE_TEMPLATE/Vulnerability-Report.yaml`
  there. Unlike a file the template keeps for itself, its line stays on and it keeps a baseline, so
  the first sync reads its absence as your deletion: it lists it under 🙈 Switched off, because you
  deleted it, writes its line back with a `#`, and never re-creates it. Take the `#` away, should the
  repository go private, and the next sync restores it.

> [!WARNING]
> **A deleted list is restored, not obeyed.** Deleting `.github/template-sync` might mean "stop", so
> the next sync writes it back with the template's defaults and syncs nothing else that run. To stop,
> delete the stub.

---

## 🔀 How Each File Is Decided

The third column is the heading the file is listed under in the pull request.

| The template...      | Your copy...                      | In the pull request                                                 |
| :------------------- | :-------------------------------- | :------------------------------------------------------------------ |
| changed it           | is untouched                      | ✅ Updated to the template's version                                |
| changed it           | changed elsewhere                 | 🔀 Merged with your changes: both kept                              |
| changed it           | changed the same lines            | ⚠️ Needs you: yours untouched, the template's change shown          |
| changed it           | changed the same lines, kept mine | 🧷 Merged, your lines kept where you both changed them              |
| added it             | does not exist                    | 🆕 Added, in your identity                                          |
| added it             | already exists, different         | ⚠️ Needs you: yours untouched                                       |
| has a section in it  | already exists, without it        | 🧩 Its section taken in under its heading, the rest yours           |
| changed its section  | left its section as it was        | 🧩 Its section brought up to date, the rest yours                   |
| changed its section  | changed that section              | ⚠️ Needs you: yours untouched, the template's change shown          |
| removed it           | is untouched                      | 🗑️ Removed, as the template removed it                              |
| removed it           | was changed                       | 📌 Kept as yours after the template removed it                      |
| moved it             | is untouched or merges            | 🚚 Moved by the template, your changes with it                      |
| moved it             | was switched off or deleted       | Stays off at the new path                                           |
| -                    | is deleted                        | 🙈 Switched off, because you deleted it: recorded, never re-created |
| -                    | was deleted, and switched back on | ♻️ Switched back on and restored                                    |
| reshaped its list    | is switched off                   | ✋ Held off, as you chose: your choice is written back by name      |
| changed a workflow   | -                                 | ⏸️ Waiting on a token, until one that can write workflows exists    |
| ships an unsafe path | -                                 | ⛔ Skipped as unsafe: never written                                 |
| -                    | is switched off                   | Never touched                                                       |

**Every file keeps its own baseline** - the template version it last merged from - in the lock. A
file that did not merge keeps the baseline it had, so its change is offered again on every run until
it lands. That is why merging a sync pull request with a conflict still in it is safe: nothing is
lost, and the issue keeps the file in view.

A conflict settles once the lines the template changed read as the template has them, or once the
file is switched off. Make that change on your default branch, never on `chore/template-sync`: each
run rewrites the sync branch from the default branch, and what was committed to it goes with it.

**A line you made your own can stay yours.** A command in `checks.yml`, say, is a choice, and
switching the whole stub off to keep it would cost every later fix to the rest of it. Add a note
under **Your rules** naming the file - `# keep mine: /.github/workflows/checks.yml` - and from the
next sync on, wherever you and the template both changed the same lines, yours stand: the
template's other changes to the file still arrive, its change to your lines is shown in the pull
request and not applied, and nothing waits on you. Delete the note to be asked again. It is the
owner's alone - a note above **Your rules** is the template's and decides nothing - and it names one
file exactly, never a pattern.

**A choice survives the template reshaping its list.** When a template folds the lines for several
files into one pattern, or splits one, a file you had switched off stays off: the sync writes the
choice back by name under **Your rules** and reports it as held off.

**A machined index is never merged.** The rows inside an `AUTO-INDEX` block are
drawn from the files beside it, and a redraw re-pads every row when one longer entry arrives - so a
folder log you never touched by hand still reads as changed after you add one file. Only the prose
and markers around a block are compared and merged; the rows are yours as they stood, and once a
sync has written anything, every block in every file it keeps current is redrawn from the tree it
leaves, by the same indexer 🗂️ Machined Indexes runs. Its pull request needs no index fix after it.

**What your repository generates from its own files is redrawn too.** A notes vault keeps a catalog
of every note's title and description, the template's notes among them; it is drawn from your files,
so it is yours and never synced, and a sync that rewrites one of the template's notes leaves it
behind for your own checks to fail on. So a template names the command that redraws such files, as
`# redraw: python3 .github/scripts/update-vault.py` in its list, above **Your rules**, and once a
sync has written anything it runs: from the repository root, without a shell, and only in a
repository generated from the template, never in one that follows it through a mapping. What it
changes joins the same pull request, which names each file. A command that fails is said in the pull
request, with what it printed, and that pull request never merges itself; the sync it follows is
still proposed.

**The command never runs where a secret can be read.** It runs your repository's own code, and a
runner holds every secret its job names, so it never runs in the job that syncs. That job stages
what it wrote on `chore/template-sync-staged`, a job with a read-only token and no secret runs the
command there, and a third job, which runs nothing from your repository, applies what it changed
and proposes the whole of it as the one pull request. That job refuses an edit that makes a symlink
or an executable or changes a file's mode, since no generator does, and a pull request whose redraw
changed anything under `.github/`, where your automation lives, waits for you rather than merging
itself. An edit too large to hand from one job to the next, about half a megabyte of diff, is said
in the pull request instead, for you to redraw yourself.

**A block your repository draws is never merged either.** A notes vault lists its owner's people,
projects and summaries in blocks of the template's own READMEs, between `<!-- brain:NAME ... -->`
and `<!-- /brain:NAME -->`, drawn by its own script, so each one differs from the template's, and a
template that rewords a line in or beside one would make every vault with entries conflict over
lines its owner never wrote. So a template names their namespace in its list, as
`# drawn blocks: brain`, above **Your rules**: their rows are taken out of all three sides before
the merge, like a machined index's, the prose and markers around them merge, and your own rows go
back in. The `# redraw:` command the list names then draws them again. A marker counts only on a
line of its own, outside a code fence, so one named in a sentence is text.

**A sealed block is never merged either.** A block marked `<!-- NAME:BEGIN sha256:<hash> -->`, such
as the `INTELLIGENCE` block tannergolden/intelligence delivers into `AGENTS.md`, belongs to the
machine that sealed it, which rewrites it and its marker line on every release. So the whole block,
marker line included, is taken out of all three sides, the rest of the file merges, and the block
comes back exactly as your repository holds it. Your own sync keeps it current; Template Sync never
offers the template's copy of it, and never conflicts over it.

**A section the template keeps in a file you write is synced on its own.** Some files are yours,
not the template's: an `AGENTS.md` holds your commands and your conventions, and a repository
generated before the template shipped one already has its own, so a whole-file merge would have no
baseline and could only conflict. So a template marks the lines every repository should carry there
between `<!-- TEMPLATE-SYNC:BEGIN -->` and `<!-- TEMPLATE-SYNC:END -->`, and a Markdown file whose
template version holds such a block is synced one block at a time. A block your file lacks is put
in at the end of the section under the heading it follows in the template, or above the footer, or
at the end; one you left as the template had it is brought up to date; one the template drops is
taken out. Every other line stays as you wrote it, and so does a block you changed, which is a
conflict like any other, or took out, which stays out. A second block in one file takes a name,
such as `<!-- TEMPLATE-SYNC:RESEARCH:BEGIN -->`. A heading inside a block another machine writes,
such as the `INTELLIGENCE` block, is never where a section is put.

**A file the template keeps whole stays whole, another template's section in it included.** A
template derived from another can take that template's section into a file it writes itself, such
as an `AGENTS.md` whose every other rule is its own. Read as a file its owner writes, that section
would be all that ever synced, and every later change to the rest of the file would stop reaching
the repositories generated from it, without a word. So such a template writes
`# kept whole: /AGENTS.md` in its list, above **Your rules**: the file then merges as a whole, like
any file the list keeps current, the section with it. The note is the template's, read from its
list at the version synced to; one in your copy decides nothing.

**A `docs/` or `assets/` you hid is synced where it lives.** A repository may keep the template's
`docs/` as `.docs/`, or its `assets/` as `.assets/`, out of the way of its own folders, as a notes
vault does. When yours tracks files under `.docs/` and none under `docs/`, every file the template
keeps under `docs/` is read and written in `.docs/` instead: a change merges into your copy there, a
new file arrives there, and no sync ever brings `docs/` back. The same holds for `assets/`. Your list
and the lock keep naming the template's paths, such as `/docs/README.md`, so a lock recorded before
you moved the folder still holds; a `# keep mine:` note may name the file by either path. A folder
the template itself ships under the hidden name is never relocated onto. Only paths move, never the
words in a file, so a page that names `docs/` still does.

**In `.gitignore`, other ignore files and `.gitattributes`, two additions in one place are kept.**
Both appending to the end of `.gitignore` is the commonest change either side makes, and git calls
it a conflict only because both landed after the same line. The template's lines go first and
yours last, so yours still win, as git reads these files; an entry both added is kept once, where
you put it. A change to a line either side started from is still a conflict, so a pattern you
deleted never comes back this way.

**A release that changes nothing you would see opens no pull request.** Forgetting a file you had
switched off, or the template redrawing only its own index rows, is bookkeeping: it is written to
the lock with the next change that matters. A file you had already brought up to date by hand is
not bookkeeping - its baseline moves, so the template's next edit to those lines merges cleanly.

> [!IMPORTANT]
> **One baseline per repository would lose changes, and only across two runs.** A run with twenty
> clean updates and one conflict gets merged; a single baseline then sits past the conflicted
> change, and no later run ever sees it again. Replaying a template's real history showed
> it happening in most histories that met a conflict. Per-file baselines are the fix, and the test
> suite carries a mutation test that fails if the design ever regresses.

### Your identity, not the template author's

Initialisation rewrote the template author's identity in your repository - the licence holder, the
documentation footers, the contact links, and a YAML `author:` naming the template's author. Template sync
passes every template file through **init's own function** before merging, with the identity init
recorded in the lock, so a new file arrives with your name in its footer and an unchanged one never
looks like your edit. References to repositories on the template's account - `tannergolden/standards`
above all - are addresses and stay as they are, and so does everything inside a sealed block: its
words belong to the machine that sealed it.

---

## 🛡️ What It Never Does

- **Write a conflict marker.** A conflict leaves your file byte for byte as it was.
- **Re-create a file you deleted**, under its old name or a new one - unless you take the `#` off
  its line again.
- **Go backwards.** A repository generated from a commit newer than the release it follows - between
  a merge to the template and the release after it - is told so, and changed only once the template
  releases past it.
- **Touch a path the template does not ship**, or one your list leaves alone.
- **Write `.github/TEMPLATE_INIT`**, whatever a list says: it would re-run initialisation.
- **Write through a symlink, outside the repository, or over a symlink or submodule of yours.**
- **Push to your branch.** It proposes; you merge - unless the stub sets `automerge: true`, which
  merges a sync with nothing waiting once its checks pass. A run with something waiting takes back
  any auto-merge an earlier run turned on.
- **Trust a lock it cannot validate.** A malformed lock stops the run with a sentence naming the
  problem, before anything is planned.

---

## 🔑 Tokens

**The GitHub App is the preferred route, and `BOT_ACCESS_TOKEN` the fallback.** With the stub
passing `app-id: ${{ vars.BOT_APP_ID }}` and the `BOT_APP_PRIVATE_KEY` secret, each job mints an
App token that lasts an hour, and the personal token is never read. Creating and installing the App:
[🔐 Security & Secrets → The Automation App](../../operations/Security-&-Secrets.md#-the-automation-app).

| With neither the App nor a `BOT_ACCESS_TOKEN`                                | With either                                                    |
| :--------------------------------------------------------------------------- | :------------------------------------------------------------- |
| Files under `.github/workflows/` wait, named in the PR and issue             | They arrive like any other file                                |
| The pull request's checks wait until someone with write access approves them | CI runs on it                                                  |
| A **private** template cannot be fetched at all                              | It can, if the App is installed on it or the token can read it |

The default `GITHUB_TOKEN` can do everything else: read a public template, push the branch, open the
pull request - once **Allow GitHub Actions to create and approve pull requests** is on, which 🎯
Apply Standards' `apply-settings` sets - and keep the issue. The App needs **Contents**, **Pull
requests** and **Workflows** write on your repository; it finds and fetches the template with a
second token, narrowed to **Contents** read on every repository of your account it is installed on,
so a private template is readable once the App is installed on it too. `BOT_ACCESS_TOKEN` is the
same secret every automation pull request here uses: a PAT with the `repo` and `workflow` scopes, or
a fine-grained token with **Contents**, **Pull requests**, **Issues** and **Workflows** write on
your repository - plus **Contents** read on the template, when the template is private.

**What the token can do is read from the token.** A classic PAT names its scopes, so one without
`workflow` is treated like no token for workflow files: they wait, and everything else arrives. A
fine-grained token, or the App's, names none and is trusted to have **Workflows** write; without it,
GitHub refuses the push and the run fails, saying so.

---

## 🏷️ Versions

A template publishes releases with **🏷️ Cut Release**: `vX.Y.Z` for the version, and the moving `vX`
that generated repositories follow. Template sync follows `v1` unless the stub says otherwise:

```yaml
uses: tannergolden/standards/.github/workflows/template-sync.yml@v1
with:
  ref: 'v2'
```

A new major of a template is a breaking change to the scaffold, so it is never followed on its own:
moving `ref` is a decision. Until a template has published its first `v1`, the sync reports that
there is nothing to sync to yet and succeeds.

Every option the stub can pass, under `with:`:

| Input       | Default                                  | What it does                                                                       |
| :---------- | :--------------------------------------- | :--------------------------------------------------------------------------------- |
| `ref`       | `v1`                                     | The template tag to follow                                                         |
| `automerge` | `false`                                  | Merges the pull request once its checks pass - only when nothing in it waits       |
| `base`      | The repository's default branch          | The branch the sync is worked out on, and its pull request targets                 |
| `template`  | The lock, then GitHub's record of origin | The template, as `owner/repo`, for a repository GitHub does not know the source of |

---

## 🧪 How It Is Tested

The engine is tested here, on real git repositories, with no network:

| Suite                               | What it holds                                                                              |
| :---------------------------------- | :----------------------------------------------------------------------------------------- |
| `tests/template-sync-decisions.py`  | Every combination of baseline, template and owner state against six safety rules           |
| `tests/template-sync-run.py`        | Each promise above, played out end to end                                                  |
| `tests/template-sync-list.py`       | The list's redraw rules, and git's matcher on hostile path names                           |
| `tests/template-sync-lock.py`       | Every way a lock can be wrong, refused                                                     |
| `tests/template-sync-properties.py` | Random template histories against random owners, and the bad designs they catch            |
| `tests/template-sync-edges.py`      | The cases review and real use found: edits, deletions, choices, indexes, ignores, notes    |
| `tests/template-sync-mapping.py`    | A mapped sync: relocations, replaced text, exclusions, and its own lock and list           |
| `tests/template-sync-workflow.py`   | The workflow, the action, the token policy, the issue, and init's first lock               |
| `tests/init-template-removal.py`    | What init deletes, the workflows it leaves alone, and every sync after it                  |
| `tests/init-template-visibility.py` | The vulnerability issue form init deletes from a public repository, and the syncs after it |
| `tests/init-template-readme.py`     | The README init writes in place of the template's own, and the syncs after it              |

The random histories carry an **oracle that does not ask the engine**: every line is a unique token,
so "did the template's change arrive" is a set question. Each known-bad design - one baseline per
repository, no identity rewrite, reinstalling deletions, conflict markers, ignoring the list, judging
removed files by the new list - is patched in by a mutation test, and must be caught.

```bash
python3 -m pytest tests/template-sync-*.py
TEMPLATE_SYNC_SEEDS=2000 python3 -m pytest tests/template-sync-properties.py -k random_history
```

---

## 🗺️ A Mapping

A repository that is not generated from its template, but keeps itself in step with one by contract,
syncs through a **mapping** instead of a list: the action's `map:` input names a JSON file the
contract was written out as. A template derived from another syncs this way, through its
`.github/template-derive.json`, as the next section sets out. A mapping changes four things:

- **Paths and text are the contract's.** A folder can be relocated, text the contract replaces -
  a footer - is replaced, and excluded paths never arrive. Nothing passes through init's identity
  rewrite: both repositories belong to the same owner.
- **It keeps its own lock**, named by the mapping, so it never touches `.github/template-sync.lock`.
- **The repository's own list is amended, not redrawn**: a file that arrives gains its line, and one
  that leaves loses it, so the list still names every file the repository ships.
- **A file deleted here is drift, not a choice.** It is reported as needing you, and its baseline
  is kept, until the contract records the difference. The issue is named after the mapping, so a
  mapping named 🔄 Template Sync opens **🔄 Template Sync is waiting on you**.

---

## 🧬 A Template Derived From Another

The golden path template, the one named `path`, follows no template itself. A repository generated
from it can be made a template of its own - a vault, a kit, a service skeleton - and still take
the golden path template's fixes. It runs both jobs: its `check`
keeps its own list whole, since that list is the one its own generated repositories read, and a
dispatch of **🔄 Template Sync** syncs it from the template it came from, as a mapped sync.

- **Its derivation is a mapping**, kept in `.github/template-derive.json` in the format above, with
  `.github/template-derive.lock` as its lock and `.github/template-sync` as its own list. It
  excludes what this template removed, relocates what it moved and replaces what it reworded.
- **Every other file of the template it came from arrives**, merged with this template's own
  changes, and a file that arrives gains a line in its list copying that template's choice, so its
  own generated repositories keep it current, or leave it to their owners, as the golden path does.
- **Record its lock once**, at the commit the repository was generated from, while every file that
  template ships is still here:
  `template-sync.py lock --template OWNER/REPO --map .github/template-derive.json --template-dir DIR --ref SHA`.
  Name both files under **Only ever in the template** in its list, so nothing generated from it
  inherits them.
- **Without the mapping, a template never syncs.** An ordinary sync redraws a list from the
  template's, which would fold this template's own lines under Your rules; the sync job stops
  instead and says what to write.
- **A file it writes whole is named `# kept whole:`** when it carries a section the template it
  came from keeps, such as that template's research section in an `AGENTS.md` of its own rules.
  Its own sync reads the list of the template it came from, never its own, so it still takes the
  section in as a section; the note makes its generated repositories take the whole file, so its
  rules keep reaching them. No mapped sync runs a `# redraw:` command or masks `# drawn blocks:`: a
  template's own checks hold its files.
- **The rest of its workflows run as they do anywhere else.** The stubs that are silent in a
  template are silent only in the golden path template, so a derived template keeps its
  checks, its governance and its maintenance. Initialisation and `release.yml` stay silent in every
  template: a template never initialises itself, and it releases with **🏷️ Cut Release**, which its
  own generated repositories follow.

---

## 🧰 For Template Authors

- **Name every file you ship in `.github/template-sync`.** The `check` job in the template's own
  `🔄 Template Sync` fails on a file the list does not name, and says which line to add.
- **Anchor every entry with `/`**, write `#/path` for a file each owner keeps, and leave
  **Your rules** empty: that section is the owner's.
- **Remove a file's line when you remove the file.** A line naming nothing fails the check.
- **Mark what you keep in a file each owner writes** between `<!-- TEMPLATE-SYNC:BEGIN -->` and
  `<!-- TEMPLATE-SYNC:END -->`, under the heading it belongs beneath, and keep the file's line
  switched on. Only those lines then sync, into every repository's copy, even one written before
  yours. The check fails on a block that never closes, a second block of the same name, or a block
  in a file the list switches off.
- **Write `# kept whole: /path`** above **Your rules** for a file you keep current whole that holds
  another template's section, **`# redraw: COMMAND`**, once, for the command that redraws what a
  repository generates from its own files, and **`# drawn blocks: NAMESPACE`** for the blocks that
  command draws in files you keep current. The check fails on a `# kept whole:` that names a pattern
  or a file the list does not keep current, on a second `# redraw:`, on one whose quoting does not
  parse, on a `# drawn blocks:` that names no lowercase namespace, and on drawn blocks with no
  `# redraw:` to draw them again.
- **Name what only the template needs under `# --- Only ever in the template`**, one file to a line,
  switched off. A folder below the top level whose files come and go, such as the drawings of the
  template's own README, goes on one line as `#/assets/banners/**`, provided no line above names
  a folder over it whole: git reads no further than that one. Initialisation deletes each of them
  from every generated repository, leaves them out of its lock and redraws every folder log from
  what is left; the check refuses a line there that is switched on, names anything but one file or
  such a folder, or decides none of the files in its folder. It changes nothing under
  `.github/workflows/`, because GitHub refuses the workflow token any push that does: a workflow
  listed there stays, named for each owner to delete, no identity in that folder is rewritten, and
  its log is never redrawn. Keep such a workflow inert outside the template with a guard on a
  repository variable only the template sets, such as
  `github.event.repository.is_template && vars.TEMPLATE_SOURCE == 'true'`: `is_template` is true in
  a derived template too, and a guard on the template's name stops matching when it is renamed.
  The golden path template sets `TEMPLATE_SOURCE` to `true`, and its stubs stay silent where it is
  set. A stub any repository might adopt -
  🏷️ Cut Release, which a kit consumed by tag uses too - belongs with the owner's files instead,
  where it arrives and stays.
- **Name `/README.md` under that heading when your README describes the template**, and ship the
  seed `docs/templates/Project-README.md`. Initialisation writes each generated repository's README
  from it, with that repository's name and description; without the seed, it writes those two alone.
- **Release with 🏷️ Cut Release, soon after each merge.** Generated repositories follow the moving
  major, so a merge to the default branch reaches nobody until a release moves it.
- **Keep the default branch on the line you integrate into, not on a release.** "Use this template"
  copies the default branch, so a repository generated between a merge and the next release starts
  a little ahead of it. That is safe: its first sync sees baselines only the newer history holds,
  says so, and waits until a release passes them, so nothing goes backwards. A default branch on
  `Release` would close the gap and cost more: GitHub names a generated repository's default branch
  after the template's, so every new repository would start on `Release`, and the template's own
  automation, Dependabot's pull requests among it, would propose its changes there.

---

## 🩺 Troubleshooting

| Symptom                                                                 | Cause, and the fix                                                                                                                                                                                          |
| :---------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| "has not published `v1` yet"                                            | The template has no release. Cut one there                                                                                                                                                                  |
| "has not been initialised yet"                                          | `.github/TEMPLATE_INIT` is still here. Let init run, or dispatch it                                                                                                                                         |
| Workflow files keep waiting                                             | Neither the App nor a `BOT_ACCESS_TOKEN`, or a classic one without the `workflow` scope                                                                                                                     |
| "Failed to push branch 'chore/template-sync'"                           | An App, or a fine-grained `BOT_ACCESS_TOKEN`, without **Workflows** write, or branch protection on the branch                                                                                               |
| "Could not fetch" the template                                          | Neither the App nor `BOT_ACCESS_TOKEN` can read it: a private template needs the App installed on it, or a token with read access, and an expired token fails even for a public one. Renew it, or delete it |
| An `App token` error                                                    | The App's key is wrong, or the App is not installed on this repository: the error names which. It never falls back to `BOT_ACCESS_TOKEN`                                                                    |
| "Could not open the pull request"                                       | Turn on **Allow GitHub Actions to create and approve pull requests**, or configure the App or a `BOT_ACCESS_TOKEN`                                                                                          |
| "already holds a newer version"                                         | It was generated after the template's last release. Nothing to do until the next one                                                                                                                        |
| A conflict is reported on every run                                     | It is waiting on you: make the lines match the template's on your default branch, add `# keep mine: /path` for it under Your rules, or put a `#` in front of the file                                       |
| "says this repository syncs from X, and the workflow names Y"           | The stub's `template` input and the lock disagree. Make them agree                                                                                                                                          |
| The lock is refused                                                     | It was edited by hand. Restore it from history                                                                                                                                                              |
| "the template no longer has the version this file was last synced from" | The template's history was rewritten. Make the file match the template's version, or switch it off                                                                                                          |

### 🔗 See also

> [!TIP]
> Every canonical guide is indexed in the [&#x1F4DA; Standards Index](../../README.md). If you
> rename or move a file, update every reference to it across the repository to prevent link drift.

---

<div align="center">

**One copy at the start. Every fix after it, when you want it. Nothing you did not choose.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
