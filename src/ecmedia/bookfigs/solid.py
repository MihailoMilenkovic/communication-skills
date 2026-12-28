"""Solid things for the books' figures: one camera, one light, and three tones of each colour.

A thing is a list of `Solid`s, built from boxes, prisms, lathed shapes, lofts and
tubes, in units of its own (metres, inches, studs). Of the axes, x runs down to
the right on the paper, y down to the left, and z up. So the reader sees three
sides of a box: its top (`z` up), its left front (`y` up) and its right front
(`x` up). The light comes from the left and above: a top is light, a left front
is middling and a right front is dark.

A mark on a face (a label, a window, a strip of tape) is an `area` in the plane of that face, later
in the list than the face. `ecmedia.bookfigs.view` puts a list of solids on the paper.
"""

import itertools
import math
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, replace
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

type Point = tuple[float, float, float]
type Polygon = tuple[Point, ...]
type Outline = Sequence[tuple[float, float]]


class Shade(BaseModel):
    """A colour on the three sides that we see: the top, the left front and the right front."""

    model_config = ConfigDict(frozen=True)

    top: str
    left: str
    right: str


def flat(colour: str) -> Shade:
    """The same colour on every side, for a mark, a shadow or a cut."""
    return Shade(top=colour, left=colour, right=colour)


# The quiet colours, for whatever isn't the subject.
CHALK = Shade(top="#ffffff", left="#eef1f4", right="#d5dbe1")
PALE = Shade(top="#eceff2", left="#d3d9df", right="#b3bcc6")
STEEL = Shade(top="#d3dae1", left="#a9b4bf", right="#7f8c99")
SLATE = Shade(top="#9aa6b2", left="#74818e", right="#566370")
IRON = Shade(top="#6b7683", left="#46515d", right="#2c353f")
SAND = Shade(top="#efe6d3", left="#dccfb4", right="#c2b290")
LAWN = Shade(top="#e3e9dc", left="#cdd6c3", right="#b3bfa7")
# The colours for the one thing that a drawing is about.
FLAME = Shade(top="#ff9166", left="#ff6b35", right="#d94f1c")
LAGOON = Shade(top="#3fa39c", left="#1f8480", right="#125f60")
BRICK = Shade(top="#d49a80", left="#bf7a5e", right="#9d5b43")
SEA = Shade(top="#d3e9ee", left="#a9d2dc", right="#83b7c5")


class Finish(StrEnum):
    """What a surface is like."""

    MATT = "matt"
    # A lighter stripe where the light strikes a curve.
    GLOSS = "gloss"
    # Glass, water and film: what is behind it shows.
    CLEAR = "clear"


class Seen(StrEnum):
    """From where the faces of a solid can be seen."""

    OUTSIDE = "outside"
    # A sheet, or a thing that is cut open.
    BOTH = "both"


class Edges(StrEnum):
    """Which edges get a line."""

    ALL = "all"
    # Only where the thing ends against what is behind it.
    OUTER = "outer"
    NONE = "none"


@dataclass(frozen=True, slots=True)
class Solid:
    """Faces that belong together, each a flat polygon, counter-clockwise from outside."""

    faces: tuple[Polygon, ...]
    shade: Shade
    finish: Finish = Finish.MATT
    seen: Seen = Seen.OUTSIDE
    edges: Edges = Edges.ALL
    opacity: float = 1.0
    # How many faces go once round it, for a thing that is made of rings.
    around: int = 0

    def mapped(self, move: Callable[[Point], Point]) -> "Solid":
        return replace(self, faces=tuple(tuple(move(p) for p in f) for f in self.faces))

    def moved(self, x: float = 0, y: float = 0, z: float = 0) -> "Solid":
        return self.mapped(lambda p: (p[0] + x, p[1] + y, p[2] + z))

    def turned(self, axis: "Axis", degrees: float, about: Point = (0, 0, 0)) -> "Solid":
        """Turned about an axis through `about`: about z, from x towards y, and so on round."""
        i, j = {Axis.X: (1, 2), Axis.Y: (2, 0), Axis.Z: (0, 1)}[axis]
        cos, sin = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))

        def turn(p: Point) -> Point:
            out = list(p)
            a, b = p[i] - about[i], p[j] - about[j]
            out[i], out[j] = about[i] + a * cos - b * sin, about[j] + a * sin + b * cos
            return out[0], out[1], out[2]

        return self.mapped(turn)


class Axis(StrEnum):
    X = "x"
    Y = "y"
    Z = "z"


def moved(things: Iterable[Solid], x: float = 0, y: float = 0, z: float = 0) -> list[Solid]:
    return [t.moved(x, y, z) for t in things]


def turned(
    things: Iterable[Solid], axis: Axis, degrees: float, about: Point = (0, 0, 0)
) -> list[Solid]:
    return [t.turned(axis, degrees, about) for t in things]


# --- shapes ---------------------------------------------------------------------------------


def _place(axis: Axis, a: float, b: float, along: float) -> Point:
    """The point (a, b) of a drawing that lies across `axis`, at `along` on the axis."""
    match axis:
        case Axis.X:
            return along, a, b
        case Axis.Y:
            return a, along, b
        case Axis.Z:
            return a, b, along


def _area(outline: Outline) -> float:
    pairs = zip(outline, [*outline[1:], outline[0]], strict=True)
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in pairs) / 2


def _convex_pieces(outline: Outline) -> list[Outline]:
    """The outline itself if it bulges everywhere, or else triangles that fill it."""
    points = list(outline)

    def turn(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
        return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])

    n = len(points)
    if all(turn(points[i - 1], points[i], points[(i + 1) % n]) >= -1e-9 for i in range(n)):
        return [points]
    out: list[Outline] = []
    while len(points) > 3:
        for i in range(len(points)):
            a, b, c = points[i - 1], points[i], points[(i + 1) % len(points)]
            if turn(a, b, c) <= 1e-12:
                continue
            others = (p for p in points if p not in (a, b, c))
            if any(min(turn(a, b, p), turn(b, c, p), turn(c, a, p)) >= 0 for p in others):
                continue
            out.append([a, b, c])
            del points[i]
            break
        else:
            raise ValueError("the outline crosses itself")
    return [*out, points]


def prism(
    outline: Outline, axis: Axis, start: float, end: float, shade: Shade,
    finish: Finish = Finish.MATT,
) -> Solid:  # fmt: skip
    """An outline drawn across `axis` and pulled along it.

    Across x the outline is in (y, z), across y in (x, z), and across z in (x, y).
    """
    points = list(outline) if _area(outline) > 0 else list(outline)[::-1]
    low, high = min(start, end), max(start, end)
    # Across y the two axes of the drawing run the other way round, and so do its faces.
    order = -1 if axis is Axis.Y else 1
    faces: list[Polygon] = []
    for piece in _convex_pieces(points):
        faces.append(tuple(_place(axis, a, b, high) for a, b in piece[::order]))
        faces.append(tuple(_place(axis, a, b, low) for a, b in piece[::-order]))
    for p, q in zip(points, [*points[1:], points[0]], strict=True):
        side = [_place(axis, *p, low), _place(axis, *q, low), _place(axis, *q, high),
                _place(axis, *p, high)]  # fmt: skip
        faces.append(tuple(side[::order]))
    return Solid(tuple(faces), shade, finish)


def box(
    x: float, y: float, z: float, wide: float, deep: float, high: float, shade: Shade,
    finish: Finish = Finish.MATT,
) -> Solid:  # fmt: skip
    """A box from its lowest corner: `wide` along x, `deep` along y and `high` along z."""
    return prism([(x, y), (x + wide, y), (x + wide, y + deep), (x, y + deep)], Axis.Z, z, z + high,
                 shade, finish)  # fmt: skip


def rounded(x: float, y: float, wide: float, high: float, r: float, steps: int = 9) -> Outline:
    """The outline of a rectangle with round corners."""
    corners = ((x + wide - r, y + high - r, 0), (x + r, y + high - r, 90), (x + r, y + r, 180),
               (x + wide - r, y + r, 270))  # fmt: skip
    return [
        (cx + r * math.cos(math.radians(a + 90 * i / steps)),
         cy + r * math.sin(math.radians(a + 90 * i / steps)))
        for cx, cy, a in corners for i in range(steps + 1)
    ]  # fmt: skip


def rectangle(x0: float, x1: float, y0: float, y1: float) -> Outline:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def oval(cx: float, cy: float, rx: float, ry: float, count: int = 44) -> Outline:
    return [
        (cx + rx * math.cos(math.tau * i / count), cy + ry * math.sin(math.tau * i / count))
        for i in range(count)
    ]


def area(
    outline: Outline, axis: Axis, at: float, shade: Shade, edges: Edges = Edges.NONE,
    opacity: float = 1.0,
) -> Solid:  # fmt: skip
    """A mark without thickness on a face across `axis`: put it after that face in the list."""
    points = list(outline) if _area(outline) > 0 else list(outline)[::-1]
    order = -1 if axis is Axis.Y else 1
    faces = tuple(
        tuple(_place(axis, a, b, at) for a, b in p[::order]) for p in _convex_pieces(points)
    )
    return Solid(faces, shade, edges=edges, opacity=opacity)


def ribbon(line: Outline, wide: float, at: float, shade: Shade) -> Solid:
    """A strip of one width along a line on level ground, such as a road or a painted edge."""
    sides = []
    for i, (x, y) in enumerate(line):
        (x0, y0), (x1, y1) = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        far = math.hypot(x1 - x0, y1 - y0)
        dx, dy = -(y1 - y0) / far * wide / 2, (x1 - x0) / far * wide / 2
        sides.append(((x + dx, y + dy, at), (x - dx, y - dy, at)))
    faces = tuple((b, d, c, a) for (a, b), (c, d) in itertools.pairwise(sides))
    return Solid(faces, shade, edges=Edges.NONE)


def cropped(thing: Solid, x: tuple[float, float], y: tuple[float, float]) -> Solid:
    """The part of a thing that stands over a rectangle of the ground."""
    faces = list(thing.faces)
    for axis, limit, sign in ((0, x[0], 1), (0, x[1], -1), (1, y[0], 1), (1, y[1], -1)):
        kept = []
        for face in faces:
            out: list[Point] = []
            for a, b in zip(face, [*face[1:], face[0]], strict=True):
                here, there = (a[axis] - limit) * sign, (b[axis] - limit) * sign
                if here >= 0:
                    out.append(a)
                if here * there < 0:
                    out.append(plus(a, times(minus(b, a), here / (here - there))))
            if len(out) > 2:
                kept.append(tuple(out))
        faces = kept
    return replace(thing, faces=tuple(faces))


def loft(rings: Sequence[Sequence[Point]], shade: Shade, finish: Finish = Finish.MATT,
         ends: bool = True, closed: bool = True) -> Solid:  # fmt: skip
    """A skin over rings of points, one ring after another, each counter-clockwise from the end."""
    faces: list[Polygon] = []
    count = len(rings[0])
    for low, high in itertools.pairwise(rings):
        for i in range(count if closed else count - 1):
            j = (i + 1) % count
            corners = [low[i], low[j], high[j], high[i]]
            # A ring that has shrunk to a point leaves triangles.
            face = [p for k, p in enumerate(corners) if math.dist(p, corners[k - 1]) > 1e-9]
            if len(face) > 2:
                faces.append(tuple(face))
    if ends:
        faces += [tuple(rings[0][::-1]), tuple(rings[-1])]
    kept = tuple(f for f in faces if normal_of(f) is not None)
    return Solid(kept, shade, finish, around=count if closed else 0)


def _fine(count: int) -> int:
    """Enough sides that no flat one shows in print. A pencil keeps its six."""
    return count if count <= 6 else count + 4 if count <= 12 else 2 * count


def smooth(profile: Outline, steps: int = 5) -> Outline:
    """The profile of a lathed shape as a curve through its points."""
    return [(r, z) for r, z, _ in curve([(r, z, 0.0) for r, z in profile], steps)]


def lathe(
    profile: Outline, shade: Shade, x: float = 0, y: float = 0, finish: Finish = Finish.MATT,
    around: tuple[float, float] = (0, 360), count: int = 32,
) -> Solid:  # fmt: skip
    """A shape that is turned about a vertical axis: `profile` is (radius, z), from the bottom up.

    `around` gives the part of the turn, in degrees from x towards y, for a thing that is cut open.
    """
    first, last = around
    whole = last - first >= 360
    count = _fine(count)
    turns = [math.radians(first + (last - first) * i / count)
             for i in range(count if whole else count + 1)]  # fmt: skip
    rings = [[(x + r * math.cos(a), y + r * math.sin(a), z) for a in turns] for r, z in profile]
    made = loft(rings, shade, finish, ends=whole, closed=whole)
    return made if whole else replace(made, seen=Seen.BOTH)


def cylinder(x: float, y: float, z: float, r: float, high: float, shade: Shade,
             finish: Finish = Finish.MATT, count: int = 28) -> Solid:  # fmt: skip
    return lathe([(r, z), (r, z + high)], shade, x, y, finish, count=count)


def ball(x: float, y: float, z: float, r: float, shade: Shade, finish: Finish = Finish.MATT,
         count: int = 20) -> Solid:  # fmt: skip
    rows = _fine(count) // 2
    angles = [math.radians(-90 + 180 * i / rows) for i in range(rows + 1)]
    return lathe([(r * math.cos(a), z + r * math.sin(a)) for a in angles], shade, x, y, finish,
                 count=count)  # fmt: skip


def tube(points: Sequence[Point], r: float | Sequence[float], shade: Shade,
         finish: Finish = Finish.MATT, count: int = 14) -> Solid:  # fmt: skip
    """A round bar or a hose along a line; `r` is one radius, or one for each point."""
    count = _fine(count)
    radii = [float(r)] * len(points) if isinstance(r, int | float) else list(r)
    rings = []
    across: Point | None = None
    for i, p in enumerate(points):
        ahead = unit(minus(points[min(i + 1, len(points) - 1)], points[max(i - 1, 0)]))
        if across is None:
            helper: Point = (0, 0, 1) if abs(ahead[2]) < 0.9 else (1, 0, 0)
            across = unit(cross(helper, ahead))
        else:
            # Carry the first ring's direction along, so that the skin doesn't twist.
            across = unit(minus(across, times(ahead, dot(across, ahead))))
        up = cross(ahead, across)
        rings.append([
            plus(p, plus(times(across, radii[i] * math.cos(math.tau * k / count)),
                           times(up, radii[i] * math.sin(math.tau * k / count))))
            for k in range(count)
        ])  # fmt: skip
    return loft(rings, shade, finish)


def curve(points: Sequence[Point], steps: int = 8) -> list[Point]:
    """A smooth line through the points."""
    padded = [points[0], *points, points[-1]]
    out: list[Point] = []
    for a, b, c, d in zip(padded, padded[1:], padded[2:], padded[3:], strict=False):
        for i in range(steps):
            t = i / steps
            x, y, z = (
                0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t**2
                       + (3 * q - p - 3 * r + s) * t**3)
                for p, q, r, s in zip(a, b, c, d, strict=True)
            )  # fmt: skip
            out.append((x, y, z))
    return [*out, points[-1]]


def person(x: float, y: float, colour: str, high: float = 1.75, z: float = 0) -> list[Solid]:
    """Somebody who stands at (x, y): a round head over a plain body, like the two on a cover.

    Things are drawn true and people simply. A figure has one flat colour and one line round it,
    with no face, no limbs and no tones that model a body.
    """
    body = ((0.1, 0.0), (0.125, 0.02), (0.15, 0.56), (0.142, 0.64), (0.115, 0.7), (0.07, 0.735),
            (0.0, 0.745))  # fmt: skip
    parts = [
        lathe([(r * high, z + h * high) for r, h in body], flat(colour), x, y),
        ball(x, y, z + 0.885 * high, 0.1 * high, flat(colour), count=24),
    ]
    return [replace(part, edges=Edges.OUTER) for part in parts]


# --- vectors --------------------------------------------------------------------------------


def plus(a: Point, b: Point) -> Point:
    return a[0] + b[0], a[1] + b[1], a[2] + b[2]


def minus(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def times(a: Point, k: float) -> Point:
    return a[0] * k, a[1] * k, a[2] * k


def dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a: Point, b: Point) -> Point:
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def unit(a: Point) -> Point:
    return times(a, 1 / math.sqrt(dot(a, a)))


def normal_of(face: Polygon) -> Point | None:
    """The direction that a face looks in, or None if its corners lie on one line."""
    x = y = z = 0.0
    for a, b in zip(face, [*face[1:], face[0]], strict=True):
        x += (a[1] - b[1]) * (a[2] + b[2])
        y += (a[2] - b[2]) * (a[0] + b[0])
        z += (a[0] - b[0]) * (a[1] + b[1])
    size = math.sqrt(x * x + y * y + z * z)
    return None if size < 1e-12 else (x / size, y / size, z / size)
