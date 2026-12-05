#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
# =============================================================================
# Commit Message Check - Conventional Commits, enforced per commit
# =============================================================================
# The pull-request TITLE check covers what a squash merge writes into
# history. It covers nothing else. On a repository that merges or rebases
# instead, every commit message on the branch lands on the default branch
# having been validated by nothing at all. This is that gate.
#
# WHY THIS IS NOT commitlint. The workflow that calls it may run on
# `pull_request_target`, which hands an elevated token to a job whose
# checkout would be the CONTRIBUTOR'S code. Running `npm install` there,
# with the pull request's own package.json and its postinstall scripts,
# would hand that token to whoever opened it. So this reads the commits
# through the API and never checks out, executes, or installs anything from
# the branch under review - the same reasoning that shapes the DCO check
# beside it.
#
# `config/commitlint.config.js` remains published for running the same rules
# in a local Node toolchain. The two encode ONE rule set and change
# together; editing either alone produces a rule nobody enforces or a gate
# nothing documents.
#
# WHO A COMMIT IS BY is checked here too, because the DCO check beside it
# only counts `Signed-off-by:` lines and never asks whose they are. An AI
# is never the author and never signs off (docs/distribution/
# Conventional-Commits.md), and a commit that carries sign-offs carries its
# author's. The sign-off half is in the message, so commitlint has it too;
# the author half is not, so only this gate can read it.
#
# EXEMPT BY CONTRACT, matching the DCO check so one pull request cannot pass
# one gate and fail the other on the same commit:
#   - bot-authored commits, which follow their own conventions
#   - merge commits, which are mechanical rather than authored
#
# FAILS CLOSED on API errors. A gate that passes when GitHub is unreachable
# is not a gate.
#
# Requires: GH_TOKEN, REPO, PR_NUMBER
# Optional: COMMIT_TYPES, MAX_HEADER_LENGTH
# =============================================================================
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"

DEFAULT_TYPES = (
    "feat,fix,docs,style,refactor,perf,test,build,ci,chore,revert,security"
)

# U+2013 EN DASH through U+2015 HORIZONTAL BAR. The em dash is the banned
# character; its neighbours are caught with it because none of the three
# belongs in a commit message and a range is harder to get wrong than a
# single code point. Written as escapes so this file never contains one.
BANNED_DASHES = re.compile("[\u2013-\u2015]")

# An AI's identity, in an author field or a sign-off: a name that is wholly a
# product's, or an address an agent commits from (a vendor's no-reply
# address, or an agent's GitHub no-reply login). Only the whole name counts,
# so a person called Claude, Devin or Gemini, or one with any address of
# their own, is a person. Co-Authored-By is deliberately not checked:
# crediting the model there is the rule.
AI_NAME = re.compile(
    r"^(?:claude(?: code)?(?: (?:opus|sonnet|haiku|fable))?(?: [\d.]+)?|anthropic|openai(?: codex)?|chatgpt|codex(?: cli)?|(?:github )?copilot(?:-swe-agent| agent)?|gemini(?: code assist| cli)?|antigravity|cursor(?: ?agent)?|grok|devin(?: ai)?|x\.ai)$",
    re.I,
)
AI_ADDRESS = re.compile(
    r"^(?:(?:\d+\+)?(?:claude|codex|chatgpt|copilot|copilot-swe-agent|devin-ai-integration|gemini-code-assist|cursor-?agent|grok|antigravity)(?:\[bot\])?@users\.noreply\.github\.com|(?:claude|codex|chatgpt|copilot|copilot-swe-agent|devin-ai-integration|gemini-code-assist|cursor-?agent|grok|antigravity|no-?reply)@(?:anthropic\.com|openai\.com|cursor\.(?:com|sh)|x\.ai|cognition\.ai))$",
    re.I,
)
IDENTITY = re.compile(r"^(.*?)\s*<([^<>]*)>\s*$")


def is_ai(name: str, email: str) -> bool:
    return bool(AI_NAME.match(name.strip()) or AI_ADDRESS.match(email.strip()))


def ai_signer(signer: str) -> bool:
    """Whether a sign-off, `Name <address>`, is an AI's."""
    found = IDENTITY.match(signer)
    return is_ai(*(found.groups() if found else (signer, "")))


# Kept in step with the same rule in config/commitlint.config.js and in the
# golden path template's commit-msg hook.
SIGNOFF = re.compile(r"(?im)^signed-off-by:\s*(.+?)\s*$")

# An optional leading emoji and space. The pull request title check encodes
# the same thing as UTF-16 surrogate pairs, because the JavaScript action
# compiling it has no unicode flag; Python matches code points directly, so
# the ranges stay legible here.
EMOJI_PREFIX = re.compile(
    "^[\U0001F000-\U0001FAFF\u2190-\u21FF\u2300-\u27BF\u2900-\u2BFF]\uFE0F?\\s"
)


def fail(message: str) -> None:
    print(f"::error title=Commit check::{message}")
    sys.exit(1)


def fetch_commits() -> list[dict]:
    """Two clients, one contract, matching .github/scripts/dco-check.sh.

    `gh api` is the primary. When it cannot reach the endpoint, a plain
    HTTPS client retries. If both are exhausted the caller fails closed
    rather than reporting zero offenders.
    """
    repo = os.environ["REPO"]
    number = os.environ["PR_NUMBER"]
    path = f"repos/{repo}/pulls/{number}/commits"

    try:
        out = subprocess.run(
            ["gh", "api", "-X", "GET", path, "--paginate"],
            capture_output=True,
            text=True,
            check=True,
            timeout=120,
        ).stdout
        # --paginate concatenates one JSON array per page.
        commits: list[dict] = []
        decoder = json.JSONDecoder()
        index = 0
        while index < len(out):
            while index < len(out) and out[index].isspace():
                index += 1
            if index >= len(out):
                break
            page, index = decoder.raw_decode(out, index)
            commits.extend(page)
        return commits
    except (subprocess.SubprocessError, OSError, ValueError) as exc:
        print(f"::warning::gh could not list the PR's commits ({exc}) - retrying via direct HTTPS.")

    commits = []
    page = 1
    while True:
        url = f"{API}/{path}?per_page=100&page={page}"
        request = urllib.request.Request(  # noqa: S310 - the URL is built from a constant API host
            url,
            headers={
                "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "commit-check",
            },
        )
        body = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
                    body = json.load(response)
                break
            except (urllib.error.URLError, OSError, ValueError) as exc:
                if attempt == 3:
                    fail(f"Unable to list the PR's commits ({exc}) - failing closed.")
        if not isinstance(body, list):
            fail("The commits endpoint did not return a list - failing closed.")
        commits.extend(body)
        if len(body) < 100:
            break
        page += 1
    return commits


def problems_for(message: str, types: list[str], max_header: int) -> list[str]:
    found = []
    header = message.split("\n", 1)[0].rstrip()

    if len(header) > max_header:
        found.append(f"the subject line is {len(header)} characters (limit {max_header})")

    # THE SCOPE IS REQUIRED, not optional as Conventional Commits allows. A
    # subject without one reads `docs: add the seed` across a hundred commits
    # and answers "where?" nowhere; with one it is `docs(templates): ...` and
    # the log is navigable. Making it optional here is what let a whole
    # rebuilt history land unscoped and pass.
    match = re.match(r"^(?P<type>[a-z]+)\((?P<scope>[a-z0-9][a-z0-9-]*)\)(?P<breaking>!)?: (?P<subject>.+)$", header)
    if not match:
        loose = re.match(r"^(?P<type>[a-z]+)(?P<breaking>!)?: ", header)
        if loose:
            found.append(
                f"`{loose.group('type')}:` has no scope - write "
                f"`{loose.group('type')}(<scope>):`, where the scope names the area "
                "changed (workflows, scripts, docs, deps, readme, config)")
        else:
            found.append("it does not match `<type>(<scope>): <subject>`")
    elif match.group("type") not in types:
        found.append(f"`{match.group('type')}` is not an allowed type ({', '.join(types)})")
    else:
        subject = EMOJI_PREFIX.sub("", match.group("subject"))
        if not subject[:1].islower() or not subject[:1].isascii():
            found.append(
                "the subject must start with a lowercase letter, optionally after an emoji and a space"
            )

    if BANNED_DASHES.search(message):
        found.append("it contains an em dash (use a comma, a colon, or a spaced hyphen)")

    for signer in SIGNOFF.findall(message):
        if ai_signer(signer):
            found.append(
                f"it is signed off by an AI ({signer}); the person contributing it signs off, "
                "and the AI is credited with Co-Authored-By"
            )

    return found


def identity_problems(commit: dict) -> list[str]:
    """What is wrong with WHO a commit is by: an AI author, or sign-offs without the author's."""
    author = (commit.get("commit") or {}).get("author") or {}
    name, email = (author.get("name") or "").strip(), (author.get("email") or "").strip()
    message = (commit.get("commit") or {}).get("message") or ""
    found = []
    if is_ai(name, email):
        found.append(
            f"its author is an AI ({name} <{email}>); author it as the person contributing it, "
            "with `git commit --author`"
        )
        return found
    signers = SIGNOFF.findall(message)
    mine = f"{name} <{email}>".lower()
    if signers and not any(signer.lower() == mine for signer in signers):
        found.append(
            f"no sign-off is its author's ({name} <{email}>); add it with "
            f"`--trailer 'Signed-off-by: {name} <{email}>'`"
        )
    return found


def main() -> int:
    types = [t.strip() for t in os.environ.get("COMMIT_TYPES", DEFAULT_TYPES).split(",") if t.strip()]
    max_header = int(os.environ.get("MAX_HEADER_LENGTH", "100"))

    commits = fetch_commits()
    offenders: list[tuple[str, str, list[str]]] = []
    checked = 0

    for commit in commits:
        sha = (commit.get("sha") or "")[:7]
        author = ((commit.get("author") or {}) or {}).get("login") or "-"
        parents = commit.get("parents") or []
        message = (commit.get("commit") or {}).get("message") or ""

        if author.endswith("[bot]"):
            continue
        if len(parents) >= 2:
            continue

        checked += 1
        found = problems_for(message, types, max_header) + identity_problems(commit)
        if found:
            offenders.append((sha, message.split("\n", 1)[0].strip(), found))

    if not offenders:
        print(f"✅ Commit messages: all {checked} human commit(s) follow Conventional Commits.")
        return 0

    print(f"::error title=Commit messages::{len(offenders)} of {checked} commit(s) have a non-conforming message.")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write("### ✍️ Commit Message Check Failed\n\n")
            handle.write(
                "Every commit must follow [Conventional Commits](https://www.conventionalcommits.org/). "
                "The pull request title is checked separately, and passing that one does not cover these.\n\n"
            )
            handle.write("| Commit | Subject | Problem |\n| :--- | :--- | :--- |\n")
            for sha, subject, found in offenders:
                handle.write(f"| `{sha}` | {subject} | {'; '.join(found)} |\n")
            handle.write(
                "\n**Fix it:** `git rebase -i @{upstream}`, reword the offending commits, "
                "then `git push --force-with-lease`. For the most recent commit, "
                "`git commit --amend` is enough. For the author and sign-off, "
                "`git commit --amend --no-edit --author '<you>' --trailer 'Signed-off-by: <you>'`.\n"
            )
    return 1


if __name__ == "__main__":
    sys.exit(main())
