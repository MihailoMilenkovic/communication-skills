"""The gallium example of the website: its density, and what its neighbors give for it.

It is one round of the test of experiment 05, with the same method (`ecmedia.neighbors`), so its
numbers and the 70% next to it belong together. For example, the neighbors of gallium give a
density of 5.2 g/cm3, where 5.9 is measured, and a melting point of 489 C, where 30 C is measured.
"""

import html
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.neighbors import (
    Guess,
    guesses,
    list_neighbors,
    neighbor_share,
    table_neighbors,
)
from ecmedia.poster import Element, load
from ecmedia.site.elements import percent

HIDDEN = "Ga"
KELVIN = 273.15
# Mendeleev's own guess, in 1871 (theory/07-dimensionality-reduction.md).
MENDELEEV_DENSITY = 6
# Where each neighbor stands around gallium.
SIDES = {"Al": "up", "Zn": "left", "Ge": "right", "In": "down"}
NAMES = {"Al": "aluminium", "Zn": "zinc", "Ge": "germanium", "In": "indium"}


class Tile(BaseModel):
    """One element around gallium, with its measured density in g/cm3."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    density: float


class Gallium(BaseModel):
    model_config = ConfigDict(frozen=True)

    tiles: tuple[Tile, ...]
    # Gallium's own facts, each with what its neighbors give; melting points are in kelvin.
    density: Guess
    melting: Guess


def _fact(elements: list[Element], symbol: str, column: str) -> Guess:
    return next(g for g in guesses(elements, symbol) if g.column == column)


def gallium(root: Path) -> Gallium:
    elements = load(root)
    complete = [e for e in elements if e.values is not None]
    hidden = next(e for e in complete if e.symbol == HIDDEN)
    return Gallium(
        tiles=tuple(
            Tile(symbol=e.symbol, density=_fact(elements, e.symbol, "Density").measured)
            for e in table_neighbors(hidden, complete)
        ),
        density=_fact(elements, HIDDEN, "Density"),
        melting=_fact(elements, HIDDEN, "MeltingPoint"),
    )


def tiles_html(data: Gallium) -> str:
    """The cross: four measured elements around gallium, with the average that they give."""
    around = "".join(
        f'<div class="tile {SIDES[tile.symbol]}"><b>{tile.symbol}</b>'
        f"<span>{html.escape(NAMES[tile.symbol])}</span><strong>{tile.density:.1f}</strong></div>"
        for tile in data.tiles
    )
    return (
        f'{around}<div class="tile gap"><b>{HIDDEN}</b><span>from these four</span>'
        f"<strong>{data.density.from_table:.1f}</strong></div>"
    )


def words(root: Path) -> dict[str, str]:
    """What the example prints in `maths.html`, by placeholder."""
    data, elements = gallium(root), load(root)
    return {
        "from_table": percent(neighbor_share(elements, table_neighbors)),
        "from_list": percent(neighbor_share(elements, list_neighbors)),
        "tiles": tiles_html(data),
        "density": f"{data.density.measured:.1f}",
        "mendeleev_density": str(MENDELEEV_DENSITY),
        "melting": f"{data.melting.measured - KELVIN:.0f}",
        "melting_average": f"{data.melting.from_table - KELVIN:.0f}",
    }
