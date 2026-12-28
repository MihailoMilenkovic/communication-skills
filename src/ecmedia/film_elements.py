"""The table of the elements as the video needs it: 85 rows, 7 columns, and their directions.

`load_facts` reads the same data as the posters, takes out each column's middle and
size, and splits the sheet into its seven directions. Every number of sections 5, 6
and 8 comes from here. For example, `shares[:2]` add up to 82%, and a listener whose
second arrow points the other way finds iridium where calcium was meant.
"""

from dataclasses import dataclass
from functools import cached_property
from math import log2
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from ecmedia.neighbors import list_neighbors, neighbor_share, table_neighbors
from ecmedia.poster import PROPERTIES, Element, Scale, load

type Array = NDArray[np.float64]

# The three columns of the periodic table that the map shows, from top to bottom, in the
# colors of the map on the website.
ALKALI, EARTH, HALOGEN = "#ff8a5c", "#5cc4b8", "#b39bfa"
FAMILIES = (
    (ALKALI, ("Li", "Na", "K", "Rb", "Cs")),
    (EARTH, ("Be", "Mg", "Ca", "Sr", "Ba", "Ra")),
    (HALOGEN, ("F", "Cl", "Br", "I")),
)
MELTS, BOILS, DENSITY, CHARGE = 3, 4, 5, 6
FURNACE = (MELTS, BOILS, DENSITY)
ZERO_CELSIUS = 273.15
# The two numbers of the message in the video, as they are said.
CALCIUM_SAID = (0.7, 1.5)


@dataclass(frozen=True)
class Facts:
    every: tuple[Element, ...]
    elements: tuple[Element, ...]
    # The table with each column's average at 0 and its typical distance at 1.
    sheet: Array
    # How far each element is along each direction, and the seven arrows as rows.
    along: Array
    arrows: Array
    sizes: Array

    @cached_property
    def symbols(self) -> tuple[str, ...]:
        return tuple(e.symbol for e in self.elements)

    @cached_property
    def raw(self) -> Array:
        return np.array([e.values for e in self.elements], dtype=np.float64)

    @cached_property
    def shares(self) -> Array:
        """The share of the whole sheet that each direction carries."""
        return np.asarray(self.sizes**2 / (self.sizes**2).sum())

    @cached_property
    def spreads(self) -> Array:
        return np.asarray(self.sizes**2 / len(self.elements))

    @cached_property
    def spreads_from_neighbors(self) -> Array:
        """The spreads of what is left when each element is guessed from the ones around it."""
        row = {e.number: i for i, e in enumerate(self.elements)}
        left = self.sheet.copy()
        for i, element in enumerate(self.elements):
            around = [row[n.number] for n in table_neighbors(element, list(self.elements))]
            if around:
                left[i] -= self.sheet[around].mean(0)
        return np.asarray(np.linalg.eigvalsh(left.T @ left / len(left))[::-1])

    def at(self, symbol: str) -> int:
        return self.symbols.index(symbol)

    def place(self, symbol: str) -> tuple[float, float]:
        x, y = self.along[self.at(symbol), :2]
        return float(x), float(y)

    def measured(self, symbol: str, column: int) -> float:
        value = float(self.raw[self.at(symbol), column])
        return float(np.exp(value)) if PROPERTIES[column].scale is Scale.LOG else value

    def rebuilt(self, k: int) -> Array:
        return np.asarray(self.along[:, :k] @ self.arrows[:k])

    def share_of(self, arrow: Array) -> float:
        """The share of the sheet that one arrow of any length catches."""
        unit = arrow / np.linalg.norm(arrow)
        return float(((self.sheet @ unit) ** 2).sum() / (self.sheet**2).sum())

    def answers(self, arrow: Array, columns: tuple[int, ...]) -> float:
        """The share of some columns that is known from how far each element is along an arrow."""
        far, asked = (self.sheet @ arrow)[:, None], self.sheet[:, columns]
        fit = far @ np.linalg.lstsq(far, asked, rcond=None)[0]
        return float(1 - ((asked - fit) ** 2).sum() / (asked**2).sum())

    @cached_property
    def furnace_arrow(self) -> Array:
        """The arrow that answers most about melting, boiling and density."""
        best = np.linalg.svd(self.sheet[:, FURNACE], full_matrices=False)[2][0]
        arrow = np.zeros(len(PROPERTIES))
        arrow[list(FURNACE)] = best * np.sign(best[0])
        return arrow

    def nearest_to(self, x: float, y: float) -> str:
        gaps = ((self.along[:, :2] - [x, y]) ** 2).sum(1)
        return self.symbols[int(gaps.argmin())]

    def filled_from(self, symbol: str) -> tuple[str, ...]:
        """The elements that touch a cell of the periodic table."""
        element = self.elements[self.at(symbol)]
        return tuple(e.symbol for e in table_neighbors(element, list(self.elements)))

    def guess(self, symbol: str, column: int) -> float:
        """What the elements around it say, in the unit of the column."""
        rows = [self.at(s) for s in self.filled_from(symbol)]
        value = float(self.raw[rows, column].mean())
        return float(np.exp(value)) if PROPERTIES[column].scale is Scale.LOG else value

    @cached_property
    def share_from_table(self) -> float:
        return neighbor_share(list(self.elements), table_neighbors)

    @cached_property
    def share_from_list(self) -> float:
        return neighbor_share(list(self.elements), list_neighbors)


def bits_at(spreads: Array, level: float) -> float:
    """The bits per element that bring every spread down to the level."""
    return sum(0.5 * log2(s / level) for s in spreads if s > level)


def level_for(spreads: Array, left: float) -> float:
    """The level at which what is left of all the spreads adds up to `left`."""
    low, high = 0.0, float(spreads.max())
    for _ in range(80):
        middle = (low + high) / 2
        if float(np.minimum(spreads, middle).sum()) > left:
            high = middle
        else:
            low = middle
    return low


def load_facts(root: Path = Path(".")) -> Facts:
    every = tuple(load(root))
    elements = tuple(e for e in every if e.values is not None)
    raw = np.array([e.values for e in elements], dtype=np.float64)
    sheet = (raw - raw.mean(0)) / raw.std(0)
    left, sizes, arrows = np.linalg.svd(sheet, full_matrices=False)
    # The mathematics leaves the front of an arrow open. Here, things that melt late are to
    # the right, and things that give away few electrons are up.
    turn = np.ones(len(sizes))
    turn[0] = np.sign(arrows[0, MELTS])
    turn[1] = -np.sign(arrows[1, CHARGE])
    return Facts(every, elements, sheet, left * sizes * turn, arrows * turn[:, None], sizes)
