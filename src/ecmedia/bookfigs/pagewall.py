"""One sheet of paper on a wall, with three words on it.

Stone Librande told a team that everything which moves through a city comes out of a source and
ends up in a sink. The idea and the words are his; the drawing is ours. The tower follows the
common one of American towns, a round-bottomed tank on braced legs with a pipe down the middle.
"""

import math

from ecmedia.bookfigs.cities import house
from ecmedia.bookfigs.draw import INK, ORANGE, WHITE, Anchor, Weight, arrow, circle, rect, text
from ecmedia.bookfigs.solid import (
    CHALK,
    FLAME,
    STEEL,
    Finish,
    Shade,
    Solid,
    cylinder,
    lathe,
    smooth,
    tube,
)
from ecmedia.bookfigs.view import View

WALL, WALL_SHADE = "#d9dee3", "#bcc5cd"
WATER = Shade(top="#7cc3d6", left="#3f9db8", right="#22728c")
WIDE, HIGH = 253.0, 206.0
MARGIN = 9.0


def water_tower() -> list[Solid]:
    """The tank is 2.4 wide and its bottom hangs 3.4 over the ground."""
    side = [(0.12, 3.4), (0.7, 3.5), (1.05, 3.8), (1.2, 4.2)]
    tank = [*smooth(side), (1.2, 5.3), (1.3, 5.3), (1.3, 5.38)]
    roof = [(1.3, 5.38), (0.12, 6.1), (0.12, 6.3), (0.0, 6.35)]
    out = [
        lathe(tank, WATER, finish=Finish.GLOSS),
        lathe(roof, STEEL),
        cylinder(0, 0, 0, 0.13, 3.4, STEEL),
    ]
    feet = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
    for k, (x, y) in enumerate(feet):
        out.append(tube([(1.5 * x, 1.5 * y, 0), (1.1 * x, 1.1 * y, 4.1)], 0.075, STEEL, count=8))
        u, v = feet[(k + 1) % 4]
        out.append(tube([(1.3 * x, 1.3 * y, 2.0), (1.3 * u, 1.3 * v, 2.0)], 0.045, STEEL, count=6))
    return out


def drop() -> list[Solid]:
    """A drop of water, 1 high."""
    side = [
        (0.0, 0.0),
        (0.2, 0.04),
        (0.33, 0.2),
        (0.34, 0.38),
        (0.22, 0.62),
        (0.08, 0.86),
        (0.0, 1.0),
    ]
    return [lathe(smooth(side), WATER, finish=Finish.GLOSS)]


def _sheet() -> str:
    """Where the water is, the water on its way, and where it ends."""
    foot = 126.0
    tower = water_tower()
    out = View(scale=15.2, cx=48, cy=foot - 6, outer=1.1, inner=0.6).draw(tower)
    out += arrow(88, foot - 22, 166, foot - 22, INK, 2.6)
    for x in (102, 127, 152):
        out += View(scale=21, cx=x, cy=foot - 34, outer=1.1).draw(drop())
    home = house(0, 0, 1.5, CHALK, FLAME)
    out += View(scale=25, cx=191, cy=foot - 26, outer=1.1, inner=0.6).draw(home)
    for x, word in ((48, "SOURCE"), (128, "AGENT"), (197, "SINK")):
        out += text(x, 164, word, 17.5, INK, Anchor.MIDDLE, Weight.BOLD)
    return out


def three_words(x: float, y: float) -> str:
    """The sheet on its piece of wall, whose upper left corner is at (x, y)."""
    wide, high = WIDE - 2 * MARGIN, HIGH - 2 * MARGIN
    out = rect(0, 0, WIDE, HIGH, WALL, rx=0)
    out += rect(MARGIN + 2, MARGIN + 2, wide, high, WALL_SHADE, rx=0)
    out += rect(MARGIN, MARGIN, wide, high, WHITE, INK, 1, rx=0)
    for px in (MARGIN + 7, WIDE - MARGIN - 7):
        for py in (MARGIN + 7, HIGH - MARGIN - 7):
            out += circle(px + 1.2, py + 1, 3.2, WALL_SHADE) + circle(px, py, 3.2, ORANGE, INK, 0.9)
    out += f'<g transform="translate({MARGIN:g} {MARGIN:g})">{_sheet()}</g>'
    return f'<g transform="translate({x:g} {y:g})">{out}</g>'
