"""Figure: the two cities that Stone Librande's team called Pittsburgh and Berkeley, as models.

What each has under it and beside it shows at the cut edge of its piece of land: coal under one,
and water at the other. Pittsburgh has a power station with its heap of coal, rows of cheap brick
houses, and no water to be seen. Berkeley has wind turbines, a school with columns, and
a bell tower like the one on its real campus. A unit is about ten metres.
"""

import math
from dataclasses import replace
from pathlib import Path

from ecmedia.bookfigs.draw import BODY, INK, Anchor, Draw, Weight, svg, text
from ecmedia.bookfigs.junction import OUTLINE, tree
from ecmedia.bookfigs.solid import (
    BRICK,
    CHALK,
    IRON,
    LAGOON,
    LAWN,
    PALE,
    SAND,
    SEA,
    SLATE,
    STEEL,
    Axis,
    Edges,
    Finish,
    Shade,
    Solid,
    area,
    ball,
    box,
    cylinder,
    flat,
    lathe,
    moved,
    prism,
    rectangle,
)
from ecmedia.bookfigs.view import (
    View,
    shadow,
)

SIDE, DEEP = 14.0, 2.4
COAL = Shade(top="#4a525c", left="#2f3740", right="#1d242c")
SOIL = Shade(top="#d8d3c6", left="#c9bfa9", right="#afa389")
SMOKE = Shade(top="#d9dee4", left="#b6bfc8", right="#929da9")
WINDOW = flat("#4d5864")


def house(
    x: float, y: float, long: float, shade: Shade, roof: Shade, high: float = 0.75
) -> list[Solid]:
    """A row of houses along x, `long` units of it, under one roof."""
    wide = 1.0
    gable = [(y, high), (y + wide, high), (y + wide / 2, high + 0.52)]
    out = [box(x, y, 0, long, wide, high, shade), prism(gable, Axis.X, x, x + long, shade)]
    slope = [
        (y - 0.1, high - 0.08),
        (y + wide / 2, high + 0.56),
        (y + wide + 0.1, high - 0.08),
        (y + wide + 0.1, high + 0.02),
        (y + wide / 2, high + 0.66),
        (y - 0.1, high + 0.02),
    ]
    out.append(prism(slope, Axis.X, x - 0.06, x + long + 0.06, roof))
    count = max(1, round(long / 0.8))
    for k in range(count):
        a = x + (k + 0.5) * long / count
        out.append(
            area(
                [(a - 0.28, 0), (a - 0.08, 0), (a - 0.08, 0.42), (a - 0.28, 0.42)],
                Axis.Y,
                y + wide,
                WINDOW,
            )
        )
        out.append(
            area(
                [(a + 0.06, 0.24), (a + 0.28, 0.24), (a + 0.28, 0.5), (a + 0.06, 0.5)],
                Axis.Y,
                y + wide,
                WINDOW,
            )
        )
        if k % 2 == 0:
            out.append(box(a - 0.1, y + 0.4, high + 0.35, 0.2, 0.22, 0.55, shade))
    return out


def _stack(x: float, y: float, high: float) -> list[Solid]:
    """A chimney of brick, wider at its foot, with a dark band at the top."""
    out = [box(x - 0.55, y - 0.55, 0, 1.1, 1.1, 0.6, BRICK)]
    out.append(lathe([(0.46, 0.6), (0.3, high - 0.5)], BRICK, x, y, count=20))
    out.append(
        lathe(
            [(0.34, high - 0.5), (0.34, high - 0.32), (0.29, high - 0.3), (0.29, high)],
            COAL,
            x,
            y,
            count=20,
        )
    )
    return out


def _smoke(x: float, y: float, z: float) -> list[Solid]:
    puffs = (
        (0.05, 0.1, 0.36),
        (0.35, 0.6, 0.5),
        (0.85, 1.05, 0.66),
        (1.5, 1.35, 0.82),
        (2.3, 1.5, 0.92),
    )
    # The wind carries it to the right, along the paper.
    return [
        replace(ball(x + d * 0.7, y - d * 0.7, z + h, r, SMOKE, count=16), edges=Edges.OUTER)
        for d, h, r in puffs
    ]


def _power_station() -> list[Solid]:
    out = [box(1.0, 4.4, 0, 5.4, 2.5, 2.0, SLATE), box(1.0, 2.2, 0, 3.4, 2.2, 3.3, SLATE)]
    for k in range(9):
        a = 1.25 + 0.57 * k
        out.append(
            area([(a, 0.35), (a + 0.34, 0.35), (a + 0.34, 1.6), (a, 1.6)], Axis.Y, 6.9, WINDOW)
        )
    out += [area([(a, 2.3), (a + 0.4, 2.3), (a + 0.4, 3.0), (a, 3.0)], Axis.Y, 4.4, WINDOW)
            for a in (1.3, 2.1, 2.9, 3.7)]  # fmt: skip
    # The saw-tooth roof lights of the hall.
    for k in range(4):
        a = 1.1 + 1.33 * k
        out.append(prism([(a, 2.0), (a + 1.15, 2.0), (a + 1.15, 2.5)], Axis.Y, 4.6, 6.7, PALE))
    return out


def _coal() -> list[Solid]:
    """The heap, and the belt that carries the coal up into the boiler house."""
    heap = lathe([(2.0, 0), (1.5, 0.5), (0.75, 1.15), (0.1, 1.55)], COAL, 8.0, 2.9, count=18)
    belt = prism([(7.4, 1.0), (7.4, 1.35), (4.4, 3.2), (4.4, 2.8)], Axis.Y, 2.6, 3.15, STEEL)
    legs = [box(a, 2.75, 0, 0.12, 0.12, h, IRON) for a, h in ((5.3, 2.3), (6.4, 1.7))]
    return [heap, belt, *legs]


def _land(top: Shade, bands: tuple[tuple[float, float, Shade], ...]) -> list[Solid]:
    """A square of land, with what lies under it in bands on the cut."""
    out = [
        box(0, 0, -DEEP, SIDE, SIDE, DEEP, SOIL),
        area([(0, 0), (SIDE, 0), (SIDE, SIDE), (0, SIDE)], Axis.Z, 0, top),
    ]
    for low, high, shade in bands:
        # A seam isn't quite level.
        wave = [(k * SIDE / 7, 0.12 * math.sin(k * 1.7)) for k in range(8)]
        seam = [(a, low + d) for a, d in wave] + [(a, high + d * 0.7) for a, d in wave[::-1]]
        out += [area(seam, Axis.X, SIDE, shade), area(seam, Axis.Y, SIDE, shade)]
    return out


def pittsburgh() -> tuple[list[Solid], list[Solid]]:
    """The ground, and what stands on it."""
    ground = _land(Shade(top="#e4e2dc", left="#cfcac0", right="#b5aea0"),
                   ((-1.35, -0.65, COAL), (-2.15, -1.85, COAL)))  # fmt: skip
    road = Shade(top="#c3cad2", left="#a9b2bc", right="#8f99a5")
    for x0, x1, y0, y1 in ((0, SIDE, 7.6, 8.4), (9.9, 10.7, 0, SIDE)):
        ground.append(area([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], Axis.Z, 0, road))
    things = [*_power_station(), *_coal(), *_stack(1.9, 1.1, 6.6), *_stack(4.1, 1.1, 6.6)]
    roof = SLATE
    for y in (8.9, 10.7, 12.5):
        things += house(0.5, y, 4.2, BRICK, roof) + house(5.3, y, 4.2, BRICK, roof)
    things += house(11.3, 12.3, 2.3, BRICK, roof)
    return ground, [*things, *_smoke(1.9, 1.1, 6.6), *_smoke(4.1, 1.1, 6.6)]


def _turbine(x: float, y: float, high: float, turn: float) -> list[Solid]:
    out = [lathe([(0.17, 0), (0.08, high)], CHALK, x, y, count=12)]
    out.append(box(x - 0.12, y - 0.45, high - 0.1, 0.24, 0.75, 0.26, CHALK))
    for k in range(3):
        a = math.radians(turn + 120 * k)
        c, s = math.cos(a), math.sin(a)
        blade = [(0.0, -0.05), (0.35, -0.13), (2.1, -0.03), (2.1, 0.03), (0.0, 0.07)]
        out.append(
            prism(
                [(x + d * c - w * s, high + 0.03 + d * s + w * c) for d, w in blade],
                Axis.Y,
                y + 0.34,
                y + 0.4,
                CHALK,
            )
        )
    out.append(lathe([(0.15, 0), (0.12, 0.12), (0.02, 0.2)], CHALK, count=12).turned(Axis.X, -90)
               .moved(x, y + 0.36, high + 0.03))  # fmt: skip
    return out


def _tower(x: float, y: float) -> list[Solid]:
    """The bell tower: a plain shaft, an open belfry with arches, and a spire with a lantern."""
    w = 1.15
    out = [
        box(x - 0.15, y - 0.15, 0, w + 0.3, w + 0.3, 0.3, CHALK),
        box(x, y, 0.3, w, w, 5.0, CHALK),
    ]
    for k in (0.24, 0.52, 0.8):
        slot = ((0.0, 0.7), (0.11, 0.7), (0.11, 4.7), (0.0, 4.7))
        out.append(area([(x + k * w - 0.05 + a, b) for a, b in slot], Axis.Y, y + w, STEEL))
        out.append(area([(y + k * w - 0.05 + a, b) for a, b in slot], Axis.X, x + w, SLATE))
    out.append(box(x - 0.08, y - 0.08, 5.3, w + 0.16, w + 0.16, 0.14, CHALK))
    out.append(box(x + 0.03, y + 0.03, 5.44, w - 0.06, w - 0.06, 0.95, CHALK))
    for k in range(3):
        a = 0.12 + 0.33 * k
        arch = [(a, 5.55), (a + 0.24, 5.55), (a + 0.24, 6.05), (a + 0.12, 6.2), (a, 6.05)]
        out.append(area([(x + p, z) for p, z in arch], Axis.Y, y + w - 0.03, WINDOW))
        out.append(area([(y + p, z) for p, z in arch], Axis.X, x + w - 0.03, WINDOW))
    out.append(box(x - 0.08, y - 0.08, 6.39, w + 0.16, w + 0.16, 0.12, CHALK))
    middle = (x + w / 2, y + w / 2)
    spire = lathe([(0.72, 6.51), (0.09, 8.1), (0.02, 8.5)], PALE, *middle, around=(0, 360), count=4)
    return [*out, spire.turned(Axis.Z, 45, (*middle, 0))]


def _school(x: float, y: float) -> list[Solid]:
    """A hall with six columns and a pediment, on three steps."""
    out = [box(x - 0.25 + 0.12 * k, y - 0.1, 0.12 * k, 4.9 - 0.24 * k, 3.2 - 0.18 * k, 0.12, CHALK)
           for k in range(3)]  # fmt: skip
    out.append(box(x + 0.25, y + 0.1, 0.36, 3.9, 2.0, 1.5, SAND))
    for k in range(6):
        out.append(cylinder(x + 0.4 + 0.72 * k, y + 2.5, 0.36, 0.13, 1.5, CHALK, Finish.MATT, 12))
    out.append(box(x + 0.1, y, 1.86, 4.2, 2.75, 0.22, CHALK))
    gable = [(x + 0.1, 2.08), (x + 4.3, 2.08), (x + 2.2, 3.0)]
    out.append(prism(gable, Axis.Y, y, y + 2.75, CHALK))
    inner = [(x + 0.75, 2.2), (x + 3.65, 2.2), (x + 2.2, 2.82)]
    out.append(area(inner, Axis.Y, y + 2.75, SAND, Edges.ALL))
    return out


def _boat(x: float, y: float) -> list[Solid]:
    hull = [
        (x - 0.55, y),
        (x - 0.2, y - 0.2),
        (x + 0.5, y - 0.16),
        (x + 0.5, y + 0.16),
        (x - 0.2, y + 0.2),
    ]
    sail = [(x - 0.4, 0.3), (x + 0.4, 0.3), (x + 0.05, 1.5)]
    return [prism(hull, Axis.Z, 0, 0.2, CHALK), prism(sail, Axis.Y, y - 0.02, y + 0.02, CHALK)]


def berkeley() -> tuple[list[Solid], list[Solid]]:
    """The ground, and what stands on it."""
    ground = _land(LAWN, ())
    shore = [
        (SIDE, 5.2),
        (11.6, 6.0),
        (10.4, 7.6),
        (9.6, 9.6),
        (7.4, 10.8),
        (5.0, 11.4),
        (3.2, 12.8),
        (2.6, SIDE),
        (SIDE, SIDE),
    ]
    beach = [
        (SIDE, 4.7),
        (11.3, 5.5),
        (10.0, 7.2),
        (9.2, 9.2),
        (7.1, 10.4),
        (4.7, 10.9),
        (2.8, 12.4),
        (2.0, SIDE),
        (SIDE, SIDE),
    ]
    ground += [area(beach, Axis.Z, 0, SAND), area(shore, Axis.Z, 0, SEA)]
    ground.append(
        area([(2.6, 0), (SIDE, 0), (SIDE, -1.7), (9.0, -1.5), (5.0, -0.9)], Axis.Y, SIDE, SEA)
    )
    ground.append(area([(5.2, 0), (SIDE, 0), (SIDE, -1.7), (9.5, -1.2)], Axis.X, SIDE, SEA))
    for k in range(18):
        x, y = 5.5 + (k * 0.618) % 1 * 7.6, 8.0 + (k * 0.7549) % 1 * 5.4
        if (x - 5) + (y - 8) * 1.4 > 5.2:
            ground.append(
                area(
                    [(x, y), (x + 0.7, y - 0.08), (x + 0.7, y - 0.02), (x, y + 0.07)],
                    Axis.Z,
                    0,
                    CHALK,
                )
            )
    things = [*_tower(5.6, 1.2), *_school(1.2, 4.4)]
    things += _turbine(9.4, 1.6, 5.6, 80) + _turbine(12.4, 1.4, 5.0, 40)
    things += house(1.0, 8.9, 1.5, CHALK, LAGOON) + house(3.4, 9.0, 1.3, CHALK, LAGOON)
    things += house(7.6, 6.6, 1.4, CHALK, LAGOON)
    for x, y, high in (
        (1.2, 1.2, 1.9),
        (3.0, 1.0, 1.6),
        (3.9, 2.6, 1.7),
        (8.2, 3.9, 1.8),
        (7.0, 4.2, 1.5),
        (10.2, 4.0, 1.6),
        (0.9, 11.2, 1.7),
        (2.9, 8.0, 1.3),
        (6.3, 8.6, 1.5),
        (0.8, 7.9, 1.5),
    ):
        things += tree(x, y, high, 0.05, 6)
    return ground, things + moved(_boat(0, 0), 8.6, 12.4) + moved(_boat(0, 0), 11.4, 9.0)


def two_cities(root: Path) -> str:
    """The two pieces of land side by side."""
    out = ""
    for x, (ground, things), name, has in (
        (146.0, pittsburgh(), "Pittsburgh", "coal, and hardly any water"),
        (454.0, berkeley(), "Berkeley", "water, and nothing to dig up"),
    ):
        view = View(scale=11.9, cx=x, cy=106, outer=0.9, inner=0.5)
        solid = [t for t in things if t.shade not in (SMOKE, OUTLINE)]
        on_land = shadow(solid, 0, rectangle(0, SIDE, 0, SIDE))
        out += view.draw(ground, on_land, things)
        out += text(x, 330, name, 20, INK, Anchor.MIDDLE, Weight.BOLD)
        out += text(x, 350, has, 14, BODY, Anchor.MIDDLE)
    return svg(600, 358, out)


FIGURES: dict[str, Draw] = {"two-cities.svg": two_cities}
