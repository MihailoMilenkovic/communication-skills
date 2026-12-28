"""The poster of The Faithful Map: its eleven designs on one line, like the stops of a train.

It is 2000 x 1414 units, the shape of a spread and of a sheet of A3, with the fold at 1000. In the
book a unit is 0.148 mm. The old prints are linked, so an SVG viewer needs `scans/` beside it.
"""

from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.cockpit import Knobs, controls
from ecmedia.bookfigs.draw import (
    EMBER,
    INK,
    LAGOON,
    MUTED,
    ORANGE,
    TEAL,
    WHITE,
    Anchor,
    Draw,
    Weight,
    circle,
    line,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.hangul import letter
from ecmedia.bookfigs.making import half_built_ducks
from ecmedia.bookfigs.maps import minard_band
from ecmedia.bookfigs.mouth import cut_head
from ecmedia.bookfigs.signs import map_board
from ecmedia.bookfigs.valve import dark_lamp
from ecmedia.bookfigs.view import View

WIDTH, HEIGHT = 2000, 1414
# The box of a picture, and where the boxes start. Nothing stands within 85 units of the fold.
WIDE, HIGH = 415.0, 272.0
COLUMNS = (62.0, 500.0, 1085.0, 1523.0)
ROWS = (58.0, 500.0, 942.0)
# From the top of a box to the line under it.
LINE = 297.0
SCANS = "../../scans"


def _scan(name: str, size: tuple[float, float], crop: tuple[float, float, float, float]) -> str:
    """A part of an old print, `crop` (x, y, wide, high) of its `size`, as large as it goes."""
    x, y, w, h = crop
    k = min(WIDE / w, HIGH / h)
    left = (WIDE - w * k) / 2
    frame = rect(left, 0, w * k, h * k, WHITE, rx=0)
    mark = name.split(".")[0]
    return (
        f'<clipPath id="{mark}">{frame}</clipPath><g clip-path="url(#{mark})">'
        f'<image href="{SCANS}/{name}" x="{left - x * k:.1f}" y="{-y * k:.1f}" '
        f'width="{size[0] * k:.1f}" height="{size[1] * k:.1f}"/></g>'
    )


def _bent(points: tuple[tuple[float, float], ...], colour: str, width: float) -> str:
    """A line with round bends."""
    d = "M" + " L".join(f"{x:g},{y:g}" for x, y in points)
    return path(d, "none", colour, width)


# An underground of our own, in Beck's way: lines that run straight or at 45 degrees.
TRACKS: tuple[tuple[str, tuple[tuple[float, float], ...]], ...] = (
    ("#d62f2f", ((0, 96), (130, 96), (170, 136), (415, 136))),
    ("#1f5fbf", ((60, 0), (60, 60), (136, 136), (136, 272))),
    (INK, ((290, 0), (290, 200), (220, 270))),
    ("#e0a100", ((0, 226), (330, 226), (415, 141))),
    ("#1a7f4b", ((180, 0), (180, 90), (226, 136), (316, 226), (415, 226))),
)
STOPS = ((36, 96), (96, 96), (60, 36), (180, 44), (290, 44), (290, 90), (252, 136), (356, 136),
         (36, 226), (86, 226), (374, 182), (374, 226))  # fmt: skip
CHANGES = ((136, 136), (226, 136), (290, 136), (136, 226), (264, 226), (316, 226), (96, 96))


def _underground(root: Path) -> str:
    river = ((0, 176), (76, 176), (110, 210), (236, 210), (268, 178), (415, 178))
    out = _bent(river, "#bcdcea", 24)
    for colour, points in TRACKS:
        out += _bent(points, colour, 11)
    for x, y in STOPS:
        out += circle(x, y, 4.2, WHITE)
    for x, y in CHANGES:
        out += circle(x, y, 9.5, WHITE, INK, 4)
    frame = f'<clipPath id="under">{rect(0, 0, WIDE, HIGH, WHITE, rx=0)}</clipPath>'
    return f'{frame}<g clip-path="url(#under)">{out}</g>'


def _army(root: Path) -> str:
    """Wider than its box: the next picture, which is narrow, stands further to the right."""
    out = f'<g transform="translate(-8 74) scale(0.242)">{minard_band()}</g>'
    out += text(0, 70, "422,000 set out", 27, "#7a3d2e", weight=Weight.BOLD)
    out += text(480, 70, "Moscow", 27, INK, Anchor.END, Weight.BOLD)
    return out + text(0, 262, "10,000 came back", 27, INK, weight=Weight.BOLD)


def _spiral(root: Path) -> str:
    return f'<g transform="translate(-42 0)">{_dubois()}</g>'


def _dubois() -> str:
    return _scan("dubois-spiral.jpg", (1600, 1956), (270, 430, 1060, 1350))


def _sign(root: Path) -> str:
    out = rect(0, 0, 70, 49, "#1d5fae", INK, 0.3, rx=3.5)
    return f'<g transform="translate(18 1) scale(5.4)">{out}{map_board(70, 49)}</g>'


def _tongue(root: Path) -> str:
    out = f'<g transform="translate(24 0) scale(0.358)">{cut_head("n")}</g>'
    return out + letter("n", 262, 62, 130, 130, INK, 24)


def _knobs(root: Path) -> str:
    return controls(View(scale=16.6, cx=163, cy=78, outer=1.6, inner=0.9), Knobs.TOLD_APART)


def _bricks(root: Path) -> str:
    return half_built_ducks(22.5, 52, 92)


def _street(root: Path) -> str:
    """The pump is at (1272, 1488) on the scan."""
    out = _scan("snow-1855.png", (2400, 2886), (800, 1150, 960, 629))
    return out + circle((1272 - 800) * 0.4323, (1488 - 1150) * 0.4323, 19, "none", ORANGE, 7)


# The middle of the table of 1871, where a family is a column. None is a place that he left empty.
TILES: tuple[tuple[str | None, ...], ...] = (
    ("Mg", "Al", "Si", "P", "S"),
    ("Zn", None, None, "As", "Se"),
    ("Cd", "In", "Sn", "Sb", "Te"),
)


def _table(root: Path) -> str:
    size, gap, out = 78.0, 6.0, ""
    for r, row in enumerate(TILES):
        for c, symbol in enumerate(row):
            x, y = c * (size + gap), 11 + r * (size + gap)
            hole = symbol is None
            out += rect(x, y, size, size, ORANGE if hole else LAGOON, rx=6)
            out += text(x + size / 2, y + 53, symbol or "?", 40, INK if hole else WHITE,
                        Anchor.MIDDLE, Weight.BOLD)  # fmt: skip
    return out


def _cup(root: Path) -> str:
    return _scan("kepler-1597.jpg", (1000, 1282), (0, 48, 1000, 830))


def _lamp(root: Path) -> str:
    return dark_lamp(View(scale=40, cx=184, cy=190, outer=1.8, inner=1.0))


class Stop(BaseModel):
    """One design: its picture, its name and two short lines."""

    model_config = ConfigDict(frozen=True)

    picture: Callable[[Path], str]
    name: str
    kept: str
    left_out: str
    # A design that went wrong shows one thing, and not another.
    wrong: bool = False


STOPS_ON_THE_LINE: tuple[Stop, ...] = (
    Stop(picture=_underground, name="The Underground map", kept="the stations in order",
         left_out="the streets, the distances"),
    Stop(picture=_army, name="Napoleon\u2019s army", kept="the men still walking",
         left_out="the battles, and Napoleon"),
    Stop(picture=_spiral, name="Where black Georgians lived", kept="city next to country",
         left_out="all the other numbers"),
    Stop(picture=_sign, name="The motorway sign", kept="the shape of the junction",
         left_out="the bridge and the fields"),
    Stop(picture=_tongue, name="The Korean letter n", kept="the line that the tongue makes",
         left_out="the lips and thirty-two teeth"),
    Stop(picture=_knobs, name="Two switches in a bomber", kept="the shape of a wheel, of a flap",
         left_out="any word to read"),
    Stop(picture=_bricks, name="The building instructions", kept="where each brick goes",
         left_out="the shadows, and every word"),
    Stop(picture=_street, name="The cholera map", kept="the house of each death",
         left_out="the names, ages and days"),
    Stop(picture=_table, name="The table of the elements", kept="the weight and the family",
         left_out="the colour and all the rest"),
    Stop(picture=_cup, name="Kepler\u2019s planets", kept="why there are six planets",
         left_out="that there are more", wrong=True),
    Stop(picture=_lamp, name="The lamp at Three Mile Island", kept="that the power was off",
         left_out="that the valve was open", wrong=True),
)  # fmt: skip
# The parts of the book, by the number of the first stop of each, and how wide the words are.
PARTS = {
    1: ("Keep one thing", 171),
    4: ("Give it the same shape", 255),
    8: ("Now it tells you something new", 355),
    10: ("Beautiful isn\u2019t the same as true", 350),
}  # fmt: skip


def _stop(number: int, stop: Stop, x: float, y: float, root: Path) -> str:
    out = f'<g transform="translate({x:g} {y:g})">{stop.picture(root)}</g>'
    at = y + LINE
    if number in PARTS:
        words, long = PARTS[number]
        out += rect(x + 12, at - 19, long + 62, 38, INK, rx=19)
        out += text(x + 54, at + 7.5, words, 22.5, WHITE, weight=Weight.BOLD)
    out += circle(x + 19, at, 21, WHITE, INK, 6)
    out += text(x + 19, at + 8, str(number), 22, INK, Anchor.MIDDLE, Weight.BOLD)
    out += text(x, at + 58, stop.name, 27, INK, weight=Weight.BOLD)
    first, second = ("SHOWED", "DIDN\u2019T SHOW") if stop.wrong else ("KEPT", "LEFT OUT")
    aside = 142 if stop.wrong else 102
    for k, (label, words, colour) in enumerate(
        ((first, stop.kept, TEAL), (second, stop.left_out, EMBER if stop.wrong else MUTED))
    ):
        base = at + 88 + 28 * k
        out += text(x, base, label, 17.5, colour, weight=Weight.BOLD)
        out += text(x + aside, base, words, 21, INK)
    return out


def poster(root: Path) -> str:
    """The title, and then the stops in rows of two on each page."""
    out = ""
    for left, right in ((COLUMNS[0], COLUMNS[1] + WIDE), (COLUMNS[2], COLUMNS[3] + WIDE)):
        for y in ROWS:
            out += line(left + 4, y + LINE, right, y + LINE, INK, 10)
    x, y = COLUMNS[0], ROWS[0]
    for k, words in enumerate(("The", "Faithful", "Map")):
        out += text(x - 5, y + 74 + 82 * k, words, 92, INK, weight=Weight.BOLD)
    out += rect(x, y + LINE - 22, 14, 44, INK, rx=2)
    out += text(x, y + LINE + 58, "Eleven designs:", 27, INK, weight=Weight.BOLD)
    out += text(x, y + LINE + 88, "what each of them kept,", 21, INK)
    out += text(x, y + LINE + 116, "and what it left out", 21, INK)
    places = [(x, y) for page in (COLUMNS[:2], COLUMNS[2:]) for y in ROWS for x in page][1:]
    # The army needs more width than the spiral beside it.
    places[2] = (places[2][0] + 90, places[2][1])
    for number, (stop, (x, y)) in enumerate(zip(STOPS_ON_THE_LINE, places, strict=True), 1):
        out += _stop(number, stop, x, y, root)
    return svg(WIDTH, HEIGHT, rect(0, 0, WIDTH, HEIGHT, WHITE, rx=0), out)


FIGURES: dict[str, Draw] = {"poster.svg": poster}
