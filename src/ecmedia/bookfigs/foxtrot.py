"""The submarine B-59 under the small charges, in metres.

She was a boat of the class that NATO called Foxtrot: 91 m long and 7.5 m wide, with a flat casing
over a round hull, a row of flooding slots along each side, a long low sail a little forward of
the middle, a sonar housing on the bow and three propellers. Lengths run aft from the bow. The
real charges were no bigger than a hand grenade; the bursts are drawn as they'd look in the water.
"""

import bisect
import itertools
import math

from ecmedia.bookfigs.draw import INK, WHITE, circle, path
from ecmedia.bookfigs.solid import (
    CHALK,
    STEEL,
    Axis,
    Edges,
    Point,
    Shade,
    Solid,
    area,
    ball,
    box,
    cylinder,
    flat,
    loft,
    prism,
    rounded,
    tube,
)
from ecmedia.bookfigs.view import (
    View,
)

HULL = Shade(top="#8b96a2", left="#5d6975", right="#3d4853")
DARK = flat("#1c242d")
# (metres from the bow, half the width, height of the keel, height of the deck)
STATIONS = (
    (0.0, 0.05, 4.4, 5.6), (0.25, 0.5, 2.6, 7.0), (0.8, 1.0, 1.2, 7.6), (2.0, 1.5, 0.4, 7.8),
    (6.0, 2.2, 0.0, 7.75),
    (12.0, 2.95, 0.0, 7.6), (20.0, 3.5, 0.0, 7.4), (30.0, 3.75, 0.0, 7.25), (45.0, 3.75, 0.0, 7.1),
    (58.0, 3.6, 0.0, 6.95), (68.0, 3.1, 0.2, 6.7), (76.0, 2.35, 1.0, 6.3), (83.0, 1.5, 2.2, 5.8),
    (88.0, 0.8, 3.2, 5.3), (90.8, 0.25, 4.0, 4.8),
)  # fmt: skip
# The cross-section: (part of the height, part of half the width).
SECTION = (
    (0.0, 0.0),
    (0.03, 0.34),
    (0.1, 0.62),
    (0.22, 0.87),
    (0.36, 0.99),
    (0.5, 1.0),
    (0.62, 0.92),
    (0.72, 0.76),
    (0.79, 0.6),
    (0.9, 0.53),
    (1.0, 0.46),
)


def _station(s: float) -> tuple[float, float, float]:
    """Half the width, the keel and the deck at a distance from the bow."""
    k = min(max(bisect.bisect_right([row[0] for row in STATIONS], s) - 1, 0), len(STATIONS) - 2)
    a, b = STATIONS[k], STATIONS[k + 1]
    t = (s - a[0]) / (b[0] - a[0])
    # A little rounder than straight lines from one station to the next.
    half, keel, deck = (p + (q - p) * t for p, q in zip(a[1:], b[1:], strict=True))
    return half, keel, deck


def _skin(s: float, high: float) -> tuple[float, float]:
    """The place on the starboard skin at a part of the height: (width, height)."""
    half, keel, deck = _station(s)
    k = min(bisect.bisect_right([h for h, _ in SECTION], high) - 1, len(SECTION) - 2)
    (h0, w0), (h1, w1) = SECTION[k], SECTION[k + 1]
    return half * (w0 + (w1 - w0) * (high - h0) / (h1 - h0)), keel + high * (deck - keel)


def _ring(s: float) -> list[Point]:
    """The hull cut across, counter-clockwise from the bow."""
    one = [_skin(s, h) for h, _ in SECTION]
    # The bow is at the high end of y, so y runs forward.
    right = [(x, -s, z) for x, z in one]
    return (right + [(-x, y, z) for x, y, z in right[:0:-1]])[::-1]


def _patch(s: float, long: float, low: float, high: float, shade: Shade) -> Solid:
    """A mark on the skin of the side that we see."""
    corners = []
    for at, h in ((s, low), (s + long, low), (s + long, high), (s, high)):
        x, z = _skin(at, h)
        corners.append((x + 0.05, -at, z))
    return Solid((tuple(corners)[::-1],), shade, edges=Edges.NONE)


def _sail() -> list[Solid]:
    """The sail, which leans back at its after edge, with its bridge windows."""

    def ring(front: float, back: float, half: float, z: float) -> list[Point]:
        middle, long = (front + back) / 2, (back - front) / 2
        out: list[Point] = []
        for i in range(28):
            a = math.tau * i / 28
            c, s = math.cos(a), math.sin(a)
            out.append((half * math.copysign(abs(c) ** 0.55, c),
                        -middle + long * math.copysign(abs(s) ** 0.75, s), z))  # fmt: skip
        return out

    low, high = 6.9, 12.2
    out = [loft([ring(31.6, 46.0, 1.25, low), ring(32.0, 44.4, 1.15, low + 1.5),
                 ring(32.4, 43.4, 1.05, high)], HULL)]  # fmt: skip
    out.append(loft([ring(38.8, 43.5, 0.8, high), ring(39.2, 43.0, 0.75, high + 0.95)], HULL))
    for k in range(3):
        y = -(33.7 + 1.05 * k)
        out.append(area([(y, high - 1.25), (y - 0.75, high - 1.25), (y - 0.75, high - 0.55),
                         (y, high - 0.55)], Axis.X, 1.11, CHALK))  # fmt: skip
    for y, h, r in ((-36.2, 2.6, 0.16), (-37.4, 3.4, 0.13), (-38.2, 2.0, 0.2)):
        out.append(cylinder(0, y, high, r, h, STEEL, count=10))
    out.append(tube([(0, -42.6, high + 0.9), (0, -42.9, high + 8.5)], [0.16, 0.06], STEEL, count=8))
    return out


def _screw(x: float, y: float, z: float, r: float) -> list[Solid]:
    """A propeller of five blades and its hub."""
    out = [ball(x, y, z, r * 0.26, STEEL, count=10)]
    for k in range(5):
        a = math.tau * k / 5 + 0.3
        c, s = math.cos(a), math.sin(a)
        blade = [
            (x + r * (d * c - w * s), y + w * r * 0.5, z + r * (d * s + w * c))
            for d, w in ((0.15, -0.1), (0.7, -0.26), (1.0, -0.05), (0.85, 0.2), (0.15, 0.1))
        ]
        out.append(Solid((tuple(blade), tuple(blade[::-1])), STEEL))
    return out


def boat() -> list[Solid]:
    """The whole boat, its bow at y = 0 and its stern at y = -91."""
    marks = [
        0.0,
        0.1,
        0.25,
        0.5,
        0.8,
        1.3,
        2,
        4,
        6,
        9,
        12,
        16,
        20,
        25,
        30,
        38,
        45,
        52,
        58,
        63,
        68,
        72,
        76,
        80,
        83,
        86,
        88,
        90.8,
    ]
    out = [loft([_ring(s) for s in marks[::-1]], HULL)]
    # The flooding slots, in groups.
    s = 7.0
    for k in itertools.count():
        s += 1.05 if k % 7 else 2.4
        if s > 80:
            break
        out.append(_patch(s, 0.62, 0.8, 0.88, DARK))
    # The slots of the upper row, wider apart, and the edge of the bow planes.
    out += [_patch(9.0 + 5.5 * k, 0.8, 0.915, 0.955, DARK) for k in range(13)]
    out.append(_patch(9.5, 3.4, 0.66, 0.71, DARK))
    out += _sail()
    dome = prism(rounded(-0.85, -5.9, 1.7, 3.0, 0.8, 5), Axis.Z, 7.7, 9.6, STEEL)
    out += [dome, cylinder(0, -3.9, 9.6, 0.3, 1.1, STEEL, count=10)]
    # The hatches and the bollards on the casing.
    for y in (-14.0, -25.0, -56.0, -70.0):
        z = _station(-y)[2]
        out.append(cylinder(0, y, z, 0.55, 0.22, STEEL, count=14))
    # The stern planes, the rudder and the three screws.
    out += [
        box(-4.0, -88.6, 3.6, 8.0, 2.6, 0.35, HULL),
        box(-0.18, -90.2, 0.6, 0.36, 2.6, 3.6, HULL),
    ]
    for x in (-1.9, 1.9):
        out.append(tube([(x, -72.0, 1.9), (x, -83.4, 2.0)], 0.28, HULL, count=10))
        out += _screw(x, -83.8, 2.0, 1.35)
    return [*out, *_screw(0, -91.4, 3.6, 1.2)]


def _burst(view: View, at: Point, r: float) -> str:
    """One charge going off under water: a ball of foam round a flash, and bubbles going up."""
    x, y = view.at(at)
    r *= view.scale
    around = [(math.cos(k * 0.785), math.sin(k * 0.785), 0.66 + 0.14 * (k % 3)) for k in range(8)]
    foam = [(1.15 * a, 1.15 * b, size) for a, b, size in around]
    rising = [(0.45 * math.sin(k * 2.1), -2.7 - 0.95 * k, 0.36 - 0.05 * k) for k in range(5)]
    stray = [(2.4 * math.cos(k * 1.3 + 0.4), 2.3 * math.sin(k * 1.3 + 0.4), 0.2) for k in range(5)]
    out = "".join(circle(x + a * r, y + b * r, size * r, WHITE, INK, 1.6) for a, b, size in foam)
    out += "".join(circle(x + a * r, y + b * r, size * r, WHITE) for a, b, size in foam)
    for a, b, size in (*rising, *stray):
        out += circle(x + a * r, y + b * r, size * r, WHITE, INK, 0.7)
    out += circle(x, y, r, WHITE)
    for size, colour in ((1.35, "#ff7a3d"), (0.75, "#ffd66b")):
        points = []
        for k in range(18):
            far = r * size * (0.5 if k % 2 else 1.0 - 0.14 * (k % 3))
            a = math.tau * k / 18 + 0.2
            points.append(f"{x + far * math.cos(a):.1f},{y + far * math.sin(a):.1f}")
        out += path("M" + " L".join(points) + " Z", colour, "none", 0)
    return out


def hunted(view: View) -> str:
    """B-59 under water, with the charges going off on every side of her."""
    beyond = (((-9.0, -33.0, 15.0), 2.0), ((-9.0, -73.0, 11.0), 1.8))
    nearer = (((10.0, -24.0, 3.0), 2.2), ((10.0, -62.0, 2.0), 2.0))
    out = "".join(_burst(view, at, r) for at, r in beyond)
    out += view.draw(boat())
    return out + "".join(_burst(view, at, r) for at, r in nearer)
