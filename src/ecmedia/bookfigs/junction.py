"""The motorway junction of the chapter on road signs, with its sign, as a model in metres.

This is one side of the motorway, with the traffic driving away from us on the left, as in Britain:
the hard shoulder is on its left, and the slip road leaves on that side. The lanes are 3.65 m
wide and the shoulder 2.7 m. The board is 7 m by 5 m, on posts of rolled steel.
"""

from dataclasses import replace

from ecmedia.bookfigs.draw import INK, WHITE
from ecmedia.bookfigs.signs import BLUE, board, lettered, map_board
from ecmedia.bookfigs.solid import (
    CHALK,
    FLAME,
    IRON,
    LAWN,
    STEEL,
    Axis,
    Edges,
    Shade,
    Solid,
    area,
    ball,
    cropped,
    cylinder,
    flat,
    lathe,
    moved,
    prism,
    rectangle,
    ribbon,
)
from ecmedia.bookfigs.view import (
    View,
    shadow,
)

OUTLINE = flat(INK)
TRUNK = Shade(top="#9a8570", left="#8a7360", right="#6a5646")
TARMAC = Shade(top="#c3cad2", left="#a9b2bc", right="#8f99a5")
LEFT, RIGHT, FAR, NEAR = -11.4, 12.4, 0.0, 27.0
SHOULDER, LANE = 2.7, 3.65
EDGE = SHOULDER + 2 * LANE
# Where the board stands: its left corner on the ground.
BOARD_AT = (-9.2, 23.6)


def _strip(x0: float, x1: float, y0: float, y1: float, shade: Shade, z: float = 0) -> Solid:
    return area([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], Axis.Z, z, shade)


# The middle of the slip road, from where it has left the shoulder to the end of the model.
SLIP = [(2.6 - 13.5 * (k / 20) ** 1.8, 22.0 - 23.0 * k / 20) for k in range(24)]


def _road(line: list[tuple[float, float]], wide: float, shade: Shade) -> Solid:
    return cropped(ribbon(line, wide, 0, shade), (LEFT, RIGHT), (FAR, NEAR))


def _ground() -> list[Solid]:
    out = [_strip(LEFT, RIGHT, FAR, NEAR, LAWN)]
    out.append(_road(SLIP, 5.0, TARMAC))
    out += [_strip(0, EDGE + 0.4, FAR, NEAR, TARMAC)]
    white = flat(WHITE)
    # The line along the shoulder is broken where the slip road leaves.
    out.append(_strip(SHOULDER - 0.1, SHOULDER + 0.1, 19.0, NEAR, white))
    out.append(_strip(SHOULDER - 0.1, SHOULDER + 0.1, FAR, 9.0, white))
    out += [_strip(SHOULDER - 0.1, SHOULDER + 0.1, y, y + 0.8, white) for y in (10, 12, 14, 16)]
    for side in (-2.2, 2.2):
        out.append(_road([(x + side, y) for x, y in SLIP[9:]], 0.2, white))
    out.append(_strip(EDGE - 0.1, EDGE + 0.1, FAR, NEAR, white))
    x = SHOULDER + LANE
    out += [_strip(x - 0.09, x + 0.09, y, y + 1.6, white) for y in range(1, 26, 4)]
    return out


def car(x: float, y: float, shade: Shade) -> list[Solid]:
    """A small saloon of the 1950s, driving away from us, with its left front corner at (x, y)."""
    long, wide = 3.9, 1.55
    body = [
        (0, 0.35),
        (0.0, 0.62),
        (0.15, 0.82),
        (1.1, 0.94),
        (3.1, 0.96),
        (3.6, 0.86),
        (3.88, 0.66),
        (long, 0.35),
    ]
    cabin = [(1.0, 0.92), (1.4, 1.42), (1.7, 1.52), (2.5, 1.52), (2.85, 1.4), (3.25, 0.94)]
    glass = Shade(top="#7d8894", left="#4d5864", right="#3a444f")
    out = [prism(body, Axis.X, 0, wide, shade), prism(cabin, Axis.X, 0.14, wide - 0.14, shade)]
    side = [(1.3, 1.0), (1.56, 1.36), (2.42, 1.36), (2.72, 1.28), (2.92, 1.0)]
    out.append(area(side, Axis.X, wide - 0.14, glass, Edges.ALL))
    for dy in (0.72, 3.1):
        wheel = cylinder(0, 0, 0, 0.33, 0.16, IRON, count=16).turned(Axis.Y, 90)
        out.append(wheel.moved(wide - 0.12, dy, 0.33))
    # The back window, on its slope.
    out.append(Solid((((0.3, 2.9, 1.36), (wide - 0.3, 2.9, 1.36), (wide - 0.28, 3.2, 1.02),
                       (0.28, 3.2, 1.02))[::-1],), glass))  # fmt: skip
    # Its tail lamps, because it drives away from us.
    for a in (0.12, wide - 0.42):
        lamp = [(a, 0.46), (a + 0.3, 0.46), (a + 0.3, 0.6), (a, 0.6)]
        out.append(area(lamp, Axis.Y, long + 0.01, FLAME))
    return moved(out, x, y)


# The crown of a tree as round masses of leaves: (across, along, up, radius), for a height of 1.
LEAVES = ((0.0, 0.0, 0.62, 0.25), (0.17, 0.02, 0.5, 0.17), (-0.15, 0.08, 0.5, 0.18),
          (0.02, 0.18, 0.52, 0.16), (0.03, -0.16, 0.54, 0.17), (0.1, 0.09, 0.73, 0.16),
          (-0.09, -0.03, 0.79, 0.16))  # fmt: skip


def tree(x: float, y: float, high: float, line: float = 0.09, fine: int = 14) -> list[Solid]:
    """A broad tree in full leaf, `high` metres tall, with an outline `line` metres wide."""
    leaves = Shade(top="#d5e0c9", left="#abbd9b", right="#7f9572")
    out = [lathe([(0.045 * high, 0), (0.028 * high, high * 0.16), (0.03 * high, high * 0.45)],
                 TRUNK, x, y, count=10)]  # fmt: skip
    # The outline goes round the whole crown, not round each mass, so it's a larger dark crown that
    # stands straight behind this one as the reader looks.
    back = -high * 0.7
    for a, b, up, r in sorted(LEAVES, key=lambda mass: sum(mass[:3])):
        spot = (x + a * high, y + b * high, up * high)
        out.append(replace(ball(*spot, r * high, leaves, count=fine), edges=Edges.NONE))
        far = (spot[0] + back, spot[1] + back, spot[2] + back)
        out.insert(0, replace(ball(*far, r * high + line, OUTLINE, count=fine), edges=Edges.NONE))
    return out


def junction(view: View) -> str:
    """The junction with nothing on the road that a driver doesn't meet, and its sign in blue."""
    x, y = BOARD_AT
    things = [
        *moved(board(BLUE), x, y),
        *car(SHOULDER + 0.9, 17.5, CHALK),
        *car(SHOULDER + LANE + 1.0, 4.0, STEEL),
    ]
    # All of the trees stand behind the sign and the cars.
    trees: list[Solid] = []
    for a, b, high in ((-3.0, 2.6, 5.4), (-10.2, 8.2, 4.6), (-9.4, 12.6, 6.2), (-9.8, 17.4, 5.0)):
        trees += tree(a, b, high)
    standing = [*things, *(part for part in trees if part.shade is not OUTLINE)]
    cast = shadow(standing, 0, rectangle(LEFT, RIGHT, FAR, NEAR))
    cx, cy = view.at((x, y, 0))
    at_board = View(view.scale, cx, cy)
    return view.draw(_ground(), cast, *([part] for part in trees), things) + lettered(
        at_board, map_board()
    )
