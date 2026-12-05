# SPDX-FileCopyrightText: 2026 Tanner Golden
# SPDX-License-Identifier: MIT
"""A file name is data: it never becomes a workflow command, and never breaks out of its code span.

The sync printed paths straight into `::warning file=...::` lines and into
the report's backtick spans. A path with a line break in it started a
workflow command of its own on the next line, and a backtick in it closed
its code span, so whatever followed rendered as Markdown in the pull
request. A path holding a control character is now unsafe and never
written; every workflow command is escaped as GitHub reads one, and every
path in the report is quoted by one helper.
"""

from __future__ import annotations

from conftest import load_script

sync = load_script(".github/scripts/template-sync.py")


class TestAWorkflowCommandCannotBeInjected:
    def test_a_line_break_in_a_file_name_stays_on_one_line(self):
        line = sync.workflow_command("warning", "conflict", file="a\n::error title=X::injected", title="T")
        assert "\n" not in line and "::error" not in line.split("::", 2)[1], line

    def test_the_message_is_escaped_too(self):
        assert sync.workflow_command("notice", "50%\r\ndone") == "::notice::50%25%0D%0Adone"

    def test_a_property_keeps_its_commas_and_colons_as_data(self):
        assert sync.workflow_command("warning", "m", title="a,b:c") == "::warning title=a%2Cb%3Ac::m"


class TestAPathStaysInsideItsCodeSpan:
    def test_a_backtick_widens_the_fence(self):
        assert sync.code("a`b <img src=x>") == "``a`b <img src=x>``"

    def test_a_leading_backtick_is_padded(self):
        assert sync.code("`x") == "`` `x ``"

    def test_a_control_character_is_shown_not_kept(self):
        assert sync.code("a\nb") == "`a?b`"


def test_a_path_with_a_control_character_is_unsafe():
    assert sync.unsafe("docs/a\nb.md")
    assert sync.unsafe("docs/a\tb.md")
    assert sync.unsafe("docs/a b.md") is None
