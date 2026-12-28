"""The spare key of a front door, on its ring with a paper tag, in centimetres.

It's a key for a pin-tumbler lock, which most front doors have: a round bow with a hole in it, and a
blade with a groove along it and cuts of different depths.
"""

import math

from ecmedia.bookfigs.solid import (
    CHALK,
    STEEL,
    Axis,
    Edges,
    Finish,
    Shade,
    Solid,
    area,
    flat,
    moved,
    oval,
    prism,
    tube,
    turned,
)
from ecmedia.bookfigs.view import View, shadow

BRASS = Shade(top="#f5cf7c", left="#d29b3d", right="#a57224")
THICK = 0.26
# The blade, from the bow to the tip: the cuts are on its upper edge, as (along, up).
CUTS = [
    (1.7, 0.42),
    (2.15, 0.42),
    (2.35, 0.1),
    (2.55, 0.1),
    (2.75, 0.3),
    (2.95, 0.3),
    (3.1, -0.05),
    (3.3, -0.05),
    (3.5, 0.22),
    (3.7, 0.22),
    (3.85, 0.05),
    (4.05, 0.05),
    (4.25, 0.33),
    (4.4, 0.33),
    (4.6, 0.12),
    (4.8, 0.12),
    (5.0, 0.3),
    (5.3, 0.05),
    (5.42, -0.12),
]


def spare_key() -> list[Solid]:
    """The key flat on a table, its bow at the origin, with a ring and a tag."""
    bow = [
        (1.45 * math.cos(math.radians(a)), 1.45 * math.sin(math.radians(a)))
        for a in range(20, 341, 10)
    ]
    shape = [
        *bow,
        (1.6, -0.5),
        (1.6, -0.42),
        (5.2, -0.42),
        (5.42, -0.2),
        *CUTS[::-1],
        (1.6, 0.42),
        (1.6, 0.5),
    ]
    key = [prism([(x, -y) for x, y in shape], Axis.Z, 0.0, THICK, BRASS)]
    key.append(
        area(
            [(1.9, 0.12), (5.1, 0.12), (5.1, 0.26), (1.9, 0.26)],
            Axis.Z,
            THICK,
            flat("#b98430"),
            Edges.ALL,
        )
    )
    key.append(area(oval(-0.75, 0, 0.4, 0.4, 20), Axis.Z, THICK, flat("#ffffff"), Edges.ALL))
    # The ring goes down through the key's hole and comes up through the hole of the tag.
    hole, eye, high = (-0.75, 0.0), (-2.9, 1.35), 0.14
    middle = ((hole[0] + eye[0]) / 2, (hole[1] + eye[1]) / 2)
    r = math.dist(hole, eye) / 2
    start = math.atan2(hole[1] - middle[1], hole[0] - middle[0])
    ring = [
        (
            middle[0] + r * math.cos(start + t),
            middle[1] + r * math.sin(start + t),
            high + 0.13 + 0.2 * math.sin(t),
        )
        for t in (math.tau * k / 60 for k in range(61))
    ]
    tag = [(-0.7, -0.5), (0.0, -1.0), (3.5, -1.0), (3.5, 1.0), (0.0, 1.0), (-0.7, 0.5)]
    paper = [
        prism(tag, Axis.Z, 0, 0.06, CHALK),
        area(oval(0, 0, 0.26, 0.26, 16), Axis.Z, 0.06, STEEL, Edges.ALL),
    ]
    return [
        *moved(key, 0, 0, high),
        *moved(turned(paper, Axis.Z, 140), *eye, high + 0.06),
        tube(ring, 0.09, STEEL, Finish.GLOSS, 14),
    ]


def door_key(view: View) -> str:
    things = spare_key()
    return view.draw(shadow(things), things)
