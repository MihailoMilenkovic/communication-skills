"""Figure: the battlefield of Balaklava as a model, seen by the man on the hill and the man below.

It's a model of cut boards, simplified from the maps of the time, with north to the upper right. On
the left are the heights where Lord Raglan stood, some 200 metres over the plain. The low ridge with
its forts lies in front, and the hills with Russian guns on them behind. The heights are much
exaggerated. A unit is about 130 metres.
"""

import math
from dataclasses import replace
from pathlib import Path

from ecmedia.bookfigs.draw import (
    EMBER,
    INK,
    ORANGE,
    TEAL,
    WHITE,
    Anchor,
    Draw,
    Weight,
    arrow,
    line,
    svg,
    text,
)
from ecmedia.bookfigs.solid import (
    FLAME,
    IRON,
    LAWN,
    Axis,
    Outline,
    Point,
    Shade,
    Solid,
    box,
    curve,
    lathe,
    moved,
    person,
    prism,
    tube,
)
from ecmedia.bookfigs.view import View, shadow

LONG, DEEP = 32.0, 21.0
BOARD = Shade(top="#eef1ea", left="#c9d2c0", right="#aab59f")
RIDGE = Shade(top="#fbe3d3", left="#e3bfa6", right="#c39c82")
# The nine guns in the four forts on the ridge: (x, y).
FORTS = (
    (8.6, 15.6),
    (10.2, 15.9),
    (14.2, 16.2),
    (15.8, 16.0),
    (19.6, 16.2),
    (21.2, 16.0),
    (24.8, 16.4),
    (26.3, 16.0),
    (27.8, 16.4),
)
# The Russian guns at the end of the valley, and those on the hills to the north of it.
BATTERY = ((30.2, 7.4), (30.2, 9.0), (30.2, 10.6), (30.2, 12.2))
HILLS = ((17.0, 3.6), (19.4, 3.9), (21.8, 3.6))
RAGLAN: Point = (3.4, 11.6, 6.0)
LUCAN: Point = (9.4, 9.6, 0.0)


def _blob(points: Outline) -> Outline:
    """A smooth outline through the points."""
    made = curve([(x, y, 0) for x, y in [*points, points[0], points[1]]], 5)
    return [(x, y) for x, y, _ in made[5:-5]]


def _inset(outline: Outline, by: float) -> Outline:
    """The outline pulled in towards its middle."""
    cx, cy = (sum(p[k] for p in outline) / len(outline) for k in (0, 1))
    out = []
    for x, y in outline:
        far = math.hypot(x - cx, y - cy)
        out.append((cx + (x - cx) * (1 - by / far), cy + (y - cy) * (1 - by * 0.6 / far)))
    return out


def ground(ridge: Shade) -> list[Solid]:
    """The base, the heights in the west, the hills in the north and the ridge."""
    out = [box(0, 0, -1.0, LONG, DEEP, 1.0, LAWN)]
    # The edge of the heights wanders from north to south, and each board stands back a little.
    for k in range(6):
        edge = [(6.6 - 0.45 * k + 0.35 * math.sin(1.1 * i + 0.4), DEEP * i / 14) for i in range(15)]
        out.append(prism([(0.0, 0.0), *edge, (0.0, DEEP)], Axis.Z, k, k + 1.0, BOARD))
    north = [
        (11.0, 1.4),
        (14.0, 0.5),
        (20.0, 0.3),
        (26.0, 0.8),
        (27.4, 2.6),
        (24.0, 4.6),
        (18.0, 5.0),
        (12.6, 4.0),
    ]
    for k in range(3):
        out.append(
            prism(_blob(_inset(north, 1.0 * k + 0.01)), Axis.Z, 0.7 * k, 0.7 * (k + 1), BOARD)
        )
    low = [
        (7.4, 15.6),
        (11.0, 14.6),
        (17.0, 14.8),
        (23.0, 14.7),
        (28.6, 14.8),
        (30.2, 16.2),
        (28.0, 17.8),
        (21.0, 17.9),
        (14.0, 17.8),
        (9.0, 17.2),
    ]
    for k in range(2):
        out.append(prism(_blob(_inset(low, 0.9 * k + 0.01)), Axis.Z, 0.7 * k, 0.7 * (k + 1), ridge))
    return out


def _gun(x: float, y: float, z: float, shade: Shade, aim: float) -> list[Solid]:
    """A field gun at the size of a finger nail; `aim` is 1 to point it east and -1 west."""
    parts = [tube([(-0.6 * aim, 0, 0.62), (1.15 * aim, 0, 0.85)], [0.24, 0.16], shade, count=8)]
    parts.append(tube([(-0.2 * aim, 0, 0.5), (-1.4 * aim, 0, 0.08)], 0.12, shade, count=6))
    for side in (-0.5, 0.5):
        rim = [(0.38, -0.06), (0.58, -0.06), (0.58, 0.06), (0.38, 0.06), (0.38, -0.06)]
        parts.append(lathe(rim, shade, count=16).turned(Axis.X, -90).moved(0, side, 0.58))
    return moved(parts, x, y, z)


def _sight(view: View, eye: Point, things: tuple[tuple[float, float], ...], z: float) -> str:
    """What somebody has in view: a thin line to each thing."""
    a = view.at((eye[0], eye[1], eye[2] + 1.5))
    return "".join(line(*a, *view.at((x, y, z + 0.5)), ORANGE, 1.4, "1 5") for x, y in things)


def _model(view: View, hot: str) -> str:
    """The ground with every gun on it; `hot` is the group that is meant."""
    quiet = IRON
    things: list[Solid] = []
    for x, y in FORTS:
        things += _gun(x, y, 1.4, FLAME if hot == "ridge" else quiet, 1)
    for x, y in BATTERY:
        things += _gun(x, y, 0.0, FLAME if hot == "valley" else quiet, -1)
    for x, y in HILLS:
        things += _gun(x, y, 2.1, quiet, 1)
    things += person(*RAGLAN[:2], INK if hot == "ridge" else "#98a4b0", 1.8, RAGLAN[2])
    things += person(*LUCAN[:2], TEAL, 1.8)
    batteries = ((FORTS, 1.4, 1), (BATTERY, 0.0, -1), (HILLS, 2.1, 1))
    casts = [
        shadow([p for x, y in places for p in _gun(x, y, z, quiet, way)], z)
        for places, z, way in batteries
    ]
    fine = replace(view, outer=0.8, inner=0.5)
    return view.draw(
        ground(RIDGE if hot == "ridge" else BOARD), shadow(person(*LUCAN[:2], TEAL, 1.8)), *casts
    ) + fine.draw(things)


def _name(x: float, y: float, name: str, colour: str) -> str:
    """A name over the model, with a white edge that keeps it clear of the lines behind it."""
    words = text(x, y, name, 16, WHITE, Anchor.MIDDLE, Weight.BOLD)
    edge = f'<g stroke="{WHITE}" stroke-width="5" stroke-linejoin="round">{words}</g>'
    return edge + text(x, y, name, 16, colour, Anchor.MIDDLE, Weight.BOLD)


def two_views(root: Path) -> str:
    """The same ground twice: "the guns" from the hill, and "the guns" from the valley."""
    out = text(0, 24, "\u201cThe guns\u201d from the hill", 20, INK, weight=Weight.BOLD)
    upper, lower = View(scale=11.8, cx=228, cy=106), View(scale=11.8, cx=228, cy=524)
    out += _model(upper, "ridge") + _sight(upper, RAGLAN, FORTS, 1.4)
    x, y = upper.at((RAGLAN[0], RAGLAN[1], RAGLAN[2] + 2.0))
    out += _name(x - 8, y - 12, "Raglan", INK)
    x, y = upper.at((16.0, 21.0, 0))
    out += text(x - 62, y + 34, "the nine guns", 17, EMBER, Anchor.END, Weight.BOLD)
    out += text(x - 62, y + 54, "on the ridge", 17, EMBER, Anchor.END, Weight.BOLD)
    a, b = upper.at((LUCAN[0], LUCAN[1], 0.6))
    out += _name(a + 34, b + 4, "Lucan", TEAL)
    out += line(x - 58, y + 28, *upper.at((14.6, 17.6, 0.3)), EMBER, 1.3)
    out += text(0, 446, "\u201cThe guns\u201d from the valley", 20, INK, weight=Weight.BOLD)
    out += _model(lower, "valley")
    # Where Captain Nolan pointed.
    (ax, ay), (bx, by) = lower.at((10.6, 9.6, 1.2)), lower.at((26.6, 9.8, 0.8))
    out += arrow(ax, ay, bx, by, EMBER, 3)
    x, y = lower.at((LUCAN[0], LUCAN[1], 1.9))
    out += _name(x, y - 10, "Lucan", TEAL)
    x, y = lower.at((30.6, 6.6, 1.2))
    out += text(x + 6, y - 16, "the guns", 17, EMBER, Anchor.MIDDLE, Weight.BOLD)
    return svg(600, 850, out)


FIGURES: dict[str, Draw] = {"two-views.svg": two_views}
