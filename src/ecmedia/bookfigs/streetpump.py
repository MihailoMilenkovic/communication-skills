"""The pump in Broad Street, in feet.

It follows the replica that stands in Broadwick Street, with the handle put back.
"""

from ecmedia.bookfigs.solid import IRON, Axis, Finish, Solid, curve, cylinder, lathe, prism, tube

# The outside of the post, as (radius, height).
POST = [
    (0.34, 0),
    (0.34, 0.12),
    (0.2, 0.2),
    (0.19, 0.6),
    (0.25, 0.64),
    (0.25, 0.72),
    (0.2, 0.76),
    (0.19, 1.8),
    (0.26, 1.85),
    (0.26, 1.95),
    (0.2, 2.0),
    (0.2, 2.95),
    (0.3, 3.12),
    (0.46, 3.2),
    (0.46, 3.3),
    (0.42, 3.34),
    (0.42, 4.16),
    (0.46, 4.2),
    (0.46, 4.28),
    (0.42, 4.32),
    (0.42, 4.95),
    (0.5, 5.0),
    (0.58, 5.05),
    (0.58, 5.16),
    (0.3, 5.26),
    (0.14, 5.4),
    (0.12, 5.55),
    (0.19, 5.6),
    (0.12, 5.66),
    (0.2, 5.76),
    (0.24, 5.84),
    (0.2, 5.92),
    (0.1, 5.98),
    (0.05, 6.1),
    (0.08, 6.18),
    (0.02, 6.24),
]


def pump(x: float, y: float) -> list[Solid]:
    """The street pump, spout to the left and handle to the right; 6 feet to its tip."""
    spout = curve([(-0.38, 0, 3.72), (-0.8, 0, 3.72), (-0.98, 0, 3.66), (-1.02, 0, 3.42)], 5)
    handle = curve(
        [
            (0.76, 0, 4.72),
            (1.0, 0, 4.6),
            (1.2, 0, 4.1),
            (1.3, 0, 3.3),
            (1.42, 0, 2.5),
            (1.62, 0, 2.1),
        ],
        5,
    )
    thick = [0.09 - 0.035 * i / (len(handle) - 1) for i in range(len(handle))]
    bracket = [
        (0.4, 4.3),
        (0.55, 4.45),
        (0.86, 4.62),
        (0.9, 4.74),
        (0.82, 4.84),
        (0.62, 4.9),
        (0.4, 5.0),
    ]
    things = [
        lathe(POST, IRON, 0, 0, Finish.GLOSS),
        tube(spout, 0.09, IRON, Finish.GLOSS),
        cylinder(-1.02, 0, 3.38, 0.13, 0.08, IRON),
        prism(bracket, Axis.Y, -0.07, 0.07, IRON),
        tube(handle, thick, IRON, Finish.GLOSS),
    ]
    return [t.moved(x, y, 0) for t in things]
