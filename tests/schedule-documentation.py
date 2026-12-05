# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The schedule page states two rules, and the repository must keep both.

It opens by saying every workflow here is reusable: it declares
`on: workflow_call`, so it carries no cron of its own and cannot fire on
its own. Three files in the directory once broke that sentence. One
declared `push`, `pull_request`, `schedule` and `workflow_dispatch`, and
its cron was missing from the page that bills itself as "Every cron, in one
table". They are gone, the directory holds the published set alone, and the
sentence is held here for every file rather than qualified for some.

Then "The On-The-Hour Rule": every recurring cron fires at minute `00` and
each takes a distinct off-peak hour. The example shipped in
`prune-runs.yml`'s header was `30 6 * * 1`, which broke both halves at
once - minute 30, and hour 6 already taken by `prune.yml`. A consumer
copying it lands a schedule violating the rule they were just told to
follow, and stacks it into the collision the staggering paragraph exists to
prevent.
"""

from __future__ import annotations

import re

from conftest import ROOT, load_yaml, workflow_on

PAGE = ROOT / "docs/distribution/automation/Automation-Schedules.md"
WORKFLOWS = ROOT / ".github/workflows"


def stub_crons() -> dict[str, str]:
    """The example cron in each published workflow's header stub."""
    found = {}
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for match in re.finditer(r"^#.*cron:\s*'([^']+)'", path.read_text(encoding="utf-8"), re.M):
            found[path.name] = match.group(1)
    return found


def triggers(name: str) -> set[str]:
    """The events a workflow file declares under `on:`."""
    on = workflow_on(load_yaml(f".github/workflows/{name}"))
    return {on} if isinstance(on, str) else set(on)


def workflow_files() -> list[str]:
    return sorted(p.name for p in WORKFLOWS.glob("*.y*ml"))


class TestNothingHereFiresOnItsOwn:
    def test_there_are_workflows_to_check(self):
        assert workflow_files(), "no workflow found, so every check below would pass having read nothing"

    def test_every_workflow_is_callable(self):
        local = [name for name in workflow_files() if "workflow_call" not in triggers(name)]
        assert not local, f"the page says every workflow here is reusable, and these are not: {local}"

    def test_none_carries_a_schedule_or_an_event(self):
        """`workflow_dispatch` is a button somebody presses. Anything else
        beside `workflow_call` runs unasked, in this repository."""
        offenders = {
            name: sorted(triggers(name) - {"workflow_call", "workflow_dispatch"})
            for name in workflow_files()
            if triggers(name) - {"workflow_call", "workflow_dispatch"}
        }
        assert not offenders, f"these fire on their own, in the repository that only publishes them: {offenders}"

    def test_the_only_button_is_cut_release(self):
        dispatched = [name for name in workflow_files() if "workflow_dispatch" in triggers(name)]
        assert dispatched == ["release.yml"], dispatched

    def test_the_page_makes_the_claim_without_exceptions(self):
        text = PAGE.read_text(encoding="utf-8")
        assert re.search(r"Every workflow here is \*\*reusable\*\*", text), (
            "the page no longer says every workflow here is reusable"
        )
        for gone in ("self-checks", "self-dependabot"):
            assert gone not in text, f"the page still describes {gone}.yml, which this repository no longer has"


class TestTheOnTheHourRuleHolds:
    def test_every_example_cron_fires_on_the_hour(self):
        offenders = {
            name: cron for name, cron in stub_crons().items() if not cron.startswith("0 ")
        }
        assert not offenders, (
            f"the page requires minute 00 and these shipped examples do not: {offenders}"
        )

    def test_no_two_example_crons_share_an_hour(self):
        by_hour: dict[str, list[str]] = {}
        for name, cron in stub_crons().items():
            by_hour.setdefault(cron.split()[1], []).append(name)
        clashes = {hour: names for hour, names in by_hour.items() if len(names) > 1}
        assert not clashes, (
            f"the page requires a distinct off-peak hour each and these collide: {clashes}"
        )
