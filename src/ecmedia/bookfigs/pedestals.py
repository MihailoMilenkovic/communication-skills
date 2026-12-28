"""Figure: the engine levers of three aeroplanes, in three orders.

The order of the levers is from Chapanis, Garner and Morgan, "Applied Experimental Psychology",
1949, page 299. The pedestal is a plain one of ours: a sheet-metal box between the two pilots, with
a slot for each lever, and a pair of each kind because there were two engines.
"""

import math
from pathlib import Path

from ecmedia.bookfigs import draw
from ecmedia.bookfigs.draw import INK, ORANGE, Anchor, Draw, Weight, circle, svg, text
from ecmedia.bookfigs.solid import (
    FLAME,
    IRON,
    LAGOON,
    PALE,
    STEEL,
    Axis,
    Finish,
    Point,
    Shade,
    Solid,
    flat,
    lathe,
    prism,
    tube,
)
from ecmedia.bookfigs.view import View, shadow

# The levers from left to right, in three aeroplanes that one pilot could fly in a month.
ORDERS: tuple[tuple[str, tuple[str, str, str]], ...] = (
    ("B-25", ("throttle", "propeller", "fuel mixture")),
    ("C-47", ("propeller", "throttle", "fuel mixture")),
    ("C-82", ("fuel mixture", "throttle", "propeller")),
)
KNOBS: dict[str, Shade] = {
    "throttle": FLAME,
    "propeller": LAGOON,
    "fuel mixture": Shade(top="#eef1f4", left="#cbd3db", right="#a3aeb9"),
}
# The box, whose top slopes towards the pilots: its width, its depth, and its height front and back.
WIDE, DEEP, FRONT, BACK = 8.4, 6.4, 2.2, 4.6
SLOPE = (BACK - FRONT) / DEEP


def _on_top(x: float, y: float, up: float = 0.0) -> Point:
    """A place on the sloping top, or a little over it."""
    size = math.hypot(1, SLOPE)
    return x, y + up * SLOPE / size, BACK - SLOPE * y + up / size


def _strip(x0: float, x1: float, y0: float, y1: float, shade: Shade) -> Solid:
    corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    return Solid((tuple(_on_top(x, y, 0.01) for x, y in corners),), shade)


def _pedestal(order: tuple[str, str, str]) -> list[Solid]:
    """The box, and six levers that stand in their slots."""
    out = [prism([(0, 0), (DEEP, 0), (DEEP, FRONT), (0, BACK)], Axis.X, 0, WIDE, STEEL)]
    for k, kind in enumerate(order):
        for engine in (0, 1):
            x = 1.1 + k * 2.65 + engine * 1.0
            out.append(_strip(x - 0.17, x + 0.17, 0.7, 5.5, flat("#222a33")))
            foot, y = _on_top(x, 3.4 - 0.4 * engine, -0.2), 3.4 - 0.4 * engine
            tip = (x, y - 0.5, _on_top(x, y)[2] + 4.6)
            out.append(tube([foot, tip], 0.14, PALE, Finish.GLOSS, 10))
            knob = [(0.2, 0), (0.42, 0.15), (0.5, 0.5), (0.42, 0.95), (0.2, 1.1)]
            out.append(
                lathe(
                    [(r, tip[2] - 0.2 + h) for r, h in knob],
                    KNOBS[kind],
                    x,
                    tip[1],
                    Finish.GLOSS,
                    count=20,
                )
            )
    for y in (0.35, DEEP - 0.35):
        out += [_strip(x - 0.13, x + 0.13, y - 0.13, y + 0.13, IRON) for x in (0.35, WIDE - 0.35)]
    return out


def levers(root: Path) -> str:
    """Three pedestals side by side; the colour says what each pair of levers does."""
    out = ""
    for i, (aeroplane, order) in enumerate(ORDERS):
        view = View(scale=12.6, cx=78 + i * 190, cy=93)
        things = _pedestal(order)
        out += view.draw(shadow(things), things)
        out += text(view.at((0, DEEP, 0))[0] + 22, 202, aeroplane, 22, INK, weight=Weight.BOLD)
    key = ((ORANGE, "throttle"), (draw.LAGOON, "propeller"), ("#cbd3db", "fuel mixture"))
    for k, (colour, name) in enumerate(key):
        x = 78 + k * 178
        out += circle(x, 230, 8, colour, INK, 1.2) + text(x + 16, 235, name, 16, INK, Anchor.START)
    return svg(600, 242, out)


FIGURES: dict[str, Draw] = {"levers.svg": levers}
