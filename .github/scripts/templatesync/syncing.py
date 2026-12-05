# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The sync itself: from the lock, the list and both trees to a plan, a
written tree, a new lock and a report.

`run` reads the lock, or recovers one a repository never got from its first
commit, redraws the list, judges each path by the list that governed it,
plans, writes and reports. `mapped_lock` records the lock a mapped
repository starts from.
"""

from __future__ import annotations

import dataclasses
import json
import os
import pathlib
import re
from collections.abc import Callable

from .decisions import plan, settle, template_moves
from .delivery import apply, redraw, redraw_indexes, render_report
from .lists import (
    amend_list,
    drawn_blocks,
    exact_on,
    honour_choices,
    kept_mine,
    kept_whole,
    matched,
    merge_list,
    parse_list,
    redraw_command,
)
from .lock import (
    MODES,
    TEMPLATE_NAME,
    FileState,
    Identity,
    Lock,
    dump_lock,
    generation_lock,
    load_lock,
    rewriter,
)
from .mapping import Mapping, Relocation, hidden_folders
from .merging import MISSING, REMOVE, Decision, Side, masked, udiff
from .plumbing import (
    LIST_PATH,
    LOCK_PATH,
    NEVER,
    SENTINEL,
    WORKFLOW_DIR,
    Skip,
    SyncError,
    escape,
    git,
    newer_objects,
    read_blobs,
    resolve,
    root_commit,
    tree,
    version_label,
)

# =============================================================================
# The run
# =============================================================================


def head_files(repo: pathlib.Path) -> tuple[dict[str, Side], set[str]]:
    """This repository's committed files as git stores them, and its symlinks and submodules."""
    entries = tree(repo, "HEAD")
    regular = {p: e for p, e in entries.items() if e.kind == "blob" and e.mode in MODES}
    blobs = read_blobs(repo, (e.sha for e in regular.values()))
    special = {p for p in entries if p not in regular}
    return {p: Side(e.mode, blobs[e.sha], e.sha) for p, e in regular.items()}, special


def bootstrap(repo: pathlib.Path, template_dir: pathlib.Path, *, template: str, identity: Identity) -> Lock:
    """A lock for a repository that never got one, recovered from its first commit.

    A blob the template's history already holds is its own baseline. One that
    init rewrote is matched by rewriting every version of that path the
    template ever had and looking for the one that produces it. A file with
    no match keeps no baseline, and the plan reports it rather than guessing.

    A folder log init redrew - its folder lost what only the template needed -
    matches on everything but its rows, the way every merge compares it, when
    no version matches it whole.
    """
    lock = generation_lock(repo, template=template, identity=identity)
    have = read_blobs(template_dir, (s.blob for s in lock.files.values()))
    unknown = sorted(p for p, s in lock.files.items() if s.blob not in have)
    if not unknown:
        return lock
    versions: dict[str, set[str]] = {p: set() for p in unknown}
    for commit in git(template_dir, "rev-list", "--all").decode().split():
        snapshot = tree(template_dir, commit)
        for path in unknown:
            if path in snapshot and snapshot[path].kind == "blob":
                versions[path].add(snapshot[path].sha)
    contents = read_blobs(template_dir, {sha for shas in versions.values() for sha in shas})
    mine = read_blobs(repo, (lock.files[p].blob for p in unknown))

    def recover(year: int) -> dict[str, str]:
        transform = rewriter(dataclasses.replace(identity, year=year), template)
        found = {}
        for path in unknown:
            want = mine.get(lock.files[path].blob)
            if want is None:
                continue
            rewritten = {sha: transform(path, contents[sha]) for sha in versions[path] if sha in contents}
            matches = sorted(sha for sha, data in rewritten.items() if data == want)
            prose = masked(path, want)[0]
            matches = matches or sorted(sha for sha, data in rewritten.items() if masked(path, data)[0] == prose)
            if matches:
                found[path] = matches[0]
        return found

    # ⚠️ THE YEAR IS A GUESS FROM A DATE, SO NEIGHBOURS ARE TRIED. Init
    # stamps the year at the moment it runs, which is seconds after the root
    # commit - and on the other side of a New Year when generation lands
    # near midnight. The year that reproduces the most files is the one init
    # used, and the identity records it so every later run agrees.
    best_year, best = identity.year, recover(identity.year)
    for year in (identity.year + 1, identity.year - 1):
        found = recover(year)
        if len(found) > len(best):
            best_year, best = year, found
    lock.identity = dataclasses.replace(identity, year=best_year)
    for path in unknown:
        if path in best:
            lock.files[path] = FileState(best[path], lock.files[path].mode)
        else:
            del lock.files[path]
    return lock


def sides(template_dir: pathlib.Path, wanted: dict[str, str], modes: dict[str, str],
          transform: Callable[[str, bytes], bytes]) -> dict[str, Side]:
    """Template sides for `wanted` (path to blob SHA), already in the owner's identity."""
    blobs = read_blobs(template_dir, wanted.values())
    return {
        path: Side(modes[path], transform(path, blobs[sha]), sha) if sha in blobs else MISSING
        for path, sha in wanted.items()
    }


@dataclasses.dataclass
class Result:
    decisions: list[Decision]
    lock: Lock
    list_text: str
    list_changed: bool
    changed: bool
    version: str
    previous: str
    report: str
    remade: list[str] = dataclasses.field(default_factory=list)
    redraw_problem: str = ""
    redraw_later: list[str] = dataclasses.field(default_factory=list)


def left_folders(arriving: set[str], known: set[str], current: set[str], alive: set[str],
                 here: set[str]) -> set[str]:
    """The new files whose folder the owner left, which arrive switched off rather than re-creating it.

    Walking up from each new file's folder, the nearest folder the template
    shipped files in before decides. When none of those files is here any
    more, the owner deleted the folder or moved it somewhere a sync does not
    follow. When some are here but none the template keeps current is still
    switched on, the owner took the folder over. Either way the new file
    starts switched off. A file in a folder the template never shipped
    before, or at the root, arrives as ever.

    `known` is every path the lock records, `current` those the template's
    list keeps current, `alive` those switched on and present here, and
    `here` every path present, each by the template's own paths.
    """
    left = set()
    for path in arriving:
        folder = path.rpartition("/")[0]
        while folder:
            under = {p for p in known if p.startswith(folder + "/")}
            if under:
                kept = under & current
                if not under & here or (kept and not kept & alive):
                    left.add(path)
                    break
                if kept:
                    break
            folder = folder.rpartition("/")[0]
    return left


def text_of(data: bytes, path: str) -> str:
    """A file this script reads as text, or a sentence naming why it cannot be."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SyncError(f"{path} is not valid UTF-8 ({exc.reason} at byte {exc.start}).") from None


def run(
    repo: pathlib.Path,
    template_dir: pathlib.Path,
    *,
    template: str = "",
    ref: str = "v1",
    workflow_files: bool = True,
    name: str = "",
    write: bool = True,
    mapping: Mapping | None = None,
    redraw_later: bool = False,
) -> Result:
    """Sync `repo` from the template repository at `template_dir` (bare or not).

    With a `mapping`, `repo` is defined as a delta of the template rather than
    generated from it: the mapping says what syncs and where it lives, nothing
    is rewritten into another identity, and the lock is the mapping's own.
    """
    files_here, special = head_files(repo)
    lock_path = mapping.lock if mapping else LOCK_PATH
    never = NEVER | {lock_path}
    if SENTINEL in files_here and mapping is None:
        raise Skip("This repository has not been initialised yet, so there is no baseline to sync from.")

    lock_side = files_here.get(lock_path)
    if lock_side is not None:
        lock = load_lock(text_of(lock_side.data, lock_path), lock_path)
        if template and lock.template and template != lock.template:
            raise SyncError(
                f"{lock_path} says this repository syncs from {lock.template}, and the workflow "
                f"names {template}. Change one of them so they agree."
            )
        template = template or lock.template
    if not TEMPLATE_NAME.match(template or ""):
        raise SyncError(
            f"{template!r} is not a template of the form OWNER/REPO. Name it in the workflow's "
            "`template` input, or in the lock."
        )
    if lock_side is None and mapping is not None:
        # A mapped repository was never generated, so no first commit holds
        # the template's tree to recover a baseline from. Guessing one would
        # read every difference the mapping permits as an edit to keep.
        raise SyncError(
            f"There is no {lock_path} yet. Record it once, while this repository and {template} "
            "agree, with `template-sync.py lock --map`, and commit it."
        )
    if lock_side is None:
        here_owner = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
        here_repo = os.environ.get("GITHUB_REPOSITORY", "")
        if not here_owner or not here_repo:
            raise SyncError("There is no lock, and GITHUB_REPOSITORY is not set, so the identity "
                            "initialisation stamped cannot be recovered.")
        root = root_commit(repo)
        year = int(git(repo, "show", "-s", "--format=%cd", "--date=format-local:%Y", root,
                       env={"TZ": "UTC"}).decode().strip())
        lock = bootstrap(repo, template_dir, template=template,
                         identity=Identity(here_owner, here_repo, name or here_owner, year))
    lock.template = template

    commit = resolve(template_dir, ref)
    if commit is None:
        raise Skip(f"{template} has not published `{ref}` yet, so there is nothing to sync to.")
    version = version_label(template_dir, commit, ref)
    target_tree = {p: e for p, e in tree(template_dir, commit).items() if e.kind == "blob"}
    if LIST_PATH not in target_tree and mapping is None:
        raise SyncError(f"{template} at {version} publishes no {LIST_PATH}, so it says nothing about what to sync.")

    # A generated repository that hid docs/ or assets/ is read and written
    # where it keeps them; everything else here goes by the template's paths.
    relocation = Relocation() if mapping else hidden_folders(files_here, target_tree)
    if relocation.pairs:
        files_seen = {there: s for p, s in files_here.items() if (there := relocation.there(p)) is not None}
        special = {there for p in special if (there := relocation.there(p)) is not None}
    else:
        files_seen = files_here

    base_blob = lock.files[LIST_PATH].blob if LIST_PATH in lock.files and mapping is None else ""
    raw_lists = read_blobs(template_dir, [s for s in (
        target_tree[LIST_PATH].sha if LIST_PATH in target_tree else "", base_blob) if s])
    target_list = (text_of(raw_lists[target_tree[LIST_PATH].sha], LIST_PATH)
                   if LIST_PATH in target_tree else None)
    base_list = text_of(raw_lists[base_blob], LIST_PATH) if base_blob in raw_lists else None
    own_list = mapping.list if mapping else LIST_PATH
    ours_list = text_of(files_here[own_list].data, own_list) if own_list and own_list in files_here else None

    # Each template path is decided at the path it lives at HERE: its own,
    # unless a mapping moves it or leaves it out. Two template paths landing
    # on one would make a merge of strangers, so that stops the run - and so
    # does a template path sitting where a relocated folder lands, whose
    # origin could not be told apart from the relocated files'.
    origin: dict[str, str] = {}
    for path, entry in sorted(target_tree.items()):
        local = mapping.here(path) if mapping else path
        if entry.mode not in MODES or path in NEVER or local is None or local in never:
            continue
        if local in origin:
            raise SyncError(f"{origin[local]} and {path} in {template} would both live at {local} here. "
                            "Fix the mapping so each has a place of its own.")
        if mapping and mapping.there(local) != path:
            raise SyncError(f"{path} in {template} sits where the mapping relocates a folder to. "
                            "Fix the mapping so each file has a place of its own.")
        origin[local] = path
    shipped = {local: target_tree[path] for local, path in origin.items()}
    known = {p: s for p, s in lock.files.items() if p not in never}

    if mapping:
        def transform(path: str, data: bytes) -> bytes:
            there = mapping.there(path)
            return mapping.content(there, data) if there is not None else data
    else:
        transform = rewriter(lock.identity, template)

    # ⚠️ EACH PATH IS JUDGED BY THE LIST THAT GOVERNED IT. A path the template
    # still ships is judged by the list as redrawn now. A path it stopped
    # shipping has also left the template's list, so the redrawn list cannot
    # name it at all: it is judged by the owner's list as it stood, which is
    # what said whether it was synced when it last was. Judging it by the new
    # list read every removal as "not synced", and no deletion ever arrived.
    #
    # A MISSING LIST IS RESTORED, NOT REPLACED BY DEFAULTS. An owner who
    # deleted it may have meant "stop", and defaults would sync everything.
    # This run writes the list back and syncs nothing else; the next one
    # follows whatever it then says. Deleting the stub is how to stop.
    base = sides(template_dir, {p: s.blob for p, s in known.items()},
                 {p: s.mode for p, s in known.items()}, transform)
    target = sides(template_dir, {p: e.sha for p, e in shipped.items()},
                   {p: e.mode for p, e in shipped.items()}, transform)
    ours = {p: s for p, s in files_seen.items() if p not in never}

    # ⚠️ A SYNC NEVER GOES BACKWARDS. "Use this template" copies the
    # template's default branch, not its release, so a repository generated
    # between a merge and the next release holds files newer than `v1`. A
    # sync to `v1` would read each of those changes as the template taking
    # it back - proposing to revert every one and delete every file added
    # since. A baseline only the template's NEWER history holds means this
    # repository is ahead of the target, and there is nothing to sync until
    # the template releases past it.
    newer = newer_objects(template_dir, commit)
    ahead = sorted(p for p, s in known.items() if s.blob in newer)
    if ahead:
        raise Skip(f"This repository already holds a newer version of {template} than {ref} ({version}) - "
                   f"{', '.join(ahead[:3])}{' and more' if len(ahead) > 3 else ''}. There is nothing to sync "
                   "until the template releases past it.")

    if mapping:
        # Moves are git's to see between TEMPLATE paths, so the baselines are
        # laid out where they came from, and each move found is brought home.
        theirs = {there: s for p, s in known.items() if (there := mapping.there(p)) is not None}
        found, found_replaced = template_moves(template_dir, theirs, commit)
        moves, replaced = {}, {}
        for into, pairs in ((moves, found), (replaced, found_replaced)):
            for old, new in pairs.items():
                old_here, new_here = mapping.here(old), mapping.here(new)
                if old_here is not None and new_here is not None and new_here not in never:
                    into[old_here] = new_here
        synced = set(shipped) | {p for p in known if mapping.there(p) is not None}
        held: set[str] = set()
        left: set[str] = set()
    else:
        moves, replaced = template_moves(template_dir, known, commit)
        held, left = set(), set()
        if ours_list is None:
            synced = set()
        else:
            reference = base_list if base_list is not None else target_list
            draft, held = honour_choices(
                merge_list(base_list, target_list, ours_list, renames=moves, carry_off=replaced),
                ours_list, reference, set(shipped), {**moves, **replaced})
            synced = (matched(draft, set(shipped)) | matched(ours_list, set(known) - set(shipped))) - held
            # ⚠️ A DELETED FILE COMES BACK ONLY WHEN ITS OWNER ASKS. That
            # means a line of its own, switched on: a pattern - the
            # template's or a rule of the owner's - still matching the path
            # is not a request, and git's matcher cannot always rule a single
            # file out from under a folder pattern anyway.
            asked = exact_on(ours_list)
            synced -= {p for p, s in known.items() if s.deleted and p not in asked}
            # ⚠️ NOR DOES A FOLDER THE OWNER LEFT. A file the template adds
            # to a folder the owner deleted, moved or took over would bring
            # the folder back, or drop a stranger into their own; it starts
            # switched off instead, unless its own line is already on. A
            # file the template moved is the move's to settle, not this.
            arriving = {p for p in synced if p in shipped and p not in known and p not in ours} - set(
                moves.values()) - set(replaced.values())
            left = left_folders(arriving, set(known), matched(target_list, set(shipped)) & set(known),
                                synced & set(ours), set(ours)) - asked
            synced -= left

    # The template's own notes, from its list at this version: the files it
    # keeps whole, at the paths they live at here, and the blocks a generated
    # repository draws itself - which its `# redraw:` draws again, so a mapped
    # repository, which runs none, merges them as text.
    whole = kept_whole(target_list)
    if mapping:
        whole = {local for p in whole if (local := mapping.here(p)) is not None}
    drawn = frozenset() if mapping else drawn_blocks(target_list)
    decisions = plan(
        base,
        target,
        ours,
        synced=synced,
        deleted={p for p, s in known.items() if s.deleted},
        special=special,
        defer=(lambda _p: False) if workflow_files else (lambda p: p.startswith(WORKFLOW_DIR)),
        moves=moves,
        replaced=replaced,
        # A mapped sync's differences live in its contract, never in a note.
        keep=set() if mapping else {relocation.there(p) or p for p in kept_mine(ours_list)},
        whole=whole,
        drawn=drawn,
    )
    decisions = [settle(d, mapping) for d in decisions]
    if mapping:
        # A file missing here is drift from the mapping, not an owner's choice:
        # it is neither switched off nor re-created, and stays in view until
        # it is restored or the mapping records its absence. Its baseline is
        # kept - or made, at a path a move just brought it to - so the next
        # run finds it missing again rather than new.
        decisions = [
            Decision(d.path, "conflict", pair=d.pair, detail=(
                f"This file is missing here, and nothing in {mapping.source or 'the mapping'} sets it "
                "apart. Restore it, or record its absence there."),
                diff=udiff(d.path, b"", target[d.path].data) if d.path in target else "",
                state=FileState(d.state.blob, d.state.mode) if isinstance(d.state, FileState) else None)
            if d.outcome == "owner-deleted" else d
            for d in decisions
        ]
    elif ours_list is None:
        # Restoring a deleted list syncs nothing else, but a file the template
        # removed meanwhile keeps its baseline and waits in the restored list,
        # so the run that follows it can still remove it.
        candidates = {d.path for d in decisions if d.outcome == "not-synced" and d.state == REMOVE
                      and d.path in ours}
        dropped = matched(base_list, candidates) if base_list is not None else set()
        decisions = [Decision(d.path, "not-synced") if d.path in dropped else d for d in decisions]
    else:
        # A choice the list could not express by name is held off here, and
        # said; so is a new file that carries on one the owner has off.
        already = {line.key for line in parse_list(ours_list).body if line.kind == "entry"}
        mentioned = {d.path for d in decisions if d.outcome != "not-synced"}
        notes = [Decision(path, "held-off", detail=(
            "You switched this file off, and the template's list no longer has a line that can say so; "
            "it is held off for you. A rule of your own under Your rules settles it.")) for path in sorted(held)]
        notes += [Decision(new, "held-off", detail=(
            f"It carries on `{old}`, which you have off, so it starts switched off too. If it is a new file "
            "you want, take the `#` away from its line."))
            for old, new in sorted(replaced.items())
            if new in shipped and new not in synced and old not in synced and escape(new) not in already
            and new not in mentioned and new not in held]
        notes += [Decision(path, "held-off", detail=(
            "It is new in the template, in a folder you deleted, moved or keep switched off, so it starts "
            "switched off too rather than bringing the folder back. If you want it, take the `#` away from its "
            "line.")) for path in sorted(left) if path not in {n.path for n in notes}]
        noted = {d.path for d in notes}
        decisions = sorted([d for d in decisions if d.path not in noted] + notes, key=lambda d: d.path)

    unsettled = ("conflict", "deferred", "waiting")
    if mapping:
        list_text = ours_list
        if ours_list is not None:
            list_text = amend_list(
                ours_list,
                target_list,
                added={d.path: origin.get(d.path, d.path) for d in decisions
                       if d.write is not None and d.path not in ours},
                removed=[d.path for d in decisions if d.delete and d.outcome != "moved"],
                renamed={d.path: d.pair for d in decisions if d.outcome == "moved"},
            )
    else:
        list_text = merge_list(
            base_list,
            target_list,
            ours_list,
            disabled=[d.path for d in decisions if d.outcome == "owner-deleted"] + sorted(left),
            renames=moves,
            carry_off=replaced,
            waiting=[d.path for d in decisions if d.path not in shipped and (
                d.outcome in unsettled or (ours_list is None and d.outcome == "not-synced"
                                           and d.state is None and d.path in known))],
        )
        if ours_list is not None:
            reference = base_list if base_list is not None else target_list
            list_text, _ = honour_choices(list_text, ours_list, reference, set(shipped), {**moves, **replaced},
                                          settled=[d.path for d in decisions if d.outcome == "owner-deleted"]
                                          + sorted(left))
    list_changed = list_text != ours_list

    writes = {d.path: d.write for d in decisions if d.write is not None}
    deletes = [d.path for d in decisions if d.delete]
    if list_changed:
        writes[own_list] = Side(files_here[own_list].mode if own_list in files_here else "100644",
                                list_text.encode("utf-8"))

    files = dict(lock.files)
    for d in decisions:
        if isinstance(d.state, FileState):
            files[d.path] = d.state
        elif d.state == REMOVE:
            files.pop(d.path, None)
    if mapping is None:
        files[LIST_PATH] = FileState(target_tree[LIST_PATH].sha, target_tree[LIST_PATH].mode)
    # A file keeps the version it STARTED waiting at, so the issue can say
    # how long it has waited - and a release that changes nothing for it
    # leaves the lock, and so the pull request, alone.
    pending: dict[str, dict] = {}
    for d in decisions:
        if d.outcome not in ("conflict", "deferred"):
            continue
        reason = "conflict" if d.outcome == "conflict" else "needs a token"
        before = lock.pending.get(d.path, {})
        since = before.get("version") if before.get("reason") == reason else None
        pending[d.path] = {"version": since if isinstance(since, str) and since else version, "reason": reason}
    previous = lock.version
    new_lock = Lock(template, version, commit, None if mapping else lock.identity, files, pending)

    # A new version that changed nothing here is not worth a pull request:
    # only the files, the per-file baselines and what is still pending count -
    # and of the baselines, only those a later merge reads.
    #
    # ⚠️ BOOKKEEPING ALONE NEVER OPENS A PULL REQUEST. The first real generated
    # repository showed why: a release that only stopped shipping files it had
    # switched off proposed a pull request that changed nothing but this lock,
    # for its owner to merge. A baseline forgotten for a path that is no longer
    # synced, or no longer anywhere, and one the template moved without
    # changing anything people wrote, are recorded with the next change that
    # matters; nothing reads them before then. One the OWNER caught up to is
    # not bookkeeping: left behind, the template's next edit to those lines
    # would read as a conflict.
    old = json.loads(lock_side.data) if lock_side is not None else None
    bookkeeping = {d.path for d in decisions if d.outcome in ("not-synced", "gone", "unchanged")}

    def counted(entries: dict) -> dict:
        return {path: entry for path, entry in entries.items() if path not in bookkeeping}

    fresh = json.loads(dump_lock(new_lock))
    lock_moved = old is None or old.get("pending") != fresh["pending"] or (
        counted(old.get("files") or {}) != counted(fresh["files"]))
    changed = bool(writes or deletes) or lock_moved
    redrawn: list[str] = []
    # A generated repository's own generators, as its template names them. A
    # mapped repository is a template itself, whose own checks hold its
    # generated files: no command of the template it follows runs here.
    command = [] if mapping else redraw_command(target_list)
    remade: list[str] = []
    problem = ""
    later: list[str] = []
    if changed:
        writes[lock_path] = Side(lock_side.mode if lock_side else "100644",
                                 dump_lock(new_lock, mapping.name if mapping else "🔄 Template Sync").encode("utf-8"))
        if write:
            apply(repo, {relocation.here(p): s for p, s in writes.items()}, [relocation.here(p) for p in deletes])
            settled = {d.path for d in decisions if d.outcome not in ("conflict", "deferred", "waiting", "unsafe")}
            redrawn = redraw_indexes(repo, sorted(
                relocation.here(p) for p in synced & settled
                if p.endswith(".md") and p not in special and (workflow_files or not p.startswith(WORKFLOW_DIR))))
            if command and redraw_later:
                later = command
            elif command:
                remade, problem = redraw(repo, command)

    report = render_report(template=template, version=version, previous=previous, decisions=decisions,
                           list_changed=list_changed, mapping=mapping, redrawn=redrawn, relocation=relocation,
                           command=command, remade=remade, problem=problem, later=bool(later),
                           changelog=changelog_link(template, version, target_tree))
    return Result(decisions, new_lock, list_text or "", list_changed, changed, version, previous, report,
                  remade, problem, later)


def changelog_link(template: str, version: str, target_tree: dict) -> str:
    """Where the release notes for `version` are: its CHANGELOG.md, when it is a release that has one.

    A release's own notes are drafted from pull request titles, so the file is
    where a release says what it switches off or asks of an owner.
    """
    if not (re.fullmatch(r"v\d+\.\d+\.\d+", version) and "CHANGELOG.md" in target_tree
            and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", template)):
        return ""
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
    return f"{server}/{template}/blob/{version}/CHANGELOG.md"


def mapped_lock(repo: pathlib.Path, template_dir: pathlib.Path, *, template: str, ref: str,
                mapping: Mapping) -> Lock:
    """The lock a mapped repository starts from: every mapped file, as the template holds it at `ref`.

    Recorded once, by hand, at a moment the two trees are known to agree -
    when the repository's own check of the mapping passes - because that is
    the claim it makes: everything up to `ref` is already here, in this
    repository's own form. A file the template ships that is missing here
    makes the claim false, so it refuses.
    """
    commit = resolve(template_dir, ref)
    if commit is None:
        raise SyncError(f"{template} has no `{ref}` to record a lock at.")
    files_here, _ = head_files(repo)
    never = NEVER | {mapping.lock}
    files: dict[str, FileState] = {}
    missing: list[str] = []
    for path, entry in sorted(tree(template_dir, commit).items()):
        local = mapping.here(path)
        if entry.kind != "blob" or entry.mode not in MODES or path in NEVER or local is None or local in never:
            continue
        if local not in files_here:
            missing.append(local)
            continue
        files[local] = FileState(entry.sha, entry.mode)
    if missing:
        raise SyncError(f"{len(missing)} file(s) {template} ships are missing here, so the trees do not agree "
                        f"yet: {', '.join(missing[:5])}{' ...' if len(missing) > 5 else ''}.")
    return Lock(template, version_label(template_dir, commit, ref), commit, None, files, {})
