# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The root editor and markdownlint configs match the golden path template's.

Both files have to sit at a repository's root, so these standards and
tannergolden/path each keep one, and nothing carried a change from one to the
other. The editor configs had drifted into two versions. `check-config-parity.py`
compares each pair byte for byte; these cases point it at a local stand-in for
the template, never the network.
"""

from __future__ import annotations

import pytest
from conftest import ROOT, load_script

parity = load_script(".github/scripts/check-config-parity.py")


@pytest.fixture
def template(tmp_path, monkeypatch):
    """A stand-in for the template's checkout, holding this repository's copies."""
    for rel in parity.FILES:
        (tmp_path / rel).write_bytes((ROOT / rel).read_bytes())
    monkeypatch.setenv("CONFIG_PARITY_PATH_DIR", str(tmp_path))
    return tmp_path


def test_both_root_configs_are_compared():
    assert parity.FILES == (".editorconfig", ".markdownlint.json")
    assert parity.TEMPLATE == "https://raw.githubusercontent.com/tannergolden/path/HEAD/"


def test_matching_copies_pass(template, capsys):
    assert parity.main() == 0
    assert "match tannergolden/path's" in capsys.readouterr().out


def test_a_drifted_copy_is_named(template, capsys):
    (template / ".editorconfig").write_text("root = true\n", encoding="utf-8")
    assert parity.main() == 1
    out = capsys.readouterr().out
    assert ".editorconfig differs" in out
    assert ".markdownlint.json differs" not in out


def test_an_unreadable_copy_fails_closed(template, capsys):
    (template / ".markdownlint.json").unlink()
    assert parity.main() == 1
    assert "could not be read" in capsys.readouterr().out


def test_lint_docs_runs_it():
    makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
    lint_docs = makefile.split("\nlint-docs:", 1)[1].split("\n\n", 1)[0]
    assert "check-config-parity.py" in lint_docs
