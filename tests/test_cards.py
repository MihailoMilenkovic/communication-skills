"""The deck is a selection of the patterns, numbered in printed order, with a picker."""

import re
from pathlib import Path

import pytest

from ecmedia.card_scenes import scenes
from ecmedia.cards import (
    FACES,
    GLYPHS,
    Card,
    DraftTest,
    Picker,
    action,
    by_color,
    cards,
    faces,
    pages,
    sheet,
    svg_of,
)

ROOT = Path(__file__).resolve().parents[1]
FACE = "{place: deck, problem: p}"


def write_faces(root: Path, text: str) -> None:
    path = root / FACES
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")


def test_the_deck_and_its_picker_fill_two_sheets() -> None:
    fronts, back, rest = pages(ROOT)
    assert (len(fronts), len(back), len(rest)) == (9, 1, 9)


def test_cards_are_numbered_in_order_with_each_color_together() -> None:
    deck = cards(ROOT)
    assert [c.number for c in deck] == list(range(1, 18))
    assert [c for _, group in by_color(deck) for c in group] == list(deck)


def test_a_card_leads_with_the_problem_and_ends_with_the_advice() -> None:
    svg = svg_of(next(c for c in cards(ROOT) if c.pattern == "13"))
    order = [
        "It breaks when you are not there",
        "Something is missing.",
        "missing<",
        "Use a form with a slot for",
    ]
    places = [svg.index(text) for text in order]
    assert places == sorted(places)


def test_a_do_line_gives_its_action(tmp_path: Path) -> None:
    entry = tmp_path / "99-x.md"
    entry.write_text("**Do.** When a draft grows, cut it, and say so.\n", encoding="utf-8")
    assert action(entry) == "Cut it, and say so."


def test_a_do_line_without_a_condition_is_refused(tmp_path: Path) -> None:
    entry = tmp_path / "99-x.md"
    entry.write_text("**Do.** Cut it.\n", encoding="utf-8")
    with pytest.raises(ValueError, match="When X, do Y"):
        action(entry)


def test_a_pattern_without_a_place_is_refused(tmp_path: Path) -> None:
    write_faces(tmp_path, f'"01": {FACE}\n')
    with pytest.raises(ValueError, match="check 02"):
        faces(tmp_path, {"01", "02"})


def test_a_cover_that_is_not_in_the_deck_is_refused(tmp_path: Path) -> None:
    write_faces(tmp_path, '"01": {place: covered, by: "02"}\n"02": {place: dropped}\n')
    with pytest.raises(ValueError, match="01 is covered by 02, which has no card"):
        faces(tmp_path, {"01", "02"})


def test_every_card_fits_its_text() -> None:
    deck = cards(ROOT)
    for card in deck:
        card.body()
    Picker(cards=deck).body()
    DraftTest(cards=deck).body()


def test_an_action_too_long_for_the_card_is_refused() -> None:
    card = cards(ROOT)[0]
    long = Card(**{**dict(card), "action": "word " * 40})
    with pytest.raises(ValueError, match="action needs"):
        long.body()


def test_the_picker_lists_every_card() -> None:
    deck = cards(ROOT)
    svg = svg_of(Picker(cards=deck))
    assert re.findall(r'text-anchor="end">(\d+)<', svg) == [str(c.number) for c in deck]


def test_the_draft_test_sends_an_answer_to_the_cards_of_its_color() -> None:
    svg = svg_of(DraftTest(cards=cards(ROOT)))
    assert re.findall(r">(cards? [\d-]+)<", svg) == [
        "card 1",
        "cards 8-13",
        "cards 2-3",
        "cards 4-7",
        "cards 14-16",
        "card 17",
    ]


def test_the_readme_table_matches_the_deck() -> None:
    readme = (ROOT / "media/cards/README.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| ([^|]+) \| \[(\d\d)\]", readme, re.MULTILINE)
    assert rows == [(str(c.number), c.face.problem, c.pattern) for c in cards(ROOT)]


def test_the_picker_backs_onto_the_test() -> None:
    fronts, back, _ = pages(ROOT)
    assert "translate(10.45,8)" in sheet({0: fronts[0]})
    assert "translate(142.45,8)" in sheet(back)


def test_the_drawn_scenes_are_current() -> None:
    for number, content in scenes().items():
        assert (ROOT / GLYPHS / f"{number}.svg").read_text(encoding="utf-8") == content
