"""Feynman's glass of ice water, with the clamp and the piece of O-ring in it, in centimetres.

The clamp is a small G-clamp from a hardware shop: a cast frame in blue
enamel, a threaded screw with a
swivel pad, and a bar to turn it by. The O-ring of the booster was a little
over 7 mm thick, and black.
"""

import math
from dataclasses import replace

from ecmedia.bookfigs.solid import (
    PALE,
    SEA,
    STEEL,
    Axis,
    Edges,
    Finish,
    Shade,
    Solid,
    area,
    cylinder,
    lathe,
    loft,
    moved,
    oval,
    prism,
    tube,
)
from ecmedia.bookfigs.view import (
    View,
    shadow,
)

# The enamel of a clamp from a shop.
PAINT = Shade(top="#4f8fc4", left="#2a6ba3", right="#1c4b75")
RUBBER = Shade(top="#58616c", left="#2b333d", right="#161c24")
ICE = Shade(top="#ffffff", left="#e3f1f5", right="#c2dee6")
GLASS = Shade(top="#ffffff", left="#e6eef2", right="#c9d6de")
FOOT, RIM, HIGH, LEVEL = 3.4, 4.2, 11.6, 9.3


def _wall(z: float) -> float:
    """The radius of the glass at a height."""
    return FOOT + (RIM - FOOT) * z / HIGH


def clamp(gap: float) -> list[Solid]:
    """A G-clamp that stands on its frame, its screw upright, with `gap` between the jaws."""
    outside = [
        (-1.05, 0.0),
        (1.9, 0.0),
        (2.5, 0.35),
        (2.75, 1.0),
        (2.75, 4.5),
        (2.5, 5.2),
        (1.9, 5.6),
        (-1.05, 5.6),
        (-1.05, 4.5),
    ]
    inside = [(1.3, 4.5), (1.75, 4.1), (1.75, 1.35), (1.3, 0.95), (-1.05, 0.95)]
    frame = prism([*outside, *inside], Axis.Y, -0.3, 0.3, PAINT)
    out = [frame]
    out.append(cylinder(-0.45, 0, 4.4, 0.62, 1.3, PAINT, Finish.GLOSS, count=20))
    out.append(cylinder(-0.45, 0, 0.9, 0.5, 0.22, PAINT, count=18))
    foot = 1.12 + gap
    out.append(
        lathe([(0.55, foot), (0.55, foot + 0.18), (0.28, foot + 0.36)], STEEL, -0.45, 0, count=18)
    )
    # The thread: rings a little wider and a little narrower, one after another.
    thread = [
        (0.24 if k % 2 else 0.32, foot + 0.36 + k * 0.13) for k in range(int((8.6 - foot) / 0.13))
    ]
    out.append(replace(lathe(thread, PALE, -0.45, 0, Finish.GLOSS, count=16), edges=Edges.OUTER))
    top = thread[-1][1]
    out.append(cylinder(-0.45, 0, top, 0.36, 0.75, PALE, Finish.GLOSS, count=16))
    bar = tube([(-2.1, 0, top + 0.4), (1.2, 0, top + 0.4)], 0.12, PALE, Finish.GLOSS, 10)
    out.append(bar)
    out += [cylinder(0, 0, -0.1, 0.2, 0.2, PALE, count=10).turned(Axis.Y, 90).moved(x, 0, top + 0.4)
            for x in (-2.1, 1.2)]  # fmt: skip
    return out


def rubber(long: float, thick: float, pressed: float) -> Solid:
    """A cut piece of O-ring, lying along y, pressed to a part of its thickness."""
    r = thick / 2
    ends = [
        [
            (r * (2 - pressed) * math.cos(a), y, r * pressed * math.sin(a))
            for a in (-math.tau * i / 28 for i in range(28))
        ]
        for y in (-long / 2, long / 2)
    ]
    return loft(ends, RUBBER, Finish.GLOSS)


def _cube(x: float, y: float, side: float, turn: float) -> tuple[Solid, Solid]:
    """An ice cube with round edges, afloat: the part over the water, and the part under it."""

    def power(v: float) -> float:
        return math.copysign(abs(v) ** 0.36, v)

    rings = []
    for i in range(25):
        a = math.radians(-90 + 180 * i / 24)
        rings.append([
            (side / 2 * power(math.cos(a)) * power(math.cos(b)),
             side / 2 * power(math.cos(a)) * power(math.sin(b)), side / 2 * power(math.sin(a)))
            for b in (math.tau * (k + 0.5) / 48 for k in range(48))
        ])  # fmt: skip
    made = loft(rings, ICE, Finish.GLOSS).turned(Axis.Z, turn)
    # The middle of the cube, where one ring ends and the next begins, is at the water.
    made = made.moved(x, y, LEVEL)
    over = tuple(f for f in made.faces if min(p[2] for p in f) >= LEVEL - 1e-6)
    under = tuple(f for f in made.faces if min(p[2] for p in f) < LEVEL - 1e-6)
    return (replace(made, faces=over, around=0, edges=Edges.OUTER),
            replace(made, faces=under, around=0, edges=Edges.OUTER, opacity=0.75))  # fmt: skip


def _disc(r: float, z: float, shade: Shade, opacity: float) -> Solid:
    return area(oval(0, 0, r, r, 44), Axis.Z, z, shade, Edges.ALL, opacity)


_GLASS = [(0.0, 0.0), (FOOT, 0.0), (_wall(0.7), 0.7), (RIM, HIGH)]


def ice_water(view: View) -> str:
    """The glass on a white table, with its shadow."""
    return view.draw(shadow([lathe(_GLASS, GLASS)])) + glass_of_water(view)


def glass_of_water(view: View) -> str:
    """The glass alone; we look through its side at the clamp."""
    full = [(0.0, 0.7), (_wall(0.7) - 0.25, 0.7), (_wall(LEVEL) - 0.25, LEVEL)]
    water = replace(lathe(full, SEA, finish=Finish.CLEAR, count=44), edges=Edges.NONE)
    inside = moved(clamp(0.42), 0.1, 0.2, 0.75)
    inside.append(rubber(2.6, 1.15, 0.37).moved(-0.35, 0.2, 2.08))
    cubes = [
        _cube(-2.7, -0.5, 1.8, 20),
        _cube(1.7, -1.9, 2.0, 62),
        _cube(-0.7, 2.6, 1.9, 38),
    ]
    outer = replace(
        lathe(_GLASS, GLASS, finish=Finish.CLEAR, count=44), edges=Edges.OUTER, opacity=0.08
    )
    return view.draw(
        [_disc(FOOT, 0, GLASS, 0.6), replace(water, opacity=0.4)],
        inside,
        *([under] for _, under in cubes),
        [_disc(_wall(LEVEL) - 0.25, LEVEL, SEA, 0.3)],
        *([over] for over, _ in cubes),
        [outer, _disc(RIM, HIGH, GLASS, 0.0), _disc(RIM - 0.22, HIGH, GLASS, 0.0)],
    )
