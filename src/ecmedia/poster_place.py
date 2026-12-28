"""Draw the elegance poster: three designs in which a place says what a thing is.

Each panel has the same parts: a name, what a person would say about the design,
what it was like before on the left, and the design on the right. The pictures
hold the same things on both sides, so the only change is where they sit. For
example, the 28 elements in the heap are the 28 filled squares of the table, and
the three orange squares are those that Mendeleev left empty in 1869 and that
were found by 1886.

The element names and the years come from `media/poster/data/elements.csv`. The
rail network is invented, and one list of stations gives both of its drawings.
"""

import csv
import random
import sys
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.poster import DATA, group_of, period_of
from ecmedia.poster_kit import (
    GROUND,
    INK,
    KNOWN,
    MARGIN,
    MUTED,
    PANEL,
    ROOM,
    SLOT,
    SOFT,
    TILE,
    UNKNOWN,
    Anchor,
    Face,
    bold,
    page,
    rect,
    text,
)

POSTER = Path("media/poster/elegance.svg")
PANEL_HEIGHT, PANEL_STEP, FIRST_PANEL = 334.0, 350.0, 170.0
# The left edges of the two pictures, their top below the panel's edge, and the arrow between.
BEFORE_X, AFTER_X, PICTURE_Y, ARROW_X = MARGIN + 28, 432.0, 136.0, 312.0


class Place(BaseModel):
    """One 4: its Roman numeral, its name, and how many places it is from the right."""

    model_config = ConfigDict(frozen=True)

    roman: str
    name: str
    zeros: int


PLACES = (
    Place(roman="CD", name="four hundred", zeros=2),
    Place(roman="XL", name="forty", zeros=1),
    Place(roman="IV", name="four", zeros=0),
)
COLUMN_NAMES = ("hundreds", "tens", "ones")


class Station(BaseModel):
    """A stop of the invented network, where it lies in the city and where the map puts it."""

    model_config = ConfigDict(frozen=True)

    city: tuple[float, float]
    diagram: tuple[float, float]


class Line(BaseModel):
    model_config = ConfigDict(frozen=True)

    color: str
    stops: tuple[str, ...]


STATIONS = {
    "a": Station(city=(0, 58), diagram=(0, 3)),
    "b": Station(city=(46, 82), diagram=(2, 3)),
    "c": Station(city=(70, 74), diagram=(4, 3)),
    "d": Station(city=(86, 94), diagram=(6, 3)),
    "e": Station(city=(102, 84), diagram=(8, 3)),
    "f": Station(city=(116, 104), diagram=(10, 3)),
    "g": Station(city=(134, 92), diagram=(12, 3)),
    "h": Station(city=(192, 128), diagram=(15, 3)),
    "i": Station(city=(18, 158), diagram=(1, 6)),
    "j": Station(city=(56, 108), diagram=(2.5, 4.5)),
    "k": Station(city=(80, 52), diagram=(5.5, 1.5)),
    "l": Station(city=(98, 40), diagram=(7, 0)),
    "m": Station(city=(112, 52), diagram=(9.25, 0)),
    "n": Station(city=(130, 34), diagram=(11.5, 0)),
    "o": Station(city=(172, 4), diagram=(13.75, 0)),
    "p": Station(city=(64, 164), diagram=(5, 6)),
    "q": Station(city=(92, 134), diagram=(7, 6)),
    "r": Station(city=(108, 142), diagram=(9, 6)),
    "s": Station(city=(124, 122), diagram=(10.5, 4.5)),
    "t": Station(city=(150, 62), diagram=(13.75, 1.25)),
}
YELLOW = "#ffd166"
LINES = (
    Line(color=UNKNOWN, stops=tuple("abcdefgh")),
    Line(color=KNOWN, stops=tuple("ijcklmno")),
    Line(color=YELLOW, stops=tuple("pqrsgto")),
)
DIAGRAM_UNIT = 28.5

# The rows of the table that the poster shows, and the last year of Mendeleev's gaps.
ROWS = (2, 3, 4)
TABLE_YEAR = 1869
CELL_WIDTH, CELL_HEIGHT, SPACE, HEAP_PITCH = 26.5, 40.0, 1.5, 27.0
# What a viewer sees when a small piece goes into water.
IN_WATER = {"Li": "Li fizzes", "Na": "Na fizzes harder", "K": "K catches fire"}


class Square(BaseModel):
    """A square of the table: its element, its place, and the year when it was found."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    name: str
    row: int
    column: int
    # None for an element that has been known since ancient times.
    found: int | None

    @property
    def was_empty(self) -> bool:
        return self.found is not None and self.found > TABLE_YEAR


def load_squares(root: Path) -> list[Square]:
    """The elements of the shown rows, without the noble gases, which had no column in 1869."""
    with (root / DATA).open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    squares = []
    for row in rows:
        number = int(row["AtomicNumber"])
        period, group = period_of(number), group_of(number)
        if period not in ROWS or group is None or group == 18:
            continue
        year = row["YearDiscovered"]
        found = None if year == "Ancient" else int(year)
        squares.append(
            Square(symbol=row["Symbol"], name=row["Name"], row=period, column=group, found=found)
        )
    return squares


def _panel(
    index: int, name: str, year: str, says: tuple[str, str], arrow_y: float, before: str, after: str
) -> str:
    """One design. The two pictures are drawn from their own top left corners."""
    y = FIRST_PANEL + index * PANEL_STEP
    arrow = (
        f'<path d="M{ARROW_X:g} {y + PICTURE_Y + arrow_y:g} h38 m-13 -12 l13 12 l-13 12" '
        f'fill="none" stroke="{MUTED}" stroke-width="5" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return "".join(
        [
            rect(MARGIN, y, ROOM, PANEL_HEIGHT, PANEL, 16),
            bold(BEFORE_X, y + 46, name, 30),
            text(MARGIN + ROOM - 28, y + 46, year, 26, MUTED, anchor=Anchor.END),
            *(
                text(BEFORE_X, y + 80 + i * 28, line, 21, SOFT, room=ROOM - 56)
                for i, line in enumerate(says)
            ),
            f'<g transform="translate({BEFORE_X:g} {y + PICTURE_Y:g})">{before}</g>',
            arrow,
            f'<g transform="translate({AFTER_X:g} {y + PICTURE_Y:g})">{after}</g>',
        ]
    )


def _romans() -> str:
    return "".join(
        bold(95, 54 + i * 60, place.roman, 50, MUTED, Anchor.MIDDLE, Face.SERIF)
        for i, place in enumerate(PLACES)
    )


def _place_value() -> str:
    """The same 4 in three rows, one place further to the right in each."""
    width, height, step = 80.0, 54.0, 60.0
    parts = [
        text(i * (width + 6) + width / 2, 0, name, 16, KNOWN, anchor=Anchor.MIDDLE)
        for i, name in enumerate(COLUMN_NAMES)
    ]
    for i, place in enumerate(PLACES):
        y, digits = 10 + i * step, "4" + "0" * place.zeros
        for j, digit in enumerate(digits.rjust(len(COLUMN_NAMES))):
            x, four = j * (width + 6), digit == "4"
            parts.append(rect(x, y, width, height, TILE if four else SLOT, 8))
            if digit != " ":
                fill = INK if four else MUTED
                parts.append(bold(x + width / 2, y + 42, digit, 42, fill, Anchor.MIDDLE))
        parts.append(text(3 * (width + 6) + 16, y + 37, place.name, 28))
    return "".join(parts)


def curve(points: list[tuple[float, float]]) -> str:
    """A smooth path through the points (Catmull-Rom), as a real tunnel would wind."""
    padded = [points[0], *points, points[-1]]
    path = f"M{points[0][0]:g} {points[0][1]:g}"
    for before, start, end, after in zip(padded, padded[1:], padded[2:], padded[3:], strict=False):
        path += (
            f" C{start[0] + (end[0] - before[0]) / 6:.1f} {start[1] + (end[1] - before[1]) / 6:.1f}"
            f" {end[0] - (after[0] - start[0]) / 6:.1f} {end[1] - (after[1] - start[1]) / 6:.1f}"
            f" {end[0]:g} {end[1]:g}"
        )
    return path


def _track(path: str, color: str, width: float) -> str:
    return (
        f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width:g}" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _stop(x: float, y: float, lines: int, radius: float) -> str:
    """A stop; one where you can change lines is a larger ring."""
    size = radius * 1.5 if lines > 1 else radius
    return (
        f'<circle cx="{x:g}" cy="{y:g}" r="{size:g}" fill="{INK}" stroke="{GROUND}" '
        f'stroke-width="{size * 0.45:g}"/>'
    )


def _lines_at(stop: str) -> int:
    return sum(stop in line.stops for line in LINES)


def _city() -> str:
    return "".join(
        [
            *(_track(curve([STATIONS[s].city for s in ln.stops]), ln.color, 5) for ln in LINES),
            *(_stop(*station.city, _lines_at(key), 4.2) for key, station in STATIONS.items()),
            text(0, 14, "A made-up city", 17, MUTED),
        ]
    )


def _diagram() -> str:
    places = {
        key: (s.diagram[0] * DIAGRAM_UNIT + 10, s.diagram[1] * DIAGRAM_UNIT + 4)
        for key, s in STATIONS.items()
    }
    return "".join(
        [
            *(
                _track(
                    "M" + " L".join(f"{places[s][0]:g} {places[s][1]:g}" for s in ln.stops),
                    ln.color,
                    10,
                )
                for ln in LINES
            ),
            *(_stop(*place, _lines_at(key), 7) for key, place in places.items()),
            text(0, 20, "The same city,", 17, MUTED),
            text(0, 42, "drawn his way", 17, MUTED),
        ]
    )


def _heap(squares: list[Square]) -> str:
    """The known elements as tiles tipped into a pile: 7 at the bottom, 1 at the top."""
    known = [s.symbol for s in squares if not s.was_empty]
    # A fixed seed, so that the committed poster is always the same pile.
    chance = random.Random(1869)
    chance.shuffle(known)
    parts, layer = [], 7
    while known:
        y = (layer - 1) * HEAP_PITCH + 6
        for i in range(min(layer, len(known))):
            x = 92 + (i - (layer - 1) / 2) * HEAP_PITCH + chance.uniform(-3, 3)
            turn = chance.uniform(-24, 24)
            parts.append(
                f'<g transform="translate({x:.1f} {y + chance.uniform(-2, 2):.1f}) '
                f'rotate({turn:.0f})">{rect(-12, -12, 24, 24, "#35536c", 4)}'
                f"{bold(0, 5, known.pop(), 13, SOFT, Anchor.MIDDLE)}</g>"
            )
        layer -= 1
    return "".join(parts)


def _table(squares: list[Square]) -> str:
    """The same tiles by row and column, with the squares that Mendeleev left empty."""
    parts = [text(-10, 2, "In water,", 17, KNOWN, anchor=Anchor.END)]
    top = 12.0
    for s in squares:
        x, y = (
            (s.column - 1) * (CELL_WIDTH + SPACE),
            top + (s.row - ROWS[0]) * (CELL_HEIGHT + SPACE),
        )
        middle = x + CELL_WIDTH / 2
        if s.was_empty:
            parts += [
                rect(x, y, CELL_WIDTH, CELL_HEIGHT, UNKNOWN, 4),
                bold(middle, y + 30, "?", 28, GROUND, Anchor.MIDDLE),
            ]
            continue
        first = s.symbol in IN_WATER
        parts += [
            rect(x, y, CELL_WIDTH, CELL_HEIGHT, KNOWN if first else TILE, 4),
            bold(middle, y + 26, s.symbol, 14.5, GROUND if first else INK, Anchor.MIDDLE),
        ]
        if first:
            parts.append(text(-10, y + 26, IN_WATER[s.symbol], 17, KNOWN, anchor=Anchor.END))
    return "".join(parts) + _found(squares, top + 3 * (CELL_HEIGHT + SPACE) + 20)


def _found(squares: list[Square], y: float) -> str:
    """The name and the year of what filled each empty square, under the square."""
    labels = []
    for s in (s for s in squares if s.was_empty):
        x = (s.column - 1) * (CELL_WIDTH + SPACE)
        # Gallium and germanium are side by side, so gallium's label goes to the left.
        edge, anchor = (
            (x + CELL_WIDTH - 14, Anchor.END) if s.symbol == "Ga" else (x + 8, Anchor.START)
        )
        labels += [
            bold(edge, y, s.name.lower(), 17, UNKNOWN, anchor),
            text(edge, y + 21, f"found {s.found}", 16, UNKNOWN, anchor=anchor),
        ]
    return "".join(labels)


def draw(squares: list[Square]) -> str:
    closing = FIRST_PANEL + 3 * PANEL_STEP + 48
    return page(
        bold(MARGIN, 100, "Everything in its place", 72),
        text(MARGIN, 143, "Three old designs that still work.", 26, MUTED),
        _panel(
            0,
            "Numbers",
            "",
            (
                "The Romans needed different letters for 400, 40 and 4.",
                "We write the same 4 and just change its place.",
            ),
            86,
            _romans(),
            _place_value(),
        ),
        _panel(
            1,
            "The Tube map",
            "Harry Beck, 1931",
            (
                "The next dot is your next stop, and where two lines meet you can change.",
                "He left out how far apart the stations really are.",
            ),
            86,
            _city(),
            _diagram(),
        ),
        _panel(
            2,
            "The periodic table",
            f"Dmitri Mendeleev, {TABLE_YEAR}",
            (
                "Elements in the same column behave alike. He left squares empty and said",
                "what was missing. These three turned up later.",
            ),
            44,
            _heap(squares),
            _table(squares),
        ),
        bold(MARGIN, closing, "Where a thing sits tells you what it is,", 44),
        bold(MARGIN, closing + 58, "so nobody has to write it down.", 44),
    )


def main() -> int:
    root = Path.cwd()
    (root / POSTER).write_text(draw(load_squares(root)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
