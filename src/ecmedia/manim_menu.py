"""The canteen's menu as a row of columns, and what stands around it.

A column is as wide as its dish is likely and as high as its name is long, so its area is
what the dish adds to the average bill. For example, Monday's columns are 1/2 wide and 1
high, 1/4 and 2, 1/8 and 3, 1/8 and 3: together 1.75.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate
from typing import Any

from manim import (
    LEFT,
    RIGHT,
    UP,
    WHITE,
    AnimationGroup,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    VGroup,
)

from ecmedia.film_lunch import DISHES, Menu
from ecmedia.manim_kit import CALM, LISTENER, QUIET, SENDER, calendar, on_line, person, words
from ecmedia.manim_one_word import CORNERS

FORMULA_Y = 1.98
# How much of their color the two people keep while the voice is not about them.
ASIDE = 0.45


@dataclass(frozen=True)
class Place:
    """Where a menu stands: left edge, width of a chance of 1, base line, height of a bit."""

    left: float = -4.44
    wide: float = 8.9
    base: float = -2.1
    bit: float = 0.92
    label_size: float = 40

    def corner(self, menu: Menu, i: int) -> float:
        return self.left + self.wide * [0.0, *accumulate(menu)][i]


FULL = Place()


def slab(menu: Menu, i: int, height: float, color: str = SENDER, place: Place = FULL,
         foot: float = 0.0) -> Any:  # fmt: skip
    """The column of one dish as one piece, from `foot` up to `height`, in bits."""
    wide, high = place.wide * menu[i], max(place.bit * (height - foot), 0.004)
    piece = Rectangle(width=wide, height=high, stroke_color=WHITE, stroke_width=2,
                      fill_color=color, fill_opacity=0.92)  # fmt: skip
    piece.move_to([place.corner(menu, i) + wide / 2, place.base + place.bit * foot + high / 2, 0])
    return piece


def slabs(menu: Menu, heights: Sequence[float], color: str = SENDER, place: Place = FULL) -> Any:
    return VGroup(*(slab(menu, i, height, color, place) for i, height in enumerate(heights)))


def level(menu: Menu, height: float, color: str = SENDER, place: Place = FULL) -> Any:
    """All columns at one height, with no lines between them."""
    return slabs(menu, [height] * len(menu), color, place).set_stroke(width=0)


@dataclass
class Column:
    """A name as a stack of boxes, its first digit at the bottom."""

    boxes: Any
    digits: Any


def named(menu: Menu, names: Sequence[str], color: str = CALM, place: Place = FULL
          ) -> list[Column]:  # fmt: skip
    columns = []
    for i, name in enumerate(names):
        boxes = VGroup(*(slab(menu, i, r + 1, color, place, r) for r in range(len(name))))
        digits = VGroup(
            *(
                MathTex(digit, font_size=46).move_to(box).set_z_index(3)
                for digit, box in zip(name, boxes, strict=True)
            )
        )
        columns.append(Column(boxes, digits))
    return columns


def all_of(columns: Sequence[Column]) -> Any:
    return VGroup(*(part for c in columns for part in (c.boxes, c.digits)))


def paint(column: Column, color: str) -> Any:
    return AnimationGroup(*(box.animate.set_fill(color, 0.95) for box in column.boxes))


def reshape(old: Sequence[Any], new: Sequence[Any]) -> list[Any]:
    """Columns or slabs turn into others: the boxes move, and the digits give way."""
    moves = []
    for a, b in zip(old, new, strict=True):
        boxes = [x.boxes if isinstance(x, Column) else x for x in (a, b)]
        moves.append(ReplacementTransform(*boxes))
        if isinstance(a, Column):
            moves.append(FadeOut(a.digits))
        if isinstance(b, Column):
            moves.append(FadeIn(b.digits))
    return moves


def fraction(p: float, size: float = 38) -> Any:
    part = Fraction(p)
    return MathTex(rf"\frac{{{part.numerator}}}{{{part.denominator}}}", font_size=size,
                   color=SENDER)  # fmt: skip


def under(menu: Menu, place: Place = FULL) -> tuple[Any, Any]:
    """The chances and the dishes below the columns."""
    middles = [place.corner(menu, i) + place.wide * p / 2 for i, p in enumerate(menu)]
    size = place.label_size
    tall = min(38, 1.12 * size)
    chances = VGroup(
        *(
            fraction(p, tall).move_to([x, 0, 0]).align_to([0, place.base - 0.14, 0], UP)
            for p, x in zip(menu, middles, strict=True)
        )
    )
    dishes = VGroup(
        *(
            words(dish.value, size).move_to([x, 0, 0])
            for dish, x in zip(DISHES, middles, strict=True)
        )
    )
    on_line(dishes, chances.get_bottom()[1] - 0.42, size)
    return chances, dishes


def tops(menu: Menu, names: Sequence[str], place: Place = FULL, size: float = 46) -> Any:
    """Each name above its column."""
    return VGroup(
        *(
            MathTex(name, font_size=size).move_to(
                [place.corner(menu, i) + place.wide * menu[i] / 2,
                 place.base + place.bit * len(name) + 0.33, 0]
            )
            for i, name in enumerate(names)
        )
    )  # fmt: skip


def scale(place: Place = FULL, high: int = 3) -> Any:
    """The axis of the bits: a line, its marks, and the word."""
    x = place.left - 0.12
    line = Line([x, place.base, 0], [x, place.base + place.bit * (high + 0.35), 0], stroke_width=3)
    marks = VGroup()
    for k in range(1, high + 1):
        y = place.base + place.bit * k
        marks.add(Line([x - 0.1, y, 0], [x, y, 0], stroke_width=3))
        marks.add(words(str(k), 32, QUIET).next_to([x - 0.1, y, 0], LEFT, buff=0.14))
    unit = words("bits", 30, QUIET).next_to([x, place.base, 0], LEFT, buff=0.2)
    return VGroup(line, marks, unit)


def ground(place: Place = FULL) -> Any:
    return Line([place.left, place.base, 0], [place.left + place.wide + 0.14, place.base, 0],
                stroke_width=3)  # fmt: skip


def mark(height: float, text: str, color: str = WHITE, place: Place = FULL, lift: float = 0.0
         ) -> Any:  # fmt: skip
    """A line across the menu at some height, with its number at the right."""
    y, right = place.base + place.bit * height, place.left + place.wide + 0.18
    line = Line([place.left, y, 0], [right, y, 0], color=color, stroke_width=5)
    number = MathTex(text, font_size=50, color=color).next_to(
        [right, y + lift, 0], RIGHT, buff=0.14
    )
    return VGroup(line, number).set_z_index(5)


def people() -> Any:
    """The two of them in the corners, quiet."""
    pair = VGroup(*(person(c, 0.34).move_to(p) for c, p in
                    zip((SENDER, LISTENER), CORNERS, strict=True)))  # fmt: skip
    return pair


def day_page(word: str, color: str = WHITE) -> Any:
    return calendar(word, color, 1.75).to_edge(UP, buff=0.14)
