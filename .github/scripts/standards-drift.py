#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
# =============================================================================
# Standards Drift - every repository the App reaches, against the standard
# =============================================================================
# 🎯 Apply Standards writes settings and rulesets one repository at a time,
# when someone dispatches it there. Nothing said when a repository drifted
# afterwards: a setting flipped by hand, a ruleset disabled to get a merge
# through and never turned back on. This reads every repository the GitHub
# App is installed on, plans the settings and the rulesets of each with the
# same scripts a dry run uses, and writes NOTHING to any of them.
#
#   check   plan every repository, write the report, the run summary and the
#           counts (`drifting`, `unchecked`, `checked`) as step outputs
#   issue   open, update or close the one drift issue in this repository
#
# ⚠️ THIS REPOSITORY IS PUBLIC, AND A PRIVATE REPOSITORY IS NEVER NAMED.
# The App reaches private repositories too. Their names, and anything the
# scripts print about them, would land in a public log, run summary and
# issue, so a private repository is only ever counted: its scripts' output
# is captured and dropped, and the report says how many drift, not which.
# Their own 🎯 Apply Standards dry run names what differs, where it is
# private.
#
# NOT CHECKED: an archived repository, which can no longer be changed; a
# template, which has nothing to protect; and this repository, a publisher
# whose settings are managed directly. Each is counted as skipped.
#
# The token is the App's, minted read-only (Administration and Metadata:
# Read) by the workflow; the issue is written with the built-in token.
#
# Requires: gh, jq, GH_TOKEN, and for `check` PUBLISHED_DIR (a `data`
#           directory of the published standard); for `issue` REPOSITORY,
#           REPORT and DRIFTING
# Optional: SELF (this repository, skipped), REPORT (where `check` writes),
#           STANDARD_REF (named in the report), RUN_URL, UNCHECKED, and
#           SETTINGS_SCRIPT and RULESETS_SCRIPT, which default to the
#           scripts beside this one
# =============================================================================
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TITLE = "🧭 Standards drift"
CHANGE = re.compile(r"^\s+CHANGE\s+(\S+)")
RULESET = re.compile(r"^\[dry run\] would (?:UPDATE|CREATE) '(.+?)'(?: \(id \d+\))?(?:: differs in (.+?)\.)?$")


def gh_lines(path: str, jq: str) -> list[str]:
    """Every line a paginated `gh api` read prints; raises when it fails."""
    proc = subprocess.run(
        ["gh", "api", path, "--paginate", "--jq", jq],
        capture_output=True, text=True, check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"gh api {path} failed")
    return [line for line in proc.stdout.splitlines() if line.strip()]


def gh_write(method: str, path: str, body: dict) -> bool:
    proc = subprocess.run(
        ["gh", "api", "-X", method, path, "--input", "-"],
        input=json.dumps(body), capture_output=True, text=True, check=False,
    )
    return proc.returncode == 0


def outputs(path: pathlib.Path) -> dict[str, str]:
    pairs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition("=")
        if sep:
            pairs[key] = value
    return pairs


def run_plan(command: list[str], env: dict[str, str]) -> tuple[int, str, dict[str, str]]:
    """Run one dry-run script with a private GITHUB_OUTPUT and no summary.

    The child never sees GITHUB_STEP_SUMMARY, so nothing it writes about a
    repository reaches the run summary unless this script puts it there.
    """
    with tempfile.TemporaryDirectory() as scratch:
        out = pathlib.Path(scratch) / "output"
        out.write_text("", encoding="utf-8")
        child = {k: v for k, v in os.environ.items() if k not in ("GITHUB_STEP_SUMMARY", "GITHUB_OUTPUT")}
        child.update(env, GITHUB_OUTPUT=str(out))
        try:
            proc = subprocess.run(command, env=child, capture_output=True, text=True, timeout=600, check=False)
        except subprocess.TimeoutExpired:
            return 124, "", {}
        return proc.returncode, proc.stdout + proc.stderr, outputs(out)


class Result:
    def __init__(self, name: str, private: bool):
        self.name = name
        self.private = private
        self.settings: list[str] = []
        self.rulesets: list[str] = []
        self.problems: list[str] = []

    @property
    def drifts(self) -> bool:
        return bool(self.settings or self.rulesets)


def check_settings(result: Result, published: pathlib.Path) -> str:
    script = os.environ.get("SETTINGS_SCRIPT") or str(HERE / "apply-settings.py")
    code, text, out = run_plan([sys.executable, script], {
        "TARGET_REPO": result.name,
        "DRY_RUN": "true",
        "FAIL_ON_DRIFT": "false",
        "SETTINGS_FILE": str(published / "repository-settings.json"),
    })
    if code != 0 or "drift" not in out:
        result.problems.append("its settings could not be planned")
    else:
        result.settings = [m.group(1) for m in map(CHANGE.match, text.splitlines()) if m]
        if out.get("drift") == "true" and not result.settings:
            result.settings = [f"{out.get('changes', 'some')} setting(s)"]
    return text


def check_rulesets(result: Result, published: pathlib.Path) -> str:
    script = os.environ.get("RULESETS_SCRIPT") or str(HERE / "apply-rulesets.sh")
    code, text, out = run_plan(["bash", script], {
        "TARGET_REPO": result.name,
        "DRY_RUN": "true",
        # The preflight asks whether a ruleset could be APPLIED; drift is
        # only whether it differs, and the read-only token cannot read a
        # private repository's workflows anyway.
        "REQUIRE_CHECKS": "false",
        "RULESETS_DIR": str(published / "rulesets"),
    })
    if code != 0 or "drift" not in out:
        result.problems.append("its rulesets could not be compared")
        return text
    for line in text.splitlines():
        match = RULESET.match(line.strip())
        if match:
            name, differs = match.groups()
            result.rulesets.append(f"`{name}` " + (f"differs in {differs}" if differs else "is missing"))
    if out.get("drift") == "true" and not result.rulesets:
        result.rulesets = [f"`{n}`" for n in json.loads(out.get("drifting") or "[]")] or ["some ruleset(s)"]
    unreadable = int(out.get("unreadable") or 0)
    if unreadable:
        result.problems.append(f"{unreadable} of its rulesets could not be read")
    return text


def cell(items: list[str]) -> str:
    return "<br>".join(item.replace("|", "\\|") for item in items) or "-"


def report(results: list[Result], skipped: int, ref: str) -> str:
    drifting = [r for r in results if r.drifts]
    unchecked = [r for r in results if r.problems]
    public = [r for r in drifting if not r.private]
    private = len(drifting) - len(public)
    lines = ["## 🧭 Standards Drift", ""]
    lines.append(
        f"Checked **{len(results)}** repositories the GitHub App is installed on against the published "
        f"standard at `{ref}`, reading only; **{skipped}** skipped (archived, templates, and this repository)."
    )
    lines.append("")
    if not drifting:
        lines.append("✅ **Nothing drifts.** Every repository checked matches the published settings and rulesets.")
    else:
        lines.append(f"⚠️ **{len(drifting)}** repositories differ from the published standard.")
        if public:
            lines += ["", "| Repository | Settings that differ | Rulesets that differ |", "| :-- | :-- | :-- |"]
            for r in public:
                settings = [f"`{s}`" if not s.endswith("setting(s)") else s for s in r.settings]
                lines.append(f"| [{r.name}](https://github.com/{r.name}) | {cell(settings)} | {cell(r.rulesets)} |")
        if private:
            lines += ["", f"**{private}** private repositories drift too. They are not named here, because this "
                      "repository is public: dispatch 🎯 Apply Standards with `dry-run` on in each private "
                      "repository to see which, and what differs."]
        lines += ["", "To bring one back, dispatch 🎯 Apply Standards there with `apply-settings` or "
                  "`apply-rulesets` on and `dry-run` off."]
    if unchecked:
        named = [f"- {r.name}: {'; '.join(r.problems)}" for r in unchecked if not r.private]
        hidden = len(unchecked) - len(named)
        lines += ["", f"❌ **{len(unchecked)}** repositories could not be checked in full, so this report is incomplete:"]
        lines += named
        if hidden:
            lines.append(f"- {hidden} private repositories, not named here")
        lines.append("")
        lines.append("Usually the App lacks **Administration: Read** there, or is not installed on the repository after all.")
    return "\n".join(lines) + "\n"


def write_outputs(**values) -> None:
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            for key, value in values.items():
                fh.write(f"{key}={value}\n")


def check() -> int:
    published = pathlib.Path(os.environ.get("PUBLISHED_DIR") or "")
    if not (published / "repository-settings.json").is_file() or not (published / "rulesets").is_dir():
        print(f"::error title=Standards drift::PUBLISHED_DIR ('{published}') is not a data directory of the published standard.")
        return 1
    me = (os.environ.get("SELF") or "").lower()
    try:
        listed = gh_lines(
            "installation/repositories?per_page=100",
            ".repositories[] | {full_name, private, archived, is_template} | @json",
        )
        repos = [json.loads(line) for line in listed]
    except (RuntimeError, json.JSONDecodeError) as exc:
        print(f"::error title=Standards drift::Could not list the repositories the GitHub App is installed on ({exc}). Check the BOT_APP_ID variable and the BOT_APP_PRIVATE_KEY secret.")
        return 1

    results: list[Result] = []
    skipped = 0
    for repo in sorted(repos, key=lambda r: r["full_name"].lower()):
        if repo.get("archived") or repo.get("is_template") or repo["full_name"].lower() == me:
            skipped += 1
            continue
        result = Result(repo["full_name"], bool(repo.get("private", True)))
        settings_log = check_settings(result, published)
        rulesets_log = check_rulesets(result, published)
        results.append(result)
        if result.private:
            # Nothing of a private repository reaches the log: not its name,
            # not what its scripts printed.
            continue
        print(f"::group::{result.name}")
        print(settings_log.rstrip())
        print(rulesets_log.rstrip())
        print("::endgroup::")

    drifting = sum(r.drifts for r in results)
    unchecked = sum(bool(r.problems) for r in results)
    private = sum(r.private for r in results)
    print(f"Checked {len(results)} repositories ({private} private, not named), skipped {skipped}: "
          f"{drifting} drift, {unchecked} could not be checked in full.")

    text = report(results, skipped, os.environ.get("STANDARD_REF") or "v1")
    if os.environ.get("REPORT"):
        pathlib.Path(os.environ["REPORT"]).write_text(text, encoding="utf-8")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(text)
    write_outputs(drifting=drifting, unchecked=unchecked, checked=len(results))
    return 0


def issue() -> int:
    repository = os.environ.get("REPOSITORY") or ""
    drifting = int(os.environ.get("DRIFTING") or 0)
    unchecked = int(os.environ.get("UNCHECKED") or 0)
    run_url = os.environ.get("RUN_URL") or ""
    body = pathlib.Path(os.environ.get("REPORT") or "").read_text(encoding="utf-8") if os.environ.get("REPORT") else ""
    if run_url:
        body += f"\n---\n\n_Written by [this run]({run_url}) of 🧭 Standards Drift, which keeps this one issue current and closes it once nothing drifts._\n"

    os.environ["TITLE"] = TITLE
    try:
        found = gh_lines(
            f"repos/{repository}/issues?state=open&per_page=100",
            ".[] | select(.pull_request == null and .title == env.TITLE) | .number",
        )
    except RuntimeError as exc:
        print(f"::error title=Standards drift::Could not search this repository's open issues ({exc}); not writing one, to avoid a duplicate.")
        return 1
    number = found[0] if found else ""

    if drifting:
        if number:
            ok = gh_write("PATCH", f"repos/{repository}/issues/{number}", {"body": body})
            print(f"Updated #{number}." if ok else f"::error title=Standards drift::Could not update #{number}.")
        else:
            ok = gh_write("POST", f"repos/{repository}/issues", {"title": TITLE, "body": body})
            print("Opened the drift issue." if ok else "::error title=Standards drift::Could not open the drift issue.")
        return 0 if ok else 1
    if not number:
        print("Nothing drifts, and no drift issue is open.")
        return 0
    if unchecked:
        # Not every repository could be read, so "nothing drifts" is not
        # known. The issue stays open with the latest report.
        ok = gh_write("PATCH", f"repos/{repository}/issues/{number}", {"body": body})
        print(f"Updated #{number}; left open, since not every repository could be checked." if ok
              else f"::error title=Standards drift::Could not update #{number}.")
        return 0 if ok else 1
    comment = "Nothing drifts any more" + (f": [this run]({run_url}) found every repository on the standard." if run_url else ".")
    ok = gh_write("POST", f"repos/{repository}/issues/{number}/comments", {"body": comment}) and gh_write(
        "PATCH", f"repos/{repository}/issues/{number}", {"state": "closed", "state_reason": "completed"})
    print(f"Closed #{number}." if ok else f"::error title=Standards drift::Could not close #{number}.")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    commands = {"check": check, "issue": issue}
    if len(argv) != 2 or argv[1] not in commands:
        print(f"::error title=Standards drift::Usage: {pathlib.Path(argv[0]).name} check|issue")
        return 2
    return commands[argv[1]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
