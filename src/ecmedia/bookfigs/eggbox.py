"""A dozen large white eggs in an open carton, and the receipt for them, in centimetres.

The carton is the usual one of grey paper pulp, after photographs. Its tray has a pocket for each
egg, low ridges between the pockets, a post with a hole wherever four pockets meet, and a rim. The
lid is about as deep as the tray, with sloping sides, and stands back from the hinge. An egg stands
on its pointed end with half of it out of the tray. No two eggs are quite alike. The total is the
one in Geoffrey Fowler's article.
"""

import math
from dataclasses import replace

from ecmedia.bookfigs.draw import BODY, INK, RED, Anchor, Weight, blend, line, path, text
from ecmedia.bookfigs.eggs import RECEIPT, dollars
from ecmedia.bookfigs.solid import (
    Axis,
    Edges,
    Finish,
    Outline,
    Point,
    Polygon,
    Shade,
    Solid,
    area,
    curve,
    flat,
    lathe,
    loft,
    oval,
    rounded,
)
from ecmedia.bookfigs.view import Side, View, shadow

STEP, LONG, DEEP, HIGH = 4.8, 30.0, 10.8, 4.2
EGG = Shade(top="#ffffff", left="#f8f4ec", right="#cfc6b7")
PULP = Shade(top="#d9d3c6", left="#c3bbac", right="#958c7b")
HOLLOW = flat("#6f6757")
PLACES = [(0.6 + STEP * (i + 0.5), 0.6 + STEP * (j + 0.5)) for j in range(2) for i in range(6)]
# Where four pockets meet, there is a post.
POSTS = [(0.6 + STEP * i, 0.6 + STEP) for i in range(1, 6)]
# The inside of the tray gets darker with depth: each part of it goes up to this height.
DEPTHS = ((1.4, 0.34), (2.4, 0.24), (3.2, 0.14), (3.8, 0.06), (9.0, 0.0))


def _step(t: float) -> float:
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _inside(x: float, y: float) -> float:
    """How high the pulp stands inside the tray at a point."""
    away = min(math.dist((x, y), p) for p in PLACES)
    pocket = 0.5 + 2.7 * _step((away - 0.9) / 1.6)
    post = max(4.9 * (1 - _step((math.dist((x, y), p) - 0.35) / 1.25)) for p in POSTS)
    edge = min(x, y, LONG - x, DEEP - y)
    wall = 0.5 + (HIGH - 0.5) * (1 - _step((edge - 0.3) / 0.9))
    return max(pocket, post, wall)


# The tray round one egg is a net of small faces, `FINE` by `FINE`, and goes down in strips from the
# back to the front: half of the strips lie behind the egg, and half before it.
FINE, STRIPS = 18, 6


def _tray(cx: float, cy: float) -> list[list[Solid]]:
    """The strips of the tray that belong to the egg at this place."""
    half = STEP / 2 + 0.6
    corner = rounded(0, 0, LONG, DEEP, 1.6, 8)
    # Each pocket has its own share of the tray, and the outer ones have the rim too.
    x0 = cx - half if cx < STEP else cx - STEP / 2
    x1 = cx + half if cx > LONG - STEP else cx + STEP / 2
    y0 = cy - half if cy < STEP else cy - STEP / 2
    y1 = cy + half if cy > STEP + 1 else cy + STEP / 2
    faces: list[dict[int, list[Polygon]]] = [{} for _ in range(STRIPS)]

    def at(i: int, j: int) -> Point:
        x, y = x0 + (x1 - x0) * i / FINE, y0 + (y1 - y0) * j / FINE
        return x, y, _inside(x, y)

    for i in range(FINE):
        for j in range(FINE):
            quad = (at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))
            x, y, z = (sum(p[k] for p in quad) / 4 for k in range(3))
            if _within(corner, x, y):
                depth = next(k for k, (top, _) in enumerate(DEPTHS) if z < top)
                strip = (i + j) * STRIPS // (2 * FINE - 1)
                # Two triangles, because the four corners are not in one plane.
                halves = [quad[:3], (quad[0], quad[2], quad[3])]
                faces[strip].setdefault(depth, []).extend(halves)
    return [
        [
            Solid(tuple(found), _darker(PULP, DEPTHS[depth][1]), edges=Edges.NONE)
            for depth, found in strip.items()
        ]
        for strip in faces
    ]


def _within(outline: Outline, x: float, y: float) -> bool:
    """Whether a point is inside an outline that has no dents."""
    return all(
        (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) >= 0
        for a, b in zip(outline, [*outline[1:], outline[0]], strict=True)
        if a != b
    )


def _darker(shade: Shade, by: float) -> Shade:
    return Shade(
        top=blend(shade.top, "#4b4437", by),
        left=blend(shade.left, "#4b4437", by),
        right=blend(shade.right, "#4b4437", by),
    )


def egg(x: float, y: float, z: float, k: int) -> Solid:
    """Egg number `k`: about 5.7 cm long and 4.4 cm wide, its blunt end up, its foot at `z`."""
    long = 5.7 * (1 + 0.035 * math.sin(k * 2.4))
    wide = 2.18 * (1 + 0.02 * math.sin(k * 1.7 + 1))
    blunt = 0.12 + 0.035 * math.sin(k * 3.1)
    side = []
    for n in range(29):
        a = math.radians(-90 + 180 * n / 28)
        up = math.sin(a)
        side.append((wide * math.cos(a) * (1 + blunt * up - 0.03 * up * up), long / 2 * (1 + up)))
    made = lathe(side, EGG, 0, 0, Finish.GLOSS, count=36)
    lean = 5 * math.sin(k * 2.9)
    return made.turned(Axis.X, lean).turned(Axis.Y, 4 * math.cos(k * 1.3)).moved(x, y, z)


def _ring(x: float, y: float, wide: float, r: float, z: float) -> list[Point]:
    return [(a, b, z) for a, b in rounded(x - wide / 2, y - wide / 2, wide, wide, r, 6)]


def _cup(x: float, y: float) -> Solid:
    """The outside of one pocket, wide at the rim and narrow at the foot."""
    side = curve([(2.5, 0.0, 0), (3.0, 0.2, 0), (3.9, 1.9, 0), (4.7, HIGH - 0.3, 0)], 6)
    made = loft([_ring(x, y, wide, wide * 0.42, z) for wide, z, _ in side], PULP)
    # It is open at the top.
    return replace(made, faces=made.faces[:-1])


def _before_the_eggs(cup: Solid) -> Solid:
    """The part of a pocket's outside that we see below the front edge of the rim."""
    kept = tuple(
        f
        for f in cup.faces
        if all(p[2] - p[1] < HIGH - DEEP for p in f) or all(p[2] - p[0] < HIGH - LONG for p in f)
    )
    return replace(cup, faces=kept, edges=Edges.NONE)


def _lid() -> list[Solid]:
    """The lid as it lies when it's shut, over the tray, its hinge at y = 0: open to below."""
    high, slope, thick = 3.6, 1.5, 0.3

    def ring(inset: float, z: float) -> list[Point]:
        outline = rounded(inset, inset, LONG - 2 * inset, DEEP - 2 * inset, 1.6, 8)
        return [(a, b, z) for a, b in outline]

    outside = loft([ring(0, 0), ring(0, thick), ring(slope, high), ring(slope + 0.5, high + 0.25)],
                   PULP, ends=False)  # fmt: skip
    walls = loft([ring(0.55, 0), ring(slope + 0.4, high - 0.2)], PULP, ends=False)
    inside = Solid(tuple(f[::-1] for f in walls.faces), _darker(PULP, 0.08), edges=Edges.ALL)
    # The rim is a flat band, and its width is the thickness of the pulp and its fold.
    band = Solid(
        tuple(
            (a, b, c, d)[::-1]
            for a, b, c, d in zip(
                ring(0, 0), [*ring(0, 0)[1:], ring(0, 0)[0]],
                [*ring(0.55, 0)[1:], ring(0.55, 0)[0]], ring(0.55, 0), strict=True,
            )
        ),
        PULP,
    )  # fmt: skip

    def under(outline: Outline, z: float, shade: Shade, edges: Edges) -> Solid:
        made = area(outline, Axis.Z, z, shade, edges)
        return Solid(tuple(face[::-1] for face in made.faces), shade, edges=edges)

    s = slope + 0.4
    roof = under(rounded(s, s, LONG - 2 * s, DEEP - 2 * s, 1.6, 8), high - 0.2,
                 _darker(PULP, 0.04), Edges.NONE)  # fmt: skip
    return [outside, roof, inside, band]


def _receipt(view: View, x: float, y: float) -> str:
    """The slip on the table, in tenths of a centimetre, 10 cm wide."""
    foot, wide = 128, 102
    teeth = "".join(f"L{x - 3},{foot - 3} L{x - 6},{foot} " for x in range(wide, 0, -6))
    out = path(f"M0,0 H{wide} V{foot} {teeth}Z", "#ffffff", INK, 1.1)
    out += text(wide / 2, 15, "Groceries", 10, INK, Anchor.MIDDLE, Weight.BOLD)
    for i, (name, cents) in enumerate(RECEIPT):
        out += text(6, 30 + 11.5 * i, name, 7.8, BODY)
        out += text(wide - 6, 30 + 11.5 * i, dollars(cents), 7.8, BODY, Anchor.END)
    out += line(6, 95, wide - 6, 95, INK, 0.9)
    total = dollars(sum(cents for _, cents in RECEIPT))
    out += text(6, 113, "Total", 12, INK, weight=Weight.BOLD)
    out += text(wide - 6, 113, total, 14, RED, Anchor.END, Weight.BOLD)
    return view.lettering(Side.TOP, (x, y, 0), f'<g transform="scale(.1)">{out}</g>')


def egg_box(view: View) -> str:
    """Six eggs in each of two rows, the lid open, and what they cost in front."""
    cups = [_cup(x, y) for x, y in PLACES]
    edge = rounded(0, 0, LONG, DEEP, 1.6, 8)
    # Only the lip of the rim is to be seen from outside.
    lip = loft([[(x, y, z) for x, y in edge] for z in (HIGH - 0.35, HIGH)], PULP, ends=False)
    # Open by a little more than a right angle, so that it leans back on its hinge.
    lid = [t.turned(Axis.X, 104).moved(0, 0, HIGH) for t in _lid()]
    layers: list[list[Solid]] = [lid[:1], lid[1:2], lid[2:], cups]
    # The outside of the tray stands between us and the lower half of the eggs, so it comes last.
    nearest = [_before_the_eggs(cup) for cup in cups]
    # From the back of the tray to the front, one pocket after another.
    for k, (x, y) in sorted(enumerate(PLACES), key=lambda place: sum(place[1])):
        strips = _tray(x, y)
        layers += [*strips[: STRIPS // 2], [egg(x, y, 1.15, k)], *strips[STRIPS // 2 :]]
        if y < STEP and x < LONG - STEP:
            hole = oval(x + STEP / 2, y + STEP / 2, 0.3, 0.3)
            layers.append([area(hole, Axis.Z, 4.95, HOLLOW, Edges.ALL)])
    ground = view.draw(shadow([*cups, lip, lid[0]]))
    return ground + _receipt(view, 5.0, DEEP + 3.0) + view.draw(*layers, nearest, [lip])
