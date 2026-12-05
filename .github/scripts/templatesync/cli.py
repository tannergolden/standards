# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The command line, with the template's own check and the issue that keeps
waiting files in view.

`main` parses the arguments and runs one command: run, redraw, redrawn,
check, track or lock. A `SyncError` from any of them is said once, as an
annotation and in the step summary, and exits 1.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import shlex
import subprocess
import sys

from .decisions import block_problems, template_blocks
from .delivery import cmd_redraw, cmd_redrawn, pr_body, write_output, write_summary
from .lists import (
    DRAWN,
    KEPT_WHOLE,
    NAMESPACE,
    REDRAW,
    RULES_MARKER,
    TEMPLATE_ONLY,
    _template_notes,
    matched,
    parse_list,
    section_of,
    template_only,
)
from .lock import Identity, Lock, dump_lock, generation_lock, load_lock
from .mapping import Mapping, load_mapping
from .plumbing import (
    LIST_PATH,
    LOCK_PATH,
    SENTINEL,
    Skip,
    SyncError,
    decode,
    escape,
    folder_line,
    git,
    literal,
    unescape,
)
from .plumbing import command as workflow_command
from .syncing import mapped_lock, run, text_of

# =============================================================================
# The template's own check
# =============================================================================


def check(repo: pathlib.Path) -> list[str]:
    """Problems with a template's list. Empty means every file it ships is named.

    A file the list does not name is a file no generated repository will ever
    receive an update to, and nobody decided that: the template author added
    it and forgot the line. So an unnamed file fails, and the message says
    which line to add.
    """
    path = repo / LIST_PATH
    if not path.is_file():
        return [f"{LIST_PATH} is missing. A template must say what it keeps current."]
    text = path.read_text(encoding="utf-8")
    parsed = parse_list(text)
    problems: list[str] = []
    if parsed.marker is None:
        problems.append(f"{LIST_PATH} has no `{RULES_MARKER}` line, which every owner's rules sit under.")
    elif any(line.strip() for line in parsed.rules):
        problems.append(f"{LIST_PATH} has lines under `{RULES_MARKER}`. That section is the owner's; "
                        "a template's defaults belong above it.")
    seen: set[str] = set()
    for line in parsed.body:
        if line.kind == "entry":
            if line.key in seen:
                problems.append(f"`{line.key}` is listed more than once. Keep one line for it.")
            seen.add(line.key)
    tracked = [p for p in decode(git(repo, "ls-files", "-z")).split("\0") if p and p != LIST_PATH]
    on = matched(text, tracked)
    off = matched("\n".join(line.key for line in parsed.body if line.kind == "entry" and not line.on) + "\n",
                  tracked)
    for p in sorted(set(tracked) - on - off):
        problems.append(f"{p} is shipped but not named. Add `{escape(p)}` to keep it current, or "
                        f"`#{escape(p)}` to leave it to each owner.")
    for p in sorted(on & off):
        problems.append(f"{p} is named both on and off. Keep one line for it.")
    if SENTINEL in on:
        problems.append(f"{SENTINEL} is switched on. Re-creating it would re-run initialisation; "
                        f"write it as `#{escape(SENTINEL)}`.")
    # Initialisation deletes what this heading names, one file to a line or a
    # folder below the top level. A line switched on would have the first sync
    # put its file straight back, and any other pattern - one that could sweep
    # up the whole tree - deletes nothing, which nobody should find out from a
    # generated repository.
    lines = [line.text for line in parsed.body]
    for number, line in enumerate(parsed.body):
        if line.kind != "entry" or not (section_of(lines, number) or "").startswith(TEMPLATE_ONLY):
            continue
        if line.on:
            problems.append(f"`{line.text}` is switched on under `{TEMPLATE_ONLY}`. Initialisation deletes "
                            f"what that heading names, and the first sync would bring it back; write it as "
                            f"`#{line.key}`.")
        if not literal(line.key) and not folder_line(line.key):
            problems.append(f"`{line.text}` is a pattern under `{TEMPLATE_ONLY}`. Initialisation deletes only "
                            "the files that heading names one to a line, and every file in a folder below the "
                            "top level written as `#/folder/subfolder/**`, so name each file on a line of its "
                            "own, or its folder that way.")
        elif folder_line(line.key):
            # Git stops at a folder an earlier line names whole: under
            # `#/assets/**`, `#/assets/drawn/**` decides no file at all.
            inside = [p for p in tracked if p.startswith(unescape(line.key[:-2]))]
            if inside and not template_only(text, inside):
                problems.append(f"`{line.text}` decides none of the files in its folder, since an earlier line "
                                "names a folder above it whole, and git reads no further. Name that folder's "
                                "other files and folders on lines of their own instead.")
    # A section the template keeps in a file its owners write reaches them
    # only if its markers pair up and the file is kept current.
    for p in sorted(tracked):
        source = repo / p
        if not p.endswith(".md") or source.is_symlink() or not source.is_file():
            continue
        data = source.read_bytes()
        if b"TEMPLATE-SYNC" not in data:
            continue
        problems += [f"{p}: {problem}." for problem in block_problems(data)]
        if template_blocks(data) and p not in on:
            problems.append(f"{p} holds a TEMPLATE-SYNC block but is not kept current, so no repository "
                            f"would ever receive it. Switch `{escape(p)}` on.")
    # The template's own notes say what a sync does with its files, so each
    # must name something the sync can do it to.
    for match in _template_notes(text, KEPT_WHOLE):
        named = match.group(1)
        if not literal(named):
            problems.append(f"`# kept whole: {named}` is a pattern. Name each file the template keeps whole "
                            "on a note of its own.")
        elif unescape(named) not in on:
            problems.append(f"`# kept whole: {named}` names a file the list does not keep current, so no "
                            "sync would ever merge it. Name a file it keeps current, or remove the note.")
    redraws = _template_notes(text, REDRAW)
    if len(redraws) > 1:
        problems.append("The list has more than one `# redraw:` note. A sync runs only the first; keep one.")
    for match in redraws[:1]:
        try:
            shlex.split(match.group(1))
        except ValueError as exc:
            problems.append(f"`# redraw: {match.group(1)}` does not parse as a command ({exc}), so no sync "
                            "would run it.")
    drawn = _template_notes(text, DRAWN)
    for match in drawn:
        if not NAMESPACE.match(match.group(1)):
            problems.append(f"`# drawn blocks: {match.group(1)}` names no namespace. Name the one word before "
                            "the colon in the block's marker, in lowercase, such as `brain` for `<!-- brain:NAME -->`.")
    if drawn and not redraws:
        problems.append("The list names `# drawn blocks:` but no `# redraw:` command, so no sync would ever draw "
                        "those blocks again. Name the command that draws them.")
    present = set(tracked)
    for line in parsed.body:
        if line.kind != "entry":
            continue
        if not line.key.startswith("/"):
            problems.append(f"`{line.text}` is not anchored, so it matches that name in every folder. "
                            "Start it with `/`.")
        elif literal(line.key) and unescape(line.key) not in present:
            problems.append(f"`{line.text}` names a file the template does not ship. Remove the line.")
    return problems


# =============================================================================
# The issue that keeps waiting files in view
# =============================================================================

ISSUE_TITLE = "🔄 Template sync is waiting on you"
ISSUE_LABEL = "automated"
REASONS = {
    "conflict": "You and the template changed the same part of it",
    "needs a token": "It is a workflow file, and no BOT_ACCESS_TOKEN can write it",
}


def issue_title(mapping: Mapping | None = None) -> str:
    return f"{mapping.name} is waiting on you" if mapping else ISSUE_TITLE


def issue_body(template: str, pending: dict[str, dict], mapping: Mapping | None = None) -> str:
    rows = "\n".join(
        f"| `{path}` | {info.get('version', '')} | {REASONS.get(info.get('reason', ''), info.get('reason', ''))} |"
        for path, info in sorted(pending.items())
    )
    settle = (
        f"or when `{mapping.source or 'the mapping'}` records the difference, if it is one this "
        "repository is meant to have."
        if mapping else
        "or when you put a `#` in front of it in `.github/template-sync` to keep it as yours. To keep "
        "only your lines and still take the template's other changes to it, add `# keep mine: /path` for "
        "it under Your rules there instead."
    )
    return (
        f"### {issue_title(mapping)}\n\n"
        f"These files have changes from `{template}` that could not be applied on their own. "
        "Nothing in them was touched.\n\n"
        "| File | Waiting since | Why |\n| :--- | :--- | :--- |\n"
        f"{rows}\n\n"
        "**A conflict** settles when the lines the template changed read as the template has them - "
        f"the sync pull request shows the change - {settle} Make the change on your default branch, "
        "never on the sync branch: each sync rewrites that branch from your default branch.\n\n"
        "**A workflow file** settles once a `BOT_ACCESS_TOKEN` secret that can write workflows exists.\n\n"
        "This issue is redrawn on every sync and closes itself when nothing is waiting.\n"
    )


def gh(*args: str, env: dict | None = None) -> tuple[int, str]:
    proc = subprocess.run(["gh", *args], capture_output=True, text=True, check=False,
                          env={**os.environ, **(env or {})})
    return proc.returncode, (proc.stdout or "").strip()


def track(repository: str, lock: Lock | None, version: str, mapping: Mapping | None = None) -> list[str]:
    """Keep one issue open while files wait on the owner; close it when none do.

    A pull request names a conflict once. When it is merged with the conflict
    still in it - the usual case, since the rest of it is worth having - the
    file keeps its old baseline and the next sync offers the change again,
    but a sync with nothing new to propose opens no pull request, so the wait
    would go quiet. The issue is what keeps it in view. Failures here warn and
    never fail the run: the sync itself already succeeded.
    """
    warnings: list[str] = []
    pending = lock.pending if lock else {}
    title = issue_title(mapping)
    # Every open automated issue, not the first page of them: a repository
    # with more than a page would otherwise open a second copy of this one.
    code, found = gh("issue", "list", "--repo", repository, "--state", "open", "--label", ISSUE_LABEL,
                     "--limit", "1000", "--json", "number,title",
                     "--jq", ".[] | select(.title == env.TITLE) | .number", env={"TITLE": title})
    if code != 0:
        warnings.append("Could not list issues, so the waiting-files issue was not updated this run.")
        return warnings
    existing = found.split("\n", 1)[0].strip()
    if pending:
        body = issue_body(lock.template, pending, mapping)
        if existing:
            if gh("issue", "edit", existing, "--repo", repository, "--body", body)[0] != 0:
                warnings.append(f"Could not update issue #{existing}.")
        else:
            gh("label", "create", ISSUE_LABEL, "--repo", repository, "--color", "c0a062", "--force",
               "--description", "🤖 Opened by repository automation (sync, formatting, refresh) - stale-exempt.")
            if gh("issue", "create", "--repo", repository, "--title", title, "--label", ISSUE_LABEL,
                  "--body", body)[0] != 0:
                warnings.append("Could not open the waiting-files issue.")
    elif existing:
        if gh("issue", "close", existing, "--repo", repository, "--comment",
              f"Nothing waits on you any more, as of {version or 'this sync'}.")[0] != 0:
            warnings.append(f"Could not close issue #{existing}.")
    return warnings


# =============================================================================
# Command line
# =============================================================================


def read_mapping(path: str) -> Mapping | None:
    """The mapping named on the command line, or None when none is."""
    if not path:
        return None
    try:
        raw = pathlib.Path(path).read_bytes()
    except OSError as exc:
        raise SyncError(f"Could not read the mapping {path}: {exc.strerror}.") from None
    return load_mapping(text_of(raw, path), path)


def cmd_run(args: argparse.Namespace) -> int:
    repo = pathlib.Path(args.repo_dir).resolve()
    mapping = read_mapping(args.map)
    if not args.dry_run and git(repo, "status", "--porcelain", "--untracked-files=no").strip():
        raise SyncError("The working tree has uncommitted changes. A sync runs on a clean checkout.")
    try:
        result = run(
            repo,
            pathlib.Path(args.template_dir).resolve(),
            template=args.template,
            ref=args.ref,
            workflow_files=args.workflow_files == "true",
            name=args.name,
            write=not args.dry_run,
            mapping=mapping,
            redraw_later=args.redraw == "later",
        )
    except Skip as skip:
        print(workflow_command("notice", str(skip), title="Template sync"))
        write_summary(f"### {mapping.name if mapping else '🔄 Template Sync'}\n\n{skip}\n")
        write_output("changed", "false")
        write_output("clean", "true")
        write_output("pending", "0")
        write_output("redraw", "")
        return 0
    conflicts = [d for d in result.decisions if d.outcome == "conflict"]
    deferred = [d for d in result.decisions if d.outcome == "deferred"]
    touched = sum(1 for d in result.decisions if d.write is not None or d.delete)
    for d in conflicts:
        print(workflow_command("warning", d.detail, file=d.path, title="Template sync conflict"))
    if result.redraw_problem:
        # One line: a workflow command ends at the first newline.
        print(workflow_command("warning", "The template's redraw command "
                               f"{result.redraw_problem.splitlines()[0].rstrip(':')}. The pull request says what it said.",
                               title="Template sync redraw"))
    print(f"{result.lock.template} {result.version}: {touched} file(s) changed, "
          f"{len(conflicts)} conflict(s), {len(deferred)} waiting on a token.")
    write_summary(result.report)
    if args.report:
        pathlib.Path(args.report).write_text(result.report, encoding="utf-8")
    name = result.lock.template
    title = f"chore(template): 🔄 sync with {name} {result.version}"
    commit_title = f"chore(template): 🔄 sync {touched} file(s) with {name} {result.version}"
    write_output("changed", "true" if result.changed else "false")
    # A redraw that failed leaves this repository's generated files in doubt,
    # so the pull request waits for its owner, like a file that waits.
    write_output("clean", "true" if not result.lock.pending and not result.redraw_problem else "false")
    write_output("pending", str(len(result.lock.pending)))
    # The command the next job runs, when the sync left it for later.
    write_output("redraw", json.dumps(result.redraw_later) if result.redraw_later else "")
    write_output("version", result.version)
    write_output("pr-title", title if len(title) <= 100 else "chore(template): 🔄 sync with the template")
    write_output("commit-title", commit_title if len(commit_title) <= 100
                 else "chore(template): 🔄 sync with the template")
    write_output("report", pr_body(result.report))
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    problems = check(pathlib.Path(args.repo_dir).resolve())
    for p in problems:
        print(workflow_command("error", p, file=LIST_PATH, title="Template sync list"))
    verdict = f"{LIST_PATH}: {len(problems)} problem(s)."
    print(verdict)
    write_summary(f"### 🔄 Template Sync List\n\n{verdict}\n" + "".join(f"\n- ❌ {p}" for p in problems) + "\n")
    return 1 if problems else 0


def cmd_track(args: argparse.Namespace) -> int:
    mapping = read_mapping(args.map)
    lock_path = mapping.lock if mapping else LOCK_PATH
    path = pathlib.Path(args.repo_dir) / lock_path
    lock = load_lock(text_of(path.read_bytes(), lock_path), lock_path) if path.is_file() else None
    for warning in track(args.repository, lock, args.version, mapping):
        print(workflow_command("warning", warning, title="Template sync"))
    return 0


def cmd_lock(args: argparse.Namespace) -> int:
    mapping = read_mapping(args.map)
    if mapping:
        if not args.template_dir:
            raise SyncError("A mapped lock is recorded from the template itself: pass --template-dir.")
        lock = mapped_lock(pathlib.Path(args.repo_dir).resolve(), pathlib.Path(args.template_dir).resolve(),
                           template=args.template, ref=args.ref, mapping=mapping)
    else:
        missing = [flag for flag in ("owner", "repository", "name", "year") if not getattr(args, flag)]
        if missing:
            raise SyncError(f"A generated repository's lock needs --{', --'.join(missing)}.")
        lock = generation_lock(
            pathlib.Path(args.repo_dir).resolve(),
            template=args.template,
            identity=Identity(args.owner, args.repository, args.name, int(args.year)),
            root=args.root or None,
        )
    sys.stdout.write(dump_lock(lock, mapping.name) if mapping else dump_lock(lock))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bring a generated repository's scaffold up to date, on request.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="sync this repository from its template")
    p_run.add_argument("--repo-dir", default=".")
    p_run.add_argument("--template-dir", required=True)
    p_run.add_argument("--template", default="")
    p_run.add_argument("--ref", default="v1")
    p_run.add_argument("--workflow-files", choices=("true", "false"), default="true")
    p_run.add_argument("--name", default="")
    p_run.add_argument("--report", default="")
    p_run.add_argument("--dry-run", action="store_true")
    p_run.add_argument("--map", default="", help="a mapping, for a repository defined as a delta of its template")
    p_run.add_argument("--redraw", choices=("now", "later"), default="now",
                       help="run the template's redraw command now, or leave it to `redraw` in a job of its own")
    p_run.set_defaults(func=cmd_run)

    p_redraw = sub.add_parser("redraw", help="run a redraw a sync left for later, and hand on what it changed")
    p_redraw.add_argument("--repo-dir", default=".")
    p_redraw.add_argument("--command", required=True, help="the command, as the JSON list `run` gave")
    p_redraw.set_defaults(func=cmd_redraw)

    p_redrawn = sub.add_parser("redrawn", help="apply what `redraw` handed on, and report its outcome")
    p_redrawn.add_argument("--repo-dir", default=".")
    p_redrawn.add_argument("--command", required=True, help="the command, as the JSON list `run` gave")
    p_redrawn.add_argument("--finished", choices=("true", "false"), default="true",
                           help="whether the job that ran `redraw` finished")
    p_redrawn.add_argument("--clean", choices=("true", "false"), default="true",
                           help="whether the sync itself left nothing waiting")
    p_redrawn.set_defaults(func=cmd_redrawn)

    p_check = sub.add_parser("check", help="check that a template's list names every file it ships")
    p_check.add_argument("--repo-dir", default=".")
    p_check.set_defaults(func=cmd_check)

    p_track = sub.add_parser("track", help="keep one issue open while files wait on the owner")
    p_track.add_argument("--repo-dir", default=".")
    p_track.add_argument("--repository", required=True)
    p_track.add_argument("--version", default="")
    p_track.add_argument("--map", default="")
    p_track.set_defaults(func=cmd_track)

    p_lock = sub.add_parser("lock", help="print the lock a repository starts with")
    p_lock.add_argument("--repo-dir", default=".")
    p_lock.add_argument("--template", required=True)
    p_lock.add_argument("--owner", default="")
    p_lock.add_argument("--repository", default="")
    p_lock.add_argument("--name", default="")
    p_lock.add_argument("--year", default="")
    p_lock.add_argument("--root", default="")
    p_lock.add_argument("--map", default="", help="record a mapped repository's lock instead")
    p_lock.add_argument("--template-dir", default="")
    p_lock.add_argument("--ref", default="v1")
    p_lock.set_defaults(func=cmd_lock)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except SyncError as exc:
        print(workflow_command("error", str(exc), title="Template sync"))
        write_summary(f"### 🔄 Template Sync\n\n❌ {exc}\n")
        return 1
