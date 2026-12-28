"""The gap table lists each tactic that names no principle, and only those."""

from pathlib import Path

import pytest

from kbcheck.gaps import render, table

GAP = """---
kind: tactic
title: Hand out pencils
evidence: E1
links: [https://example.org/deck]
patterns: [patterns/22-participation]
---
"""

EXPLAINED = """---
kind: tactic
title: Date every page
evidence: E1
links: [https://example.org/deck]
patterns: [patterns/11-broadcast]
principles: [principles/design-at-the-head]
---
"""


def test_table_lists_only_the_tactic_with_no_principle(tmp_path: Path) -> None:
    (tmp_path / "tactics").mkdir()
    (tmp_path / "tactics/pencils.md").write_text(GAP, encoding="utf-8")
    (tmp_path / "tactics/dates.md").write_text(EXPLAINED, encoding="utf-8")
    assert table(tmp_path) == (
        "| Tactic | Evidence | Patterns |\n|---|---|---|\n"
        "| [Hand out pencils](pencils.md) | E1 | 22 |\n"
    )


def test_render_replaces_only_the_table(tmp_path: Path) -> None:
    (tmp_path / "tactics").mkdir()
    (tmp_path / "tactics/pencils.md").write_text(GAP, encoding="utf-8")
    index = "# Tactics\n\n<!-- gaps:begin -->\nold\n<!-- gaps:end -->\n\nAfter.\n"
    (tmp_path / "tactics/README.md").write_text(index, encoding="utf-8")
    assert render(tmp_path) == (
        "# Tactics\n\n<!-- gaps:begin -->\n"
        "| Tactic | Evidence | Patterns |\n|---|---|---|\n"
        "| [Hand out pencils](pencils.md) | E1 | 22 |\n"
        "<!-- gaps:end -->\n\nAfter.\n"
    )


def test_render_without_markers_names_the_file(tmp_path: Path) -> None:
    (tmp_path / "tactics").mkdir()
    (tmp_path / "tactics/README.md").write_text("# Tactics\n", encoding="utf-8")
    with pytest.raises(SystemExit, match=r"tactics/README\.md: needs"):
        render(tmp_path)


def test_nested_tactic_keeps_its_folder_and_long_pattern_number(tmp_path: Path) -> None:
    (tmp_path / "tactics/visual").mkdir(parents=True)
    nested = GAP.replace("patterns/22-participation", "patterns/101-long-number")
    (tmp_path / "tactics/visual/pencils.md").write_text(nested, encoding="utf-8")
    assert "| [Hand out pencils](visual/pencils.md) | E1 | 101 |" in table(tmp_path)
