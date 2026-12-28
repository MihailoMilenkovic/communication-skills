"""A hidden element is guessed from its neighbors, with one method for both layouts."""

from pathlib import Path

from ecmedia.neighbors import guesses, list_neighbors, neighbor_share, table_neighbors
from ecmedia.poster import load

ELEMENTS = load(Path(__file__).resolve().parents[1])


def test_gallium_sits_between_four_cells_and_two_list_entries() -> None:
    gallium = next(e for e in ELEMENTS if e.symbol == "Ga")
    assert {e.symbol for e in table_neighbors(gallium, ELEMENTS)} == {"Al", "In", "Zn", "Ge"}
    assert {e.symbol for e in list_neighbors(gallium, ELEMENTS)} == {"Zn", "Ge"}


def test_table_neighbors_predict_more_than_list_neighbors() -> None:
    assert round(neighbor_share(ELEMENTS, table_neighbors), 2) == 0.7
    assert round(neighbor_share(ELEMENTS, list_neighbors), 2) == 0.54


def test_gallium_density_is_close_and_its_melting_point_is_not() -> None:
    found = {g.column: g for g in guesses(ELEMENTS, "Ga")}
    density, melting = found["Density"], found["MeltingPoint"]
    assert (round(density.from_table, 1), round(density.from_list, 1)) == (5.2, 6.2)
    assert round(density.measured, 1) == 5.9
    assert (round(melting.from_table), round(melting.measured)) == (762, 303)


def test_a_gap_in_the_list_is_not_skipped() -> None:
    # Neon lacks a property, so fluorine keeps only oxygen: it does not reach over to sodium.
    known = [e for e in ELEMENTS if e.values is not None]
    fluorine = next(e for e in known if e.symbol == "F")
    assert [e.symbol for e in list_neighbors(fluorine, known)] == ["O"]
