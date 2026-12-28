"""The minimal form of an intent card is generated from its frontmatter."""

from pathlib import Path

from kbcheck.intent import stale

CARD = """---
kind: intent-card
title: Intent of a test plan
purpose: Show that the minimal form is generated
end_state: The test passes
constraints: [Change nothing else]
priorities: [Truth, Speed]
non_goals: [Speed tests]
taste:
  - taste: good
    example: A short test
asks: [Any schema change]
---

<!-- minimal:begin -->
{block}<!-- minimal:end -->
"""

FRESH = (
    "> Show that the minimal form is generated\n>\n"
    "> **Done when:** The test passes\n>\n"
    "> **First** truth, **then** speed.\n"
)


def write(root: Path, block: str) -> None:
    (root / "intent").mkdir()
    (root / "intent/card.md").write_text(CARD.format(block=block), encoding="utf-8")


def test_fresh_minimal_form_has_no_problem(tmp_path: Path) -> None:
    write(tmp_path, FRESH)
    assert stale(tmp_path) == []


def test_hand_edited_minimal_form_is_stale(tmp_path: Path) -> None:
    write(tmp_path, FRESH.replace("truth", "speed"))
    assert [str(p) for p in stale(tmp_path)] == [
        "intent/card.md: the minimal form is stale: run `task intent`"
    ]


def test_card_without_markers_fails(tmp_path: Path) -> None:
    (tmp_path / "intent").mkdir()
    text = CARD.split("<!-- minimal:begin -->")[0]
    (tmp_path / "intent/card.md").write_text(text, encoding="utf-8")
    assert [p.message for p in stale(tmp_path)] == [
        "the card needs the markers <!-- minimal:begin --> and <!-- minimal:end -->, in that order"
    ]
