"""Fill a hidden element from the cells around it, in the periodic table and in a sorted list.

This is how Mendeleev filled his gaps, and it gives both layouts the same
method, so the difference between them is the layout's. For example, hide
gallium: the mean of aluminium, indium, zinc and germanium gives a density of
5.2 g/cm3, where 5.9 is measured. The same mean gives a melting point of about
760 K, where 303 K is measured: the table misses that gallium melts in a hand.

Over the 85 elements with all seven properties, the table's neighbors predict
70% of the variation and the list's neighbors 54%. A straight line on atomic
number predicts 11%, but nobody reads a list that way, so it is no fair rival.
"""

from collections.abc import Callable

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict

from ecmedia.poster import PROPERTIES, Element, Scale

type Neighbors = Callable[[Element, list[Element]], list[Element]]


class Guess(BaseModel):
    """One property of a hidden element, in its own unit."""

    model_config = ConfigDict(frozen=True)

    column: str
    measured: float
    from_table: float
    from_list: float


def table_cell(element: Element) -> tuple[int, int]:
    """The row and column as the table is drawn; the f-block is rows 9 and 10, so no row 8."""
    if element.group is not None:
        return element.period, element.group
    row, first = (9, 57) if element.number < 89 else (10, 89)
    return row, element.number - first


def table_neighbors(hidden: Element, known: list[Element]) -> list[Element]:
    """The cells that touch the hidden one: above, below, left and right."""
    row, column = table_cell(hidden)
    around = {(row - 1, column), (row + 1, column), (row, column - 1), (row, column + 1)}
    return [e for e in known if table_cell(e) in around]


def list_neighbors(hidden: Element, known: list[Element]) -> list[Element]:
    """The elements just before and just after, by atomic number.

    A gap is not skipped, as in the table. Skipping neon would average fluorine
    from oxygen and sodium, and would make the list look worse than it is.
    """
    return [e for e in known if abs(e.number - hidden.number) == 1]


def _standardized(elements: list[Element]) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    raw = np.array([e.values for e in elements], dtype=np.float64)
    return raw, (raw - raw.mean(0)) / raw.std(0)


def neighbor_share(elements: list[Element], neighbors: Neighbors) -> float:
    """Hide each complete element, guess it as the mean of its neighbors, and score the guesses.

    Return the share of the variation between elements that the guesses
    recover: 1 is exact, and 0 is no better than guessing the average. An
    element with no measured neighbor is guessed as the average.
    """
    complete = [e for e in elements if e.values is not None]
    _, table = _standardized(complete)
    row = {e.number: i for i, e in enumerate(complete)}
    error = 0.0
    for i, hidden in enumerate(complete):
        rows = [row[e.number] for e in neighbors(hidden, complete)]
        guess = table[rows].mean(0) if rows else np.zeros(table.shape[1])
        error += float(((guess - table[i]) ** 2).sum())
    return 1.0 - error / float((table**2).sum())


def guesses(elements: list[Element], symbol: str) -> list[Guess]:
    """Guess every property of one hidden element from both layouts, in real units."""
    complete = [e for e in elements if e.values is not None]
    raw, _ = _standardized(complete)
    row = {e.number: i for i, e in enumerate(complete)}
    hidden = next(e for e in complete if e.symbol == symbol)
    table_mean = raw[[row[e.number] for e in table_neighbors(hidden, complete)]].mean(0)
    list_mean = raw[[row[e.number] for e in list_neighbors(hidden, complete)]].mean(0)
    result = []
    for j, prop in enumerate(PROPERTIES):
        values = [raw[row[hidden.number], j], table_mean[j], list_mean[j]]
        measured, from_table, from_list = (
            float(np.exp(v)) if prop.scale is Scale.LOG else float(v) for v in values
        )
        result.append(
            Guess(column=prop.column, measured=measured, from_table=from_table, from_list=from_list)
        )
    return result
