"""The element data, and how few directions explain it, for the works that teach the thesis.

PubChem's table of the elements is in `media/poster/data/elements.csv`.
`load` reads it, and `measure` reports two older measures that experiment 05
and the book's figures use. With the 85 elements that have all seven
properties, two principal directions carry about 82% of the standardized
table. A least-squares fit on period and group predicts about 56% of a
held-out element's properties, and a line on atomic number about 11%; the
fair test of the table against a sorted list is in `ecmedia.neighbors`.
The posters are drawn by `ecmedia.poster_gaps` and `ecmedia.poster_place`.
"""

import csv
from enum import StrEnum
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict

DATA = Path("media/poster/data/elements.csv")
# The last atomic number of each period: period 1 ends at helium (2).
PERIOD_ENDS = (2, 10, 18, 36, 54, 86, 118)
# Lanthanum to lutetium and actinium to lawrencium: the f-block rows under the table.
F_BLOCK = (range(57, 72), range(89, 104))


class Scale(StrEnum):
    """How a property enters the table: as measured, or as its logarithm.

    Melting point, boiling point and density span orders of magnitude, so
    their logarithm keeps a few extreme elements from setting the directions.
    """

    LINEAR = "linear"
    LOG = "log"


class Property(BaseModel):
    model_config = ConfigDict(frozen=True)

    column: str
    scale: Scale


PROPERTIES = (
    Property(column="Electronegativity", scale=Scale.LINEAR),
    Property(column="AtomicRadius", scale=Scale.LINEAR),
    Property(column="IonizationEnergy", scale=Scale.LINEAR),
    Property(column="MeltingPoint", scale=Scale.LOG),
    Property(column="BoilingPoint", scale=Scale.LOG),
    Property(column="Density", scale=Scale.LOG),
    Property(column="OxidationStates", scale=Scale.LINEAR),
)
ELECTRONEGATIVITY = 0


class Element(BaseModel):
    """One element, its place in the table, and its properties when all are known."""

    model_config = ConfigDict(frozen=True)

    number: int
    symbol: str
    period: int
    # The column of the 18-column table; None for the f-block, which has no group number.
    group: int | None
    # The properties in the order of PROPERTIES, already scaled; None when one is missing.
    values: tuple[float, ...] | None


class Measures(BaseModel):
    """The knee of the property table, and the least-squares held-out test.

    Experiment 05 and the book's figures report these; the posters do not.
    """

    model_config = ConfigDict(frozen=True)

    elements: int
    properties: int
    # cumulative[k - 1] is the share of the table that the first k directions carry.
    cumulative: tuple[float, ...]
    # The share of a held-out element's 7 properties that each layout predicts.
    from_list: float
    from_table: float


def period_of(number: int) -> int:
    return next(i + 1 for i, end in enumerate(PERIOD_ENDS) if number <= end)


def group_of(number: int) -> int | None:
    """Return the IUPAC group, 1 to 18, or None for the f-block."""
    if any(number in block for block in F_BLOCK):
        return None
    period = period_of(number)
    position = number - (0, *PERIOD_ENDS)[period - 1]
    if period == 1:
        return 1 if position == 1 else 18
    if period in (2, 3) and position > 2:
        return position + 10
    if period in (6, 7) and position > 2:
        return position - 14
    return position


def _value(prop: Property, text: str) -> float | None:
    if text == "":
        return None
    if prop.column == "OxidationStates":
        # "+4, +2" -> 4: the highest oxidation state.
        return float(max(int(state) for state in text.split(",")))
    value = float(text)
    return float(np.log(value)) if prop.scale is Scale.LOG else value


def load(root: Path) -> list[Element]:
    with (root / DATA).open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    elements = []
    for row in rows:
        number = int(row["AtomicNumber"])
        values = [_value(prop, row[prop.column]) for prop in PROPERTIES]
        known = [v for v in values if v is not None]
        elements.append(
            Element(
                number=number,
                symbol=row["Symbol"],
                period=period_of(number),
                group=group_of(number),
                values=tuple(known) if len(known) == len(values) else None,
            )
        )
    return elements


def _one_hot(labels: list[str]) -> NDArray[np.float64]:
    """Indicator columns for each label but the first; the intercept carries the first."""
    kinds = sorted(set(labels))[1:]
    return np.array([[1.0 if label == kind else 0.0 for kind in kinds] for label in labels])


def held_out(features: NDArray[np.float64], table: NDArray[np.float64]) -> NDArray[np.float64]:
    """Leave each element out, fit the rest by least squares, and predict it."""
    design = np.column_stack([np.ones(len(table)), features])
    predictions = np.empty_like(table)
    for i in range(len(table)):
        rest = np.arange(len(table)) != i
        coefficients, *_ = np.linalg.lstsq(design[rest], table[rest], rcond=None)
        predictions[i] = design[i] @ coefficients
    return predictions


def share(predictions: NDArray[np.float64], table: NDArray[np.float64]) -> float:
    """The share of a standardized table's variation that predictions recover.

    1 is perfect, 0 is no better than the mean of every property.
    """
    return 1.0 - float(((table - predictions) ** 2).sum()) / float((table**2).sum())


def measure(elements: list[Element]) -> Measures:
    complete = [e for e in elements if e.values is not None]
    raw = np.array([e.values for e in complete])
    table = (raw - raw.mean(0)) / raw.std(0)
    singular = np.linalg.svd(table, compute_uv=False)
    energy = singular**2 / float((singular**2).sum())
    places = np.column_stack(
        [
            _one_hot([str(e.period) for e in complete]),
            _one_hot(["f" if e.group is None else str(e.group) for e in complete]),
        ]
    )
    from_table = held_out(places, table)
    from_list = held_out(np.array([[float(e.number)] for e in complete]), table)
    return Measures(
        elements=len(complete),
        properties=len(PROPERTIES),
        cumulative=tuple(round(float(c), 3) for c in np.cumsum(energy)),
        from_list=round(share(from_list, table), 3),
        from_table=round(share(from_table, table), 3),
    )
