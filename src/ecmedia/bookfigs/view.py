"""The camera and the light for solid things: `View` puts a list of `Solid`s on the paper.

There is one camera, which looks from (1, 1, 1), and one light, from the left and above. The far
things are drawn first, and a face is cut where two things pass through each other, so the order
is always right. `View.lettering` sets words on a face.

Example: `View(scale=20, cx=300, cy=200).draw(ground, [box(0, 0, 0, 4, 2, 1, STEEL)])`.
"""

import itertools
import math
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, replace
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.draw import INK, blend
from ecmedia.bookfigs.solid import (
    Edges,
    Finish,
    Outline,
    Point,
    Polygon,
    Seen,
    Shade,
    Solid,
    dot,
    minus,
    normal_of,
    plus,
    times,
    unit,
)

# --- the light, and the shadow on the ground -------------------------------------------------

# Towards the light. It stands to the left, so a shadow falls to the right along the ground, where
# the thing itself doesn't cover it, about 0.7 as long as the thing is high.
LIGHT: Point = unit((-0.36, 0.44, 1.0))
_GLINT = unit(plus(LIGHT, unit((1.0, 1.0, 1.0))))

# A shadow is several faint ones, one inside the other. This is how far each reaches out for each
# unit of height, so a shadow is sharp where the thing touches the ground and soft at its far end.
_SPREAD = tuple(0.015 * k for k in range(6, -1, -1))
_FAINT = 0.03
_TINT = "#373a55"
_ROUND = tuple((math.cos(math.tau * k / 10), math.sin(math.tau * k / 10)) for k in range(10))


class Cast(BaseModel):
    """What the light keeps off the ground: a layer of its own, after the ground."""

    model_config = ConfigDict(frozen=True)

    # For each faint shadow, its pieces on the ground.
    layers: tuple[tuple[Polygon, ...], ...]


def shadow(
    things: Iterable[Solid],
    z: float = 0,
    within: Outline | None = None,
) -> Cast:
    """The shadow of these things on the ground at height `z`.

    `within` is the outline of the ground, with no dents and counter-clockwise, when a shadow could
    fall over its edge.
    """
    things = list(things)
    layers = []
    for spread in _SPREAD:
        pieces: list[Polygon] = []
        for thing in things:
            # A shape made of rings keeps its waists and bends if its rings throw their own shadows,
            # a few together when there are many.
            many = len(thing.faces)
            step = thing.around * (1 + many // thing.around // 14) if thing.around else many
            for k in range(0, len(thing.faces), step):
                points = {
                    (
                        round(x - (h - z) * (LIGHT[0] / LIGHT[2] - spread * dx), 4),
                        round(y - (h - z) * (LIGHT[1] / LIGHT[2] - spread * dy), 4),
                    )
                    for face in thing.faces[k : k + step]
                    for x, y, h in face
                    if h >= z - 1e-6
                    for dx, dy in (_ROUND if spread else ((0.0, 0.0),))
                }
                hull = _hull(sorted(points))
                if within:
                    hull = _overlap(hull, within)
                if len(hull) > 2:
                    pieces.append(tuple((x, y, z) for x, y in hull))
        layers.append(tuple(pieces))
    return Cast(layers=tuple(layers))


def _overlap(shape: list[tuple[float, float]], ground: Outline) -> list[tuple[float, float]]:
    """The part of a shape that lies inside an outline, neither with any dents."""
    for a, b in zip(ground, [*ground[1:], ground[0]], strict=True):

        def side(p: tuple[float, float], a: tuple[float, float] = a,
                 b: tuple[float, float] = b) -> float:  # fmt: skip
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

        kept: list[tuple[float, float]] = []
        for p, q in zip(shape, [*shape[1:], *shape[:1]], strict=True):
            here, there = side(p), side(q)
            if here >= 0:
                kept.append(p)
            if here * there < 0:
                t = here / (here - there)
                kept.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        shape = kept
    return shape


def _hull(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    def half(row: Iterable[tuple[float, float]]) -> list[tuple[float, float]]:
        out: list[tuple[float, float]] = []
        for p in row:
            while (
                len(out) > 1
                and (
                    (out[-1][0] - out[-2][0]) * (p[1] - out[-1][1])
                    - (out[-1][1] - out[-2][1]) * (p[0] - out[-1][0])
                )
                <= 1e-9
            ):
                out.pop()
            out.append(p)
        return out[:-1]

    return half(points) + half(points[::-1])


def _tone(normal: Point, shade: Shade, finish: Finish) -> str:
    """The colour of a face: one of the three tones, or on a curve one of many steps between two."""
    top, left, right = LIGHT[2], LIGHT[1], LIGHT[0]
    bright = dot(normal, LIGHT)
    if bright >= left:
        colour = blend(shade.left, shade.top, _step((bright - left) / (top - left)))
    else:
        colour = blend(shade.right, shade.left, _step((bright - right) / (left - right)))
    if finish is not Finish.GLOSS:
        return colour
    # A small highlight that fades out at its edge.
    shine = _step((dot(normal, _GLINT) - 0.84) / 0.16, 10)
    return blend(colour, "#ffffff", 0.75 * shine**2)


def _step(t: float, steps: int = 32) -> float:
    return round(min(1.0, max(0.0, t)) * steps) / steps


# --- the camera, and what is in front of what -------------------------------------------------


class Side(StrEnum):
    """A side of a thing that words can stand on."""

    TOP = "top"
    LEFT = "left"
    RIGHT = "right"


class _Line(StrEnum):
    NONE = "none"
    CREASE = "crease"
    OUTER = "outer"


@dataclass(frozen=True, slots=True)
class _Piece:
    """A face, or a part of one, on its way to the paper."""

    corners: Polygon
    lines: tuple[_Line, ...]
    normal: Point
    # Its distance from the origin along the normal.
    offset: float
    fill: str
    opacity: float
    order: int
    # The solid that it belongs to, and whether its outline has to wait for the whole of that solid.
    solid: int
    waits: bool


_THIN = 1e-6
_CREASE = math.cos(math.radians(34))
_COS, _SIN = math.cos(math.radians(30)), math.sin(math.radians(30))


@dataclass(frozen=True, slots=True)
class View:
    """The camera, always from the same side: `scale` units of paper to a unit of the thing."""

    scale: float
    # Where the origin of the thing falls on the paper.
    cx: float
    cy: float
    # The widths of the line round a thing, and of the lines within it.
    outer: float = 1.3
    inner: float = 0.75

    def at(self, p: Point) -> tuple[float, float]:
        x, y, z = p
        return (self.cx + (x - y) * _COS * self.scale,
                self.cy + ((x + y) * _SIN - z) * self.scale)  # fmt: skip

    def draw(self, *layers: Iterable[Solid] | Cast) -> str:
        """The things of each layer, sorted among themselves, over those of the layers before.

        The ground and its shadows go in a layer of their own, under everything that stands on it.
        """
        out = ""
        for things in layers:
            if isinstance(things, Cast):
                out += self._shade(things)
                continue
            pieces: list[_Piece] = []
            for number, thing in enumerate(things):
                pieces += _pieces(thing, len(pieces), number)
            out += self._paint(_far_first(pieces))
        return f'<g fill="none" stroke-width=".7" stroke-linecap="round">{out}</g>'

    def lettering(self, side: Side, at: Point, content: str) -> str:
        """SVG that lies on a side of a thing, its origin at `at`, in the thing's own units."""
        k = self.scale
        x, y = self.at(at)
        across, down = {
            Side.TOP: ((_COS, _SIN), (-_COS, _SIN)),
            Side.LEFT: ((_COS, _SIN), (0, 1)),
            Side.RIGHT: ((_COS, -_SIN), (0, 1)),
        }[side]
        matrix = " ".join(f"{v * k:.4f}" for v in (*across, *down))
        return f'<g transform="matrix({matrix} {x:.1f} {y:.1f})">{content}</g>'

    def _paint(self, pieces: list[_Piece]) -> str:
        """Every piece in order. What belongs to one solid and follows on is drawn together."""
        out = ""
        for _, chunk in itertools.groupby(pieces, key=lambda p: p.solid):
            group = list(chunk)
            if group[0].waits:
                # No face of it hides another, so its colours can go down in any order, and the
                # lines after all of them: the next face would cut into the outline of the last.
                fills: dict[str, list[_Piece]] = {}
                for piece in group:
                    fills.setdefault(piece.fill, []).append(piece)
                out += "".join(self._faces(run) for run in fills.values()) + self._edges(group)
                continue
            runs = _runs(group)
            # The faces nearby would cut into an outline too, so a line waits for the last face of
            # the solid, unless a face that hides the line comes first.
            shapes = [
                [_Flat.of([self.at(p) for p in q.corners], q.corners) for q in run] for run in runs
            ]
            waiting: dict[int, list[_Piece]] = {}
            for k, run in enumerate(runs):
                last = k
                if set(run[-1].lines) != {_Line.NONE}:
                    last = self._until_hidden(run[-1], shapes, k)
                waiting.setdefault(last, []).append(run[-1])
            for k, run in enumerate(runs):
                out += self._faces(run) + self._edges(waiting.get(k, []))
        return out

    def _until_hidden(self, piece: _Piece, shapes: "list[list[_Flat]]", first: int) -> int:
        """The last run up to which nothing covers the lines of a piece."""
        dots = [self.at(p) for p in piece.corners]
        marks = [
            (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            for a, b, k in zip(dots, [*dots[1:], dots[0]], piece.lines, strict=True)
            if k is not _Line.NONE
            for t in (0.1, 0.5, 0.9)
        ]
        corners = {_near(p) for p in piece.corners}
        for k in range(first + 1, len(shapes)):
            if any(shape.covers(m, corners) for shape in shapes[k] for m in marks):
                return k - 1
        return len(shapes) - 1

    def _shade(self, cast: Cast) -> str:
        """Each faint shadow as one path, so that it doesn't get darker where its pieces overlap."""
        out = ""
        for pieces in cast.layers:
            d = "".join(
                "M" + " ".join("{:.1f},{:.1f}".format(*self.at(p)) for p in piece) + "Z"
                for piece in pieces
            )
            if d:
                out += f'<path d="{d}" fill="{_TINT}" fill-opacity="{_FAINT}"/>'
        return out

    def _faces(self, run: list[_Piece]) -> str:
        """Pieces of one colour as one path, without the edges that they share."""
        ways: dict[str, list[str]] = {}
        for piece in run:
            dots = ["{:.1f},{:.1f}".format(*self.at(p)) for p in piece.corners]
            for a, b in zip(dots, [*dots[1:], dots[0]], strict=True):
                if a == b:
                    continue
                if a in ways.get(b, []):
                    ways[b].remove(a)
                else:
                    ways.setdefault(a, []).append(b)
        d = ""
        for start in list(ways):
            while ways[start]:
                loop, here = [start], ways[start].pop()
                while here != start and ways.get(here):
                    loop.append(here)
                    here = ways[here].pop()
                d += "M" + " ".join(loop) + "Z"
        if not d:
            return ""
        last = run[-1]
        # The hair line in its own colour closes the seam to the next piece.
        look = (
            f'fill="{last.fill}" fill-opacity="{last.opacity:g}"'
            if last.opacity < 1
            else f'fill="{last.fill}" stroke="{last.fill}"'
        )
        return f'<path d="{d}" {look}/>'

    def _edges(self, pieces: list[_Piece]) -> str:
        """The lines of these pieces, the thin ones first."""
        out = ""
        for kind, width in ((_Line.CREASE, self.inner), (_Line.OUTER, self.outer)):
            drawn = ""
            for piece in pieces:
                dots = [self.at(p) for p in piece.corners]
                drawn += "".join(
                    f"M{a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f}"
                    for a, b, k in zip(dots, [*dots[1:], dots[0]], piece.lines, strict=True)
                    if k is kind and math.dist(a, b) > 0.05
                )
            if drawn:
                out += f'<path d="{drawn}" stroke="{INK}" stroke-width="{width:g}"/>'
        return out


def _runs(pieces: list[_Piece]) -> list[list[_Piece]]:
    """Neighbours in the drawing order that share a colour, with no line to cover in between."""
    out: list[list[_Piece]] = []
    for piece in pieces:
        before = out[-1][-1] if out else None
        if (
            before
            and before.fill == piece.fill
            and before.opacity == piece.opacity == 1
            and set(before.lines) == {_Line.NONE}
        ):
            out[-1].append(piece)
        else:
            out.append([piece])
    return out


@dataclass(frozen=True, slots=True)
class _Flat:
    """A face on the paper, with no dents, and the box round it."""

    corners: list[tuple[float, float]]
    left: float
    right: float
    top: float
    foot: float
    # Its corners in space.
    solid: frozenset[Point]

    @classmethod
    def of(cls, corners: list[tuple[float, float]], solid: Polygon) -> "_Flat":
        across, down = [x for x, _ in corners], [y for _, y in corners]
        found = frozenset(_near(p) for p in solid)
        return cls(corners, min(across), max(across), min(down), max(down), found)

    def covers(self, p: tuple[float, float], line: set[Point]) -> bool:
        """Whether this face hides a point of a line, whose ends in space are among `line`.

        The next face along has the line on its own edge, and doesn't hide it. Any other face that
        has it on its edge does, together with its neighbour.
        """
        if not (self.left - 0.2 < p[0] < self.right + 0.2):
            return False
        if not (self.top - 0.2 < p[1] < self.foot + 0.2):
            return False
        sides = []
        for a, b in zip(self.corners, [*self.corners[1:], self.corners[0]], strict=True):
            long = math.dist(a, b)
            if long > 1e-6:
                sides.append(((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / long)
        least = 0.1 if self.solid & line else -0.2
        return min(sides) > least or max(sides) < -least


def _near(p: Point) -> Point:
    return round(p[0], 5), round(p[1], 5), round(p[2], 5)


def _pieces(thing: Solid, order: int, number: int) -> list[_Piece]:
    """The faces of a solid that the reader can see, with the edges that get a line."""
    looks = [(face, normal) for face in thing.faces if (normal := normal_of(face)) is not None]
    meets: dict[frozenset[Point], list[Point]] = {}

    for face, normal in looks:
        for a, b in zip(face, [*face[1:], face[0]], strict=True):
            meets.setdefault(frozenset((_near(a), _near(b))), []).append(normal)

    def line(a: Point, b: Point) -> _Line:
        if thing.edges is Edges.NONE:
            return _Line.NONE
        normals = meets[frozenset((_near(a), _near(b)))]
        if len(normals) != 2 or (sum(normals[0]) > 0) != (sum(normals[1]) > 0):
            return _Line.OUTER
        if thing.edges is Edges.ALL and dot(normals[0], normals[1]) < _CREASE:
            return _Line.CREASE
        return _Line.NONE

    waits = _bulges(looks)
    out: list[_Piece] = []
    for face, normal in looks:
        away = sum(normal) <= _THIN
        if away and thing.seen is Seen.OUTSIDE and thing.finish is not Finish.CLEAR:
            continue
        lines = tuple(line(a, b) for a, b in zip(face, [*face[1:], face[0]], strict=True))
        lit = times(normal, -1) if away else normal
        out.append(
            _Piece(
                face,
                lines,
                normal,
                dot(normal, face[0]),
                _tone(lit, thing.shade, thing.finish),
                thing.opacity,
                order + len(out),
                number,
                waits,
            )
        )
    return out


def _bulges(looks: list[tuple[Polygon, Point]]) -> bool:
    """Whether a solid bulges everywhere, so that no part of it can hide its own outline."""
    if len(looks) < 4:
        return False
    points = list({p for face, _ in looks for p in face})
    # The faces of an egg are not quite flat, so a fiftieth of its size is no dent.
    size = max(max(p[k] for p in points) - min(p[k] for p in points) for k in range(3))
    return all(
        dot(normal, p) <= dot(normal, face[0]) + 0.02 * size
        for face, normal in looks
        # A few hundred of its points tell as much as all of them.
        for p in points[:: 1 + len(points) // 300]
    )


def _cut(piece: _Piece, normal: Point, offset: float) -> tuple[_Piece | None, _Piece | None]:
    """The parts of a piece in front of a plane and behind it."""
    gaps = [dot(normal, p) - offset for p in piece.corners]
    if min(gaps) >= -_THIN:
        return piece, None
    if max(gaps) <= _THIN:
        return None, piece
    halves = []
    for sign in (1, -1):
        corners: list[Point] = []
        lines: list[_Line] = []
        for i, (p, gap) in enumerate(zip(piece.corners, gaps, strict=True)):
            j = (i + 1) % len(gaps)
            here, there = gap * sign, gaps[j] * sign
            if here >= -_THIN:
                corners.append(p)
                # From here on the edge leaves the half, so the next one runs along the cut.
                lines.append(piece.lines[i])
            if (here > _THIN and there < -_THIN) or (here < -_THIN and there > _THIN):
                t = here / (here - there)
                corners.append(plus(p, times(minus(piece.corners[j], p), t)))
                lines.append(_Line.NONE if here > 0 else piece.lines[i])
            elif abs(here) <= _THIN and there < -_THIN and lines:
                lines[-1] = _Line.NONE
        whole = len(corners) > 2 and normal_of(tuple(corners)) is not None
        halves.append(replace(piece, corners=tuple(corners), lines=tuple(lines)) if whole else None)
    return halves[0], halves[1]


def _far_first(pieces: list[_Piece]) -> list[_Piece]:
    """The pieces in the order to draw them: split space by the plane of one, and so on down."""
    out: list[_Piece] = []
    # Each entry is a group still to be split, or one that is ready to draw.
    waiting: list[tuple[list[_Piece], bool]] = [(pieces, False)]
    while waiting:
        group, ready = waiting.pop()
        # A solid with no dents hides none of its own faces that we see.
        if ready or len(group) < 2 or (group[0].waits and len({p.solid for p in group}) == 1):
            out += group
            continue
        if parts := _apart(group):
            waiting += [(parts[1], False), (parts[0], False)]
            continue
        owner = _best_plane(group)
        normal, offset = owner.normal, owner.offset
        level: list[_Piece] = []
        front: list[_Piece] = []
        behind: list[_Piece] = []
        for piece in group:
            # A face of a bent hose is not quite flat, so the owner of the plane is level by name.
            if piece is owner or all(
                abs(dot(normal, p) - offset) <= _THIN * 10 for p in piece.corners
            ):
                level.append(piece)
                continue
            ahead, back = _cut(piece, normal, offset)
            front += [ahead] if ahead else []
            behind += [back] if back else []
        level.sort(key=lambda p: p.order)
        # The reader looks from (1, 1, 1).
        near, far = (front, behind) if sum(normal) > 0 else (behind, front)
        waiting += [(near, False), (level, True), (far, False)]
    return out


def _apart(group: list[_Piece]) -> tuple[list[_Piece], list[_Piece]] | None:
    """The far pieces and the near ones, if a plane across x, y or z parts them without a cut.

    The plane that goes through the fewest solids wins, so that a solid is drawn in one go, and
    then the one that splits the pieces most evenly.
    """
    best: tuple[tuple[int, int], list[_Piece], list[_Piece]] | None = None
    whole = Counter(piece.solid for piece in group)
    for axis in range(3):
        spans = sorted(
            ((min(p[axis] for p in g.corners), max(p[axis] for p in g.corners), g.order, i)
             for i, g in enumerate(group))
        )  # fmt: skip
        reach = -math.inf
        seen: Counter[int] = Counter()
        parted = 0
        for i, (low, high, _, k) in enumerate(spans):
            score = (parted, abs(2 * i - len(spans)))
            if i and reach <= low + _THIN and (best is None or score < best[0]):
                rows = [group[n] for *_, n in spans]
                best = (score, rows[:i], rows[i:])
            reach = max(reach, high)
            solid = group[k].solid
            seen[solid] += 1
            # Its first piece on this side may part it from the rest, and its last joins it again.
            parted += (seen[solid] == 1) - (seen[solid] == whole[solid])
    return best and (best[1], best[2])


def _best_plane(group: list[_Piece]) -> _Piece:
    """The piece, among a few, whose plane cuts the fewest others and splits the rest evenly."""

    def score(piece: _Piece) -> int:
        cuts = ahead = back = 0
        for other in group:
            gaps = [dot(piece.normal, p) - piece.offset for p in other.corners]
            if min(gaps) >= -_THIN:
                ahead += 1
            elif max(gaps) <= _THIN:
                back += 1
            else:
                cuts += 1
        return cuts * 6 + abs(ahead - back)

    return min(group[:: max(1, len(group) // 14)], key=score)
