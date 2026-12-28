"""The two posters are drawn from the data, and what they say matches what they show."""

from pathlib import Path
from xml.etree import ElementTree

import pytest

from ecmedia import poster_gaps, poster_place
from ecmedia.poster_kit import text
from ecmedia.poster_place import LINES, PLACES, STATIONS, load_squares

ROOT = Path(__file__).resolve().parents[1]


def _texts(svg: str) -> list[str]:
    return [node.text or "" for node in ElementTree.fromstring(svg).iter() if node.text]


def test_committed_posters_are_the_drawn_ones() -> None:
    drawn = {
        poster_gaps.POSTER: poster_gaps.draw(),
        poster_place.POSTER: poster_place.draw(load_squares(ROOT)),
    }
    for path, svg in drawn.items():
        assert (ROOT / path).read_text(encoding="utf-8") == svg


def test_the_captions_count_the_gaps_that_are_drawn() -> None:
    full = "Most people can read this."
    shown = " ".join(poster_gaps.HEADLINE)
    assert len(shown) == len(full)
    hidden = [f for f, s in zip(full, shown, strict=True) if f != s]
    assert "".join(hidden) == "oeoeaeai"
    texts = _texts(poster_gaps.draw())
    assert "Eight letters are missing," in texts
    assert "My phone number, with only three digits missing. Good luck." in texts
    assert poster_gaps.PHONE.count("_") == 3


def test_a_line_that_is_too_long_for_its_room_is_refused() -> None:
    assert ">fits<" in text(0, 0, "fits", 20, room=100)
    with pytest.raises(ValueError, match="needs about"):
        text(0, 0, "does not fit in this room", 20, room=100)


def test_the_roman_numerals_are_the_numbers_beside_them() -> None:
    assert [(p.roman, 4 * 10**p.zeros) for p in PLACES] == [("CD", 400), ("XL", 40), ("IV", 4)]


def test_every_track_of_the_diagram_runs_flat_upright_or_at_45_degrees() -> None:
    for line in LINES:
        for start, end in zip(line.stops, line.stops[1:], strict=False):
            (x1, y1), (x2, y2) = STATIONS[start].diagram, STATIONS[end].diagram
            across, down = abs(x2 - x1), abs(y2 - y1)
            assert across == 0 or down == 0 or across == down, (start, end)
    assert {stop for line in LINES for stop in line.stops} == set(STATIONS)


def test_the_empty_squares_are_the_three_that_mendeleev_described() -> None:
    squares = load_squares(ROOT)
    empty = {s.symbol: s.found for s in squares if s.was_empty}
    assert empty == {"Sc": 1879, "Ga": 1875, "Ge": 1886}
    # Each known element is drawn twice: once in the heap, and once in the table.
    texts = _texts(poster_place.draw(squares))
    known = [s.symbol for s in squares if not s.was_empty]
    assert len(known) == 28
    assert all(texts.count(symbol) == 2 for symbol in known)
