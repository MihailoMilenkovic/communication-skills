"""The singular value reduction of the website: 85 elements, rebuilt from 0 to 7 directions.

The table is that of experiment 05: seven properties, each with mean 0 and variance 1 over the 85
elements. Its singular value decomposition gives the closest table of each rank (Eckart and Young,
1936). `frames` holds the rebuilt table for each number of directions, so the script of the page
only draws. For example, two directions carry 82% of the variation; they give sodium's density
exactly, 0.97 g/cm3, and miss gold's by far, 4.8 where 19.3 is measured.
"""

import csv
import html
import json
from enum import StrEnum
from pathlib import Path

import numpy as np
import yaml
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict, TypeAdapter

from ecmedia.poster import DATA, PROPERTIES, Element, load
from ecmedia.site.data_files import csv_text

FAMILIES = Path("media/site/elegance/families.yaml")
# The names of `PROPERTIES`, in its order, short enough for a phone.
LABELS = (
    "electronegativity",
    "atomic radius",
    "ionization energy",
    "melting point",
    "boiling point",
    "density",
    "top oxidation state",
)
DENSITY = LABELS.index("density")
# The same, with their units, for the table that a visitor can take along.
UNITS = (
    "electronegativity_pauling",
    "atomic_radius_pm",
    "ionization_energy_eV",
    "melting_point_K",
    "boiling_point_K",
    "density_g_per_cm3",
    "top_oxidation_state",
)
# The elements whose density the page prints for each number of directions: a hit and a miss.
FOLLOWED = ("Na", "Au")
# A cell is one byte: 0 is this many standard deviations below the mean, and 255 as many above.
SPREADS = 2.5

# The map of the elements by their first two numbers. One scale serves both axes, so that near on
# the page is near in the numbers.
MAP_WIDTH, MAP_EDGE, DOT = 1000.0, 24.0, 13.0
# More rounds than it takes to clear the metal crowd.
PUSHES = 500


# The label of a lanthanide or an actinide in `columns_found`.
NO_COLUMN = 0


class Drawn(StrEnum):
    """How a family shows: joined by a line in order, or as dots only."""

    CHAIN = "chain"
    CROWD = "crowd"


class Family(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    color: str
    drawn: Drawn
    symbols: tuple[str, ...]


class Rebuilt(BaseModel):
    """The table from its first k directions, for each k from 0 to 7."""

    model_config = ConfigDict(frozen=True)

    symbols: tuple[str, ...]
    # shares[k] is the share of the variation that the first k directions carry.
    shares: tuple[float, ...]
    # frames[k] is the table as hexadecimal bytes: one row for each property, one column for
    # each element.
    frames: tuple[str, ...]
    # For each of `FOLLOWED`, its density in g/cm3 for each k; the last is the measured one.
    densities: dict[str, tuple[float, ...]]
    # The weights of the first two directions, in the order of `LABELS`.
    weights: tuple[tuple[float, ...], tuple[float, ...]]
    # The two numbers of each element.
    places: tuple[tuple[float, float], ...]


def _bytes(table: NDArray[np.float64]) -> str:
    level = np.clip((table / SPREADS + 1) / 2, 0, 1) * 255
    return level.round().astype(np.uint8).T.tobytes().hex()


def rebuild(elements: list[Element]) -> Rebuilt:
    """Return the decomposition of the elements that have all seven properties."""
    complete = [e for e in elements if e.values is not None]
    raw = np.array([e.values for e in complete], dtype=np.float64)
    mean, spread = raw.mean(0), raw.std(0)
    table = (raw - mean) / spread
    left, singular, right = np.linalg.svd(table, full_matrices=False)
    energy = singular**2 / float((singular**2).sum())
    tables = [(left[:, :k] * singular[:k]) @ right[:k] for k in range(len(PROPERTIES) + 1)]
    symbols = tuple(e.symbol for e in complete)
    # The sign of a direction is free, so fix it: density up in the first, radius in the second.
    signs = (np.sign(right[0, DENSITY]), np.sign(right[1, LABELS.index("atomic radius")]))
    places = left[:, :2] * singular[:2] * signs
    return Rebuilt(
        symbols=symbols,
        shares=(0.0, *(round(float(c), 3) for c in np.cumsum(energy))),
        frames=tuple(_bytes(t) for t in tables),
        densities={
            s: tuple(
                float(np.exp(t[symbols.index(s), DENSITY] * spread[DENSITY] + mean[DENSITY]))
                for t in tables
            )
            for s in FOLLOWED
        },
        weights=(
            tuple(float(w) for w in right[0] * signs[0]),
            tuple(float(w) for w in right[1] * signs[1]),
        ),
        places=tuple((float(x), float(y)) for x, y in places),
    )


class Columns(BaseModel):
    """How far the two numbers know the columns of the periodic table, which they never saw.

    Only the 67 elements with a column number count. The values by chance are what labels without
    any meaning would give: with 18 columns for 67 elements, that is far from nothing.
    """

    model_config = ConfigDict(frozen=True)

    elements: int
    # The share of the variance of the first and the second number that the columns account for.
    explained: tuple[float, float]
    explained_by_chance: float
    # The elements whose nearest dot on the whole map is of their own column. The nearest dot can
    # also be a lanthanide or an actinide, which has no column number and so never matches.
    neighbors: int
    neighbors_by_chance: float


def columns_found(rebuilt: Rebuilt, elements: list[Element]) -> Columns:
    groups = {e.symbol: e.group for e in elements}
    places = np.array(rebuilt.places)
    labels = np.array([groups[s] or NO_COLUMN for s in rebuilt.symbols])
    kept = labels != NO_COLUMN
    kinds, sizes = np.unique(labels[kept], return_counts=True)

    def explained(values: NDArray[np.float64]) -> float:
        inside = sum(
            float(((values[labels == k] - values[labels == k].mean()) ** 2).sum()) for k in kinds
        )
        return 1 - inside / float(((values[kept] - values[kept].mean()) ** 2).sum())

    apart = ((places[:, None] - places[None]) ** 2).sum(-1)
    np.fill_diagonal(apart, np.inf)
    nearest = labels[apart.argmin(1)]
    count = int(kept.sum())
    # Shuffle the columns among the 67: two of them then match this often.
    same_by_chance = float((sizes * (sizes - 1)).sum()) / (count * (count - 1))
    return Columns(
        elements=count,
        explained=(explained(places[:, 0]), explained(places[:, 1])),
        explained_by_chance=(len(kinds) - 1) / (count - 1),
        neighbors=int((nearest == labels)[kept].sum()),
        neighbors_by_chance=same_by_chance * int((nearest[kept] != NO_COLUMN).sum()),
    )


def _apart(places: NDArray[np.float64]) -> NDArray[np.float64]:
    """Push dots that overlap away from each other, each only as far as it takes."""
    spots = places.copy()
    least = 2 * DOT + 1
    for _ in range(PUSHES):
        moved = False
        for i in range(len(spots)):
            for j in range(i):
                gap = spots[i] - spots[j]
                near = float(np.hypot(*gap))
                if near < least - 0.1:
                    push = gap / near * (least - near) / 2
                    spots[i] += push
                    spots[j] -= push
                    moved = True
        if not moved:
            return spots
    raise ValueError(f"the dots still overlap after {PUSHES} rounds")


def map_svg(rebuilt: Rebuilt, families: tuple[Family, ...]) -> str:
    """Each element at its two numbers, with the families in color."""
    known = set(rebuilt.symbols)
    if unknown := [s for f in families for s in f.symbols if s not in known]:
        raise ValueError(f"no complete data for {unknown}, so the map cannot show them")
    xs, ys = [p[0] for p in rebuilt.places], [p[1] for p in rebuilt.places]
    scale = (MAP_WIDTH - 2 * MAP_EDGE) / (max(xs) - min(xs))
    height = (max(ys) - min(ys)) * scale + 2 * MAP_EDGE
    exact = np.array(
        [
            (MAP_EDGE + (x - min(xs)) * scale, height - MAP_EDGE - (y - min(ys)) * scale)
            for x, y in rebuilt.places
        ]
    )
    spots = {
        s: (float(x), float(y)) for s, (x, y) in zip(rebuilt.symbols, _apart(exact), strict=True)
    }
    marks = {
        s: f' class="{f.drawn}" style="--color: {f.color}"' for f in families for s in f.symbols
    }
    chains = "".join(
        f'<polyline pathLength="1" style="--color: {f.color}" points="'
        f'{" ".join(f"{spots[s][0]:.1f},{spots[s][1]:.1f}" for s in f.symbols)}"/>'
        for f in families
        if f.drawn is Drawn.CHAIN
    )

    def layer(shape: str) -> str:
        """One mark for each element. The names are a layer above all dots, so no dot hides one."""
        return "".join(
            f"<g{marks.get(symbol, '')} "
            f'transform="translate({x:.1f} {y:.1f})">{shape.format(symbol=symbol)}</g>'
            for symbol, (x, y) in spots.items()
        )

    dots = layer(f'<circle r="{DOT:g}"/>') + layer('<text y="5">{symbol}</text>')
    return (
        f'<svg class="elements" viewBox="0 0 {MAP_WIDTH:g} {height:.0f}" role="img" aria-label="'
        f'The {len(spots)} elements as dots, placed by their first two numbers.">'
        f"{chains}{dots}</svg>"
    )


def key_html(families: tuple[Family, ...]) -> str:
    """What each color on the map stands for."""
    entries = "".join(
        f'<li style="--color: {f.color}">{html.escape(f.name)}</li>' for f in families
    )
    return f'<ul class="key">{entries}<li style="--color: #dfe3e8">Everything else</li></ul>'


def _weights(name: str, weights: tuple[float, ...]) -> str:
    """The seven weights of a direction as bars to the left or right of zero."""
    rows = "".join(
        f'<li><span>{label}</span><i class="{"high" if w > 0 else "low"}" '
        f'style="--from:{50 + min(w, 0) * 80:.1f}%;--long:{abs(w) * 80:.1f}%"></i>'
        f"<b>{w:+.2f}</b></li>".replace("-0.", "\u22120.")
        for label, w in zip(LABELS, weights, strict=True)
    )
    return f'<div class="weights"><h4>{name}</h4><ul>{rows}</ul></div>'


def data_of(rebuilt: Rebuilt) -> dict[str, object]:
    """What the script needs to draw the table."""
    return {
        "columns": len(rebuilt.symbols),
        "rows": len(LABELS),
        "frames": rebuilt.frames,
        "shares": rebuilt.shares,
        "densities": rebuilt.densities,
    }


def percent(share: float) -> str:
    if 0 < share < 0.005:
        return "&lt;1%"
    return f"{share * 100:.0f}%"


def load_families(root: Path) -> tuple[Family, ...]:
    return TypeAdapter(tuple[Family, ...]).validate_python(
        yaml.safe_load((root / FAMILIES).read_text(encoding="utf-8"))
    )


def elements_csv(root: Path) -> str:
    """The seven measurements of each element that has them all, as PubChem gives them."""
    complete = {e.symbol: e for e in load(root) if e.values is not None}
    with (root / DATA).open(encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(handle) if row["Symbol"] in complete]
    *measured, _ = PROPERTIES

    def top_state(symbol: str) -> int:
        values = complete[symbol].values
        assert values is not None
        return int(values[-1])

    return csv_text(
        ("number", "symbol", "name", *UNITS),
        (
            (
                *(row[key] for key in ("AtomicNumber", "Symbol", "Name")),
                *(row[p.column] for p in measured),
                top_state(row["Symbol"]),
            )
            for row in rows
        ),
        "PubChem, https://pubchem.ncbi.nlm.nih.gov/periodic-table/",
    )


def words(root: Path) -> dict[str, str]:
    """What the map and the reduction print, by placeholder."""
    elements, families = load(root), load_families(root)
    found = rebuild(elements)
    columns = columns_found(found, elements)
    count, facts = len(found.symbols), len(LABELS)
    each = [b - a for a, b in zip(found.shares, found.shares[1:], strict=False)]
    return {
        "elements": str(count),
        "cells": str(count * facts),
        # Two for each element, two directions of weights, and the average and spread of each fact.
        "kept": str(2 * count + 4 * facts),
        "labels": "".join(f"<li>{label}</li>" for label in LABELS),
        "share_3": percent(each[2]),
        "share_top_2": percent(found.shares[2]),
        "share_bars": "".join(
            f'<li style="--share:{share / each[0]:.3f}"><b>{percent(share)}</b><i></i>{k}</li>'
            for k, share in enumerate(each, start=1)
        ),
        "gold": f"{found.densities['Au'][-1]:.1f}",
        "sodium": f"{found.densities['Na'][-1]:.2f}",
        "table_data": json.dumps(data_of(found), separators=(",", ":")),
        "map_of_elements": map_svg(found, families),
        "map_key": key_html(families),
        "grouped": str(columns.elements),
        "same_column": str(columns.neighbors),
        "same_column_chance": f"{columns.neighbors_by_chance:.0f}",
        "first_by_column": percent(columns.explained[0]),
        "second_by_column": percent(columns.explained[1]),
        "explained_by_chance": percent(columns.explained_by_chance),
        "weights": _weights("First direction", found.weights[0])
        + _weights("Second direction", found.weights[1]),
    }
