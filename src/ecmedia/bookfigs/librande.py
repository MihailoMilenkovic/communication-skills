"""Figure: a one-page design in Stone Librande's manner.

The snow is a feature that we made up, for a game about a city, and so are the numbers. The street
with the snow in it is the last of four; each has four houses, and each house sends one worker.
"""

import math
from pathlib import Path

from ecmedia.bookfigs.cities import house
from ecmedia.bookfigs.draw import (
    BODY,
    INK,
    MUTED,
    SLATE,
    TEAL,
    Anchor,
    Draw,
    Weight,
    line,
    lines,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.solid import (
    BRICK,
    CHALK,
    FLAME,
    IRON,
    LAGOON,
    PALE,
    STEEL,
    Axis,
    Edges,
    Shade,
    Solid,
    area,
    ball,
    box,
    cylinder,
    moved,
    person,
    prism,
    rectangle,
)
from ecmedia.bookfigs.view import View, shadow

ROAD = Shade(top="#b3bcc6", left="#98a4b0", right="#7f8c99")
GRASS = Shade(top="#e8ede3", left="#cdd6c3", right="#b3bfa7")
SNOW = Shade(top="#ffffff", left="#e6f0f5", right="#c3d6e0")
WORKER = "#e9a400"
WIDE, DEEP = 15.6, 16.4
# The four streets from the far one to the near one: how far along y each one starts.
STREETS = (2.2, 6.0, 9.8, 13.6)


def _road(x0: float, x1: float, y0: float, y1: float, shade: Shade) -> Solid:
    return area([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], Axis.Z, 0, shade)


def plough(x: float, y: float) -> list[Solid]:
    """A lorry with a blade in front, driving to the lower right."""
    out = [box(0, 0, 0.22, 2.1, 0.86, 0.14, IRON), box(0, 0, 0.36, 1.35, 0.86, 0.5, FLAME)]
    cab = [(1.4, 0.36), (2.1, 0.36), (2.1, 0.8), (1.98, 1.2), (1.4, 1.2)]
    out.append(prism(cab, Axis.Y, 0.03, 0.83, FLAME))
    out.append(area([(1.52, 0.78), (1.98, 0.78), (1.9, 1.1), (1.52, 1.1)], Axis.Y, 0.83, IRON))
    for wheel in (0.35, 1.7):
        out.append(
            cylinder(0, 0, 0, 0.23, 0.12, IRON, count=14)
            .turned(Axis.X, -90)
            .moved(wheel, 0.8, 0.23)
        )
    blade = [(2.3, 0.06), (2.5, 0.06), (2.38, 0.35), (2.55, 0.68), (2.42, 0.68), (2.24, 0.35)]
    out.append(prism(blade, Axis.Y, -0.15, 1.05, STEEL))
    return moved(out, x, y)


def _bakery(x: float, y: float) -> list[Solid]:
    """A low building with an oven chimney and a wide window."""
    out = [box(0, 0, 0, 2.6, 3.0, 1.7, FLAME), box(-0.08, -0.08, 1.7, 2.76, 3.16, 0.16, BRICK),
           box(0.4, 0.4, 1.86, 0.5, 0.5, 1.1, BRICK)]  # fmt: skip
    out.append(area([(0.3, 0), (0.95, 0), (0.95, 1.2), (0.3, 1.2)], Axis.Y, 3.0, IRON, Edges.ALL))
    out.append(
        area([(1.2, 0.45), (2.35, 0.45), (2.35, 1.25), (1.2, 1.25)], Axis.Y, 3.0, CHALK, Edges.ALL)
    )
    return moved(out, x, y)


def _town(view: View) -> str:
    """Three streets that the plough has cleared, a fourth under snow, the depot and the bakery."""
    ground = [_road(0, WIDE, 0, DEEP, GRASS)]
    right = 11.2
    ground += [
        _road(0.4, 1.6, 1.4, STREETS[2] + 1.2, ROAD),
        _road(right, right + 1.2, 1.4, STREETS[2] + 1.2, ROAD),
    ]
    ground += [_road(0.4, right + 1.2, y, y + 1.2, ROAD) for y in STREETS[:3]]
    ground += [
        _road(2.0 + 0.8 * k, 2.4 + 0.8 * k, y + 0.56, y + 0.64, CHALK)
        for y in STREETS[:3]
        for k in range(11)
    ]
    things: list[Solid] = []
    for row, y in enumerate(STREETS):
        clear = row < 3
        for k in range(4):
            x = 2.2 + 2.2 * k
            things += house(x, y - 1.25, 1.35, CHALK if clear else PALE, LAGOON if clear else SNOW)
            if clear:
                things += person(x + 0.3 - 0.12 * row, y + 0.95, WORKER, 0.95)
    # The snow, in drifts over the last street and the ways into it.
    drift = [
        (0.4, STREETS[2] + 1.2),
        (1.6, STREETS[2] + 1.2),
        (1.6, STREETS[3]),
        (right, STREETS[3]),
        (right, STREETS[2] + 1.2),
        (right + 1.2, STREETS[2] + 1.2),
        (right + 1.2, STREETS[3] + 1.4),
        (0.4, STREETS[3] + 1.4),
    ]
    snow = [prism(drift, Axis.Z, 0, 0.3, SNOW)]
    for k in range(16):
        a = 0.9 + k * 0.72
        heap = ball(0, 0, 0, 1, SNOW, count=14)
        snow.append(
            heap.mapped(
                lambda p, a=a, k=k: (  # type: ignore[misc]
                    a + p[0] * 0.5,
                    STREETS[3] + 0.7 + 0.25 * math.sin(k * 2.0) + p[1] * 0.42,
                    0.25 + max(0.0, p[2]) * 0.4,
                )
            )
        )
    depot = [box(0.3, -0.2, 0, 1.7, 1.5, 1.2, STEEL), box(0.2, -0.3, 1.2, 1.9, 1.7, 0.14, PALE)]
    depot.append(
        area([(0.55, 0), (1.75, 0), (1.75, 0.95), (0.55, 0.95)], Axis.Y, 1.3, IRON, Edges.ALL)
    )
    things += [*depot, *_bakery(12.7, 5.0), *plough(9.6, STREETS[2] + 0.15)]
    return view.draw(ground, shadow(things, 0, rectangle(0, WIDE, 0, DEEP)), snow, things)


def snow_day(root: Path) -> str:
    """The page: a title, a date, one large picture, and each note beside its thing."""
    out = rect(1, 1, 598, 712, "#ffffff", SLATE, 1.6, rx=4)
    out += text(24, 50, "When it snows", 34, INK, weight=Weight.BOLD)
    out += text(576, 48, "12 March", 15, MUTED, Anchor.END)
    out += lines(
        24,
        78,
        [
            "Snow blocks a street until the plough has been.",
            "People in a blocked street can't get to work.",
        ],
        16,
        BODY,
        gap=1.4,
    )
    view = View(scale=20.4, cx=304, cy=182, outer=1.0, inner=0.6)
    out += _town(view)

    def note(
        x: float,
        y: float,
        rows: list[str],
        start: tuple[float, float],
        end: tuple[float, float, float],
    ) -> str:
        made = lines(x, y, rows, 15, INK, weight=Weight.BOLD, gap=1.3)
        return made + line(*start, *view.at(end), INK, 1.3)

    out += note(
        24,
        148,
        ["The plough leaves the", "depot at five and clears", "three streets by eight."],
        (200, 177),
        (0.6, 1.0, 1.0),
    )
    out += note(
        418,
        176,
        ["The bakery needs 16.", "12 got here: there's", "bread, but no cake."],
        (500, 222),
        (13.6, 5.6, 1.9),
    )
    out += note(24, 556, ["No plough yet.", "They stay at home."], (90, 538), (2.6, 14.6, 0.4))
    out += line(24, 640, 576, 640, SLATE, 1)
    out += text(24, 666, "What the player decides:", 16, TEAL, weight=Weight.BOLD)
    out += text(24, 691, "where to build the depot, and how many ploughs to buy.", 15, BODY)
    return svg(600, 714, out)


FIGURES: dict[str, Draw] = {"snow-day.svg": snow_day}
