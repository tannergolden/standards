# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Every forwarder at an old address offers exactly what the action it forwards to does.

The composite actions moved from actions/ to .github/actions/, and each old
address keeps a forwarder so a caller pinned to v1 still works: it declares
the same inputs and outputs, passes every input on, and hands every output
back. Nothing held a forwarder to that once the action behind it grew. An
input added to an action and not its forwarder fails a caller of the old
address with "Unexpected input" the day it sets it, and one the forwarder
takes but never passes on is silently dropped; an output it does not hand
back reads as empty.

Two checks covered single inputs, `install-env` and `frontmatter`'s modes.
This one covers every forwarder, every input and every output, so the next
input an action gains cannot leave its old address behind.
"""

from __future__ import annotations

import pytest
from conftest import ROOT, load_yaml

FORWARDERS = sorted(p.parent.name for p in (ROOT / "actions").glob("*/action.yml"))


def forwarder(name: str) -> dict:
    return load_yaml(f"actions/{name}/action.yml")


def target(name: str) -> dict:
    return load_yaml(f".github/actions/{name}/action.yml")


def test_every_old_address_is_a_forwarder_to_a_real_action():
    assert FORWARDERS, "no forwarders left: this test can go at the next major"
    for name in FORWARDERS:
        assert (ROOT / f".github/actions/{name}/action.yml").is_file(), f"actions/{name} forwards to nothing"


@pytest.mark.parametrize("name", FORWARDERS)
class TestEachForwarder:
    def test_it_calls_the_action_at_the_new_address_on_the_major(self, name):
        steps = forwarder(name)["runs"]["steps"]
        assert len(steps) == 1, "a forwarder does one thing: call the action it stands in for"
        assert steps[0]["uses"] == f"tannergolden/standards/.github/actions/{name}@v1"

    def test_it_takes_the_same_inputs(self, name):
        mine, theirs = forwarder(name).get("inputs") or {}, target(name).get("inputs") or {}
        assert sorted(mine) == sorted(theirs)
        for key, spec in theirs.items():
            assert bool(mine[key].get("required", False)) == bool(spec.get("required", False)), key
            assert str(mine[key].get("default", "")) == str(spec.get("default", "")), key

    def test_it_passes_every_input_on(self, name):
        passed = forwarder(name)["runs"]["steps"][0].get("with") or {}
        inputs = forwarder(name).get("inputs") or {}
        assert sorted(passed) == sorted(inputs)
        for key in inputs:
            assert passed[key].replace(" ", "") == f"${{{{inputs.{key}}}}}", key

    def test_it_hands_every_output_back(self, name):
        mine, theirs = forwarder(name).get("outputs") or {}, target(name).get("outputs") or {}
        assert sorted(mine) == sorted(theirs)
        step = forwarder(name)["runs"]["steps"][0].get("id")
        for key, spec in mine.items():
            assert spec["value"].replace(" ", "") == f"${{{{steps.{step}.outputs.{key}}}}}", key
