"""The line from 0 to 1, cut by what a language model expects, and flights into its slices.

Each level is the line that one word cuts. A flight makes one slice as wide as the whole
line, and the cuts of the next word appear in it. All places come from the model's run in
`minds.json`: `Step.slices` are shares of the slice before.
"""

from collections.abc import Sequence
from math import exp, log
from typing import Any

from manim import (
    BLACK,
    PI,
    RIGHT,
    WHITE,
    Circle,
    FadeIn,
    FadeOut,
    Line,
    Rectangle,
    UpdateFromAlphaFunc,
    VGroup,
    smooth,
    squish_rate_func,
)

from ecmedia.film_minds import Step
from ecmedia.manim_kit import words

LEFT_EDGE, WIDE, HIGH = -6.65, 13.3, 1.5
SHADES = ("#12304a", "#2f6690")
# Slices that are for a mark: the model often opens a text message with a quotation mark.
MARKS = {'"': "``", "'": "`", "\u00a0": "", "\u00ab": "", "\u2018": "`"}


def x_of(share: float) -> float:
    return LEFT_EDGE + WIDE * share


class Level:
    """The cuts of one word at the height `y`: the slices and the names of the wide ones."""

    def __init__(self, step: Step, y: float) -> None:
        self.step, self.y = step, y
        self.ends = [(low, high) for _, low, high in step.slices]
        self.slices = VGroup()
        self.names = VGroup()
        for i, (word, low, high) in enumerate(step.slices):
            slab = Rectangle(width=1, height=HIGH, stroke_width=0, fill_color=SHADES[i % 2],
                             fill_opacity=1)  # fmt: skip
            self.slices.add(put(slab, low, high, y))
            name = named(word.strip(), low, high, y)
            if name is not None:
                self.names.add(name)

    @property
    def whole(self) -> Any:
        return VGroup(self.slices, self.names)

    @property
    def taken(self) -> Any:
        """The slice of the word that comes."""
        words_ = [word for word, _, _ in self.step.slices]
        return self.slices[words_.index(self.step.token)]


def put(slab: Any, low: float, high: float, y: float) -> Any:
    """The slab from one share of the line to another; what is outside of the line goes."""
    a, b = max(0.0, min(1.0, low)), max(0.0, min(1.0, high))
    width = WIDE * (b - a)
    slab.stretch_to_fit_width(max(0.004, width - min(0.02, 0.3 * width)))
    slab.move_to([x_of((a + b) / 2), y, 0])
    return slab.set_opacity(1.0 if width > 0.004 else 0.0)


def named(word: str, low: float, high: float, y: float) -> Any | None:
    """The word in its slice: across it, or upright where the slice is narrow."""
    text = MARKS.get(word, word)
    room = WIDE * (high - low) - 0.12
    if not text or room < 0.22:
        return None
    # A mark alone is drawn larger, or it looks like dirt on the slice.
    name = words(text, 120 if word in MARKS and high - low > 0.05 else 50)
    if name.width > room:
        name.rotate(PI / 2)
        name.scale(min(1.0, room / name.width, 0.86 * HIGH / name.height))
        if name.width < 0.17:
            return None
    return name.move_to([x_of((low + high) / 2), y, 0]).set_z_index(2)


def frame(y: float) -> Any:
    outline = Rectangle(width=WIDE + 0.06, height=HIGH + 0.06, color=WHITE, stroke_width=4)
    return outline.move_to([LEFT_EDGE + WIDE / 2, y, 0]).set_z_index(3)


def needle(share: float, y: float, reach: float = 0.42) -> Any:
    """A pin that stands on the line. Its first part is the shaft."""
    x, top = x_of(share), y + HIGH / 2 + reach
    shaft = Line([x, top, 0], [x, y - HIGH / 2 - 0.16, 0], color=WHITE, stroke_width=6)
    shaft.set_stroke(BLACK, width=14, background=True)
    head = Circle(0.1, color=WHITE, fill_opacity=1).move_to([x, top, 0])
    return VGroup(shaft, head).set_z_index(5)


def set_needle(pin: Any, share: float) -> Any:
    return pin.shift((x_of(share) - pin[0].get_center()[0]) * RIGHT)


def _view(step: Step, share: float) -> tuple[float, float]:
    """The part of the line that fills the picture: all of it at 0, only the slice at 1."""
    size = step.high - step.low
    width = exp(share * log(size))
    return step.low / (1 - size) * (1 - width), width


def flight(old: Level, new: Level, pin: Any) -> list[Any]:
    """Into the slice of the word that was said, with the needle at its place in it."""
    step = old.step
    moving = VGroup(old.slices, new.slices, pin)
    new.slices.set_opacity(0)

    def fly(group: Any, alpha: float) -> None:
        start, width = _view(step, alpha)
        for slab, (low, high) in zip(old.slices, old.ends, strict=True):
            put(slab, (low - start) / width, (high - start) / width, old.y)
        inside = smooth((alpha - 0.3) / 0.5) if alpha > 0.3 else 0.0
        for slab, (low, high) in zip(new.slices, new.ends, strict=True):
            a, b = (step.low + (step.high - step.low) * end for end in (low, high))
            put(slab, (a - start) / width, (b - start) / width, new.y)
            slab.set_opacity(min(inside, slab.get_fill_opacity()))
        set_needle(pin, (step.needle - start) / width)

    late = squish_rate_func(smooth, 0.65, 1.0)
    return [
        FadeOut(old.names, rate_func=squish_rate_func(smooth, 0.0, 0.3)),
        UpdateFromAlphaFunc(moving, fly),
        FadeIn(new.names, rate_func=late),
    ]


def said(steps: Sequence[Step], count: int) -> str:
    """The first words of a message as they are written."""
    return "".join(step.token for step in steps[:count]).strip()
