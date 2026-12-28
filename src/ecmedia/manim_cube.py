"""Section 4, first part: three bits, a copy with one mistake, and a cube.

The eight strings stand on the corners of a cube, and a mistake is a step along an edge. The
sender names one of the four long diagonals, which takes two bits. Its ends are three steps
apart, so a copy with at most one mistake is nearer to the right end. For example, the copy
111 is one step from 101 and two from 010.
"""

from itertools import pairwise
from math import cos, sin
from typing import Any

import numpy as np
from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    RoundedRectangle,
    SurroundingRectangle,
    Transform,
    TransformFromCopy,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
    smooth,
)

from ecmedia.manim_kit import (
    CALM,
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    FilmScene,
    person,
    pulse,
    words,
)
from ecmedia.manim_picture import heads

MINE, YOURS = "101", "111"
PAIRS = (("000", "111"), ("001", "110"), ("010", "101"), ("011", "100"))
PAIR_NAMES = ("00", "01", "10", "11")
PAIR_TONES = ("#c9b6ff", "#ffe08a", SENDER, "#8fd0ff")
MY_PAIR = 2
CORNERS = tuple(f"{i:03b}" for i in range(8))
SIZE, MIDDLE = 1.8, np.array([0.0, 0.0, 0.0])
TURN_FROM, TURN_TO = 1.15, 0.55
# Where each string stands beside its corner after the turn, clear of every line.
NAME_AT = {"000": (-0.35, -0.52), "001": (-0.72, 0.36), "010": (-0.1, 0.6), "011": (0.0, 0.55),
           "100": (0.66, -0.1), "101": (0.35, -0.55), "110": (-0.24, 0.6),
           "111": (0.1, 0.66)}  # fmt: skip


def steps_between(a: str, b: str) -> int:
    """In how many places two strings differ."""
    return sum(p != q for p, q in zip(a, b, strict=True))


def nearest_end(pair: tuple[str, str], copy: str) -> str:
    """The end of the diagonal that the listener takes."""
    return min(pair, key=lambda end: steps_between(end, copy))


def way(start: str, stop: str) -> list[str]:
    """The corners on the way along the edges, one place of the string after the other."""
    here, corners = start, [start]
    for i, bit in enumerate(stop):
        if here[i] != bit:
            here = here[:i] + bit + here[i + 1 :]
            corners.append(here)
    return corners


def place(corner: str, turn: float, tilt: float = 0.5) -> Any:
    """Where a string stands: the first bit goes right, the second up, and the third back."""
    a, b, c = (2 * int(bit) - 1 for bit in corner)
    across = a * cos(turn) + c * sin(turn)
    depth = c * cos(turn) - a * sin(turn)
    height, back = b * cos(tilt) + depth * sin(tilt), depth * cos(tilt) - b * sin(tilt)
    near = 1 / (1 + 0.13 * back)
    return MIDDLE + SIZE * np.array([across * near, height * near, 0])


class Corners:
    """The cube: edges, corners and their strings, which can turn together."""

    def __init__(self) -> None:
        self.ends = [(a, b) for a in CORNERS for b in CORNERS if a < b and steps_between(a, b) == 1]
        self.edges = VGroup(*(Line(color=QUIET, stroke_width=4) for _ in self.ends))
        self.rods = VGroup(*(Line(color=tone, stroke_width=7) for tone in PAIR_TONES))
        self.dots = {c: Dot(radius=0.15, color=WHITE).set_z_index(3) for c in CORNERS}
        self.names = {c: MathTex(c, font_size=48).set_z_index(4) for c in CORNERS}
        for name in self.names.values():
            name.set_stroke(BLACK, width=9, background=True)
        self.turn(TURN_FROM)

    @property
    def frame(self) -> Any:
        return VGroup(self.edges, *self.dots.values(), *self.names.values())

    def turn(self, angle: float) -> None:
        self.spots = {c: place(c, angle) for c in CORNERS}
        for edge, (a, b) in zip(self.edges, self.ends, strict=True):
            edge.put_start_and_end_on(self.spots[a], self.spots[b])
        for rod, (a, b) in zip(self.rods, PAIRS, strict=True):
            rod.put_start_and_end_on(self.spots[a], self.spots[b])
        for corner, spot in self.spots.items():
            self.dots[corner].move_to(spot)
            self.names[corner].move_to(spot + np.array([*NAME_AT[corner], 0]))

    def path(self, start: str, stop: str, color: str) -> Any:
        return VGroup(*(Line(self.spots[a], self.spots[b], color=color, stroke_width=11)
                        for a, b in pairwise(way(start, stop)))).set_z_index(2)  # fmt: skip


def tile(value: str, color: str, side: float = 1.0) -> Any:
    square = RoundedRectangle(width=side, height=side, corner_radius=0.12 * side, stroke_width=0,
                              fill_color=color, fill_opacity=1)  # fmt: skip
    return VGroup(square, words(value, 68 * side, BLACK))


def tiles(values: str, color: str, side: float = 1.0) -> Any:
    return VGroup(*(tile(value, color, side) for value in values)).arrange(RIGHT, buff=0.12 * side)


class Cube(FilmScene):
    begins = ("cant-see",)
    ends = ("degrees",)

    def construct(self) -> None:
        if nearest_end(PAIRS[MY_PAIR], YOURS) != MINE:
            raise ValueError("the copy does not show what the voice says")
        self._closed()
        self._tiles()
        self._cube()
        self._distances()
        self.finish()

    def _closed(self) -> None:
        """What the listener has is behind a wall."""
        his, hers = heads()
        k = MathTex("K", font_size=190, color=LISTENER).move_to(hers[0])
        self.go(FadeIn(his, hers), Write(k), most=0.7)
        look = Line(his[0].get_right() + 0.15 * RIGHT, hers[0].get_left() + 0.15 * LEFT,
                    color=SENDER, stroke_width=5)  # fmt: skip
        self.go(Create(look), most=0.6)
        wall = Rectangle(width=0.3, height=7.0, stroke_width=0, fill_color=CALM, fill_opacity=1)
        self.reach("cant-see", "can't", 0.1)
        short = Line(look.get_start(), 0.2 * LEFT + look.get_start()[1] * UP, color=SENDER,
                     stroke_width=5)  # fmt: skip
        self.go(GrowFromEdge(wall, DOWN), Transform(look, short), k.animate.set_opacity(0.25),
                most=0.8)  # fmt: skip
        self.reach("three-bits", None, 0.4)
        self.go(FadeOut(his, hers, k, look, wall), most=0.5)

    def _tiles(self) -> None:
        """My three bits, and your copy with one of them turned over."""
        self.mine = tiles(MINE, SENDER, 1.25).move_to([0, 2.4, 0])
        self.go(LaggedStart(*(FadeIn(t, shift=0.3 * UP) for t in self.mine), lag_ratio=0.25),
                most=0.9)  # fmt: skip
        self.reach("your-copy", "copy", 0.2)
        self.yours = tiles(MINE, LISTENER, 1.25).move_to([0, 0.6, 0])
        self.go(TransformFromCopy(self.mine, self.yours), most=1.0)
        self.reach("your-copy", "mistake", 0.3)
        self._flip(1, YOURS[1], 0.9)
        ring = SurroundingRectangle(self.yours[1], color=LOSS, stroke_width=6, corner_radius=0.16,
                                    buff=0.06)  # fmt: skip
        self.go(Create(ring), most=0.5)
        cases = VGroup()
        for i in range(4):
            values = [str(1 - int(b)) if j == i - 1 else b for j, b in enumerate(MINE)]
            case = tiles("".join(values), LISTENER, 0.78)
            if i:
                case[i - 1][0].set_fill(LOSS)
            cases.add(case)
        cases.arrange(RIGHT, buff=0.65).move_to([0, -1.3, 0])
        for case, cue in zip(cases, ("no", "first", "second", "third"), strict=True):
            self.reach("four-cases", cue, 0.3)
            self.go(TransformFromCopy(self.mine, case), most=0.7)
        self.reach("two-bits", None, 0.1)
        names = VGroup(*(MathTex(n, font_size=72, color=SENDER) for n in PAIR_NAMES))
        for name, case in zip(names, cases, strict=True):
            name.next_to(case, DOWN, buff=0.4)
        self.go(LaggedStart(*(Write(n) for n in names), lag_ratio=0.2), most=1.0)
        self.extra = VGroup(ring, cases, names)

    def _flip(self, index: int, value: str, seconds: float) -> None:
        """A tile turns about its upright axis and shows its other side."""
        old = self.yours[index]
        new = tile(value, LISTENER, float(old[0].width)).move_to(old)
        start = old.copy()

        def turn(thing: Any, alpha: float) -> None:
            side = start if alpha < 0.5 else new
            thing.become(side.copy().stretch(max(0.03, abs(1 - 2 * alpha)), 0))

        self.go(UpdateFromAlphaFunc(old, turn, rate_func=smooth), most=seconds)

    def _cube(self) -> None:
        self.reach("still-two", None, 0.1)
        small = tiles(MINE, SENDER, 0.85).move_to([-5.2, 2.3, 0])
        closed = tiles("???", LISTENER, 0.85).move_to([5.2, 2.3, 0])
        self.go(FadeOut(self.extra), Transform(self.mine, small),
                ReplacementTransform(self.yours, closed), most=1.1)  # fmt: skip
        self.yours = closed
        self.reach("corners", None, 0.1)
        self.cube = Corners()
        bare = VGroup(self.cube.edges, *self.cube.dots.values())
        self.go(Create(self.cube.edges, lag_ratio=0.1), *(FadeIn(d, scale=0.4) for d in bare[1:]),
                most=1.2)  # fmt: skip

        def turn(_: Any, alpha: float) -> None:
            self.cube.turn(TURN_FROM + (TURN_TO - TURN_FROM) * alpha)

        self.go(UpdateFromAlphaFunc(bare, turn, rate_func=smooth), most=1.6)
        self.go(LaggedStart(*(FadeIn(self.cube.names[c], scale=0.4) for c in CORNERS),
                lag_ratio=0.12), most=1.2)  # fmt: skip
        self.reach("corners", "pair", 0.2)
        self.go(LaggedStart(*(Create(rod) for rod in self.cube.rods), lag_ratio=0.5), most=2.0)
        self.names = VGroup()
        for i, name in enumerate(PAIR_NAMES):
            line = Line(0.35 * LEFT, 0.35 * RIGHT, color=PAIR_TONES[i], stroke_width=9)
            self.names.add(VGroup(line, MathTex(name, font_size=70)).arrange(RIGHT, buff=0.3))
        self.names.arrange(DOWN, buff=0.4).move_to([-5.2, -0.8, 0])
        self.reach("which-pair", None, 0.2)
        self.go(LaggedStart(*(TransformFromCopy(rod, n[0]) for rod, n in
                              zip(self.cube.rods, self.names, strict=True)), lag_ratio=0.1),
                LaggedStart(*(Write(n[1]) for n in self.names), lag_ratio=0.1),
                most=1.0)  # fmt: skip
        others = [i for i in range(4) if i != MY_PAIR]
        ends = [self.cube.dots[c] for c in PAIRS[MY_PAIR]]
        self.go(*(self.cube.rods[i].animate.set_stroke(opacity=0.12) for i in others),
                *(self.names[i].animate.set_opacity(0.25) for i in others),
                *(end.animate.set_color(SENDER).scale(1.4) for end in ends), most=0.6)  # fmt: skip
        self.sent = MathTex(PAIR_NAMES[MY_PAIR], font_size=100).move_to([5.2, 0.7, 0])
        self.go(TransformFromCopy(self.names[MY_PAIR][1], self.sent, path_arc=-1.0), most=1.4)

    def _distances(self) -> None:
        cube = self.cube
        start, stop = MINE, "010"
        path = cube.path(start, stop, WHITE)
        self.reach("all-three", None, 0.1)
        count: Any = None
        for i, step in enumerate(path):
            number = words(str(i + 1), 120).move_to([5.2, -1.5, 0])
            change = Write(number) if count is None else ReplacementTransform(count, number)
            self.go(Create(step), change, most=0.75)
            count = number
        self.reach("at-least-two", None, 0.2)
        copy = tiles(YOURS, LISTENER, 0.85).move_to(self.yours)
        ring = Dot(cube.spots[YOURS], radius=0.32, color=LISTENER).set_z_index(1)
        self.go(FadeOut(path, count), ReplacementTransform(self.yours, copy), FadeIn(ring, scale=2),
                most=0.9)  # fmt: skip
        self.yours = copy
        self.reach("at-least-two", "one", 0.3)
        near, far = cube.path(YOURS, MINE, LISTENER), cube.path(YOURS, stop, LOSS)
        one = words("1", 90, LISTENER).move_to(near.get_center() + 0.4 * RIGHT)
        self.go(Create(near), Write(one), most=0.8)
        self.reach("at-least-two", "two", 0.3)
        self.go(Create(far, lag_ratio=1), most=1.1)
        two = words("2", 90, LOSS).move_to(far.get_center() + 0.05 * DOWN)
        self.go(Write(two), most=0.5)
        self.reach("nearer", None, 0.1)
        took = tiles(MINE, SENDER, 0.85).move_to([5.2, -1.2, 0])
        self.go(far.animate.set_stroke(opacity=0.2), two.animate.set_opacity(0.2),
                pulse(cube.dots[MINE], 1.8), TransformFromCopy(cube.names[MINE], took),
                most=1.2)  # fmt: skip
        self.reach("never-found", None, 0.1)
        shut = tiles("???", LISTENER, 0.85).move_to(self.yours)
        self.go(ReplacementTransform(self.yours, shut), most=0.9)
        self.close(FadeOut(cube.frame, cube.rods, self.names, self.mine, shut, self.sent, near, far,
                           one, two, ring, took), most=0.7)  # fmt: skip


DEGREES_NOW, NEAR, WRONG_GUESS = 23, 4, 12


class Disagree(FilmScene):
    """The last digit of a temperature: the same trick on a scale, and how it goes wrong."""

    begins = ("degrees",)
    ends = ("juba",)

    def construct(self) -> None:
        self.fits = range(DEGREES_NOW % 10, 41, 10)
        for guess, right in ((21, DEGREES_NOW), (WRONG_GUESS, 13)):
            if [t for t in self.fits if abs(t - guess) <= NEAR] != [right]:
                raise ValueError("the last digit does not say what the voice says")
        self._scale()
        self._digit()
        self._name()
        self._too_far()
        self.finish()

    @staticmethod
    def _x(degrees: float) -> float:
        return -6.2 + 0.31 * degrees

    def _scale(self) -> None:
        """A scale from 0 to 40, what I read, and the part of it that you think possible."""
        his = person(SENDER, 0.85).move_to([-5.3, 2.1, 0])
        hers = person(LISTENER, 0.85).move_to([5.3, 2.1, 0])
        said = words(f"{DEGREES_NOW}\u00b0", 80, SENDER).move_to(his[0])
        line = Line([self._x(0), -1.3, 0], [self._x(40), -1.3, 0], stroke_width=6)
        ticks, numbers = VGroup(), VGroup()
        for t in range(41):
            high = 0.22 if t % 10 == 0 else 0.1
            ticks.add(Line([self._x(t), -1.3 - high, 0], [self._x(t), -1.3 + high, 0],
                           stroke_width=5 if t % 10 == 0 else 3))  # fmt: skip
            if t % 10 == 0:
                numbers.add(MathTex(str(t), font_size=60).move_to([self._x(t), -2.15, 0]))
        self.go(FadeIn(his, hers), Create(line), Create(ticks, lag_ratio=0.02), most=1.2)
        self.go(FadeIn(numbers), most=0.5)
        self.reach("degrees", "twenty-three", 0.2)
        spot = Dot([self._x(DEGREES_NOW), -1.3, 0], radius=0.17, color=SENDER).set_z_index(4)
        self.go(Write(said), FadeIn(spot, scale=2), most=0.8)
        self.reach("degrees", "near", 0.3)
        self.band = Rectangle(width=self._x(NEAR) - self._x(-NEAR), height=0.9, stroke_width=5,
                              color=LISTENER, fill_color=LISTENER, fill_opacity=0.35)  # fmt: skip
        self.band.move_to([self._x(21), -1.3, 0])
        self.go(TransformFromCopy(hers[0], self.band), most=1.2)
        self.reach("degrees", "four", 0.2)
        self.go(self.band.animate(rate_func=lambda t: 4 * t * (1 - t)).shift(0.3 * RIGHT), most=0.9)
        self.base = VGroup(his, hers, said, line, ticks, numbers, spot)

    def _digit(self) -> None:
        self.reach("last-digit", None, 0.1)
        self.sent = tile(str(DEGREES_NOW % 10), SENDER, 1.3).move_to([-3.3, 2.3, 0])
        self.go(TransformFromCopy(self.base[2], self.sent), most=0.8)
        self.reach("last-digit", "three", 0.7)
        self.go(self.sent.animate.move_to([3.2, 2.3, 0]), most=1.1)
        # Every temperature with this digit, and the one of them that lies in the band.
        self.reach("take-near", None, 0.4)
        self.marks = VGroup(
            *(Dot([self._x(t), -1.3, 0], radius=0.2, color=WHITE) for t in self.fits)
        )
        self.marks.set_z_index(3)
        self.labels = VGroup(*(MathTex(str(t), font_size=66).move_to([self._x(t), -0.25, 0])
                               for t in self.fits))  # fmt: skip
        self.go(
            LaggedStart(*(TransformFromCopy(self.sent, m) for m in self.marks), lag_ratio=0.2),
            LaggedStart(*(FadeIn(n) for n in self.labels), lag_ratio=0.2),
            most=1.3,
        )
        self.reach("take-near", "you", 0.2)
        away = [part[i] for part in (self.marks, self.labels) for i in (0, 1, 3)]
        self.read = words(f"{DEGREES_NOW}\u00b0", 80, LISTENER).move_to(self.base[1][0])
        self.go(*(a.animate.set_opacity(0.25) for a in away), self.labels[2].animate.scale(1.3),
                TransformFromCopy(self.labels[2], self.read), most=1.0)  # fmt: skip

    def _name(self) -> None:
        name = words("David Slepian and Jack Wolf, 1973", 54).move_to([0, -3.2, 0])
        self.reach("slepian", None, 0.1)
        self.go(Write(name), most=1.3)
        # Whatever I know about your guess, the message stays one digit.
        self.reach("slepian", "not", 0.2)
        cover = words("?", 90, LISTENER).move_to(self.band)
        self.go(FadeOut(self.band), Write(cover), pulse(self.sent, 1.25), most=1.2)
        self.reach("slepian", "costs", 0.2)
        self.go(FadeOut(cover), FadeIn(self.band), pulse(self.sent, 1.25), most=1.2)
        self.name = name

    def _too_far(self) -> None:
        self.reach("at-most-one", None, 0.2)
        limit = MathTex(rf"\pm {NEAR}", font_size=100).move_to([0, 2.3, 0])
        self.go(FadeOut(self.name), Write(limit), most=0.9)
        links = VGroup(
            Line([-0.9, 2.3, 0], [-4.3, 2.3, 0], color=SENDER, stroke_width=4),
            Line([0.9, 2.3, 0], [2.4, 2.3, 0], color=LISTENER, stroke_width=4),
        )
        self.go(Create(links), most=0.7)
        self.reach("if-two", None, 0.0)
        self.go(self.band.animate.set_x(self._x(WRONG_GUESS)),
                self.labels[2].animate.scale(1 / 1.3).set_opacity(0.25),
                most=1.2)  # fmt: skip
        self.reach("if-two", "take", 0.2)
        wrong = words("13\u00b0", 80, LOSS).move_to(self.read)
        self.go(
            self.labels[1].animate.set_opacity(1).set_color(LOSS).scale(1.3),
            self.marks[1].animate.set_opacity(1).set_color(LOSS),
            FadeOut(self.read, shift=0.3 * UP),
            FadeIn(wrong, shift=0.3 * UP),
            most=0.9,
        )
        self.reach("agree-disagree", "agree", 0.3)
        self.go(pulse(limit, 1.3), pulse(links, 1.05), most=1.2)
        self.close(FadeOut(self.base, self.band, self.sent, self.marks, self.labels, wrong, limit,
                           links), most=0.6)  # fmt: skip
