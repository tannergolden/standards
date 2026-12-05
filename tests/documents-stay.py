# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""Cut Release must refuse to drop a document the last release published.

Every repository links to these standards at `blob/v1/...`. Moving `v1` to a
commit where a linked document was renamed or deleted breaks each of those
links at once, and the link checker skips `blob` links, so nothing else
would notice. `check-documents-stay.py` compares the Markdown files of the
last release of the same major with the commit being released.

Each case builds a throwaway repository holding the real script, tags a
release, changes the tree and runs the script as Cut Release does.
"""

from __future__ import annotations

import shutil
import subprocess
import sys

import pytest
from conftest import ROOT, load_yaml

SCRIPT = ".github/scripts/check-documents-stay.py"


@pytest.fixture
def repo(git_repo):
    (git_repo / ".github/scripts").mkdir(parents=True)
    shutil.copy(ROOT / SCRIPT, git_repo / SCRIPT)
    (git_repo / "docs").mkdir()
    (git_repo / "docs/Guide.md").write_text("# Guide\n", encoding="utf-8")
    (git_repo / "docs/Other.md").write_text("# Other\n", encoding="utf-8")
    commit(git_repo, "v1.0.0")
    return git_repo


def commit(cwd, tag=None):
    subprocess.run(["git", "add", "-A"], cwd=cwd, check=True)
    subprocess.run(
        ["git", "commit", "-q", "--allow-empty", "-m", "docs(test): 📝 change", "--no-gpg-sign"],
        cwd=cwd,
        check=True,
    )
    if tag:
        subprocess.run(["git", "tag", tag], cwd=cwd, check=True)


def run(cwd, version):
    return subprocess.run(
        [sys.executable, SCRIPT, version], cwd=cwd, capture_output=True, text=True, check=False
    )


def test_a_release_that_keeps_every_document_passes(repo):
    (repo / "docs/Guide.md").write_text("# Guide, edited\n", encoding="utf-8")
    (repo / "docs/New.md").write_text("# New\n", encoding="utf-8")
    commit(repo)
    result = run(repo, "v1.1.0")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "still here" in result.stdout


def test_a_moved_document_is_refused_by_name(repo):
    subprocess.run(["git", "mv", "docs/Guide.md", "docs/Renamed.md"], cwd=repo, check=True)
    commit(repo)
    result = run(repo, "v1.1.0")
    assert result.returncode == 1
    assert "docs/Guide.md was in v1.0.0 and is gone" in result.stdout
    assert "docs/Other.md" not in result.stdout


def test_a_forwarding_page_at_the_old_path_passes(repo):
    subprocess.run(["git", "mv", "docs/Guide.md", "docs/Renamed.md"], cwd=repo, check=True)
    (repo / "docs/Guide.md").write_text("Moved to [Renamed](Renamed.md).\n", encoding="utf-8")
    commit(repo)
    assert run(repo, "v1.1.0").returncode == 0


def test_it_compares_with_the_newest_release_of_the_same_major(repo):
    (repo / "docs/Later.md").write_text("# Later\n", encoding="utf-8")
    commit(repo, "v1.2.0")
    (repo / "docs/Later.md").unlink()
    commit(repo)
    result = run(repo, "v1.3.0")
    assert result.returncode == 1
    assert "docs/Later.md was in v1.2.0" in result.stdout


def test_a_new_major_may_drop_documents(repo):
    (repo / "docs/Guide.md").unlink()
    commit(repo)
    result = run(repo, "v2.0.0")
    assert result.returncode == 0, result.stdout
    assert "No earlier release" in result.stdout


def test_anything_but_a_version_is_refused(repo):
    for args in ("1.1.0", "v1.1"):
        assert run(repo, args).returncode == 2


def test_cut_release_runs_it_here_and_only_here():
    steps = load_yaml(".github/workflows/release.yml")["jobs"]["release"]["steps"]
    step = next(s for s in steps if s.get("name") == "📄 Verify Published Documents Stay")
    assert step["if"] == "${{ github.repository == 'tannergolden/standards' }}"
    assert SCRIPT in step["run"]
    assert step["env"]["VERSION"] == "${{ inputs.version }}"
