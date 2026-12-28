from pathlib import Path

import pytest

from ecmedia.film_references import Reference, description, load_references, mark_at, shown_at
from ecmedia.film_script import Timetable, load_script

SOURCE = Path("media/video/communication")


@pytest.fixture
def table() -> Timetable:
    return Timetable(load_script(SOURCE / "script.yaml"))


def test_every_reference_of_the_film_has_its_place(table: Timetable) -> None:
    references = load_references(SOURCE / "references.yaml")
    assert len(shown_at(references, table)) == sum(len(item.at) for item in references)
    for item in references:
        assert item.href or item.more
        for more in item.more:
            assert more.href.startswith("https://") or Path(more.href).exists()


def test_the_number_stays_until_the_sentence_is_over(table: Timetable) -> None:
    shown = shown_at(load_references(SOURCE / "references.yaml"), table)
    newton = table.spoken["newton"]
    assert mark_at(shown, newton.start - 0.1) == ""
    assert mark_at(shown, newton.start) == "[6]"
    assert mark_at(shown, newton.end - 0.01) == "[6]"


def test_a_wrong_order_stops_the_build(table: Timetable) -> None:
    late = Reference(name="a", author="A", title="A", at=(("newton",),))
    early = Reference(name="b", author="B", title="B", at=(("series",),))
    with pytest.raises(ValueError, match="order"):
        shown_at([late, early], table)


def test_the_list_gives_the_data(table: Timetable) -> None:
    text = description(load_references(SOURCE / "references.yaml"), table)
    assert "[11] PubChem. Periodic table of elements." in text
    assert "/tree/main/media/poster/data/elements.csv" in text
