"""The streets, the river and the parks of central London, as the cover draws them.

`load` reads `media/book/data/london.json`, a small file that holds only what
the cover shows. This module also makes that file, from the answers of the
Overpass API to its two `QUERIES`, saved in one folder under the names there:
`python -m ecmedia.london FOLDER`. `reduce` projects each way onto
the page, joins ways that meet end to end, cuts away what is off the page,
and drops the points that nobody would see. Map data (c) OpenStreetMap
contributors, under the Open Database License:
https://www.openstreetmap.org/copyright
"""

import argparse
import itertools
import math
import sys
from collections.abc import Iterable
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

DATA = Path("media/book/data/london.json")

# The page in units, and the part of London that lies on it (degrees).
WIDTH, HEIGHT = 1000, 1414
WEST, NORTH = -0.1485, 51.545
SPAN_LON, SPAN_LAT = 0.0702, 0.0618
# The title covers the page down to here, so the file holds nothing above it.
TOP = 364
# How far past the edge a line still counts as on the page, and how far a dropped point may lie
# from the line that is left: about a seventh of a millimetre on an A5 page.
MARGIN = 10.0
TOLERANCE = 0.9

BOX = "(51.483,-0.182,51.545,-0.071)"
QUERIES: dict[str, str] = {
    "roads.json": '[out:json][timeout:120];(way["highway"~"^(trunk|primary|secondary|tertiary|'
    f'unclassified|residential|living_street|pedestrian)$"]{BOX};);out geom qt;',
    "green.json": '[out:json][timeout:120];(relation["natural"="water"]["name"="River Thames"]'
    f'(51.48,-0.19,51.55,-0.06);way["natural"="water"]{BOX};way["leisure"="park"]{BOX};'
    f'relation["natural"="water"]{BOX};);out geom qt;',
}

type Point = tuple[float, float]


class Road(StrEnum):
    """How big a road is, which sets the width of its line."""

    MAIN = "main"
    MIDDLE = "middle"
    SMALL = "small"


ROAD_OF: dict[str, Road] = {
    "trunk": Road.MAIN,
    "primary": Road.MAIN,
    "secondary": Road.MIDDLE,
    "tertiary": Road.MIDDLE,
}


class London(BaseModel):
    """What the cover shows, in page units: each shape is x, y, x, y and so on."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    roads: dict[Road, list[list[int]]]
    water: list[list[int]]
    parks: list[list[int]]


class Place(BaseModel):
    """A point of an Overpass answer."""

    lon: float
    lat: float


class Member(BaseModel):
    """A way that belongs to a relation, such as one stretch of a river bank."""

    role: str = ""
    geometry: list[Place] = Field(default_factory=list)


class Element(BaseModel):
    """A way or a relation of an Overpass answer, with the few fields that we read."""

    type: str
    tags: dict[str, str] = Field(default_factory=dict)
    geometry: list[Place] = Field(default_factory=list)
    members: list[Member] = Field(default_factory=list)


class Answer(BaseModel):
    """What the Overpass API sends back."""

    elements: list[Element]


def project(places: Iterable[Place]) -> list[Point]:
    """Degrees to page units. The map is small enough for a plain linear scale."""
    return [
        ((p.lon - WEST) / SPAN_LON * WIDTH, (NORTH - p.lat) / SPAN_LAT * HEIGHT) for p in places
    ]


def join(ways: list[list[Point]]) -> list[list[Point]]:
    """Join lines that meet end to end, so that each long street or shore is one line."""
    left = [w for w in ways if len(w) > 1]
    ends: dict[Point, list[int]] = {}
    for i, w in enumerate(left):
        ends.setdefault(w[0], []).append(i)
        ends.setdefault(w[-1], []).append(i)
    used = [False] * len(left)

    def take(point: Point) -> list[Point] | None:
        """An unused line that touches `point`, turned to start there."""
        for i in ends[point]:
            if not used[i]:
                used[i] = True
                return left[i] if left[i][0] == point else left[i][::-1]
        return None

    joined: list[list[Point]] = []
    for i, w in enumerate(left):
        if used[i]:
            continue
        used[i] = True
        chain = list(w)
        while chain[0] != chain[-1] and (more := take(chain[-1])):
            chain += more[1:]
        while chain[0] != chain[-1] and (more := take(chain[0])):
            chain = more[:0:-1] + chain
        joined.append(chain)
    return joined


def on_page(point: Point) -> bool:
    x, y = point
    return -MARGIN <= x <= WIDTH + MARGIN and TOP - MARGIN <= y <= HEIGHT + MARGIN


def cut(line: list[Point]) -> list[list[Point]]:
    """The runs of `line` on the page, each with the point before it and the point after it."""
    runs: list[list[Point]] = []
    run: list[Point] = []
    for a, b in itertools.pairwise(line):
        if on_page(a) or on_page(b):
            run = run or [a]
            run.append(b)
        elif run:
            runs.append(run)
            run = []
    return [*runs, run] if run else runs


def cut_area(ring: list[Point]) -> list[Point]:
    """The part of a closed shape that lies on the page (Sutherland and Hodgman's method)."""
    edges = ((0, -MARGIN, 1), (0, WIDTH + MARGIN, -1), (1, TOP - MARGIN, 1),
             (1, HEIGHT + MARGIN, -1))  # fmt: skip
    for axis, limit, side in edges:
        kept: list[Point] = []
        for a, b in zip(ring[-1:] + ring[:-1], ring, strict=True):
            da, db = (a[axis] - limit) * side, (b[axis] - limit) * side
            if (da < 0) != (db < 0):
                t = da / (da - db)
                kept.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if db >= 0:
                kept.append(b)
        ring = kept
    return ring


def distance(p: Point, a: Point, b: Point) -> float:
    """From `p` to the line through `a` and `b`, or to `a` when they are one point."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    size = math.hypot(dx, dy)
    if size == 0:
        return math.dist(p, a)
    return abs(dx * (p[1] - a[1]) - dy * (p[0] - a[0])) / size


def simplify(line: list[Point]) -> list[Point]:
    """Drop each point within `TOLERANCE` of the line that is left (Douglas and Peucker)."""
    keep = {0, len(line) - 1}
    stack = [(0, len(line) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        away = {i: distance(line[i], line[a], line[b]) for i in range(a + 1, b)}
        far = max(away, key=lambda i: away[i])
        if away[far] > TOLERANCE:
            keep.add(far)
            stack += [(a, far), (far, b)]
    return [line[i] for i in sorted(keep)]


def flat(line: list[Point]) -> list[int]:
    return [round(value) for point in line for value in point]


def area(ring: list[Point]) -> list[int]:
    """A closed shape, cut to the page; empty when it is off the page or too small to see."""
    inside = cut_area(ring)
    shape = simplify(inside) if inside else []
    return flat(shape) if len(shape) > 2 else []


def reduce(roads: Answer, green: Answer) -> London:
    """What the cover needs, from the answers to the two `QUERIES`."""
    by_size: dict[Road, list[list[Point]]] = {size: [] for size in Road}
    for e in roads.elements:
        by_size[ROAD_OF.get(e.tags["highway"], Road.SMALL)].append(project(e.geometry))
    water: list[list[int]] = []
    parks: list[list[int]] = []
    for e in green.elements:
        if e.type == "way":
            shapes = parks if e.tags.get("leisure") == "park" else water
            shapes.append(area(project(e.geometry)))
        else:
            outer = [project(m.geometry) for m in e.members if m.role == "outer"]
            water += [area(ring) for ring in join(outer)]
    return London(
        roads={
            size: [flat(simplify(run)) for line in join(ways) for run in cut(line)]
            for size, ways in by_size.items()
        },
        water=[w for w in water if w],
        parks=[p for p in parks if p],
    )


def load(root: Path) -> London:
    return London.model_validate_json((root / DATA).read_text(encoding="utf-8"))


def main() -> int:
    """Usage: `python -m ecmedia.london FOLDER`, with the answers to `QUERIES` in it."""
    parser = argparse.ArgumentParser(description="Make the cover's street data from OpenStreetMap")
    parser.add_argument("folder", type=Path, help=f"holds {' and '.join(QUERIES)}")
    folder: Path = parser.parse_args().folder
    roads, green = (
        Answer.model_validate_json((folder / name).read_text(encoding="utf-8")) for name in QUERIES
    )
    # One shape on each line, so that a change to the data gives a readable diff.
    content = reduce(roads, green).model_dump_json().replace("],[", "],\n[")
    DATA.write_text(content + "\n", encoding="utf-8")
    print(f"{DATA}: {len(content) // 1000} kB", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
