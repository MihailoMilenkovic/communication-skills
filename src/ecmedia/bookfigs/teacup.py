"""A cup of hot tea, and over it a spoon of gallium that has just come out, in centimetres.

Gallium melts at 30 degrees Celsius, so a teaspoon that is cast from it doesn't last in tea. The
end that was in the tea has gone soft and runs down in bright drops like mercury, and the handle
is still solid.
"""

import math
from dataclasses import replace
from functools import partial

from ecmedia.bookfigs.draw import INK, WHITE, path
from ecmedia.bookfigs.solid import (
    Axis,
    Edges,
    Finish,
    Point,
    Shade,
    Solid,
    area,
    curve,
    lathe,
    moved,
    oval,
    smooth,
    tube,
)
from ecmedia.bookfigs.view import View, shadow

TEA = Shade(top="#c9773a", left="#c06a2c", right="#9c501c")
RIPPLE = Shade(top="#dd9a63", left="#dd9a63", right="#dd9a63")
SILVER = Shade(top="#f6f8fa", left="#c3ccd5", right="#707d8a")
CLAY = Shade(top="#ffffff", left="#f3f5f7", right="#cdd4db")
# The outside of the cup and then its inside, as (radius, height).
OUTER = [(2.15, 0.0), (2.15, 0.3),
         *smooth([(2.2, 0.45), (3.2, 1.2), (3.95, 2.5), (4.3, 4.0), (4.5, 5.9)])]  # fmt: skip
# Only down to a little under the tea, which hides the rest.
INNER = [(4.42, 6.0), (4.3, 5.95), (4.12, 4.8)]
LEVEL = 5.1
# How high the middle of the saucer is, where the cup stands.
LIFT = 0.32
SAUCER = [(2.4, 0), (4.6, 0.25), (6.9, 1.0), (7.1, 1.15), (6.8, 1.12), (4.5, 0.45), (2.6, 0.3),
          (0, 0.3)]  # fmt: skip


# The middle of the handle, as (out from the axis of the cup, height).
HANDLE = [(4.0, 2.3), (4.9, 1.75), (5.8, 2.2), (6.25, 3.4), (5.8, 4.7), (4.2, 5.0)]
HANDLE_WIDE = 0.8


def _handle(view: View) -> str:
    """The handle, to the left: a round bar, so it's as wide on paper wherever it turns."""
    half = math.sqrt(0.5)
    way = [view.at(p) for p in curve([(-r * half, r * half, z + LIFT) for r, z in HANDLE])]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in way)
    wide = HANDLE_WIDE * view.scale
    out = path(d, "none", INK, wide + 3.2) + path(d, "none", "#d9dfe5", wide)
    lit = "M" + " L".join(f"{x - wide * 0.1:.1f},{y - wide * 0.12:.1f}" for x, y in way)
    return out + path(lit, "none", "#f4f6f8", wide * 0.66)


# Half of the spoon's outline, as (across, along), from the end of the hanging drop to the handle's
# end, and the hollow of its bowl. Half of the bowl has gone, and what is left hangs down.
SPOON = [(0.0, -1.6), (0.24, -1.5), (0.34, -1.2), (0.25, -0.82), (0.17, -0.45), (0.32, -0.02),
         (0.8, 0.36), (1.14, 0.95), (1.2, 1.6), (1.02, 2.3), (0.6, 2.95), (0.3, 3.5), (0.22, 4.4),
         (0.24, 5.6), (0.33, 7.0), (0.45, 8.2), (0.42, 8.7), (0.22, 9.0), (0.0, 9.06)]  # fmt: skip
HOLLOW = [(0.0, 0.3), (0.55, 0.48), (0.85, 1.0), (0.9, 1.6), (0.72, 2.2), (0.36, 2.62), (0.0, 2.74)]


def _spoon(view: View, at: Point, lean: float) -> str:
    """The spoon from the front, leaned over by some degrees, bright as mercury."""
    x, y = view.at(at)
    k = view.scale * 1.1

    def outline(half: list[tuple[float, float]]) -> str:
        right = smooth(half)
        ring = [*right, *((-a, b) for a, b in right[-2:0:-1])]
        return "M" + " L".join(f"{a * k:.1f},{-b * k:.1f}" for a, b in ring) + " Z"

    shades = (("metal", "#eef2f5", "#aab5c0", "#6d7986"), ("bowl", "#6f7b88", "#a5b0bb", "#eef2f5"))
    out = "".join(
        f'<linearGradient id="{name}"><stop offset="0" stop-color="{a}"/>'
        f'<stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>'
        for name, a, b, c in shades
    )
    out += path(outline(SPOON), "url(#metal)", INK, 1.6)
    out += path(outline(HOLLOW), "url(#bowl)", "#5a6672", 1)
    # The light on the drop, and along the handle.
    out += path(f"M{-0.12 * k:.1f},{1.3 * k:.1f} V{1.1 * k:.1f}", "none", WHITE, 2)
    out += path(
        f"M{-0.06 * k:.1f},{-4.4 * k:.1f} L{-0.14 * k:.1f},{-7.8 * k:.1f}", "none", WHITE, 1.6
    )
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({lean:g})">{out}</g>'


def _drop(size: float) -> Solid:
    """A falling drop, round below and drawn out above."""
    side = [(0.0, -0.5), (0.3, -0.42), (0.48, -0.1), (0.42, 0.2), (0.2, 0.6), (0.06, 0.95),
            (0.0, 1.05)]  # fmt: skip
    made = lathe(smooth(side), SILVER, finish=Finish.GLOSS)
    return made.mapped(partial(_larger, size))


def _larger(size: float, p: Point) -> Point:
    return p[0] * size, p[1] * size, p[2] * size


def teacup(view: View) -> str:
    """The whole cup, the rings where drops have gone in, the drop on its way, and the spoon."""
    saucer = lathe(smooth(SAUCER), CLAY, finish=Finish.GLOSS, count=44)
    # The outside with the rim, and the inside, each open where a lathe would close it.
    outside = lathe([*OUTER, *INNER[:2]], CLAY, count=40, finish=Finish.GLOSS)
    outside = replace(outside, faces=outside.faces[:-1])
    inside = lathe(INNER[1:], CLAY, count=40, finish=Finish.GLOSS)
    inside = replace(inside, faces=inside.faces[:-2])
    body = [outside]
    # It throws a shadow, and is drawn flat.
    half = math.sqrt(0.5)
    bar = tube(curve([(-r * half, r * half, z) for r, z in HANDLE]), HANDLE_WIDE / 2, CLAY)
    tea = [area(oval(0, 0, 4.18, 4.18), Axis.Z, LEVEL, TEA, Edges.ALL)]
    rings = [area(oval(-0.65, 0.65, r, r), Axis.Z, LEVEL, shade)
             for r, shade in ((1.7, RIPPLE), (1.45, TEA), (0.85, RIPPLE), (0.62, TEA))]  # fmt: skip
    out = view.draw(
        shadow([saucer, *body, bar]), [saucer], shadow([*body, bar], 0.8, oval(0, 0, 6.9, 6.9))
    )
    drop = _drop(0.75).moved(-0.65, 0.65, 7.6)
    out += _handle(view)
    # The front of the rim hides the near edge of the tea, so the outside comes after it.
    layers = [[inside], [*tea, *rings], body]
    out += view.draw(*(moved(layer, 0, 0, LIFT) for layer in layers), [drop])
    return out + _spoon(view, (-0.65, 0.65, 11.4), 24)
