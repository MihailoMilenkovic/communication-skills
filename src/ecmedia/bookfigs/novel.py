"""An old novel lying open, in centimetres, with a pencil beside it."""

import math

from ecmedia.bookfigs.solid import (
    CHALK,
    FLAME,
    IRON,
    LAGOON,
    SAND,
    Axis,
    Edges,
    Point,
    Shade,
    Solid,
    box,
    lathe,
    moved,
    prism,
    turned,
)
from ecmedia.bookfigs.view import View, shadow

PAGE, HIGH = 12.6, 19.0
PAPER = Shade(top="#ffffff", left="#efe9dc", right="#d5ccb9")
PRINT = Shade(top="#7a838d", left="#7a838d", right="#7a838d")


def _leaf(x: float) -> float:
    """The height of the open page at a distance from the fold: it rises and then falls away."""
    t = abs(x) / PAGE
    return 0.55 + 1.75 * math.sin(math.pi * min(1.0, t * 1.02) ** 0.42) * (1 - 0.35 * t)


def _printed(x0: float, x1: float, y: float, high: float) -> Solid:
    """A line of print that follows the curve of the page."""
    steps = 6
    faces = []
    for k in range(steps):
        a, b = (x0 + (x1 - x0) * i / steps for i in (k, k + 1))
        corners: tuple[Point, ...] = tuple(
            (x, z, _leaf(x) + 0.02) for x, z in ((a, y), (b, y), (b, y + high), (a, y + high))
        )
        faces.append(corners)
    return Solid(tuple(faces), PRINT, edges=Edges.NONE)


def novel(view: View) -> str:
    """The open book, its boards under the pages."""
    boards = [box(-PAGE - 0.5, -0.4, 0, 2 * PAGE + 1.0, HIGH + 0.8, 0.3, LAGOON)]
    out: list[Solid] = []
    for side in (-1, 1):
        across = [side * PAGE * k / 14 for k in range(15)]
        block = [(0.0, 0.3), *((x, _leaf(x)) for x in across), (side * PAGE, 0.3)]
        out.append(prism(block, Axis.Y, 0, HIGH, PAPER))
    marks: list[Solid] = []
    for side in (-1, 1):
        for row in range(24):
            y = 2.0 + row * 0.63
            short = (0.0, 0.12, 0.05, 0.4, 0.0, 0.2, 0.0)[row % 7] * (PAGE - 3.2)
            left, right = (-PAGE + 1.4, -1.8) if side < 0 else (1.8, PAGE - 1.4)
            indent = 0.9 if (row + (side > 0)) % 7 == 4 else 0.0
            marks.append(_printed(left + indent, right - short, y, 0.24))
    pencil = [
        lathe([(0.36, 0), (0.36, 13.0)], FLAME, count=6),
        lathe([(0.36, 13.0), (0.12, 14.3)], SAND, count=6),
        lathe([(0.12, 14.3), (0.02, 14.6)], IRON, count=6),
        lathe([(0.37, -1.0), (0.37, 0)], CHALK, count=12),
    ]
    pencil = moved(turned(turned(pencil, Axis.X, -90), Axis.Z, -14), PAGE + 3.2, 2.5, 0.36)
    return view.draw(shadow([*boards, *pencil]), [*boards, *out], marks, pencil)
