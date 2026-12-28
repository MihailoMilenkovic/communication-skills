"""The element data loads with each place, and the older measures match experiment 05."""

from pathlib import Path

from ecmedia.poster import group_of, load, measure, period_of

ROOT = Path(__file__).resolve().parents[1]


def test_places_match_the_periodic_table() -> None:
    # Gallium (31) is in period 4, group 13; cerium (58) is in the f-block.
    assert (period_of(31), group_of(31)) == (4, 13)
    assert (period_of(58), group_of(58)) == (6, None)
    assert (group_of(1), group_of(2), group_of(10), group_of(72)) == (1, 18, 18, 4)


def test_the_measures_of_experiment_05() -> None:
    measures = measure(load(ROOT))
    assert (measures.elements, measures.properties) == (85, 7)
    assert measures.cumulative[:3] == (0.596, 0.818, 0.912)
    assert (measures.from_list, measures.from_table) == (0.109, 0.56)
