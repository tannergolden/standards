# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The generated documents must be checked by something that runs.

Three documents claimed CI enforcement that did not exist.
`update-doc-indexes.py` says an index "can never disagree with the tree";
`docs/references/Repository-Labels.md` said "CI fails if it drifts";
`check-type-parity.py` names the three files it keeps in step. No job
anywhere invoked any of them, and the drift they promised to catch had
already shipped: `--check` on the doc indexes exited 1 on a clean checkout.

These tests require the gate to exist and to be reachable, and re-run the
generators so a stale committed file fails here rather than in a consumer's
copy of the standards.

THE GATE IS `make check`, and Cut Release is what runs it. A workflow that
ran on this repository alone once did, on every push; it went when the
workflows directory became the published set and nothing else. So the gate
is a `make` target a contributor runs before a push, and the release job
that proves these standards runs the same target before anything is tagged
(`release-callable.py` holds that half).
"""

from __future__ import annotations

import pytest
from conftest import ROOT, load_yaml

RELEASE = ".github/workflows/release.yml"

GENERATORS = [
    ".github/scripts/update-doc-indexes.py",
    ".github/scripts/update-label-docs.py",
    ".github/scripts/check-type-parity.py",
]


def makefile() -> str:
    return (ROOT / "Makefile").read_text(encoding="utf-8")


def prerequisites(target: str) -> list[str]:
    """What a Makefile target runs first, read from its rule line."""
    rule = next(line for line in makefile().splitlines() if line.startswith(f"{target}:"))
    return rule.split(":", 1)[1].split("##", 1)[0].split()


def recipe(target: str) -> str:
    """The commands of a Makefile target."""
    return makefile().split(f"\n{target}:", 1)[1].split("\n\n", 1)[0]


class TestTheGateExists:
    def test_the_gate_runs_the_generators(self):
        assert "lint-docs" in prerequisites("check"), (
            "`make check` does not run the generators, so every 'fails if it drifts' claim is false"
        )

    def test_a_release_runs_the_gate(self):
        steps = load_yaml(RELEASE)["jobs"]["standards"]["steps"]
        assert any(str(step.get("run", "")).split()[:2] == ["make", "check"] for step in steps), (
            "no release runs `make check`, so nothing but a contributor's memory runs the generators"
        )

    def test_the_gate_target_covers_every_generator(self):
        target = recipe("lint-docs")
        for generator in GENERATORS:
            assert generator in target, f"`make lint-docs` does not run {generator}"


class TestNothingHasDrifted:
    @pytest.mark.parametrize("generator", GENERATORS)
    def test_the_generator_reports_no_drift(self, run_shell, generator):
        flag = "" if generator.endswith("check-type-parity.py") else " --check"
        result = run_shell(f"python3 {ROOT / generator}{flag}", cwd=ROOT)
        assert result.returncode == 0, result


class TestTheFormatterIsGatedToo:
    """A rule enforced everywhere except at its origin drifts back."""

    def test_the_gate_runs_the_formatter(self):
        assert "lint-format" in prerequisites("check"), (
            "nothing checks formatting here, so the config this repository publishes "
            "can drift out of compliance in the tree that defines it"
        )
        assert "prettier" in recipe("lint-format")

    def test_it_checks_rather_than_writes(self):
        target = recipe("lint-format")
        assert "--check" in target
        assert "--write" not in target, (
            "the gate reformats the tree; rewriting from CI is auto-format.yml's job"
        )

    def test_the_version_is_pinned(self):
        """An unpinned formatter reddens untouched code: it comes pinned from the toolchain."""
        steps = load_yaml(RELEASE)["jobs"]["standards"]["steps"]
        uses = [str(step.get("uses", "")) for step in steps]
        toolchain = next(i for i, u in enumerate(uses) if u.startswith("tannergolden/environment/.github/actions/toolchain@"))
        gate = next(i for i, step in enumerate(steps) if str(step.get("run", "")).split()[:2] == ["make", "check"])
        assert toolchain < gate, "the gate runs before the toolchain installs the pinned Prettier"
        assert "npx" not in makefile(), "npx fetches whatever version it is asked for, outside the pins"

    def test_the_make_target_passes_the_published_config(self):
        target = recipe("lint-format")
        for flag in ("--config config/prettierrc.json", "--ignore-path config/prettierignore"):
            assert flag in target, f"`make lint-format` does not pass {flag}"
