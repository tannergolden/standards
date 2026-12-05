# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Every token a converted workflow acts with comes from its job's token step.

Five published workflows read `BOT_ACCESS_TOKEN` or `ADMIN_TOKEN`, personal
access tokens, straight from `secrets`, step by step. Each job that needs one
now starts, after the harden step, with the `app-token` action, which mints a
GitHub App token when the caller configured the App and hands on the personal
token when not; every later step reads that step's output. A step left
reading the secret itself would quietly keep acting as a person with the App
configured, and a check of "is the token set" left on the secret would hold
back workflow files the App could have pushed.

These read the workflows that ship: no personal token anywhere but as the
token step's fallback, every token read traced to a token step earlier in the
same job, the App passed in from the inputs and secrets each workflow
declares, and the stub in each header passing both by name.
"""

from __future__ import annotations

import json
import re

import pytest
from conftest import ROOT, load_yaml, workflow_on

ACTION = "tannergolden/standards/.github/actions/app-token@v1"
PATS = ("BOT_ACCESS_TOKEN", "ADMIN_TOKEN")

# Each converted workflow, its personal token, and the token steps of each
# job that acts with one, in order.
CONVERTED = {
    ".github/workflows/apply-standards.yml": ("ADMIN_TOKEN", {"settings": ["token"], "rulesets": ["token"]}),
    ".github/workflows/auto-format.yml": ("BOT_ACCESS_TOKEN", {"deliver": ["token"]}),
    ".github/workflows/auto-index.yml": ("BOT_ACCESS_TOKEN", {"index": ["token"]}),
    ".github/workflows/dependabot-automerge.yml": ("BOT_ACCESS_TOKEN", {"dependabot": ["token"]}),
    ".github/workflows/template-sync.yml": ("BOT_ACCESS_TOKEN", {"sync": ["token", "template-token"],
                                                                 "deliver": ["token"]}),
}

PAIRS = [(rel, job) for rel, (_, jobs) in CONVERTED.items() for job in jobs]


def strings(node, path=()):
    """Every string in a step or job, with the keys that lead to it."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield from strings(value, (*path, key))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from strings(value, (*path, i))
    elif isinstance(node, str):
        yield path, node


def is_token_step(step: dict) -> bool:
    return step.get("uses", "").startswith("tannergolden/standards/.github/actions/app-token@")


def header(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8").split("\n---\n", 1)[0]


class TestEveryWorkflowThatTakesAPersonalTokenIsConverted:
    def test_the_list_is_every_published_workflow_that_declares_one(self):
        declaring = set()
        for path in sorted((ROOT / ".github/workflows").glob("*.yml")):
            call = workflow_on(load_yaml(f".github/workflows/{path.name}")).get("workflow_call") or {}
            if set(call.get("secrets") or {}) & set(PATS):
                declaring.add(f".github/workflows/{path.name}")
        assert declaring == set(CONVERTED)


@pytest.mark.parametrize("rel", sorted(CONVERTED))
class TestThePersonalTokenIsOnlyAFallback:
    def test_no_step_reads_it_but_the_token_step(self, rel):
        pat, _ = CONVERTED[rel]
        found = []
        for job_id, job in load_yaml(rel)["jobs"].items():
            for step in job.get("steps", []):
                for path, text in strings(step):
                    for name in re.findall(r"secrets\.(\w+)", text):
                        if name in PATS:
                            found.append((job_id, step.get("id") or step.get("name"), path, text))
        allowed = [f for f in found if f[2] == ("with", "token") and f[3] == f"${{{{ secrets.{pat} }}}}"]
        assert found == allowed, f"{rel} reads a personal token outside a token step's fallback: {found}"
        token_steps = [(job_id, step) for job_id, job in load_yaml(rel)["jobs"].items()
                       for step in job.get("steps", []) if is_token_step(step)]
        assert len(allowed) == len(token_steps)

    def test_no_job_reads_it_outside_its_steps(self, rel):
        for job_id, job in load_yaml(rel)["jobs"].items():
            rest = {key: value for key, value in job.items() if key != "steps"}
            for _, text in strings(rest):
                assert not any(f"secrets.{pat}" in text for pat in PATS), (rel, job_id, text)


@pytest.mark.parametrize(("rel", "job_id"), PAIRS)
class TestEveryTokenComesFromTheJobsTokenStep:
    def steps(self, rel, job_id):
        return load_yaml(rel)["jobs"][job_id]["steps"]

    def test_the_token_steps_follow_the_harden_step(self, rel, job_id):
        steps = self.steps(rel, job_id)
        wanted = CONVERTED[rel][1][job_id]
        assert steps[0]["name"] == "🛡️ Harden Runner"
        assert [s.get("id") for s in steps[1:1 + len(wanted)]] == wanted
        assert all(is_token_step(s) for s in steps[1:1 + len(wanted)])
        assert sum(is_token_step(s) for s in steps) == len(wanted)

    def test_each_is_given_the_app_and_the_personal_token(self, rel, job_id):
        pat, _ = CONVERTED[rel]
        for step in self.steps(rel, job_id):
            if is_token_step(step):
                assert step["uses"] == ACTION
                assert step["with"]["app-id"] == "${{ inputs.app-id }}"
                assert step["with"]["private-key"] == "${{ secrets.BOT_APP_PRIVATE_KEY }}"
                assert step["with"]["token"] == f"${{{{ secrets.{pat} }}}}"

    def test_every_token_read_names_a_token_step_before_it(self, rel, job_id):
        steps = self.steps(rel, job_id)
        seen: set[str] = set()
        reads = 0
        for step in steps:
            for _, text in strings({k: v for k, v in step.items() if k != "uses"}):
                for source in re.findall(r"steps\.([\w-]+)\.outputs\.token\b", text):
                    reads += 1
                    assert source in seen, f"{rel}:{job_id}: {step.get('name')} reads steps.{source}, no token step before it"
            if is_token_step(step):
                seen.add(step["id"])
        assert reads, f"{rel}:{job_id}: mints a token nothing reads"

    def test_a_check_of_whether_a_token_is_set_asks_the_token_step(self, rel, job_id):
        for step in self.steps(rel, job_id):
            for _, text in strings(step.get("env") or {}):
                if "!= ''" in text:
                    assert re.fullmatch(r"\$\{\{ steps\.token\.outputs\.token != '' \}\}", text), (rel, job_id, text)

    def test_no_token_leaves_the_job(self, rel, job_id):
        job = load_yaml(rel)["jobs"][job_id]
        assert "outputs.token" not in json.dumps(job.get("outputs") or {})


@pytest.mark.parametrize("rel", sorted(CONVERTED))
class TestTheAppIsDeclaredAndPassed:
    def test_the_workflow_declares_the_app_id_input(self, rel):
        call = workflow_on(load_yaml(rel))["workflow_call"]
        spec = call["inputs"]["app-id"]
        assert spec["type"] == "string" and spec["required"] is False and spec["default"] == ""

    def test_the_workflow_declares_the_key_as_an_optional_secret(self, rel):
        call = workflow_on(load_yaml(rel))["workflow_call"]
        assert call["secrets"]["BOT_APP_PRIVATE_KEY"]["required"] is False
        assert call["secrets"][CONVERTED[rel][0]]["required"] is False

    def test_the_stub_passes_both_by_name(self, rel):
        text = header(rel)
        assert re.search(r"^#\s+app-id: \$\{\{ vars\.BOT_APP_ID \}\}$", text, re.M), rel
        assert re.search(r"^#\s+BOT_APP_PRIVATE_KEY: \$\{\{ secrets\.BOT_APP_PRIVATE_KEY \}\}$", text, re.M), rel
        assert "secrets: inherit" not in text

    def test_a_job_with_no_token_step_holds_no_key(self, rel):
        for job_id, job in load_yaml(rel)["jobs"].items():
            if job_id not in CONVERTED[rel][1]:
                assert "BOT_APP_PRIVATE_KEY" not in json.dumps(job), (rel, job_id)


class TestTheTemplateIsReadWithAReadOnlyToken:
    def test_the_second_token_reaches_the_owners_repositories_and_only_reads(self):
        steps = load_yaml(".github/workflows/template-sync.yml")["jobs"]["sync"]["steps"]
        step = next(s for s in steps if s.get("id") == "template-token")
        assert step["with"]["repositories"] == "*"
        assert step["with"]["permissions"] == "contents:read metadata:read"

    def test_it_is_what_finds_and_fetches_the_template_and_nothing_else(self):
        steps = load_yaml(".github/workflows/template-sync.yml")["jobs"]["sync"]["steps"]
        readers = {s.get("id") or s.get("name") for s in steps
                   if "steps.template-token.outputs.token" in json.dumps(s)}
        assert readers == {"derive", "resolve", "📥 Fetch The Template"}
