# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The list, .github/template-sync: read, redrawn with every owner's choice
kept, and matched by git.

The owner's copy says which paths are kept current, in .gitignore syntax,
and which paths a list keeps is decided by git's own matcher, never a
reimplementation. The template's notes in it (`# kept whole:`, `# redraw:`,
`# drawn blocks:`) and the owner's `# keep mine:` are read here, and so is
what a template keeps for itself, which initialisation deletes. A mapped
repository's own list is amended here rather than redrawn.
"""

from __future__ import annotations

import atexit
import dataclasses
import os
import pathlib
import re
import shlex
import shutil
import tempfile
from collections.abc import Iterable

from .plumbing import decode, encode, escape, folder_line, git, literal, unescape

RULES_MARKER = "# --- Your rules"
# The heading a template names what it alone needs under, one file to a
# line. Each is deleted by initialisation and left out of the lock a
# generated repository is born with, so the repository never holds it and
# its absence never reads as the owner's deletion. The lines stay, switched
# off, so the list still names everything the template ships.
TEMPLATE_ONLY = "# --- Only ever in the template"
# Above the marker, the engine's own: paths the template dropped that still
# wait on the owner, kept named so the next run can finish what this one
# could not. Redrawn on every run, so they leave once they resolve.
WAITING_NOTE = "# --- Waiting on you: the template moved or removed these, and they are not settled yet"


# =============================================================================
# The list: .github/template-sync
# =============================================================================


@dataclasses.dataclass(frozen=True)
class Line:
    """One line of a list: a blank, a note, or an entry (on or off)."""

    kind: str  # 'blank' | 'note' | 'entry'
    text: str
    key: str = ""
    on: bool = False


def classify(text: str) -> Line:
    """A note starts `# ` or is a bare `#`. An entry switched off is `#` and no space."""
    if not text.strip():
        return Line("blank", text)
    if text.startswith("#"):
        if len(text) == 1 or text[1] in " \t":
            return Line("note", text)
        return Line("entry", text, text[1:], False)
    return Line("entry", text, text, True)


@dataclasses.dataclass
class ParsedList:
    body: list[Line]
    marker: str | None
    rules: list[str]

    def defaults(self) -> dict[str, bool]:
        out: dict[str, bool] = {}
        for line in self.body:
            if line.kind == "entry":
                out[line.key] = line.on
        return out


def parse_list(text: str | None) -> ParsedList | None:
    if text is None:
        return None
    body: list[Line] = []
    marker = None
    rules: list[str] = []
    for raw in text.splitlines():
        if marker is None and raw.startswith(RULES_MARKER):
            marker = raw
            continue
        if marker is None:
            body.append(classify(raw))
        else:
            rules.append(raw)
    return ParsedList(body, marker, rules)


def merge_list(
    base: str | None,
    target: str,
    ours: str | None,
    *,
    disabled: Iterable[str] = (),
    renames: dict[str, str] | None = None,
    carry_off: dict[str, str] | None = None,
    waiting: Iterable[str] = (),
) -> str:
    """Redraw the list from the template's latest, keeping every choice the owner made.

    A choice is a difference between the owner's copy and the template list it
    was drawn from (`base`): an entry switched off, an entry switched on, a
    line deleted (read as off), and anything the template never wrote - which
    moves under "Your rules", where it wins over everything above it.
    `disabled` names paths this run found deleted by the owner; each is
    switched off where an entry names it exactly, and ruled out with `!`
    where only a pattern does.

    ⚠️ `waiting` NAMES PATHS THE TEMPLATE DROPPED THAT ARE NOT SETTLED: a move
    that conflicted, a deletion held for a token. The template's list no
    longer names them, so without this the redraw dropped their lines, the
    next run read them as unsynced, and the conflict - or the deletion - was
    abandoned without a word. They stay named, switched on, under
    WAITING_NOTE, until a run settles them.

    `renames` carries every choice across a move; `carry_off` carries only
    "off", for a move git could see only by its content - one that left a
    new file at the old path, which may as well be a rewrite and a copy.
    """
    t = parse_list(target)
    b = parse_list(base)
    d = parse_list(ours)
    t_defaults = t.defaults()
    b_defaults = b.defaults() if b else {}

    choices: dict[str, bool] = {}
    # ⚠️ A LINE THE OWNER HAS OFF IS NEVER SWITCHED ON FOR THEM. A template
    # may change its own default either way, but only "off" may reach an
    # owner who never chose: a line off by the owner's hand and then off by
    # the template's default too reads exactly like one following the
    # default, and the template switching it back on restored a file the
    # owner had deleted. Off is the safe direction - it stops writes - so
    # that is the only one a template's default can take an owner in.
    held_off: set[str] = set()
    rules: list[str] = []
    if d is not None:
        mine = d.defaults()
        reference = b_defaults if b is not None else t_defaults
        for key, default in reference.items():
            state = mine.get(key, False)
            if state != default:
                choices[key] = state
            if not state:
                held_off.add(key)

        template_notes = {line.text for line in (b.body if b else []) + t.body if line.kind == "note"}
        template_notes.add(WAITING_NOTE)
        template_keys = set(b_defaults) | set(t_defaults)
        in_waiting = False
        for line in d.body:
            # The waiting section is the engine's - but only the exact paths
            # it writes there. Anything else an owner put under it is a rule
            # of theirs, kept like any other.
            if line.kind == "note" or line.kind == "blank":
                in_waiting = line.text == WAITING_NOTE
            if line.kind == "entry" and in_waiting and line.key.startswith("/") and literal(line.key):
                if not line.on:
                    choices[line.key] = False  # the owner gave up on it: settled as theirs
                    held_off.add(line.key)
                continue
            if line.kind == "entry" and line.key not in template_keys:
                rules.append(line.text)
            elif line.kind == "note" and line.text not in template_notes:
                rules.append(line.text)
        rules.extend(d.rules)

        # After every choice is known, the waiting section's included: a file
        # the owner settled as theirs there carries that across its move too.
        for old, new in (renames or {}).items():
            if escape(old) in choices and escape(new) not in choices:
                choices[escape(new)] = choices[escape(old)]
            if escape(old) in held_off:
                held_off.add(escape(new))
        for old, new in (carry_off or {}).items():
            if escape(old) in held_off and escape(new) not in choices:
                choices[escape(new)] = False
                held_off.add(escape(new))

    off_keys = set()
    for path in sorted(set(disabled)):
        key = escape(path)
        # A rule of the owner's that names the file exactly is switched off
        # where it stands: it would otherwise go on syncing - and restoring -
        # the file they just deleted.
        named = key in rules
        rules = [f"#{key}" if rule == key else rule for rule in rules]
        if key in t_defaults:
            off_keys.add(key)
        elif not named and f"!{key}" not in rules:
            rules.append(f"!{key}")

    out: list[str] = []
    for line in t.body:
        if line.kind == "entry":
            on = choices.get(line.key, line.on and line.key not in held_off) and line.key not in off_keys
            out.append(line.key if on else f"#{line.key}")
        else:
            out.append(line.text)
    while out and not out[-1].strip():
        out.pop()
    held = sorted({escape(p) for p in waiting} - set(t_defaults))
    held = [key for key in held if choices.get(key, True)]
    if held:
        out += ["", WAITING_NOTE, *held]
    out.append("")
    out.append(t.marker or f"{RULES_MARKER} {'-' * 60}")
    while rules and not rules[0].strip():
        rules.pop(0)
    while rules and not rules[-1].strip():
        rules.pop()
    out.extend(rules)
    return "\n".join(out) + "\n"


KEEP_MINE = re.compile(r"^#\s*keep mine:\s*(/.*?)\s*$", re.IGNORECASE)


def kept_mine(text: str | None) -> set[str]:
    """The files whose owner keeps their own lines wherever they and the template changed the same ones.

    `# keep mine: /path`, written under Your rules: a note there is the
    owner's, git's matcher never reads it, and every redraw keeps it where
    they put it. Above that marker it would be the template's, which never
    decides this for an owner. One file per note, named exactly - an owner
    keeps lines they know, never a pattern of files.
    """
    parsed = parse_list(text)
    if parsed is None:
        return set()
    found = (KEEP_MINE.match(rule.strip()) for rule in parsed.rules)
    return {unescape(match.group(1)) for match in found if match and literal(match.group(1))}


# The template's own notes, written above Your rules in its list, are read
# from its list at the version synced to - never from an owner's copy.
KEPT_WHOLE = re.compile(r"^#\s*kept whole:\s*(/.*?)\s*$", re.IGNORECASE)
REDRAW = re.compile(r"^#\s*redraw:\s*(\S.*?)\s*$", re.IGNORECASE)
DRAWN = re.compile(r"^#\s*drawn blocks:\s*(\S.*?)\s*$", re.IGNORECASE)
NAMESPACE = re.compile(r"^[a-z][a-z0-9-]*$")


def _template_notes(text: str | None, pattern: re.Pattern[str]) -> list[re.Match[str]]:
    """Each note above Your rules that `pattern` matches, in order."""
    parsed = parse_list(text)
    if parsed is None:
        return []
    found = (pattern.match(line.text.strip()) for line in parsed.body if line.kind == "note")
    return [match for match in found if match]


def kept_whole(text: str | None) -> set[str]:
    """The files a template keeps current whole, sections of another template's in them included.

    ⚠️ A SECTION ANOTHER TEMPLATE KEEPS DOES NOT MAKE THE FILE THE OWNER'S. A
    template derived from another can take that template's TEMPLATE-SYNC
    section into a file it writes itself - an AGENTS.md whose every rule is
    its own. Read as a file its owner writes, that one section is all that
    would ever sync, and every later change to the rest - the rules the file
    exists for - would stop reaching the repositories generated from it,
    without a word. `# kept whole: /path` in the template's list says the file
    is the template's: it merges as a whole, the sections with it.
    """
    return {unescape(match.group(1)) for match in _template_notes(text, KEPT_WHOLE) if literal(match.group(1))}


def redraw_command(text: str | None) -> list[str]:
    """The command a template's list names to redraw what a repository generates from its own files.

    `# redraw: COMMAND`, the first of them; empty when there is none, or when
    its quoting does not parse, which `check` names in the template.
    """
    for match in _template_notes(text, REDRAW):
        try:
            return shlex.split(match.group(1))
        except ValueError:
            return []
    return []


def drawn_blocks(text: str | None) -> frozenset[bytes]:
    """The namespaces of the blocks a repository draws itself, as its template's list names them.

    ⚠️ A BLOCK A REPOSITORY DRAWS FROM ITS OWN FILES IS NEVER THE OWNER'S EDIT.
    A notes vault lists its owner's people, projects and session summaries in
    blocks of the template's own READMEs, between `<!-- brain:NAME ... -->`
    and `<!-- /brain:NAME -->`, drawn by its own script. Merged line by line,
    every one of them differs from the template's, so a template that rewords
    a line in or beside one - an empty list's wording - makes each vault with
    entries conflict over lines its owner never wrote and could not make
    match. `# drawn blocks: brain` takes those rows out of every side before
    the merge, as a machined index's are, and puts the repository's own back;
    the template's `# redraw:` command then draws them again.
    """
    names = (match.group(1) for match in _template_notes(text, DRAWN))
    return frozenset(name.encode() for name in names if NAMESPACE.match(name))


def exact_on(text: str | None) -> set[str]:
    """The paths a list switches on by a line of their own: what an owner can only have meant."""
    parsed = parse_list(text)
    if parsed is None:
        return set()
    lines = [line for line in parsed.body if line.kind == "entry"] + [classify(rule) for rule in parsed.rules]
    return {unescape(line.key) for line in lines
            if line.kind == "entry" and line.on and line.key.startswith("/") and literal(line.key)}


def honour_choices(redrawn: str, ours: str, reference: str, paths: Iterable[str],
                   renames: dict[str, str] | None = None, *, settled: Iterable[str] = ()) -> tuple[str, set[str]]:
    """Keep every owner's choice per PATH, whatever shape the template gave its list.

    The redraw keeps choices line by line. When the template reshapes its
    list - a pattern where it named files, or files where it had a pattern -
    a choice made on a line that no longer exists has nowhere to stay, and
    the redraw quietly followed the template instead: a file the owner
    switched off was synced again. So each path is compared directly, the
    owner's list against the one it was drawn from (`reference`), and
    wherever the redraw would undo a choice it is written back by name under
    "Your rules". A path git's matcher cannot rule out by name - one under a
    folder a pattern takes whole - is returned to be held off by the run.

    `settled` names paths this run switched off itself - files the owner
    deleted - which no choice in their list as committed may switch back on.
    """
    wanted = sorted(set(paths) - set(settled))
    if not wanted:
        return redrawn, set()
    mine = matched(ours, wanted)
    default = matched(reference, wanted)
    for old, new in (renames or {}).items():
        if old in wanted and new in wanted:
            mine = (mine - {new}) | ({new} if old in mine else set())
            default = (default - {new}) | ({new} if old in default else set())
    chosen_off = {p for p in wanted if p in default and p not in mine}
    chosen_on = {p for p in wanted if p in mine and p not in default}
    now = matched(redrawn, wanted)
    lost_off, lost_on = sorted(chosen_off & now), sorted(chosen_on - now)
    if not lost_off and not lost_on:
        return redrawn, set()
    text = redrawn.rstrip("\n") + "\n"
    text += "".join(f"!{escape(p)}\n" for p in lost_off) + "".join(f"{escape(p)}\n" for p in lost_on)
    return text, set(lost_off) & matched(text, lost_off)


def section_of(lines: list[str], index: int) -> str | None:
    """The `# --- ` heading a list line sits under, or None above the first one."""
    for line in reversed(lines[:index]):
        if line.startswith("# ---"):
            return line
    return None


def amend_list(
    text: str,
    template_list: str | None,
    *,
    added: dict[str, str],
    removed: Iterable[str] = (),
    renamed: dict[str, str] | None = None,
) -> str:
    """This repository's OWN list, still naming every file it ships after a mapped sync.

    A repository synced through a mapping is usually a template itself, and
    its list is the one ITS generated repositories read, so it is amended,
    never redrawn: a file that left loses its line, a moved file's line moves
    with it, and a file that arrived gains one. `added` maps each arrival to
    the template path it came from, and its line copies the template list's
    choice for it - on or off, in the section of the same name, in order -
    so a file the template leaves to its owners is left to them here too.

    ⚠️ THE TEMPLATE'S CHOICE IS READ THE WAY ITS LIST MEANS IT, PATTERNS
    INCLUDED. A file the template names only through `#/assets/**` is a file
    it leaves to owners, and taking "no line of its own" for "not named"
    switched it on here - kept current in every repository generated from
    this one, and named both on and off, which this list's own check refuses.
    And an arrival this list already names, by a line of its own or a pattern,
    gains no line: a second could only repeat this list's choice or
    contradict it.
    """
    lines = text.splitlines()

    def body_end() -> int:
        for i, line in enumerate(lines):
            if line.startswith(RULES_MARKER) or line == WAITING_NOTE:
                return i
        return len(lines)

    def position(key: str) -> int | None:
        for i, line in enumerate(lines[:body_end()]):
            parsed = classify(line)
            if parsed.kind == "entry" and parsed.key == key:
                return i
        return None

    def insert(key: str, on: bool, section: str | None) -> None:
        if position(key) is not None:
            return
        end = body_end()
        if section is None or section not in lines[:end]:
            # No section of that name here: the one holding the first entry
            # in the same state, so an arrival lands among its own kind.
            listed = [i for i in range(end) if classify(lines[i]).kind == "entry"]
            alike = [i for i in listed if classify(lines[i]).on == on] or listed
            if not alike:
                lines.insert(end, key if on else f"#{key}")
                return
            section = section_of(lines, alike[0])
        start = lines.index(section) + 1 if section is not None else 0
        stop = next((i for i in range(start, end) if lines[i].startswith("# ---")), end)
        entries = [i for i in range(start, stop) if classify(lines[i]).kind == "entry"]
        after = [i for i in entries if classify(lines[i]).key > key]
        at = after[0] if after else (entries[-1] + 1 if entries else start)
        lines.insert(at, key if on else f"#{key}")

    template_lines = (template_list or "").splitlines()
    rules_at = next((i for i, line in enumerate(template_lines) if line.startswith(RULES_MARKER)),
                    len(template_lines))

    moving: list[tuple[str, bool, str | None]] = []
    for old, new in sorted((renamed or {}).items()):
        at = position(escape(old))
        if at is not None:
            moving.append((escape(new), classify(lines[at]).on, section_of(lines, at)))
            del lines[at]
    for path in sorted(set(removed)):
        at = position(escape(path))
        if at is not None:
            del lines[at]
    for key, on, section in moving:
        insert(key, on, section)
    arrivals = sorted(added.items())
    named_here = naming(lines[:body_end()], [path for path, _ in arrivals])
    choices = naming(template_lines[:rules_at], [origin for _, origin in arrivals])
    for path, origin in arrivals:
        if path not in named_here:
            on, section = choices.get(origin, (True, None))
            insert(escape(path), on, section)
    return "\n".join(lines) + "\n"


_ISOLATED = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
_MATCH_REPO: pathlib.Path | None = None


def _match_repo() -> pathlib.Path:
    """An empty repository to evaluate lists in, so no real .gitignore interferes."""
    global _MATCH_REPO
    if _MATCH_REPO is None:
        _MATCH_REPO = pathlib.Path(tempfile.mkdtemp(prefix="template-sync-match-"))
        atexit.register(shutil.rmtree, _MATCH_REPO, True)
        git(_MATCH_REPO, "init", "-q", env=_ISOLATED)
    return _MATCH_REPO


def matched(list_text: str, paths: Iterable[str]) -> set[str]:
    """The paths a list keeps current, decided by git's own .gitignore matcher.

    Git rather than a reimplementation, so the file means exactly what the same
    lines would mean in a .gitignore: anchoring, `**`, negation, the last match
    winning. A list here is an allowlist, so "ignored" reads as "kept current".
    """
    return {path for path, (_, pattern) in deciding(list_text, paths).items() if not pattern.startswith("!")}


def deciding(list_text: str, paths: Iterable[str]) -> dict[str, tuple[int, str]]:
    """For each path a list's lines match, the line that decides it: its number, from 1, and its pattern.

    Git's own matcher, as in `matched`, so the last matching line wins. A path
    no line matches is left out.
    """
    wanted = sorted(set(paths))
    if not wanted:
        return {}
    repo = _match_repo()
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".list", delete=False) as handle:
        handle.write(list_text)
        list_file = handle.name
    try:
        raw = git(
            repo,
            "-c", f"core.excludesFile={list_file}",
            "check-ignore", "--no-index", "-v", "-n", "-z", "--stdin",
            data=b"".join(encode(p) + b"\0" for p in wanted),
            ok=(0, 1),
            env=_ISOLATED,
        )
    finally:
        os.unlink(list_file)
    fields = raw.split(b"\0")
    out: dict[str, tuple[int, str]] = {}
    for i in range(0, len(fields) - 3, 4):
        pattern = decode(fields[i + 2])
        if pattern:
            out[decode(fields[i + 3])] = (int(decode(fields[i + 1])), pattern)
    return out


def naming(lines: list[str], paths: Iterable[str]) -> dict[str, tuple[bool, str | None]]:
    """For each path a list's entries name, on or off, the state and section of the entry that decides it.

    Every entry is read as the pattern it carries, whatever its state, so
    `#/assets/**` names each file under assets/ just as `/assets/**` would:
    which line speaks for a file is the question, and the last match wins, as
    in a .gitignore. A negation that decides names its file off. A path no
    entry names is left out.
    """
    entries = [classify(line) for line in lines]
    text = "\n".join(line.key if line.kind == "entry" else "" for line in entries) + "\n"
    return {path: (entries[number - 1].on and not pattern.startswith("!"), section_of(lines, number - 1))
            for path, (number, pattern) in deciding(text, paths).items()}


def template_only(list_text: str | None, paths: Iterable[str]) -> set[str]:
    """The paths a list keeps for the template alone: each named, on a line of its own, under TEMPLATE_ONLY.

    Read the way the list is read everywhere - git's matcher, each entry
    whatever its state, the last match winning - so a later line that names
    the same path takes it back. Only the template's part of the list is
    read: the heading is the template's, and nothing under Your rules decides
    what initialisation deletes.

    ⚠️ A PATTERN UNDER THE HEADING DELETES NOTHING. What this returns is
    deleted from every generated repository, and `#/**` there would take the
    whole tree with it - as would `#/.github`, which git reads as the folder
    and everything in it. So only a line naming the path itself counts, or a
    folder below the top level written as one (`folder_line`), and the
    template's own check refuses any other line there rather than let it pass
    silently.
    """
    parsed = parse_list(list_text)
    if parsed is None:
        return set()
    lines = [line.text for line in parsed.body]
    text = "\n".join(line.key if line.kind == "entry" else "" for line in parsed.body) + "\n"
    return {path for path, (number, pattern) in deciding(text, paths).items()
            if ((pattern.startswith("/") and unescape(pattern) == path) or folder_line(pattern))
            and (section_of(lines, number - 1) or "").startswith(TEMPLATE_ONLY)}
