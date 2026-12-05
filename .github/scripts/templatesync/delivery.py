# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""What a sync does once every path is decided: the files written, what the
repository draws redrawn, and the report.

The files are written through git's index, so attributes like eol apply as
on any checkout. Every machined index the sync kept current is redrawn by
the standards' own indexer, and a template's `# redraw:` command runs in
place, or, in the workflow, in a job of its own (`redraw`) whose edit the
job that proposes the pull request applies (`redrawn`). The report is the
pull request's body, cut to what GitHub accepts.
"""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile
from collections.abc import Iterable

from .mapping import Mapping, Relocation
from .merging import Decision, Side
from .plumbing import SyncError, code, decode, encode, git, unsafe
from .plumbing import command as workflow_command

# GitHub refuses a pull request body over 65,536 characters.
REPORT_LIMIT = 60_000


# =============================================================================
# Applying a plan to the working tree
# =============================================================================


def apply(repo: pathlib.Path, writes: dict[str, Side], deletes: Iterable[str]) -> None:
    """Write through git's index, so attributes like eol apply as on any checkout."""
    root = repo.resolve()
    for path in sorted(writes) + sorted(deletes):
        reason = unsafe(path)
        if reason:
            raise SyncError(f"Refusing to touch {path!r}: {reason}.")
        for parent in pathlib.PurePosixPath(path).parents:
            if str(parent) != "." and (root / parent).is_symlink():
                raise SyncError(f"Refusing to touch {path!r}: {parent} is a symlink.")
        if (root / path).is_symlink():
            raise SyncError(f"Refusing to touch {path!r}: it is a symlink.")
    gone = sorted(set(deletes))
    if gone:
        git(root, "--literal-pathspecs", "rm", "-q", "-f", "--ignore-unmatch",
            "--pathspec-from-file=-", "--pathspec-file-nul", data=b"".join(encode(p) + b"\0" for p in gone))
    if not writes:
        return
    info = []
    for path, side in sorted(writes.items()):
        sha = git(root, "hash-object", "-w", "--stdin", data=side.data).decode().strip()
        info.append(encode(f"{side.mode} {sha}\t{path}") + b"\0")
    git(root, "update-index", "-z", "--index-info", data=b"".join(info))
    git(root, "checkout-index", "-f", "-z", "--stdin", data=b"".join(encode(p) + b"\0" for p in sorted(writes)))


def _load_indexer():
    """update-doc-indexes.py, beside template-sync.py: the indexer Machined Indexes runs. None if absent."""
    path = pathlib.Path(__file__).parent.with_name("update-doc-indexes.py")
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("update_doc_indexes", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def redraw_indexes(repo: pathlib.Path, paths: Iterable[str], title: str = "Template sync") -> list[str]:
    """Redraw every machined index in `paths` from the working tree as it now stands.

    The standards' own indexer, so a block comes out exactly as the owner's
    Machined Indexes would draw it. Best-effort: a block it cannot draw is left
    as merged, with a warning under `title`, for that workflow to name.
    Initialisation calls it too, once it has deleted what only the template
    needed.
    """
    root = repo.resolve()
    wanted = [p for p in paths if (root / p).is_file() and not (root / p).is_symlink()
              and b"AUTO-INDEX:BEGIN" in (root / p).read_bytes()]
    indexer = _load_indexer() if wanted else None
    if indexer is None:
        return []
    redrawn: list[str] = []
    here = os.getcwd()
    try:
        os.chdir(root)
        for path in wanted:
            try:
                if indexer.process(path, True):
                    redrawn.append(path)
            except (SystemExit, OSError, ValueError) as exc:
                print(workflow_command("warning", f"Could not redraw the machined index in {path}: {exc}", title=title))
    finally:
        os.chdir(here)
    return redrawn


# ⚠️ WHAT A REPOSITORY GENERATES FROM ITS OWN FILES GOES STALE IN EVERY SYNC.
# A notes vault keeps a catalog of every note's title and description, drawn
# from its own notes and the template's alike, so it is the owner's file and
# never synced. A sync that rewrites one of the template's notes leaves that
# catalog behind, and the repository's own check fails the pull request - in
# every repository, on every release, whether its owner touched a thing or
# not. So a template names the command that redraws such files, as
# `# redraw: COMMAND` in its list, and once a sync has written, it runs:
# from the repository root, without a shell, and with only the variables a
# program needs to start. What it changes joins the pull request. One that
# fails is said in the pull request, which then never merges itself; the
# sync it follows is still proposed.
#
# ⚠️ IN THE WORKFLOW IT RUNS IN A JOB OF ITS OWN, WITH NO SECRET IN IT. The
# command runs this repository's own code, and a runner holds every secret
# its job names, so in the job that syncs, that code could read
# BOT_ACCESS_TOKEN however bare its environment. So the workflow syncs with
# `--redraw later`: the report holds a note in place of the outcome, the
# sync job stages what it wrote, `redraw` runs the command there in a job
# with a read-only token and hands on only its edit, and `redrawn`, in the
# job that proposes the pull request, applies that edit without running
# anything from the repository and puts the outcome where the note was.
REDRAW_SECONDS = 300
REDRAW_ENV = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "SYSTEMROOT")
REDRAW_TAIL = 20
REDRAW_MARK = ("<!-- template-sync:redraw -->", "<!-- /template-sync:redraw -->")
# Characters of compressed edit one job hands the next: it travels in one
# environment variable, and Linux holds one to 128 KiB.
REDRAW_HANDOFF = 120_000
# What a generator may do to a file. Anything else - a symlink, an
# executable, a mode changed, a submodule - is no generator's work.
REDRAW_SUMMARY = re.compile(r"^ (?:create|delete) mode 100644 \S")


def _unstaged(root: pathlib.Path) -> dict[str, str | None]:
    """Each path the working tree holds apart from the index, and a hash of what it holds now."""
    names = decode(git(root, "ls-files", "-z", "--modified", "--deleted", "--others", "--exclude-standard"))
    held: dict[str, str | None] = {}
    for name in filter(None, names.split("\0")):
        path = root / name
        held[name] = (hashlib.sha256(path.read_bytes()).hexdigest()
                      if path.is_file() and not path.is_symlink() else None)
    return held


def redraw(repo: pathlib.Path, command: list[str]) -> tuple[list[str], str]:
    """Run a template's redraw command once a sync has written. The paths it changed, and what went wrong.

    The sync writes through the index, so whatever differs from the index
    afterwards and did not before - or differs differently - is the
    command's. The second value is empty when the command finished cleanly.
    """
    root = repo.resolve()
    before = _unstaged(root)
    env = {key: os.environ[key] for key in REDRAW_ENV if key in os.environ}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    problem = ""
    try:
        proc = subprocess.run(command, cwd=root, env=env, capture_output=True, timeout=REDRAW_SECONDS,
                              check=False)
        if proc.returncode != 0:
            said = (proc.stdout + proc.stderr).decode("utf-8", "replace").strip().splitlines()
            problem = f"exited with {proc.returncode}" + (
                ":\n" + "\n".join(said[-REDRAW_TAIL:]) if said else ", and said nothing")
    except subprocess.TimeoutExpired:
        problem = f"did not finish within {REDRAW_SECONDS} seconds"
    except OSError as exc:
        problem = f"could not start: {exc.strerror or exc}"
    after = _unstaged(root)
    changed = sorted(p for p in set(before) | set(after) if before.get(p, "") != after.get(p, ""))
    return changed, problem


# =============================================================================
# Reporting
# =============================================================================

HEADINGS = (
    ("conflict", "⚠️ Needs you"),
    ("deferred", "⏸️ Waiting on a token"),
    ("updated", "✅ Updated to the template's version"),
    ("merged", "🔀 Merged with your changes"),
    ("shared", "🧩 The template's section kept current, the rest yours"),
    ("yours-kept", "🧷 Merged, your lines kept where you both changed them"),
    ("added", "🆕 Added"),
    ("restored", "♻️ Switched back on and restored"),
    ("moved", "🚚 Moved by the template"),
    ("deleted", "🗑️ Removed, as the template removed it"),
    ("kept", "📌 Kept as yours after the template removed it"),
    ("owner-deleted", "🙈 Switched off, because you deleted it"),
    ("held-off", "✋ Held off, as you chose"),
    ("unsafe", "⛔ Skipped as unsafe"),
)
EXPLAINED = frozenset({"conflict", "deferred", "kept", "unsafe", "restored", "owner-deleted", "moved", "held-off",
                       "yours-kept", "shared"})


def render_report(*, template: str, version: str, previous: str, decisions: list[Decision],
                  list_changed: bool, mapping: Mapping | None = None, redrawn: Iterable[str] = (),
                  relocation: Relocation | None = None, command: list[str] | None = None,
                  remade: Iterable[str] = (), problem: str = "", later: bool = False, changelog: str = "") -> str:
    where = relocation.here if relocation else (lambda path: path)
    groups: dict[str, list[Decision]] = {}
    for decision in decisions:
        groups.setdefault(decision.outcome, []).append(decision)
    lines = [f"### {mapping.name if mapping else '🔄 Template Sync'}", ""]
    origin = f"`{template}` **{version}**"
    lines.append(f"{origin}, synced from {previous}." if previous and previous != version else f"{origin}.")
    if changelog:
        lines.append(f"What changed, and anything it asks of you: [CHANGELOG.md at {version}]({changelog}).")
    lines.append("")
    counted = [(title, len(groups[key])) for key, title in HEADINGS if groups.get(key)]
    if counted:
        lines += ["| Outcome | Files |", "| :------ | ----: |"]
        lines += [f"| {title} | {count} |" for title, count in counted]
        lines.append("")
    else:
        lines += ["Everything synced is already current.", ""]
    if list_changed and mapping:
        lines += [f"`{mapping.list}` was amended so it still names every file this repository ships.", ""]
    elif list_changed:
        lines += ["`.github/template-sync` was redrawn from the template's latest list. Every "
                  "choice you made in it is kept.", ""]
    if relocation and relocation.pairs:
        lines += [relocation.said(), ""]
    redrawn = sorted(redrawn)
    if redrawn:
        lines += ["🗂️ Every machined index this changed was redrawn from the tree, as Machined Indexes "
                  "would: " + ", ".join(f"`{p}`" for p in redrawn) + ".", ""]
    if later and command:
        lines += [REDRAW_MARK[0], f"🧮 {redraw_said(command)} runs next, in a job of its own with no "
                  "token in reach. What it changes joins this pull request.", REDRAW_MARK[1], ""]
    else:
        lines += redraw_lines(command, remade, problem)
    for key, title in HEADINGS:
        items = groups.get(key)
        if not items:
            continue
        lines += [f"#### {title}", ""]
        for d in items:
            lines.append(f"- {code(where(d.path))}" + (f" - {d.detail}" if d.detail and key in EXPLAINED else ""))
            if d.diff and key in ("conflict", "yours-kept"):
                # Longer than any backtick run inside: a Markdown file's own
                # fences would otherwise close this one partway through.
                fence = "`" * max(3, 1 + max((len(run) for run in re.findall(r"`+", d.diff)), default=0))
                lines += ["", "  <details><summary>The template's change</summary>", "", f"  {fence}diff"]
                lines += [f"  {ln}" for ln in d.diff.splitlines()]
                lines += [f"  {fence}", "", "  </details>", ""]
        lines.append("")
    if mapping:
        lines += [
            "> [!TIP]",
            f"> `{mapping.source or 'The mapping'}` says how this repository differs from `{template}`.",
            "> Everything it does not set apart is synced; a difference belongs there, not in a file.",
        ]
    else:
        lines += [
            "> [!TIP]",
            "> `.github/template-sync` names every path the template ships. Put a `#` in front of",
            "> one to keep it as yours, or add a rule under **Your rules**.",
        ]
    return "\n".join(lines) + "\n"


def redraw_said(command: list[str] | None) -> str:
    return f"`{shlex.join(command)}`" if command else "The template's redraw command"


def redraw_lines(command: list[str] | None, remade: Iterable[str], problem: str) -> list[str]:
    """What the report says of a redraw that ran: the files it drew, and what went wrong."""
    lines: list[str] = []
    remade = sorted(remade)
    said = redraw_said(command)
    if remade:
        lines += [f"🧮 What this repository generates from its own files was redrawn with {said}, as the "
                  "template's list asks: " + ", ".join(f"`{p}`" for p in remade) + ".", ""]
    if problem:
        head, _, rest = problem.partition("\n")
        lines += ["> [!WARNING]",
                  f"> {said} {head.rstrip(':')}, so what this repository generates may be out of date. "
                  "Run it yourself once this merges. This pull request never merges itself while it says so.", ""]
        if rest:
            fence = "`" * max(3, 1 + max((len(run) for run in re.findall(r"`+", rest)), default=0))
            lines += ["<details><summary>What it said</summary>", "", f"{fence}text", rest, fence, "",
                      "</details>", ""]
    return lines


def pr_body(report: str) -> str:
    """The report as a pull request can carry it: GitHub refuses a body over 65,536 characters.

    Cut between items, never inside one, so no code fence or <details> is
    left open; the run's step summary keeps all of it.
    """
    if len(report) <= REPORT_LIMIT:
        return report
    note = "\n... and more: the run's step summary lists every file.\n"
    cut = report.rfind("\n- `", 0, REPORT_LIMIT - len(note))
    return report[:cut if cut > 0 else REPORT_LIMIT - len(note)].rstrip() + "\n" + note


def write_output(name: str, value: str) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if not path:
        return
    with open(path, "a", encoding="utf-8") as handle:
        if "\n" in value:
            delimiter = "TEMPLATE_SYNC_EOF"
            while delimiter in value:
                delimiter += "_"
            handle.write(f"{name}<<{delimiter}\n{value}\n{delimiter}\n")
        else:
            handle.write(f"{name}={value}\n")


def write_summary(text: str) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(text)


# =============================================================================
# A redraw left for later: the job that runs it, and the one that applies it
# =============================================================================

def redraw_argv(text: str) -> list[str]:
    """The command a sync left for later, as `run` gave it."""
    try:
        command = json.loads(text)
    except json.JSONDecodeError:
        command = None
    if not isinstance(command, list) or not command or not all(isinstance(a, str) and a for a in command):
        raise SyncError("The redraw command is not the JSON list of arguments `run` gives.")
    return command


def cmd_redraw(args: argparse.Namespace) -> int:
    """Run the redraw a sync left for later, in a checkout of what it staged, and hand on the edit.

    This is the job with no secret in it: the command runs the repository's
    own code. What it changed leaves as one compressed patch, the only thing
    the job that proposes the pull request takes from here.
    """
    repo = pathlib.Path(args.repo_dir).resolve()
    command = redraw_argv(args.command)
    if git(repo, "status", "--porcelain").strip():
        raise SyncError("The working tree already has changes. The redraw runs on a clean checkout of the staged sync.")
    remade, problem = redraw(repo, command)
    packed = ""
    if remade:
        git(repo, "add", "-A")
        diff = git(repo, "diff", "--cached", "--binary", "--no-renames")
        packed = base64.b64encode(gzip.compress(diff, 9)).decode("ascii")
        if len(packed) > REDRAW_HANDOFF:
            problem = (f"changed {len(remade)} file(s), more than one run can hand on to the job that "
                       "proposes them" + (f"\n{problem}" if problem else ""))
            remade, packed = [], ""
    if problem:
        print(workflow_command("warning", "The template's redraw command "
                               f"{problem.splitlines()[0].rstrip(':')}. The pull request says what it said.",
                               title="Template sync redraw"))
    print(f"{shlex.join(command)}: {len(remade)} file(s) redrawn.")
    write_output("problem", problem)
    write_output("patch", packed)
    return 0


# The first line of a problem the redraw job reports goes into the pull
# request as prose. That job ran code nothing vouches for, so a line that is
# not one of the plain sentences `redraw` writes is said in the fenced block
# with the rest, where no markup or mention works.
PLAIN_PROBLEM = re.compile(r"^[A-Za-z0-9 .,:;()'/_-]{1,200}$")


NEVER_REDRAWN = (".github/workflows", ".github/actions")


def apply_redraw(repo: pathlib.Path, packed: str) -> tuple[list[str], str]:
    """Apply the edit `redraw` handed on. The paths it changed, or why none of it was applied."""
    try:
        patch = gzip.decompress(base64.b64decode(packed, validate=True))
    except (ValueError, OSError, EOFError):
        return [], "handed on an edit that does not decode, so none of it was applied"
    with tempfile.TemporaryDirectory() as scratch:
        path = pathlib.Path(scratch) / "redraw.patch"
        path.write_bytes(patch)
        try:
            summary = decode(git(repo, "apply", "--summary", str(path)))
            listed = decode(git(repo, "apply", "--numstat", "-z", str(path)))
        except SyncError:
            return [], "handed on an edit that is not a patch, so none of it was applied"
        odd = [line.strip() for line in summary.splitlines() if line.strip() and not REDRAW_SUMMARY.match(line)]
        if odd:
            return [], ("handed on an edit that does what no generator does, so none of it was applied: "
                        + "; ".join(odd[:5]))
        paths = sorted({entry.split("\t", 2)[2] for entry in listed.split("\0") if entry.count("\t") >= 2})
        # ⚠️ The redraw ran code this job does not trust, and the pull request
        # proposed with the token runs every workflow it changes with this
        # repository's secrets before anyone reads it. A machined index under
        # those folders is Markdown, and runs nothing.
        guarded = [p for p in paths if not p.endswith(".md")
                   and any(p == folder or p.startswith(folder + "/") for folder in NEVER_REDRAWN)]
        if guarded:
            return [], ("handed on an edit to a workflow or an action, which a redraw never makes, so none of it "
                        "was applied: " + ", ".join(guarded[:5]))
        try:
            git(repo, "apply", "--binary", str(path))
        except SyncError as exc:
            return [], f"handed on an edit that does not apply, so none of it was: {exc}"
    return paths, ""


def cmd_redrawn(args: argparse.Namespace) -> int:
    """Apply what `redraw` handed on, and put its outcome in the report where the sync left a note.

    This runs in the job that proposes the pull request, with the token, so
    it runs nothing from the repository and trusts nothing the redraw job
    said: the patch must only create, change or delete plain files, the
    files named are the ones the patch touches, and a first line of its
    problem that is not plain prose is fenced with the rest.
    """
    repo = pathlib.Path(args.repo_dir).resolve()
    command = redraw_argv(args.command)
    problem = os.environ.get("PROBLEM", "")
    packed = os.environ.get("PATCH", "")
    report = os.environ.get("REPORT", "")
    remade: list[str] = []
    if args.finished != "true":
        problem, packed = "did not finish: the job that runs it failed, and its log says why", ""
    elif problem:
        head = problem.partition("\n")[0]
        if not PLAIN_PROBLEM.match(head):
            problem = "did not finish cleanly\n" + problem
    if packed:
        remade, refused = apply_redraw(repo, packed)
        if refused:
            problem = refused + (f"\n{problem}" if problem else "")
    lines = redraw_lines(command, remade, problem)
    automation = [p for p in remade if p.startswith(".github/")]
    if automation:
        lines += ["> [!NOTE]",
                  f"> {redraw_said(command)} changed files under `.github/`, where this repository's automation "
                  "lives: " + ", ".join(f"`{p}`" for p in automation) + ". This pull request waits for you "
                  "to read them, and never merges itself.", ""]
    if not lines:
        lines = [f"🧮 {redraw_said(command)} ran, and changed nothing.", ""]
    section = "\n".join(lines).rstrip("\n")
    start, end = REDRAW_MARK
    at = report.find(start)
    until = report.find(end, at + len(start)) if at >= 0 else -1
    if at >= 0 and until >= 0:
        report = report[:at] + section + report[until + len(end):]
    else:
        report = report.rstrip("\n") + "\n\n" + section + "\n"
    if problem:
        print(workflow_command("warning", "The template's redraw command "
                               f"{problem.splitlines()[0].rstrip(':')}. The pull request says what it said.",
                               title="Template sync redraw"))
    write_summary("### 🧮 Redraw\n\n" + section + "\n")
    write_output("report", pr_body(report))
    write_output("clean", "true" if args.clean == "true" and not problem and not automation else "false")
    return 0
