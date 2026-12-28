"""The filter that the crew of Apollo 13 built, in centimetres, from NASA's photographs of it.

It is a square canister from the command module, 18 cm across, on its side. The end with the
grating faces us, with the two pairs of tape across it and a piece of towel in the hole in its
middle. The bag is taped round the other end, over an arch of card that keeps it off the holes,
and the suit hose goes into a corner of the bag.
"""

import itertools
import math
from dataclasses import replace

from ecmedia.bookfigs.solid import (
    CHALK,
    FLAME,
    PALE,
    Axis,
    Edges,
    Point,
    Shade,
    Solid,
    area,
    curve,
    flat,
    lathe,
    loft,
    moved,
    prism,
    rounded,
    tube,
    turned,
)
from ecmedia.bookfigs.view import (
    View,
    shadow,
)

HALF, LONG = 9.0, 14.0
CASE = Shade(top="#c9c6b8", left="#a8a594", right="#7f7d6d")
MESH = flat("#5c5b50")
TAPE = Shade(top="#eef1f4", left="#d5dbe2", right="#a5afba")
FILM = Shade(top="#ffffff", left="#e9f0f4", right="#cfdae1")
CARD = Shade(top="#fbf3df", left="#eadcb9", right="#cdb98c")
CLOTH = Shade(top="#ffffff", left="#f3f0ea", right="#d8d3c8")


def _square(x: float, y: float, wide: float, high: float) -> list[tuple[float, float]]:
    return [(x, y), (x + wide, y), (x + wide, y + high), (x, y + high)]


def _canister() -> list[Solid]:
    """The canister on its end, the grating on top at `LONG`."""
    out = [prism(rounded(-HALF, -HALF, 2 * HALF, 2 * HALF, 1.5), Axis.Z, 0, LONG, CASE)]
    # The pressed panels of the two sides that we see.
    for k in range(4):
        a = -7.4 + 3.85 * k
        out.append(area(_square(a, 0.9, 3.2, LONG - 2.2), Axis.X, HALF, CASE, Edges.ALL))
        out.append(area(_square(a, 0.9, 3.2, LONG - 2.2), Axis.Y, -HALF, CASE, Edges.ALL))
    out.append(area(rounded(-8.3, -8.3, 16.6, 16.6, 1.1), Axis.Z, LONG, CASE, Edges.ALL))
    for i in range(4):
        for j in range(4):
            x, y = -7.7 + 3.95 * i, -7.7 + 3.95 * j
            out.append(area(rounded(x, y, 3.5, 3.5, 0.4, 2), Axis.Z, LONG, PALE, Edges.ALL))
            for m in range(5):
                for n in range(5):
                    hole = _square(x + 0.3 + 0.6 * m, y + 0.3 + 0.6 * n, 0.42, 0.42)
                    if abs(x + 0.5 + 0.6 * m) + abs(y + 0.5 + 0.6 * n) > 3.6:
                        out.append(area(hole, Axis.Z, LONG, MESH))
    eye = [(3.3, 0), (0, 3.3), (-3.3, 0), (0, -3.3)]
    out.append(area(eye, Axis.Z, LONG, MESH, Edges.ALL))
    return out


def _tape() -> list[Solid]:
    """Two strips each way over the grating and down the sides, and the belts round the case."""
    out = []
    lift = 0.06
    for a in (-4.55, 3.0):
        out.append(area(_square(-HALF, a, 2 * HALF, 1.6), Axis.Z, LONG + lift, TAPE, Edges.ALL))
        out.append(area(_square(a, 6.0, 1.6, LONG - 6.0), Axis.X, HALF + lift, TAPE, Edges.ALL))
    for a in (-4.55, 3.0):
        out.append(area(_square(a, -HALF, 1.6, 2 * HALF), Axis.Z, LONG + 2 * lift, TAPE, Edges.ALL))
        out.append(area(_square(a, 6.0, 1.6, LONG - 6.0), Axis.Y, -HALF - lift, TAPE, Edges.ALL))
    return out


def _towel() -> list[Solid]:
    """A corner of a towel, stuffed into the hole."""
    count, out = 16, []
    rings: list[list[Point]] = []
    for r, z in ((2.7, 0.0), (2.5, 0.7), (1.7, 1.3), (0.7, 1.25)):
        rings.append(
            [
                (
                    (r + 0.4 * math.sin(3 * a + r)) * math.cos(a),
                    (r + 0.3 * math.cos(4 * a + z)) * math.sin(a),
                    LONG + 0.1 + z + 0.25 * math.sin(5 * a + z * 2),
                )
                for a in (math.tau * i / count for i in range(count))
            ]
        )
    out.append(loft(rings, CLOTH))
    return out


def _bag() -> list[Solid]:
    """The film round the far end, blown out a little, with the belt of tape that holds it."""
    rings: list[list[Point]] = []
    count = 40
    for half, z, crease in ((9.15, 7.4, 0.0), (9.35, 5.0, 0.12), (9.7, 1.0, 0.3), (9.6, -3.2, 0.45),
                            (8.0, -6.6, 0.5), (4.4, -8.4, 0.3), (0.3, -8.9, 0.0)):  # fmt: skip
        ring: list[Point] = []
        for i in range(count):
            a = math.tau * i / count
            c, s = math.cos(a), math.sin(a)
            r = half / (abs(c) ** 7 + abs(s) ** 7) ** (1 / 7) + crease * math.sin(9 * a + z)
            ring.append((r * c, r * s, z))
        rings.append(ring)
    film = loft(rings[::-1], FILM, ends=False)
    return [replace(film, opacity=0.34)]


def _belt() -> Solid:
    """The tape that holds the bag to the case."""
    outline = rounded(-HALF - 0.35, -HALF - 0.35, 2 * HALF + 0.7, 2 * HALF + 0.7, 1.7)
    return loft([[(x, y, z) for x, y in outline] for z in (6.3, 8.1)], TAPE, ends=False)


def _arch() -> Solid:
    """The card, bent from one side of the case to the other."""
    line = [
        (-7.6 * math.cos(math.pi * i / 14), -5.2 * math.sin(math.pi * i / 14)) for i in range(15)
    ]
    faces = []
    for (a, z0), (b, z1) in itertools.pairwise(line):
        face = ((a, -6.4, z0), (a, 6.4, z0), (b, 6.4, z1), (b, -6.4, z1))
        faces += [face, face[::-1]]
    return Solid(tuple(faces), CARD)


def _hose() -> list[Solid]:
    """The corrugated hose, from the corner of the bag round to the front, with its red end."""
    way = curve([(5.0, -13.5, 14.0), (9.5, -14.6, 14.6), (15.0, -13.0, 12.0), (18.6, -8.4, 5.6),
                 (19.4, -2.0, 2.2), (18.0, 5.0, 2.0), (16.4, 11.0, 2.0)], 16)  # fmt: skip
    radii = [1.95 if k % 2 else 1.62 for k in range(len(way))]
    hose = replace(tube(way, radii, CHALK, count=14), edges=Edges.OUTER)
    sleeve = tube(way[8:20], 2.12, TAPE, count=14)
    x, y, z = way[-1]
    turn = lathe(
        [(1.9, 0), (2.25, 0.1), (2.25, 1.5), (1.9, 1.6), (1.9, 3.4), (1.5, 3.4), (1.5, 1.8)],
        FLAME,
        count=22,
    )
    end = moved(turned([turn], Axis.X, -90), x, y - 0.4, z)
    end = [t.turned(Axis.Z, 14, (x, y, z)) for t in end]
    return [hose, sleeve, *end]


def _over(thing: Solid) -> Solid:
    """The same thing at the other end of the case, its faces still turned outward."""
    turned_over = thing.mapped(lambda p: (p[0], p[1], LONG - p[2]))
    return replace(turned_over, faces=tuple(face[::-1] for face in turned_over.faces))


def stage(view: View, step: int) -> str:
    """The filter on its end after `step` of the steps that Houston read out, the first being 0."""
    case = _canister()
    strap = [
        (-3.4, LONG),
        (-3.0, LONG + 1.0),
        (0.0, LONG + 1.7),
        (3.0, LONG + 1.0),
        (3.4, LONG),
        (2.9, LONG),
        (2.6, LONG + 0.7),
        (0.0, LONG + 1.3),
        (-2.6, LONG + 0.7),
        (-2.9, LONG),
    ]
    if step < 2:
        case.append(prism(strap, Axis.Y, -0.9, 0.9, TAPE))
    if step >= 1:
        outline = rounded(-HALF - 0.2, -HALF - 0.2, 2 * HALF + 0.4, 2 * HALF + 0.4, 1.6)
        for low in (1.0, 9.4):
            case.append(
                loft([[(x, y, z) for x, y in outline] for z in (low, low + 3.4)], TAPE, ends=False)
            )
    arch = [_over(_arch())] if step >= 2 else []
    bag = [_over(film) for film in _bag()] if step >= 3 else []
    hose: list[Solid] = []
    if step >= 4:
        way = curve(
            [
                (5.5, 3.5, LONG + 7.0),
                (11.0, 5.0, LONG + 8.0),
                (16.5, 5.5, LONG + 3.0),
                (18.0, 6.0, 7.0),
                (18.4, 6.4, 1.0),
            ],
            12,
        )
        radii = [1.75 if k % 2 else 1.45 for k in range(len(way))]
        hose = [
            replace(tube(way, radii, CHALK, count=12), edges=Edges.OUTER),
            tube(way[:7], 1.95, TAPE, count=12),
            lathe([(1.7, -2.4), (2.0, -2.3), (2.0, -0.4), (1.7, -0.3)], FLAME, 18.4, 6.4, count=18),
        ]
    return view.draw(shadow([*case, *arch, *hose]), case, arch, bag, hose)


def mailbox(view: View) -> str:
    """The filter as it hung in the lander, laid on a table."""

    def lay(things: list[Solid]) -> list[Solid]:
        """From standing on its end to lying on its side, the grating to the front."""
        return moved(turned(things, Axis.X, -90), 0, -4.0, HALF + 0.7)

    case, bag = lay([*_canister(), *_tape(), *_towel()]), lay(_bag())
    hose = _hose()
    ground = shadow([*case, *bag, *hose])
    return view.draw(ground, lay([_arch()]), case, bag, lay([_belt()]), hose)
