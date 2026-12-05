# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""The initial commit describes the template a repository came from, read from its tree.

The golden path ships its seeds in docs/templates/ beside its Template Sync
list, .github/template-sync, so that is what names it. It ships no folder for
code, so src/ names nothing. Any other tree is described in general, whatever
it holds.
"""

from __future__ import annotations

from conftest import load_script

init = load_script(".github/scripts/init-template.py")

GOLDEN = "This is the golden path."
GENERAL = "golden-path template"
LIST = ".github/template-sync"


def tree(root, *paths):
    """Make each path: a file where it is the sync list, a folder otherwise."""
    for path in paths:
        if path == LIST:
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text("/docs/templates/ADR.md\n", encoding="utf-8")
        else:
            (root / path).mkdir(parents=True)
    return root


class TestTheShapeIsReadFromTheTree:
    def test_the_golden_path_ships_its_seeds_beside_its_sync_list(self, tmp_path):
        shape = init.shape_of(tree(tmp_path, "docs/templates", "assets", LIST))
        assert shape.startswith(GOLDEN)
        assert "makes\nonly the folders it uses" in shape

    def test_a_golden_path_that_still_ships_src_reads_the_same(self, tmp_path):
        # A copy of the template from before it dropped src/ still has its
        # seeds and its list, and they still name it.
        assert init.shape_of(tree(tmp_path, "docs/templates", "src", LIST)).startswith(GOLDEN)

    def test_seeds_with_no_sync_list_are_described_in_general(self, tmp_path):
        shape = init.shape_of(tree(tmp_path, "docs/templates", "src", "assets"))
        assert GENERAL in shape and GOLDEN not in shape

    def test_a_sync_list_with_no_seeds_is_described_in_general(self, tmp_path):
        shape = init.shape_of(tree(tmp_path, ".github/docs/templates", LIST))
        assert GENERAL in shape and GOLDEN not in shape

    def test_a_tree_with_no_seeds_is_described_in_general(self, tmp_path):
        shape = init.shape_of(tree(tmp_path, "src"))
        assert GENERAL in shape and GOLDEN not in shape
