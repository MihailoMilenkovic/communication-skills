"""A field gun of the 1850s, in metres: a smooth bronze barrel on a wooden carriage.

It follows the twelve-pounders of the time, which looked much the same in every army: a barrel
of about 1.8 m with a swell at the muzzle, two wheels of 1.4 m with fourteen spokes, and a
single trail.
"""

import math

from ecmedia.bookfigs.solid import (
    IRON,
    STEEL,
    Axis,
    Finish,
    Shade,
    Solid,
    box,
    lathe,
    moved,
    prism,
    tube,
    turned,
)
from ecmedia.bookfigs.view import View, shadow

BRONZE = Shade(top="#f0c777", left="#d29b3d", right="#a57224")
WOOD = Shade(top="#c3cbd3", left="#98a4b0", right="#717e8b")
RADIUS, AXLE = 0.72, 0.72


def _wheel(y: float) -> list[Solid]:
    """A wheel that stands across the axle, `y` to the side."""
    tyre = [
        (RADIUS - 0.13, -0.045),
        (RADIUS - 0.02, -0.045),
        (RADIUS - 0.02, 0.045),
        (RADIUS - 0.13, 0.045),
    ]
    iron = [(RADIUS - 0.02, -0.05), (RADIUS, -0.05), (RADIUS, 0.05), (RADIUS - 0.02, 0.05)]
    hub = [
        (0.05, -0.17),
        (0.1, -0.15),
        (0.13, -0.05),
        (0.13, 0.06),
        (0.1, 0.16),
        (0.06, 0.2),
        (0.0, 0.2),
    ]
    out = [
        lathe([*profile, profile[0]], shade, count=36)
        for profile, shade in ((tyre, WOOD), (iron, IRON))
    ]
    out.append(lathe(hub, WOOD, count=18))
    for k in range(14):
        a = math.tau * k / 14
        out.append(
            tube(
                [
                    (0.11 * math.cos(a), 0.11 * math.sin(a), 0.0),
                    ((RADIUS - 0.12) * math.cos(a), (RADIUS - 0.12) * math.sin(a), 0.0),
                ],
                [0.036, 0.026],
                WOOD,
                count=6,
            )
        )
    return moved(turned(out, Axis.X, -90), 0, y, AXLE)


def field_gun() -> list[Solid]:
    """The gun with its muzzle to the lower right, the middle of its axle over the origin."""
    barrel = [
        (0.0, -0.78),
        (0.05, -0.77),
        (0.07, -0.72),
        (0.04, -0.67),
        (0.1, -0.64),
        (0.19, -0.6),
        (0.2, -0.54),
        (0.175, -0.52),
        (0.17, -0.2),
        (0.185, -0.18),
        (0.185, -0.14),
        (0.16, -0.12),
        (0.15, 0.3),
        (0.165, 0.32),
        (0.165, 0.36),
        (0.14, 0.38),
        (0.118, 1.02),
        (0.13, 1.04),
        (0.12, 1.08),
        (0.15, 1.2),
        (0.155, 1.25),
        (0.12, 1.27),
        (0.068, 1.27),
        (0.068, 1.1),
    ]
    made = (
        lathe(barrel, BRONZE, finish=Finish.GLOSS, count=26).turned(Axis.Y, 90).turned(Axis.Y, -3)
    )
    out = [made.moved(0, 0, AXLE + 0.36)]
    out.append(
        tube([(0.02, -0.26, AXLE + 0.33), (0.02, 0.26, AXLE + 0.33)], 0.05, BRONZE, count=12)
    )
    # The two cheeks that hold the barrel, and the beam that runs back to the ground.
    cheek = [(-0.62, 0.5), (-0.5, 0.86), (0.05, 1.04), (0.24, 0.98), (0.26, 0.72), (0.0, 0.62)]
    out += [prism(cheek, Axis.Y, y - 0.05, y + 0.05, WOOD) for y in (-0.22, 0.22)]
    trail = [
        (0.12, 0.6),
        (0.12, 0.78),
        (-0.6, 0.72),
        (-2.3, 0.16),
        (-2.42, 0.02),
        (-2.2, 0.0),
        (-0.6, 0.46),
    ]
    out.append(prism(trail, Axis.Y, -0.12, 0.12, WOOD))
    out.append(tube([(-2.2, -0.24, 0.16), (-2.2, 0.24, 0.16)], 0.025, IRON, count=8))
    out.append(tube([(-0.45, 0, 0.62), (-0.45, 0, 0.92)], 0.035, STEEL, count=8))
    out.append(box(-0.09, -0.78, AXLE - 0.1, 0.18, 1.56, 0.18, WOOD))
    return [*out, *_wheel(-0.78), *_wheel(0.78)]


def gun(view: View) -> str:
    things = field_gun()
    return view.draw(shadow(things), things)
