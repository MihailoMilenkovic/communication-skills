"""A scene is drawn again when its words, its code or its data change, and only then."""

from pathlib import Path

import pytest

from ecmedia.film_parts import RATE, code_of, fingerprint, span
from ecmedia.film_script import Script, Timetable


def _table(first: str, seconds: float | None = None) -> Timetable:
    sentences = [
        {"id": "a", "say": first, "seconds": seconds},
        {"id": "b", "say": "Soup is one zero."},
        {"id": "c", "say": "Fish is long."},
    ]
    sections = [{"name": "s", "paragraphs": [sentences]}]
    return Timetable(Script.model_validate({"title": "t", "sections": sections}))


def test_two_scenes_meet_on_a_whole_frame() -> None:
    table = _table("Pizza is zero.")
    one, two = span(table, None, ("b", "one")), span(table, ("b", "one"), None)
    assert one.first + one.count == two.first
    assert two.end == pytest.approx(table.length, abs=0.5 / RATE)


def test_a_longer_sentence_moves_the_scenes_after_it_and_does_not_draw_them_again() -> None:
    module, data = "ecmedia.film_parts", [Path(__file__)]
    prints = []
    for seconds in (2.0, 3.0):
        table = _table("Pizza is zero.", seconds)
        parts = span(table, None, ("b",)), span(table, ("c",), None)
        prints.append([fingerprint(module, part, table, data, [30]) for part in parts])
    assert prints[0][0] != prints[1][0]
    assert prints[0][1] == prints[1][1]


def test_the_code_of_a_scene_is_its_module_and_what_it_imports() -> None:
    assert set(code_of("ecmedia.film_parts")) == {"ecmedia.film_parts", "ecmedia.film_script"}
