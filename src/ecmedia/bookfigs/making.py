"""Figures: how something is made, on one page: a toy duck, an apple crumble, and a bar of soap.

All three are our own examples. The duck is drawn as a booklet of steps, the
crumble as a table in which each operation spans what it combines, and the
soap as a road from its raw materials to the goal.
"""

import math
from collections.abc import Sequence
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.draw import (
    AMBER_LIGHT,
    INK,
    ORANGE,
    PANEL,
    SLATE,
    TEAL_LIGHT,
    WHITE,
    Anchor,
    Draw,
    Weight,
    arrow,
    circle,
    lines,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.soap_things import THINGS
from ecmedia.bookfigs.solid import STEEL, box
from ecmedia.bookfigs.view import View, shadow


class Shade(BaseModel):
    """A colour of plastic, on the three sides of a brick that the reader sees."""

    model_config = ConfigDict(frozen=True)

    top: str
    front: str
    side: str


YELLOW = Shade(top="#ffd95a", front="#e3b01f", side="#f2c230")
FLAME = Shade(top="#ff9166", front="#d94f1c", side="#ff6b35")
# A brick that was there before this step.
PLACED = Shade(top="#c9d3dc", front="#8b9cab", side="#a9b7c3")

BRICK, PLATE = 1.2, 0.4


class Brick(BaseModel):
    """A brick at (`x`, `y`, `z`), in studs: `long` by 2 studs, `high` tall."""

    model_config = ConfigDict(frozen=True)

    x: int
    z: float
    long: int
    high: float
    shade: Shade
    eye: bool = False


# The duck, from its feet up, in the order of the steps. It looks to the right.
DUCK: tuple[Brick, ...] = (
    Brick(x=1, z=0, long=3, high=PLATE, shade=FLAME),
    Brick(x=0, z=0.4, long=4, high=BRICK, shade=YELLOW),
    Brick(x=-1, z=1.6, long=4, high=BRICK, shade=YELLOW),
    Brick(x=1, z=2.8, long=2, high=BRICK, shade=YELLOW),
    Brick(x=1, z=4.0, long=3, high=PLATE, shade=FLAME),
    Brick(x=1, z=4.4, long=2, high=BRICK, shade=YELLOW, eye=True),
)
DEEP = 2


def _place(x: float, y: float, z: float, unit: float) -> tuple[float, float]:
    """Where a point of the model falls on the paper, seen from above and to the side."""
    across, down = math.cos(math.radians(30)), math.sin(math.radians(30))
    return (x - y) * across * unit, (x + y) * down * unit - z * unit


def _brick(brick: Brick, shade: Shade, cx: float, cy: float, unit: float) -> str:
    """One brick, with the origin of the model at (`cx`, `cy`)."""

    def shape(corners: Sequence[tuple[float, float, float]], fill: str) -> str:
        points = [_place(*corner, unit) for corner in corners]
        d = "M" + " L".join(f"{cx + px:.1f},{cy + py:.1f}" for px, py in points) + " Z"
        return path(d, fill, INK, 1.4)

    x0, x1, z0, z1 = brick.x, brick.x + brick.long, brick.z, brick.z + brick.high
    out = shape([(x0, DEEP, z0), (x1, DEEP, z0), (x1, DEEP, z1), (x0, DEEP, z1)], shade.side)
    out += shape([(x1, 0, z0), (x1, DEEP, z0), (x1, DEEP, z1), (x1, 0, z1)], shade.front)
    out += shape([(x0, 0, z1), (x1, 0, z1), (x1, DEEP, z1), (x0, DEEP, z1)], shade.top)
    wide, flat, tall = unit * 0.33, unit * 0.19, unit * 0.2
    for i in range(brick.long):
        for j in range(DEEP):
            px, py = _place(x0 + i + 0.5, j + 0.5, z1, unit)
            left, right, base = cx + px - wide, cx + px + wide, cy + py
            out += path(f"M{left:.1f},{base:.1f} v{-tall:.1f} H{right:.1f} v{tall:.1f} "
                        f"A{wide:.1f},{flat:.1f} 0 0,1 {left:.1f},{base:.1f} Z",
                        shade.side, INK, 1)  # fmt: skip
            out += (
                f'<ellipse cx="{cx + px:.1f}" cy="{base - tall:.1f}" rx="{wide:.1f}" '
                f'ry="{flat:.1f}" fill="{shade.top}" stroke="{INK}" stroke-width="1"/>'
            )
    if brick.eye:
        px, py = _place(x1 - 0.7, DEEP, z0 + 0.72, unit)
        out += circle(cx + px, cy + py, unit * 0.21, INK)
    return out


def _model(count: int, cx: float, cy: float, unit: float, finished: bool = False) -> str:
    """The first `count` bricks of the duck; only the newest is in colour, unless it's finished."""
    solid = [box(b.x, 0, b.z, b.long, DEEP, b.high, STEEL) for b in DUCK[:count]]
    return View(scale=unit, cx=cx, cy=cy).draw(shadow(solid)) + "".join(
        _brick(b, b.shade if finished or i == count - 1 else PLACED, cx, cy, unit)
        for i, b in enumerate(DUCK[:count])
    )


def _alone(count: int, finished: bool = False) -> str:
    """The duck after `count` steps as a drawing of its own, always from the same place."""
    return svg(240, 215, _model(count, 90, 142, 22, finished))


def duck_step(count: int) -> str:
    """One step, with only its new brick in colour."""
    return _alone(count)


def whole_duck() -> str:
    """The finished duck in its colours."""
    return _alone(len(DUCK), finished=True)


def duck(root: Path) -> str:
    """Six steps from one viewpoint, each with the brick to look for, and the finished duck."""
    out = text(0, 30, "A duck in six steps", 28, INK, weight=Weight.BOLD)
    out += _model(len(DUCK), 484, 104, 14.5, finished=True)
    wide, tall, gap, top = 292.0, 206.0, 14.0, 158.0
    for i, brick in enumerate(DUCK):
        x, y = (i % 2) * (wide + gap), top + (i // 2) * (tall + gap)
        out += rect(x, y, wide, tall, PANEL, rx=8)
        out += text(x + 14, y + tall - 16, str(i + 1), 40, INK, weight=Weight.BOLD)
        out += _model(i + 1, x + 152, y + 132, 20)
        # The box with the part to look for, at the size of a thumbnail.
        out += rect(x + 12, y + 12, 82, 68, WHITE, SLATE, 1, rx=5)
        loose = brick.model_copy(update={"x": 0, "z": 0.0})
        shift = (DEEP - brick.long) * 0.433 * 12
        out += _brick(loose, brick.shade, x + 53 + shift, y + 40, 12)
    return svg(600, top + 3 * tall + 2 * gap, out)


def half_built_ducks(unit: float, x: float, y: float) -> str:
    """Three of the steps in a row, a stud being `unit` wide."""
    steps = ((1, 0.0, 3.2), (3, 4.1, 1.6), (6, 8.4, 0.0))
    return "".join(
        _model(n, x + a * unit, y + b * unit, unit, finished=n == len(DUCK)) for n, a, b in steps
    )


class Step(BaseModel):
    """One operation of a recipe: the columns and the rows that its box covers."""

    model_config = ConfigDict(frozen=True)

    words: tuple[str, ...]
    columns: tuple[int, int]
    rows: tuple[int, int]
    fill: str


INGREDIENTS = ("900 g cooking apples", "2 spoons of sugar", "half a lemon, juice", "180 g flour",
               "110 g cold butter", "110 g sugar")  # fmt: skip
BOTH = "#cfe0f5"
CRUMBLE: tuple[Step, ...] = (
    Step(words=("peel,", "slice"), columns=(0, 1), rows=(0, 1), fill=TEAL_LIGHT),
    Step(words=("toss", "in a dish"), columns=(1, 3), rows=(0, 3), fill=TEAL_LIGHT),
    Step(words=("cut up",), columns=(0, 1), rows=(4, 5), fill=AMBER_LIGHT),
    Step(words=("rub in",), columns=(1, 2), rows=(3, 5), fill=AMBER_LIGHT),
    Step(words=("stir in",), columns=(2, 3), rows=(3, 6), fill=AMBER_LIGHT),
    Step(words=("spread", "on top"), columns=(3, 4), rows=(0, 6), fill=BOTH),
    Step(words=("bake at", "180 \u00b0C,", "45 min"), columns=(4, 5), rows=(0, 6), fill=BOTH),
)


def crumble(root: Path) -> str:
    """Ingredients down the left, and each operation as tall as the things that it combines."""
    left, wide, tall = 172.0, 85.6, 46.0
    out = "".join(
        rect(0, i * tall + 2, left - 4, tall - 4, "#f1f5f9", rx=4)
        + text(10, i * tall + tall / 2 + 5, name, 14, INK)
        for i, name in enumerate(INGREDIENTS)
    )
    for step in CRUMBLE:
        (c0, c1), (r0, r1) = step.columns, step.rows
        x, y = left + c0 * wide, r0 * tall + 2
        w, h = (c1 - c0) * wide - 4, (r1 - r0) * tall - 4
        out += rect(x, y, w, h, step.fill, INK, 1.2, rx=4)
        first = y + h / 2 + 5 - (len(step.words) - 1) * 9
        out += lines(x + w / 2, first, list(step.words), 14, INK, Anchor.MIDDLE, Weight.BOLD, 1.29)
    return svg(600, len(INGREDIENTS) * tall, out)


class Stage(StrEnum):
    """What a stop on the road to soap is."""

    RAW = "raw"
    MADE = "made"
    KEY = "key"
    GOAL = "goal"


class Stop(BaseModel):
    """A material on the road, centred at (`x`, `y`)."""

    model_config = ConfigDict(frozen=True)

    x: float
    y: float
    r: float
    words: str
    stage: Stage


class Road(BaseModel):
    """From one stop to the next, and what has to be done on the way."""

    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    words: tuple[str, ...] = ()
    # Where the words start, from the middle of the road.
    aside: tuple[float, float] = (12, 0)


STOPS: dict[str, Stop] = {
    "wood": Stop(x=62, y=104, r=48, words="wood", stage=Stage.RAW),
    "shells": Stop(x=226, y=104, r=48, words="shells", stage=Stage.RAW),
    "fat": Stop(x=390, y=104, r=48, words="fat", stage=Stage.RAW),
    "sea": Stop(x=538, y=104, r=48, words="sea water", stage=Stage.RAW),
    "ash": Stop(x=62, y=254, r=42, words="ash", stage=Stage.MADE),
    "quicklime": Stop(x=226, y=254, r=42, words="lime", stage=Stage.MADE),
    "potash": Stop(x=62, y=396, r=42, words="potash", stage=Stage.MADE),
    "slaked": Stop(x=226, y=396, r=42, words="slaked lime", stage=Stage.MADE),
    "lye": Stop(x=144, y=532, r=50, words="lye", stage=Stage.KEY),
    "soft": Stop(x=316, y=626, r=48, words="soft soap", stage=Stage.MADE),
    "salt": Stop(x=538, y=396, r=42, words="salt", stage=Stage.MADE),
    "soap": Stop(x=500, y=736, r=88, words="a bar of soap", stage=Stage.GOAL),
}
ROADS: tuple[Road, ...] = (
    Road(start="wood", end="ash", words=("burn",), aside=(12, 6)),
    Road(start="ash", end="potash", words=("soak,", "strain"), aside=(12, 9)),
    Road(start="shells", end="quicklime", words=("burn", "very hot"), aside=(12, 9)),
    Road(start="quicklime", end="slaked", words=("add water",), aside=(12, 6)),
    Road(start="potash", end="lye"),
    Road(start="slaked", end="lye", words=("stir, let the", "chalk sink"), aside=(26, 17)),
    Road(start="lye", end="soft"),
    Road(start="fat", end="soft", words=("boil", "with the lye"), aside=(6, 116)),
    Road(start="sea", end="salt", words=("boil", "dry"), aside=(12, -14)),
    Road(start="soft", end="soap"),
    Road(start="salt", end="soap", words=("stir", "in"), aside=(12, 0)),
)
# The ground of each circle, and the size of the name on it.
LOOK: dict[Stage, tuple[str, float]] = {
    Stage.RAW: ("#f6ead2", 15),
    Stage.MADE: ("#d3ece6", 14),
    Stage.KEY: ("#ffe08a", 17),
    Stage.GOAL: (ORANGE, 20),
}


def _stop(name: str, stop: Stop) -> str:
    """The picture of a thing in its circle, and its name on a label over the lower edge."""
    ground, size = LOOK[stop.stage]
    scale = 1.0 if stop.stage is Stage.GOAL else stop.r / 48
    out = circle(stop.x, stop.y, stop.r, ground, INK, 2.2)
    out += f'<g transform="translate({stop.x:g},{stop.y - 5:g}) scale({scale:.3f})">'
    out += THINGS[name]() + "</g>"
    wide, foot = len(stop.words) * size * 0.58 + 18, stop.y + stop.r
    out += rect(
        stop.x - wide / 2, foot - size * 0.75, wide, size * 1.5, WHITE, INK, 1.8, rx=size * 0.75
    )
    return out + text(stop.x, foot + size * 0.35, stop.words, size, INK, Anchor.MIDDLE, Weight.BOLD)


def soap(root: Path) -> str:
    """Four raw materials at the top, one bar of soap at the bottom, and every road between them."""
    out = text(0, 30, "The road to a bar of soap", 28, INK, weight=Weight.BOLD)
    for road in ROADS:
        a, b = STOPS[road.start], STOPS[road.end]
        far = math.hypot(b.x - a.x, b.y - a.y)
        dx, dy = (b.x - a.x) / far, (b.y - a.y) / far
        x1, y1 = a.x + dx * (a.r + 5), a.y + dy * (a.r + 5)
        x2, y2 = b.x - dx * (b.r + 7), b.y - dy * (b.r + 7)
        out += arrow(x1, y1, x2, y2, INK, 5)
        x, y = (x1 + x2) / 2 + road.aside[0], (y1 + y2) / 2 + road.aside[1]
        out += lines(x, y + 5 - (len(road.words) - 1) * 9, list(road.words), 14.5, INK, gap=1.24)
    out += "".join(_stop(name, stop) for name, stop in STOPS.items())
    return svg(600, 846, out)


FIGURES: dict[str, Draw] = {"duck.svg": duck, "crumble.svg": crumble, "soap.svg": soap}
