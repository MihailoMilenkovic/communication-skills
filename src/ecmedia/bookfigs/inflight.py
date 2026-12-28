"""A basketball that has been thrown, at five moments with the same time between them.

The chapter says that one force acts on it all the way, so the same arrow hangs from every ball. A
basketball has eight panels: two seams run right round it, and two are bent. The path is a true
parabola.
"""

import itertools
import math
from dataclasses import replace

from ecmedia.bookfigs.draw import INK, WHITE, path
from ecmedia.bookfigs.solid import (
    Edges,
    Finish,
    Point,
    Shade,
    Solid,
    ball,
    cross,
    dot,
    flat,
    tube,
)
from ecmedia.bookfigs.view import View

LEATHER = Shade(top="#f3a866", left="#dd7a2e", right="#a24d12")
# How far apart two moments are across the page, and how far the ball falls in the first.
STEP, FALL = 52.0, 41.0


def _spun(p: Point, degrees: float) -> Point:
    """A point turned about the line that runs across the page."""
    a, k = math.radians(degrees), math.sqrt(0.5)
    axis = (k, -k, 0.0)
    along = dot(axis, p) * (1 - math.cos(a))
    side = cross(axis, p)
    x, y, z = (p[n] * math.cos(a) + side[n] * math.sin(a) + axis[n] * along for n in range(3))
    return x, y, z


def _seams(x: float, y: float, z: float, r: float, spin: float) -> list[Solid]:
    """The black lines on the ball: two rings round it, and two bent ones."""
    turns = [math.tau * k / 60 for k in range(61)]
    ways: list[list[Point]] = [
        [(math.cos(a), 0.0, math.sin(a)) for a in turns],
        [(0.0, math.cos(a), math.sin(a)) for a in turns],
    ]
    for side in (-1, 1):
        way: list[Point] = []
        for a in turns:
            across = side * (0.6 + 0.16 * math.cos(2 * a))
            rest = math.sqrt(1 - across**2)
            way.append((rest * math.cos(a), across, rest * math.sin(a)))
        ways.append(way)
    out = r * 1.004
    made = []
    for way in ways:
        shown = [_spun(p, spin) for p in way]
        # Only the half of a seam that is on our side of the ball.
        for near, part in itertools.groupby(shown, key=lambda p: sum(p) > 0):
            points = [(x + a * out, y + b * out, z + c * out) for a, b, c in part]
            if near and len(points) > 1:
                made.append(
                    replace(tube(points, r * 0.036, flat("#1a222b"), count=5), edges=Edges.NONE)
                )
    return made


def ball_with_seams(
    x: float, y: float, z: float, r: float, spin: float = 0
) -> tuple[list[Solid], list[Solid]]:
    """The ball, and the lines on it for a layer of their own."""
    return [ball(x, y, z, r, LEATHER, Finish.GLOSS, 44)], _seams(x, y, z, r, spin)


def thrown(cx: float, top: float) -> str:
    """Up from the left, over, and down on the right, where the ball is now.

    (cx, top) is where the ball is at its highest.
    """
    way = " ".join(
        f"{cx + STEP * t:.1f},{top + FALL * t * t:.1f}" for t in (k / 10 - 2 for k in range(41))
    )
    out = path(f"M{way}", "none", "#98a4b0", 1.4, dash="2 5")
    for t, there in ((-2, 0.3), (-1, 0.42), (0, 0.55), (1, 0.72), (2, 1.0)):
        x, y = cx + STEP * t, top + FALL * t * t
        view = View(scale=205, cx=x, cy=y, outer=1.4, inner=0.8)
        out += f'<g opacity="{there}">{view.draw(*ball_with_seams(0, 0, 0, 0.12, 40 * t))}</g>'
    for t in (-2, -1, 0, 1, 2):
        out += _pull(cx + STEP * t, top + FALL * t * t + 3)
    return out


def _pull(x: float, y: float) -> str:
    """The arrow of the force, always as long, straight down from the middle of the ball."""
    shape = f"M{x - 2.4:.1f},{y:.1f} h4.8 v44 h5 l-7.4,12 l-7.4,-12 h5 Z"
    return path(shape, INK, WHITE, 1.6)
