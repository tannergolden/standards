# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A template's redraw command never runs where a secret can be read.

The command a template names as `# redraw: COMMAND` runs the repository's
own code. It ran inside the sync job, which names BOT_ACCESS_TOKEN, a token
for every repository its owner has, and a runner holds every secret its job
names: the bare environment the command was given hid the token from its
variables and from nothing else. The workflow now syncs with `--redraw
later`, stages what it wrote, runs the command in a job with a read-only
token and no secret, and applies only the edit it hands on, in a job that
runs nothing from the repository and checks that edit first.
"""

from __future__ import annotations

import base64
import gzip
import json
import os
import shlex
import subprocess
import sys

import pytest

from conftest import ROOT, SYNC_ENV, TEMPLATE_LIST, load_yaml, workflow_step_shell

WORKFLOW = ".github/workflows/template-sync.yml"
ACTION = ".github/actions/template-sync/action.yml"

# A generator of the repository's own: the first line of the guide, drawn
# into a catalog the owner keeps, which no sync ever writes.
DRAW = ("import pathlib\n"
        "first = pathlib.Path('docs/guide.md').read_text(encoding='utf-8').splitlines()[0]\n"
        "pathlib.Path('catalog.txt').write_text(first + '\\n', encoding='utf-8')\n")


def drawing(world, draw: str = DRAW) -> list[str]:
    """A template that names its redraw command, released and generated from. The command."""
    text = (TEMPLATE_LIST.replace("/scripts/tool.py\n", "/scripts/tool.py\n/scripts/draw.py\n")
            .replace("#/LICENSE\n", "#/LICENSE\n#/catalog.txt\n"))
    command = f"{shlex.quote(sys.executable)} scripts/draw.py"
    world.release("v1.0.1", {".github/template-sync": text.replace(
        "# --- Yours:", f"# redraw: {command}\n\n# --- Yours:", 1),
        "scripts/draw.py": draw, "catalog.txt": "# Guide\n"})
    world.generate()
    world.release("v1.1.0", {"docs/guide.md": "# Guide, revised\n"})
    return shlex.split(command)


def outputs(path) -> dict[str, str]:
    """What a step wrote to $GITHUB_OUTPUT, as the next step reads it."""
    found: dict[str, str] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        name, _, value = lines[i].partition("=")
        if "<<" in lines[i] and not _:
            name, delimiter = lines[i].split("<<", 1)
            end = lines.index(delimiter, i + 1)
            found[name] = "\n".join(lines[i + 1:end])
            i = end + 1
            continue
        found[name] = value
        i += 1
    return found


def stage(world) -> str:
    """What the sync job does before the redraw: commit the sync as it stands."""
    world.git(world.repo, "add", "-A")
    world.git(world.repo, "commit", "-q", "-m", "chore(template): stage the sync for its redraw")
    return world.git(world.repo, "rev-parse", "HEAD").strip()


def clone_at(world, sha: str, where):
    world.git(world.root, "clone", "-q", str(world.repo), str(where))
    world.git(where, "checkout", "-q", sha)
    return where


def main(world, monkeypatch, tmp_path, *argv: str, **env: str) -> dict[str, str]:
    out = tmp_path / f"out-{len(list(tmp_path.glob('out-*')))}"
    out.write_text("", encoding="utf-8")
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    assert world.sync.main(list(argv)) == 0
    return outputs(out)


def packed(patch: bytes) -> str:
    return base64.b64encode(gzip.compress(patch)).decode()


class TestTheSyncLeavesTheRedrawForLater:
    def test_the_command_does_not_run_and_the_report_says_it_runs_next(self, sync_world):
        command = drawing(sync_world)
        result = sync_world.run_sync(merge=False, redraw_later=True)
        assert result.redraw_later == command
        assert result.remade == [] and result.redraw_problem == ""
        assert sync_world.text("catalog.txt") == "# Guide\n", "the command ran in the sync job"
        assert "<!-- template-sync:redraw -->" in result.report and "runs next" in result.report

    def test_the_run_says_what_the_next_job_runs(self, sync_world, monkeypatch, tmp_path):
        command = drawing(sync_world)
        said = main(sync_world, monkeypatch, tmp_path, "run", "--repo-dir", str(sync_world.repo),
                    "--template-dir", str(sync_world.template), "--redraw", "later")
        assert json.loads(said["redraw"]) == command
        assert said["changed"] == "true" and said["clean"] == "true"

    def test_by_default_it_still_runs_in_place(self, sync_world, monkeypatch, tmp_path):
        drawing(sync_world)
        said = main(sync_world, monkeypatch, tmp_path, "run", "--repo-dir", str(sync_world.repo),
                    "--template-dir", str(sync_world.template))
        assert said["redraw"] == ""
        assert sync_world.text("catalog.txt") == "# Guide, revised\n"


class TestTheRedrawJobHandsOnItsEdit:
    def test_what_the_command_changed_leaves_as_one_patch(self, sync_world, monkeypatch, tmp_path):
        command = drawing(sync_world)
        sync_world.run_sync(merge=False, redraw_later=True)
        staged = clone_at(sync_world, stage(sync_world), tmp_path / "staged")
        said = main(sync_world, monkeypatch, tmp_path, "redraw", "--repo-dir", str(staged),
                    "--command", json.dumps(command))
        assert said["problem"] == ""
        patch = gzip.decompress(base64.b64decode(said["patch"])).decode()
        assert "+# Guide, revised" in patch and "catalog.txt" in patch

    def test_a_command_that_fails_is_said(self, sync_world, monkeypatch, tmp_path):
        command = drawing(sync_world, "import sys\nprint('The catalog cannot be drawn.')\nsys.exit(3)\n")
        sync_world.run_sync(merge=False, redraw_later=True)
        staged = clone_at(sync_world, stage(sync_world), tmp_path / "staged")
        said = main(sync_world, monkeypatch, tmp_path, "redraw", "--repo-dir", str(staged),
                    "--command", json.dumps(command))
        assert said["problem"].startswith("exited with 3") and said["patch"] == ""

    def test_an_edit_too_large_to_hand_on_is_said_not_sent(self, sync_world, monkeypatch, tmp_path):
        command = drawing(sync_world)
        sync_world.run_sync(merge=False, redraw_later=True)
        staged = clone_at(sync_world, stage(sync_world), tmp_path / "staged")
        monkeypatch.setattr(sync_world.sync.delivery, "REDRAW_HANDOFF", 10)
        said = main(sync_world, monkeypatch, tmp_path, "redraw", "--repo-dir", str(staged),
                    "--command", json.dumps(command))
        assert said["patch"] == "" and "more than one run can hand on" in said["problem"]


class TestTheDeliveryJobChecksBeforeItApplies:
    def deliver(self, world, monkeypatch, tmp_path, staged_sha, command, *, patch="", problem="",
                finished="true", clean="true", report="### 🔄 Template Sync\n\n<!-- template-sync:redraw -->\n"
                "note\n<!-- /template-sync:redraw -->\n\n#### ✅ Updated\n"):
        tree = clone_at(world, staged_sha, tmp_path / "deliver")
        world.git(tree, "reset", "-q", "--soft", "HEAD~1")
        said = main(world, monkeypatch, tmp_path, "redrawn", "--repo-dir", str(tree), "--command",
                    json.dumps(command), "--finished", finished, "--clean", clean,
                    PATCH=patch, PROBLEM=problem, REPORT=report)
        return tree, said

    def staged_with_edit(self, world, monkeypatch, tmp_path):
        command = drawing(world)
        world.run_sync(merge=False, redraw_later=True)
        sha = stage(world)
        handed = main(world, monkeypatch, tmp_path, "redraw", "--repo-dir",
                      str(clone_at(world, sha, tmp_path / "redraw")), "--command", json.dumps(command))
        return command, sha, handed

    def test_the_edit_lands_and_the_note_becomes_the_outcome(self, sync_world, monkeypatch, tmp_path):
        command, sha, handed = self.staged_with_edit(sync_world, monkeypatch, tmp_path)
        tree, said = self.deliver(sync_world, monkeypatch, tmp_path, sha, command, patch=handed["patch"])
        assert (tree / "catalog.txt").read_text(encoding="utf-8") == "# Guide, revised\n"
        assert (tree / "docs/guide.md").read_text(encoding="utf-8") == "# Guide, revised\n", "the sync stands"
        assert "<!-- template-sync:redraw -->" not in said["report"] and "`catalog.txt`" in said["report"]
        assert said["report"].index("`catalog.txt`") < said["report"].index("#### ✅ Updated")
        assert said["clean"] == "true"

    def test_the_result_is_what_one_job_would_have_proposed(self, sync_world, monkeypatch, tmp_path):
        command, sha, handed = self.staged_with_edit(sync_world, monkeypatch, tmp_path)
        tree, _ = self.deliver(sync_world, monkeypatch, tmp_path, sha, command, patch=handed["patch"])
        sync_world.git(sync_world.repo, "reset", "-q", "--hard", "HEAD~1")
        sync_world.run_sync(merge=False)
        for name in ("catalog.txt", "docs/guide.md", ".github/template-sync.lock"):
            assert (tree / name).read_bytes() == (sync_world.repo / name).read_bytes(), name

    def edit(self, world, tmp_path, change) -> tuple[str, bytes]:
        """A patch against the staged sync, made by `change` in a scratch clone."""
        sha = stage(world)
        scratch = clone_at(world, sha, tmp_path / "scratch")
        change(scratch)
        world.git(scratch, "add", "-A")
        return sha, subprocess.run(["git", "diff", "--cached", "--binary", "--no-renames"], cwd=scratch,
                                   capture_output=True, check=True).stdout

    def test_a_symlink_is_refused_whole(self, sync_world, monkeypatch, tmp_path):
        command = drawing(sync_world)
        sync_world.run_sync(merge=False, redraw_later=True)

        def change(tree):
            (tree / "catalog.txt").write_text("# Guide, revised\n", encoding="utf-8")
            os.symlink("/etc/passwd", tree / "linked")
        sha, patch = self.edit(sync_world, tmp_path, change)
        tree, said = self.deliver(sync_world, monkeypatch, tmp_path, sha, command, patch=packed(patch))
        assert not (tree / "linked").exists() and not (tree / "linked").is_symlink()
        assert (tree / "catalog.txt").read_text(encoding="utf-8") == "# Guide\n", "none of it applies"
        assert "does what no generator does" in said["report"] and said["clean"] == "false"

    def test_a_mode_change_is_refused(self, sync_world, monkeypatch, tmp_path):
        command = drawing(sync_world)
        sync_world.run_sync(merge=False, redraw_later=True)
        sha, patch = self.edit(sync_world, tmp_path, lambda tree: (tree / "scripts/draw.py").chmod(0o755))
        tree, said = self.deliver(sync_world, monkeypatch, tmp_path, sha, command, patch=packed(patch))
        assert not os.access(tree / "scripts/draw.py", os.X_OK)
        assert said["clean"] == "false"

    @pytest.mark.parametrize("folder, name", [(".github/workflows", "new.yml"), (".github/actions/tool", "action.yml")])
    def test_an_edit_to_a_workflow_or_an_action_is_refused_whole(self, sync_world, monkeypatch, tmp_path, folder,
                                                                 name):
        """The pull request would run the edited workflow with the repository's secrets before review."""
        command = drawing(sync_world)
        sync_world.run_sync(merge=False, redraw_later=True)

        def change(tree):
            (tree / "catalog.txt").write_text("# Guide, revised\n", encoding="utf-8")
            (tree / folder).mkdir(parents=True, exist_ok=True)
            (tree / folder / name).write_text("name: new\n", encoding="utf-8")
        sha, patch = self.edit(sync_world, tmp_path, change)
        tree, said = self.deliver(sync_world, monkeypatch, tmp_path, sha, command, patch=packed(patch))
        assert not (tree / folder / name).exists()
        assert (tree / "catalog.txt").read_text(encoding="utf-8") == "# Guide\n", "none of it applies"
        assert "a workflow or an action" in said["report"] and said["clean"] == "false"

    def test_an_index_under_github_lands_but_waits_for_its_owner(self, sync_world, monkeypatch, tmp_path):
        command = drawing(sync_world)
        sync_world.run_sync(merge=False, redraw_later=True)

        def change(tree):
            (tree / ".github/workflows").mkdir(parents=True, exist_ok=True)
            (tree / ".github/workflows/README.md").write_text("# Workflows\n", encoding="utf-8")
        sha, patch = self.edit(sync_world, tmp_path, change)
        tree, said = self.deliver(sync_world, monkeypatch, tmp_path, sha, command, patch=packed(patch))
        assert (tree / ".github/workflows/README.md").exists()
        assert "`.github/workflows/README.md`" in said["report"] and "never merges itself" in said["report"]
        assert said["clean"] == "false"

    def test_a_redraw_job_that_failed_is_said_and_the_sync_still_proposed(self, sync_world, monkeypatch,
                                                                           tmp_path):
        command, sha, handed = self.staged_with_edit(sync_world, monkeypatch, tmp_path)
        tree, said = self.deliver(sync_world, monkeypatch, tmp_path, sha, command, patch=handed["patch"],
                                  finished="false")
        assert (tree / "catalog.txt").read_text(encoding="utf-8") == "# Guide\n", "a failed job hands on nothing"
        assert (tree / "docs/guide.md").read_text(encoding="utf-8") == "# Guide, revised\n"
        assert "did not finish" in said["report"] and said["clean"] == "false"

    def test_a_problem_that_is_not_plain_prose_is_fenced(self, sync_world, monkeypatch, tmp_path):
        command, sha, _ = self.staged_with_edit(sync_world, monkeypatch, tmp_path)
        _, said = self.deliver(sync_world, monkeypatch, tmp_path, sha, command,
                               problem="exited with 1 @janedoe [click](https://example.com)")
        warning = next(line for line in said["report"].splitlines() if line.startswith("> `"))
        assert "@janedoe" not in warning and "did not finish cleanly" in warning
        assert "@janedoe" in said["report"].split("<details>", 1)[1]

    def test_a_sync_that_left_files_waiting_stays_unclean(self, sync_world, monkeypatch, tmp_path):
        command, sha, handed = self.staged_with_edit(sync_world, monkeypatch, tmp_path)
        _, said = self.deliver(sync_world, monkeypatch, tmp_path, sha, command, patch=handed["patch"],
                               clean="false")
        assert said["clean"] == "false"


class TestTheJobsKeepTheSecretFromTheCommand:
    def jobs(self):
        return load_yaml(WORKFLOW)["jobs"]

    def test_the_sync_job_never_runs_the_command(self):
        sync = next(s for s in self.jobs()["sync"]["steps"] if s.get("id") == "sync")
        assert sync["with"]["redraw"] == "later"

    def test_the_redraw_job_holds_no_secret_and_only_reads(self):
        job = self.jobs()["redraw"]
        assert job["permissions"] == {"contents": "read"}
        assert "secrets." not in json.dumps(job)
        assert job["needs"] == "sync"
        checkout = next(s for s in job["steps"] if s.get("uses", "").startswith("actions/checkout"))
        assert checkout["with"]["ref"] == "${{ needs.sync.outputs.staged }}"
        assert checkout["with"]["persist-credentials"] is False

    def test_the_delivery_job_runs_nothing_from_the_repository(self):
        job = self.jobs()["deliver"]
        assert job["needs"] == ["sync", "redraw"]
        scripts = [s.get("run", "") for s in job["steps"]]
        assert all("python" not in run and "make" not in run.split() for run in scripts), scripts
        modes = [s["with"]["mode"] for s in job["steps"]
                 if s.get("uses", "").startswith("tannergolden/standards/.github/actions/template-sync")]
        assert modes == ["redrawn"]

    def test_only_a_sync_with_a_redraw_takes_the_long_road(self):
        jobs = self.jobs()
        steps = {s.get("id") or s.get("name"): s for s in jobs["sync"]["steps"]}
        assert steps["stage"]["if"] == "${{ steps.sync.outputs.redraw != '' }}"
        assert "steps.sync.outputs.redraw == ''" in steps["🚀 Propose The Sync As A Pull Request"]["if"]
        assert jobs["redraw"]["if"] == "${{ needs.sync.outputs.redraw != '' }}"
        assert "needs.sync.outputs.redraw != ''" in jobs["deliver"]["if"]
        assert "!cancelled()" in jobs["deliver"]["if"], "a redraw job that failed still delivers the sync"

    def test_the_delivery_holds_auto_merge_unless_the_whole_of_it_is_clean(self):
        steps = self.jobs()["deliver"]["steps"]
        hold = next(i for i, s in enumerate(steps) if "Hold Any Earlier Auto-Merge" in s.get("name", ""))
        push = next(i for i, s in enumerate(steps) if s.get("uses", "").startswith(
            "tannergolden/standards/.github/actions/open-pr"))
        assert hold < push
        assert steps[hold]["if"].replace(" ", "") == "${{!(inputs.automerge&&steps.redrawn.outputs.clean=='true')}}"
        assert steps[push]["with"]["automerge"].replace(" ", "") == (
            "${{inputs.automerge&&steps.redrawn.outputs.clean=='true'}}")


class TestTheActionCarriesItThrough:
    def act(self, run_shell, cwd, **env):
        base = {"GITHUB_ACTION_PATH": str(ROOT / ".github/actions/template-sync"), "TEMPLATE_DIR": "",
                "TEMPLATE": "", "REF": "v1", "WORKFLOW_FILES": "true", "OWNER_NAME": "", "REPOSITORY": "a/b",
                "VERSION": "", "MAP": "", "REDRAW": "now", "COMMAND": "", "PATCH": "", "PROBLEM": "",
                "FINISHED": "true", "CLEAN": "true", "REPORT": "", **SYNC_ENV}
        return run_shell(workflow_step_shell(ACTION, None, "sync"), cwd=cwd, env={**base, **env})

    def test_redraw_then_redrawn(self, run_shell, sync_world, tmp_path):
        command = drawing(sync_world)
        made = self.act(run_shell, sync_world.repo, MODE="run", TEMPLATE_DIR=str(sync_world.template),
                        REDRAW="later")
        assert made.returncode == 0, made.output
        assert json.loads(made.outputs["redraw"]) == command
        sha = stage(sync_world)
        handed = self.act(run_shell, clone_at(sync_world, sha, tmp_path / "redraw"), MODE="redraw",
                          COMMAND=made.outputs["redraw"])
        assert handed.returncode == 0, handed.output
        tree = clone_at(sync_world, sha, tmp_path / "deliver")
        sync_world.git(tree, "reset", "-q", "--soft", "HEAD~1")
        done = self.act(run_shell, tree, MODE="redrawn", COMMAND=made.outputs["redraw"],
                        PATCH=handed.outputs["patch"], PROBLEM=handed.outputs.get("problem", ""),
                        REPORT="<!-- template-sync:redraw -->\nnote\n<!-- /template-sync:redraw -->\n")
        assert done.returncode == 0, done.output
        assert (tree / "catalog.txt").read_text(encoding="utf-8") == "# Guide, revised\n"
        assert done.outputs["clean"] == "true"
