"""Figures: Mendeleev's first table in his own arrangement, and a hole in it with its neighbours."""

import math
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.draw import (
    INK,
    LAGOON,
    MUTED,
    ORANGE,
    SLATE,
    WHITE,
    Anchor,
    Draw,
    Weight,
    arrow,
    lines,
    rect,
    svg,
    text,
)
from ecmedia.poster import PROPERTIES, load

# The elements that touched the hole in 1871: symbol, name, column step and row step. The fourth
# place, to its right, was a hole as well.
AROUND_GALLIUM = [("Al", "aluminium", 0, -1), ("Zn", "zinc", -1, 0), ("In", "indium", 0, 1)]


def guess_it(root: Path) -> str:
    """The hole in the table, its neighbours, and what Mendeleev wrote for it."""
    column = [p.column for p in PROPERTIES]
    values = {e.symbol: e.values for e in load(root) if e.values is not None}
    out = text(0, 28, "A hole in the table, 1871", 28, INK, weight=Weight.BOLD)
    out += lines(
        0,
        56,
        [
            "The elements around it, and in the middle what Mendeleev",
            "expected of the one that was missing.",
        ],
        16,
        INK,
    )
    size, gap, top = 192.0, 12.0, 108.0

    def cell(dx: int, dy: int) -> tuple[float, float]:
        return (dx + 1) * (size + gap), top + (dy + 1) * (size + gap)

    for symbol, name, dx, dy in AROUND_GALLIUM:
        x, y = cell(dx, dy)
        density = math.exp(values[symbol][column.index("Density")])
        melts = math.exp(values[symbol][column.index("MeltingPoint")]) - 273.15
        out += rect(x, y, size, size, LAGOON, rx=8)
        out += text(x + 16, y + 66, symbol, 58, WHITE, weight=Weight.BOLD)
        out += text(x + 16, y + 92, name, 15, WHITE)
        out += text(x + 16, y + 134, "density", 13.5, WHITE)
        out += text(x + size - 14, y + 134, f"{density:.1f}", 21, WHITE, Anchor.END, Weight.BOLD)
        out += text(x + 16, y + 168, "melts at", 13.5, WHITE)
        out += text(x + size - 14, y + 168, f"{melts:.0f} °C", 21, WHITE, Anchor.END, Weight.BOLD)
    x, y = cell(1, 0)
    out += rect(x + 2, y + 2, size - 4, size - 4, "none", SLATE, 3, rx=8, dash="9 9")
    out += text(x + 16, y + 66, "?", 58, SLATE, weight=Weight.BOLD)
    out += text(x + 16, y + 92, "missing too", 15, INK)
    x, y = cell(0, 0)
    out += rect(x, y, size, size, ORANGE, rx=8)
    out += text(x + 16, y + 72, "?", 66, INK, weight=Weight.BOLD)
    out += text(x + 16, y + 96, "eka-aluminium", 15, INK)
    for i, (label, said) in enumerate((("density", "about 6"), ("melts", "low"))):
        out += text(x + 16, y + 134 + 34 * i, label, 13.5, INK)
        out += text(x + size - 14, y + 134 + 34 * i, said, 21, INK, Anchor.END, Weight.BOLD)
    return svg(600, 722, out)


# Mendeleev's table of 1869, one tuple for each row of his print and one place for each of its six
# columns, with the weights and the question marks that he had, and today's symbols.
type Entry = tuple[str, str] | None
TABLE_1869: tuple[tuple[Entry, ...], ...] = (
    (None, None, None, ("Ti", "50"), ("Zr", "90"), ("?", "180")),
    (None, None, None, ("V", "51"), ("Nb", "94"), ("Ta", "182")),
    (None, None, None, ("Cr", "52"), ("Mo", "96"), ("W", "186")),
    (None, None, None, ("Mn", "55"), ("Rh", "104.4"), ("Pt", "197.4")),
    (None, None, None, ("Fe", "56"), ("Ru", "104.4"), ("Ir", "198")),
    (None, None, None, ("Ni, Co", "59"), ("Pd", "106.6"), ("Os", "199")),
    (("H", "1"), None, None, ("Cu", "63.4"), ("Ag", "108"), ("Hg", "200")),
    (None, ("Be", "9.4"), ("Mg", "24"), ("Zn", "65.2"), ("Cd", "112"), None),
    (None, ("B", "11"), ("Al", "27.4"), ("?", "68"), ("U", "116"), ("Au", "197?")),
    (None, ("C", "12"), ("Si", "28"), ("?", "70"), ("Sn", "118"), None),
    (None, ("N", "14"), ("P", "31"), ("As", "75"), ("Sb", "122"), ("Bi", "210?")),
    (None, ("O", "16"), ("S", "32"), ("Se", "79.4"), ("Te", "128?"), None),
    (None, ("F", "19"), ("Cl", "35.5"), ("Br", "80"), ("I", "127"), None),
    (("Li", "7"), ("Na", "23"), ("K", "39"), ("Rb", "85.4"), ("Cs", "133"), ("Tl", "204")),
    (None, None, ("Ca", "40"), ("Sr", "87.6"), ("Ba", "137"), ("Pb", "207")),
    (None, None, ("?", "45"), ("Ce", "92"), None, None),
    (None, None, ("?Er", "56"), ("La", "94"), None, None),
    (None, None, ("?Y", "60"), ("Di", "95"), None, None),
    (None, None, ("?In", "75.6"), ("Th", "118?"), None, None),
)
# The ink of what filled a hole.
FOUND = "#c2410c"
# The rows that the drawing colours: a family of soft metals, and one of sharp-smelling elements.
METALS, SHARP = 13, 12
FAMILIES = {METALS: "#a9dcd3", SHARP: "#c9d7f2"}


class Hole(BaseModel):
    """A place that Mendeleev left empty, by its row and column, and what filled it."""

    model_config = ConfigDict(frozen=True)

    row: int
    column: int
    filled: str


HOLES: tuple[Hole, ...] = (
    Hole(row=0, column=5, filled="hafnium, 1923"),
    Hole(row=8, column=3, filled="gallium, 1875"),
    Hole(row=9, column=3, filled="germanium, 1886"),
    Hole(row=15, column=2, filled="scandium, 1879"),
)


def table_1869(root: Path) -> str:
    """The table as he printed it, quiet but for two families in colour and the four holes."""
    wide, tall, top = 74.0, 25.0, 30.0
    aside = 6 * wide + 10
    holes = {(hole.row, hole.column): hole for hole in HOLES}
    out = text(0, 15, "heavier, down each column", 14, MUTED)
    out += arrow(196, 5, 196, 20, MUTED, 2)
    for r, row in enumerate(TABLE_1869):
        y = top + r * tall
        # Behind the names, so that a family is one band across the page.
        first = next(c for c, entry in enumerate(row) if entry is not None)
        last = max(c for c, entry in enumerate(row) if entry is not None)
        if r in FAMILIES:
            out += rect(first * wide, y + 1, (last - first + 1) * wide - 4, tall - 3,
                        FAMILIES[r], rx=4)  # fmt: skip
        for c, entry in enumerate(row):
            if entry is None:
                continue
            symbol, weight = entry
            x = c * wide
            if (r, c) in holes:
                out += rect(x, y + 1, wide - 4, tall - 3, ORANGE, rx=4)
                out += text(x + 8, y + 18, symbol, 17, INK, weight=Weight.BOLD)
                out += text(x + wide - 9, y + 17, weight, 13.4, INK, Anchor.END)
                continue
            shown = INK if r in FAMILIES else MUTED
            weight_of = Weight.BOLD if r in FAMILIES else Weight.NORMAL
            out += text(x + 7, y + 17, symbol, 14, shown, weight=weight_of)
            out += text(x + wide - 9, y + 17, weight, 13.4, shown, Anchor.END)
    for hole in HOLES:
        # To the right of the table, or to the left where the row starts late.
        y = top + hole.row * tall + 17
        if hole.column == 2:
            out += text(2 * wide - 8, y, hole.filled, 14, FOUND, Anchor.END, Weight.BOLD)
        else:
            out += text(aside, y, hole.filled, 14, FOUND, weight=Weight.BOLD)
    out += text(5 * wide + 4, top + SHARP * tall + 17, "a family: sharp smells", 14, INK)
    out += text(aside, top + METALS * tall + 17, "a family: soft metals", 14, INK)
    return svg(600, top + len(TABLE_1869) * tall, out)


FIGURES: dict[str, Draw] = {"guess-it.svg": guess_it, "table-1869.svg": table_1869}
