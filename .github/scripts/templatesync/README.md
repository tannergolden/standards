<!--
title: '🔄 TEMPLATE SYNC ENGINE'
description: 'The Template Sync engine, one concern to a module, which template-sync.py beside it loads and runs.'
type: index
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🔄 TEMPLATE SYNC ENGINE

<a name="top"></a>

**The code template-sync.py runs, one concern to a module.**

_Each module imports only from the ones before it._

</div>

---

## 💡 What This Folder Is For

[`template-sync.py`](../template-sync.py) is the script the [`template-sync`](../../actions/template-sync/README.md) action runs and the module `init-template.py`, `check-frontmatter.py` and the tests load by path. The engine it runs is here, one concern to a module, each importing only from the modules before it: `plumbing`, `lists`, `lock`, `mapping`, `merging`, `decisions`, `delivery`, `syncing`, then `cli`. Nothing imports this folder by name: `template-sync.py` loads it afresh from beside itself on every load and copies every name onto itself, so a caller still reads each one from the script, and a test that swaps a name swaps it in every module that holds it. [Template Sync](../../../docs/distribution/automation/Template-Sync.md) says what the engine decides, and why.

---

## 📝 File Log

<!-- AUTO-INDEX:BEGIN dir=. style=log -->

| Entry                          | Purpose                                                                                                                   |
| :----------------------------- | :------------------------------------------------------------------------------------------------------------------------ |
| [`__init__.py`](__init__.py)   | The Template Sync engine, one concern to a module, loaded through template-sync.py beside this folder.                    |
| [`cli.py`](cli.py)             | The command line, with the template's own check and the issue that keeps waiting files in view.                           |
| [`decisions.py`](decisions.py) | One decision per path: the template's own sections in a file the owner writes, a moved file, and the plan.                |
| [`delivery.py`](delivery.py)   | What a sync does once every path is decided: the files written, what the repository draws redrawn, and the report.        |
| [`lists.py`](lists.py)         | The list, .github/template-sync: read, redrawn with every owner's choice kept, and matched by git.                        |
| [`lock.py`](lock.py)           | The lock, .github/template-sync.lock: each file's baseline, the identity init stamped, and a new repository's first lock. |
| [`mapping.py`](mapping.py)     | A mapping, for a repository defined as a delta of its template, and the folders a generated one hid.                      |
| [`merging.py`](merging.py)     | One file's three versions merged: the template's when it last synced, the template's now, and the owner's.                |
| [`plumbing.py`](plumbing.py)   | What every other part of Template Sync stands on: its errors, the files it keeps, git, and safe paths.                    |
| [`README.md`](README.md)       | This file.                                                                                                                |
| [`syncing.py`](syncing.py)     | The sync itself: from the lock, the list and both trees to a plan, a written tree, a new lock and a report.               |

<!-- AUTO-INDEX:END -->

---

<div align="center">

**One way in, and one concern to a module.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden). Distributed under the terms in [LICENSE](/LICENSE).

</div>
