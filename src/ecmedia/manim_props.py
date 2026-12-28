"""Real objects as flat outlines: a key, a room, an oven dial, and pieces of metal."""

from collections.abc import Sequence
from math import cos, pi, sin
from typing import Any

import numpy as np
from manim import (
    WHITE,
    Annulus,
    Arc,
    Circle,
    Ellipse,
    Line,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Union,
    VGroup,
    VMobject,
)

from ecmedia.manim_kit import CALM, DARK, LOSS, QUIET

BRASS, BRASS_EDGE = "#d9a441", "#f3cf86"
STEEL, STEEL_LIGHT, STEEL_DARK = "#8f9aa5", "#d5dde4", "#56616c"


def outline(points: Sequence[tuple[float, float]], color: str, edge: str, smooth: bool) -> Any:
    """A closed filled shape through the points."""
    shape = VMobject(color=edge, stroke_width=4, fill_color=color, fill_opacity=1)
    corners = [np.array([x, y, 0.0]) for x, y in (*points, points[0])]
    if smooth:
        return shape.set_points_smoothly(corners)
    return shape.set_points_as_corners(corners)


def key() -> Any:
    """A house key from the side: a bow with a hole, a shaft, and a bit with notches."""
    bow = Annulus(inner_radius=0.3, outer_radius=0.78, color=BRASS)
    shaft = Rectangle(width=2.6, height=0.27).move_to([1.95, 0, 0])
    collar = Rectangle(width=0.2, height=0.52).move_to([0.98, 0, 0])
    bit = Polygon([2.35, 0, 0], [2.35, -0.78, 0], [2.6, -0.78, 0], [2.6, -0.5, 0], [2.78, -0.5, 0],
                  [2.78, -0.68, 0], [3.0, -0.68, 0], [3.0, 0, 0])  # fmt: skip
    body = Union(bow, shaft, collar, bit)
    body.set_fill(BRASS, 1).set_stroke(BRASS_EDGE, 4)
    groove = Line([1.2, 0.02, 0], [3.1, 0.02, 0], color="#8a6420", stroke_width=5)
    return VGroup(body, groove).center()


def room() -> Any:
    """A small guest room: a window at night, a bed that is made, and a lamp."""
    wide, high = 5.8, 3.3
    wall = Rectangle(width=wide, height=high, stroke_width=0, fill_color="#22333f", fill_opacity=1)
    floor = Rectangle(width=wide, height=0.75, stroke_width=0, fill_color="#5b4634", fill_opacity=1)
    floor.move_to([0, -high / 2 + 0.375, 0])
    window = VGroup(
        Rectangle(width=1.3, height=1.45, color=WHITE, stroke_width=6, fill_color="#0b1630",
                  fill_opacity=1),
        Line([0, -0.72, 0], [0, 0.72, 0], stroke_width=5),
        Line([-0.65, 0, 0], [0.65, 0, 0], stroke_width=5),
        Circle(0.15, stroke_width=0, fill_color="#f6e9b0", fill_opacity=1).move_to([0.33, 0.4, 0]),
    ).move_to([-1.75, 0.6, 0])  # fmt: skip
    head = RoundedRectangle(
        width=0.22,
        height=1.45,
        corner_radius=0.08,
        stroke_width=0,
        fill_color="#a9794a",
        fill_opacity=1,
    ).move_to([2.35, -0.55, 0])
    foot = RoundedRectangle(
        width=0.2,
        height=0.9,
        corner_radius=0.08,
        stroke_width=0,
        fill_color="#a9794a",
        fill_opacity=1,
    ).move_to([-1.15, -0.83, 0])
    mattress = RoundedRectangle(
        width=3.4,
        height=0.42,
        corner_radius=0.12,
        stroke_width=0,
        fill_color="#e8e4da",
        fill_opacity=1,
    ).move_to([0.6, -0.72, 0])
    cover = RoundedRectangle(
        width=2.4,
        height=0.5,
        corner_radius=0.14,
        stroke_width=0,
        fill_color="#c0504d",
        fill_opacity=1,
    ).move_to([0.05, -0.62, 0])
    pillow = RoundedRectangle(width=0.8, height=0.34, corner_radius=0.16, color="#cfc9bb",
                              stroke_width=3, fill_color=WHITE, fill_opacity=1)  # fmt: skip
    pillow.move_to([1.75, -0.36, 0])
    base = Rectangle(width=3.4, height=0.14, stroke_width=0, fill_color="#a9794a", fill_opacity=1)
    base.move_to([0.6, -0.98, 0])
    shade = Polygon([-0.32, 0, 0], [0.32, 0, 0], [0.2, 0.4, 0], [-0.2, 0.4, 0], stroke_width=0,
                    fill_color="#ffd98a", fill_opacity=1).move_to([0.55, 1.05, 0])  # fmt: skip
    cord = Line([0.55, high / 2, 0], [0.55, 1.25, 0], color=QUIET, stroke_width=4)
    light = Polygon([0.25, 0.85, 0], [0.85, 0.85, 0], [1.9, -0.35, 0], [-0.8, -0.35, 0],
                    stroke_width=0, fill_color="#ffd98a", fill_opacity=0.12)  # fmt: skip
    return VGroup(
        wall, floor, window, head, foot, base, mattress, cover, pillow, cord, light, shade
    )


def dial(radius: float = 1.35) -> tuple[Any, Any]:
    """An oven dial from the front: the plate with its marks, and the knob with a pointer.

    The knob points straight up. The marks run from -135 to 135 degrees.
    """
    marks = VGroup()
    for k in range(9):
        angle = pi / 2 + 3 * pi / 4 - 1.5 * pi * k / 8
        near, far = 1.12 * radius, 1.32 * radius
        way = np.array([cos(angle), sin(angle), 0])
        marks.add(Line(near * way, far * way, color=LOSS if k > 6 else WHITE, stroke_width=7))
    ring = Circle(radius, color=STEEL_LIGHT, stroke_width=5, fill_color=DARK, fill_opacity=1)
    grip = RoundedRectangle(
        width=0.5 * radius,
        height=1.75 * radius,
        corner_radius=0.12 * radius,
        color=STEEL_LIGHT,
        stroke_width=4,
        fill_color=CALM,
        fill_opacity=1,
    )
    pointer = Line([0, 0.35 * radius, 0], [0, 0.78 * radius, 0], color=WHITE, stroke_width=9)
    return marks, VGroup(ring, grip, pointer)


def lump(dull: bool) -> Any:
    """A piece of metal: grey and rough for calcium, bright and heavy for iridium."""
    if dull:
        points = ((-1.3, -0.5), (-1.15, 0.25), (-0.6, 0.62), (0.05, 0.55), (0.65, 0.78),
                  (1.2, 0.3), (1.32, -0.35), (0.6, -0.72), (-0.5, -0.75))  # fmt: skip
        body = outline(points, STEEL, STEEL_LIGHT, smooth=True)
        pits = VGroup()
        for x, y, size in (
            (-0.7, 0.1, 0.16),
            (0.1, -0.2, 0.22),
            (0.75, 0.2, 0.14),
            (-0.25, 0.32, 0.1),
            (0.7, -0.35, 0.12),
            (-0.75, -0.4, 0.12),
        ):
            pits.add(
                Ellipse(
                    width=2 * size,
                    height=1.2 * size,
                    stroke_width=0,
                    fill_color=STEEL_DARK,
                    fill_opacity=0.7,
                ).move_to([x, y, 0])
            )
        return VGroup(body, pits)
    top = outline(((-1.2, 0.2), (-0.7, 0.62), (0.75, 0.62), (1.2, 0.2)), "#f2f6fa", WHITE, False)
    front = outline(((-1.2, 0.2), (1.2, 0.2), (1.35, -0.6), (-1.35, -0.6)), "#a8b4c0", WHITE, False)
    shine = outline(((-0.8, 0.1), (-0.45, 0.1), (-0.65, -0.5), (-1.05, -0.5)), WHITE, WHITE, False)
    return VGroup(top, front, shine.set_stroke(width=0).set_fill(opacity=0.65))


def hand_with_drop() -> tuple[Any, Any, Any]:
    """An open hand from above, a solid piece on its palm, and the drop that it melts into."""
    skin, edge = "#e0b08c", "#f6d9c2"
    parts = [RoundedRectangle(width=1.75, height=1.85, corner_radius=0.55).move_to([0, -0.7, 0])]
    # Four fingers side by side, and the thumb that stands out.
    for x, long, angle in ((-0.66, 1.5, 0.16), (-0.23, 1.85, 0.05), (0.22, 1.75, -0.05),
                           (0.66, 1.35, -0.18)):  # fmt: skip
        finger = RoundedRectangle(width=0.4, height=long + 0.5, corner_radius=0.19)
        parts.append(
            finger.move_to([x, -0.1 + long / 2, 0]).rotate(angle, about_point=[x, -0.2, 0])
        )
    thumb = RoundedRectangle(width=0.44, height=1.7, corner_radius=0.21).move_to([0.75, -0.3, 0])
    parts.append(thumb.rotate(-0.95, about_point=[0.6, -1.0, 0]))
    wrist = Rectangle(width=1.15, height=1.1).move_to([0, -1.95, 0])
    hand = Union(*parts, wrist).set_fill(skin, 1).set_stroke(edge, 4)
    crease = Arc(radius=0.75, start_angle=1.9, angle=1.7, color="#b98461", stroke_width=3)
    crease.move_to([0.42, -0.95, 0])
    solid = outline(((-0.42, -0.3), (-0.45, 0.2), (-0.1, 0.42), (0.35, 0.3), (0.45, -0.15),
                     (0.1, -0.4)), "#c3ccd6", WHITE, False).move_to([-0.1, -0.65, 0])  # fmt: skip
    drop = outline(
        (
            (-0.6, -0.1),
            (-0.45, 0.3),
            (0.05, 0.36),
            (0.55, 0.2),
            (0.6, -0.2),
            (0.1, -0.38),
            (-0.35, -0.34),
        ),
        "#dbe3ea",
        WHITE,
        smooth=True,
    ).move_to([-0.1, -0.65, 0])
    return VGroup(hand, crease), solid, drop
