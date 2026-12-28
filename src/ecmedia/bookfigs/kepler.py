"""Figures: Kepler's six orbits with a solid in each gap, and the path of Mars against a circle."""

import itertools
import math
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.draw import (
    INK,
    MUTED,
    ORANGE,
    PAPER,
    TEAL,
    WHITE,
    Anchor,
    Draw,
    Weight,
    circle,
    line,
    path,
    svg,
    text,
)

type Point = tuple[float, float, float]

GOLDEN = (1 + math.sqrt(5)) / 2


def _signs(x: float, y: float, z: float) -> list[Point]:
    """The point with every choice of sign for each part that isn't nought."""
    return [
        (a * x, b * y, c * z)
        for a in ((1, -1) if x else (1,))
        for b in ((1, -1) if y else (1,))
        for c in ((1, -1) if z else (1,))
    ]


def _turns(x: float, y: float, z: float) -> list[Point]:
    return [*_signs(x, y, z), *_signs(z, x, y), *_signs(y, z, x)]


CUBE = _signs(1, 1, 1)
PYRAMID: list[Point] = [
    (0, 1, 0),
    *((math.cos(a) * 8**0.5 / 3, -1 / 3, math.sin(a) * 8**0.5 / 3)
      for a in (0.0, 2 * math.pi / 3, 4 * math.pi / 3)),
]  # fmt: skip
TWELVE = [*CUBE, *_turns(0, 1 / GOLDEN, GOLDEN)]
TWENTY = _turns(0, 1, GOLDEN)
EIGHT = _turns(1, 0, 0)


class Orbit(BaseModel):
    """A planet, and the solid between its orbit and the next one in."""

    model_config = ConfigDict(frozen=True)

    planet: str
    solid: str
    corners: list[Point]


# From the outside in. The last planet has nothing inside it but the Sun.
ORBITS: tuple[Orbit, ...] = (
    Orbit(planet="Saturn", solid="cube", corners=CUBE),
    Orbit(planet="Jupiter", solid="pyramid", corners=PYRAMID),
    Orbit(planet="Mars", solid="12 sides", corners=TWELVE),
    Orbit(planet="Earth", solid="20 sides", corners=TWENTY),
    Orbit(planet="Venus", solid="8 sides", corners=EIGHT),
    Orbit(planet="Mercury", solid="", corners=[]),
)


def _minus(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def _dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Point, b: Point) -> Point:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(a: Point) -> Point:
    size = math.sqrt(_dot(a, a))
    return a[0] / size, a[1] / size, a[2] / size


def _tilted(p: Point) -> Point:
    """The point after the solid is turned and tipped, so that no face is seen edge on."""
    a, b = math.radians(28), math.radians(-24)
    x, z = p[0] * math.cos(a) + p[2] * math.sin(a), p[2] * math.cos(a) - p[0] * math.sin(a)
    return x, p[1] * math.cos(b) - z * math.sin(b), p[1] * math.sin(b) + z * math.cos(b)


def _faces(corners: list[Point]) -> dict[Point, list[Point]]:
    """The faces of a solid that bulges everywhere: each one's direction, and its corners."""
    faces: dict[Point, list[Point]] = {}
    for a, b, c in itertools.combinations(corners, 3):
        across = _cross(_minus(b, a), _minus(c, a))
        if math.sqrt(_dot(across, across)) < 1e-9:
            continue
        out = _unit(across)
        if _dot(out, a) < 0:
            out = (-out[0], -out[1], -out[2])
        reach = _dot(out, a)
        if any(_dot(out, p) > reach + 1e-6 for p in corners):
            continue
        key = (round(out[0], 5) + 0.0, round(out[1], 5) + 0.0, round(out[2], 5) + 0.0)
        faces[key] = [p for p in corners if abs(_dot(out, p) - reach) < 1e-6]
    return faces


def _solid(corners: list[Point], cx: float, cy: float, r: float) -> str:
    """The solid in the round, lit from above, with its corners `r` from its middle."""
    out = ""
    for facing, face in _faces([_tilted(_unit(p)) for p in corners]).items():
        if facing[2] <= 0:
            continue
        middle = _unit(facing)
        side = _unit(_minus(face[0], (middle[0] * _dot(face[0], middle),
                                      middle[1] * _dot(face[0], middle),
                                      middle[2] * _dot(face[0], middle))))  # fmt: skip
        up = _cross(middle, side)
        ring = sorted(face, key=lambda p: math.atan2(_dot(p, up), _dot(p, side)))
        d = "M" + " L".join(f"{cx + p[0] * r:.1f},{cy - p[1] * r:.1f}" for p in ring) + " Z"
        light = max(0.0, _dot(middle, _unit((-0.4, 0.8, 0.5))))
        out += path(d, TEAL, WHITE, 2) + path(d, INK, WHITE, 2, opacity=0.62 * (1 - light))
    return out


def solids(root: Path) -> str:
    """Six orbits round the Sun, evenly spaced, with one solid in each of the five gaps."""
    cx, cy, inner, gap = 300.0, 762.0, 114.0, 112.0
    out = text(0, 28, "Six planets, five gaps, five solids", 27, INK, weight=Weight.BOLD)
    drawn = ""
    for i, orbit in enumerate(reversed(ORBITS)):
        r = inner + i * gap
        drawn += circle(cx, cy, r, "none", ORANGE, 2.6)
        # The planet sits to the left on its orbit, with its name inside the line.
        angle = math.radians(-90 - 20)
        x, y = cx + r * math.cos(angle), cy + r * math.sin(angle)
        drawn += circle(x, y, 9, ORANGE)
        drawn += text(x + 4, y + 30, orbit.planet, 18, INK, Anchor.MIDDLE)
        if orbit.corners:
            drawn += _solid(orbit.corners, cx, cy - r + gap / 2, 45)
            drawn += text(cx + 66, cy - r + gap / 2 + 7, orbit.solid, 18, TEAL, weight=Weight.BOLD)
    drawn += circle(cx, cy, 34, "#f2b134") + text(cx, cy + 6, "Sun", 17, INK, Anchor.MIDDLE,
                                                  Weight.BOLD)  # fmt: skip
    out += '<clipPath id="page"><rect x="0" y="44" width="600" height="766"/></clipPath>'
    return svg(600, 810, out, f'<g clip-path="url(#page)">{drawn}</g>')


# The eccentricity of the orbit of Mars.
ECCENTRICITY = 0.0934


# How much the lens over the path of Mars enlarges what is under it.
LENS = 20


def mars(root: Path) -> str:
    """The orbit of Mars to scale over a circle, with a lens on the place where they part most."""
    cx, cy, a = 168.0, 182.0, 140.0
    b = a * math.sqrt(1 - ECCENTRICITY**2)
    out = circle(cx, cy, a, "none", ORANGE, 1.6)
    out += (
        f'<ellipse cx="{cx:g}" cy="{cy:g}" rx="{a:g}" ry="{b:.2f}" fill="none" stroke="{INK}" '
        f'stroke-width="1.4"/>'
    )
    out += circle(cx + a * ECCENTRICITY, cy, 7, "#f2b134") + circle(cx, cy, 2, MUTED)
    out += text(cx + a * ECCENTRICITY + 14, cy + 5, "the Sun", 14, INK)
    out += text(cx - 10, cy + 5, "the middle", 14, MUTED, Anchor.END)
    # The lens shows the top of the orbit, with the middle of the gap in its own middle.
    lx, ly, r = 462.0, 150.0, 118.0
    out += line(cx, cy - a - 13, lx - 32, ly - r + 4, MUTED, 1) + line(
        cx + 7, cy - a + 12, lx - r + 7, ly + 40, MUTED, 1
    )
    out += circle(cx, cy - a, 14, "none", MUTED, 1.6)
    gap = (a - b) * LENS
    lens = circle(lx, ly, r, PAPER)
    lens += circle(lx, ly - gap / 2 + a * LENS, a * LENS, "none", ORANGE, 4)
    lens += (
        f'<ellipse cx="{lx:g}" cy="{ly + gap / 2 + b * LENS:.1f}" rx="{a * LENS:g}" '
        f'ry="{b * LENS:.1f}" fill="none" stroke="{INK}" stroke-width="4"/>'
    )
    out += f'<clipPath id="lens"><circle cx="{lx:g}" cy="{ly:g}" r="{r:g}"/></clipPath>'
    out += f'<g clip-path="url(#lens)">{lens}</g>' + circle(lx, ly, r, "none", MUTED, 2.4)
    out += text(lx, ly - 30, "a circle", 16, "#c2410c", Anchor.MIDDLE, Weight.BOLD)
    out += text(lx, ly + 38, "the path of Mars", 16, INK, Anchor.MIDDLE, Weight.BOLD)
    out += text(lx, ly + r + 24, f"{LENS} times as large", 14, MUTED, Anchor.MIDDLE)
    return svg(600, 336, out)


FIGURES: dict[str, Draw] = {"solids.svg": solids, "mars.svg": mars}
