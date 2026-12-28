"""Section 5: a table is a sum of multiplication tables, and nothing does better with less.

One number for each element times one arrow is a whole sheet. All seven of them add up to the
measured one, biggest first. What is left out after two is the red area of five squares.
"""

from math import cos, sin
from typing import Any

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
    linear,
    smooth,
)

from ecmedia.film_elements import Facts, load_facts
from ecmedia.manim_alpha import slab, stand
from ecmedia.manim_cloud import PALE, SECOND, View, arrow_to, unit
from ecmedia.manim_kit import (
    LOSS,
    QUIET,
    SENDER,
    FilmScene,
    pulse,
    words,
)
from ecmedia.manim_sheet import COLUMNS, ROWS, sheet, unroll

# The row and the column whose product the video shows.
SHOWN_ROW, SHOWN_COLUMN = 7, 0
CUT = 2


def along_bars(facts: Facts, k: int, x: float, y: float, high: float, wide: float = 2.6) -> Any:
    """One number for each element: a bar to the left or to the right of the middle."""
    bars, step = VGroup(), high / ROWS
    for i, value in enumerate(facts.along[:, k]):
        long = max(0.01, 0.5 * wide * abs(float(value)) / 7.7)
        bar = slab(long, 0.8 * step, SENDER)
        edge = LEFT if value > 0 else RIGHT
        bars.add(bar.move_to([x, y - step * (i + 0.5), 0], aligned_edge=edge))
    return bars


def arrow_bars(facts: Facts, k: int, x: float, y: float, wide: float, high: float = 0.85) -> Any:
    """The seven numbers of an arrow, as bars up and down from a line."""
    bars, step = VGroup(), wide / COLUMNS
    for j, value in enumerate(facts.arrows[k]):
        long = max(0.01, high * abs(float(value)))
        bar = slab(step - 0.08, long, WHITE)
        edge = DOWN if value > 0 else UP
        bars.add(bar.move_to([x + step * (j + 0.5), y, 0], aligned_edge=edge))
    return bars


class Sums(FilmScene):
    begins = ("as-table",)
    ends = ("not-obvious",)

    def construct(self) -> None:
        self.facts: Facts = load_facts()
        self.parts = [np.outer(self.facts.along[:, k], self.facts.arrows[k])
                      for k in range(COLUMNS)]  # fmt: skip
        self._product()
        self._three()
        self._seven()
        self.finish()

    def _product(self) -> None:
        top, high, left, wide = 2.35, 6.0, 1.6, 4.4
        column = along_bars(self.facts, 0, -3.4, top, high, 3.6)
        self.go(LaggedStart(*(FadeIn(b, shift=0.3 * RIGHT) for b in column), lag_ratio=0.03),
                most=2.4)  # fmt: skip
        arrow = arrow_bars(self.facts, 0, left, 3.1, wide)
        times = MathTex(r"\times", font_size=120).move_to([-0.4, 3.1, 0])
        self.reach("as-table", "arrow", 0.4)
        self.go(LaggedStart(*(FadeIn(b, scale=0.5) for b in arrow), lag_ratio=0.15), Write(times),
                most=1.2)  # fmt: skip
        self.reach("times-table", None, 0.1)
        made = sheet(self.parts[0], wide, high).move_to([left + wide / 2, top - high / 2, 0])
        self.add(made)
        self.go(unroll(made), most=2.0)
        # One cell: its row's number times its column's number.
        i, j = SHOWN_ROW, SHOWN_COLUMN
        y, x = top - high * (i + 0.5) / ROWS, left + wide * (j + 0.5) / COLUMNS
        a, b = float(self.facts.along[i, 0]), float(self.facts.arrows[0][j])
        marks = VGroup(
            Rectangle(width=3.8, height=0.16, stroke_width=4).move_to([-3.4, y, 0]),
            Rectangle(width=0.7, height=0.95, stroke_width=4).move_to([x, 3.1, 0]),
            Rectangle(width=0.7, height=0.16, stroke_width=4).move_to([x, y, 0]),
        )
        self.go(Create(marks[:2]), most=0.7)
        said = MathTex(rf"{a:.1f} \times {b:.2f}", rf"= {a * b:.1f}", font_size=52)
        said.arrange(DOWN, buff=0.15).move_to([-0.45, y - 0.9, 0])
        self.go(Write(said), most=0.8)
        self.go(Create(marks[2]), most=0.5)
        self.reach("add-second", None, 0.35)
        self.first = made
        self.go(FadeOut(column, arrow, times, marks, said), most=0.35)

    def _sum_of(self, count: int) -> Any:
        return self.facts.rebuilt(count)

    def _three(self) -> None:
        """Three sheets, and what they add up to, beside the measured one."""
        wide, high, y = 1.9, 5.6, 0.45
        xs = (-5.9, -3.35, -0.8)
        sheets = [sheet(part, wide, high).move_to([x, y, 0]) for part, x in
                  zip(self.parts, xs, strict=False)]  # fmt: skip
        whole = sheet(self._sum_of(1), wide, high).move_to([2.6, y, 0])
        true = sheet(self.facts.sheet, wide, high).move_to([5.9, y, 0])
        about = MathTex(r"\approx", font_size=110).move_to([4.25, y, 0])
        equal = MathTex("=", font_size=90).move_to([0.9, y, 0])
        name = words("measured", 46, QUIET).move_to([5.9, -2.85, 0])
        shares = np.cumsum(self.facts.shares)
        number = words(f"{shares[0]:.0%}", 76).move_to([2.6, -2.95, 0])
        self.go(self.first.animate.stretch_to_fit_width(wide).stretch_to_fit_height(high)
                .move_to([xs[0], y, 0]), FadeIn(whole, true), Write(about), Write(equal),
                FadeIn(name, number), most=0.9)  # fmt: skip
        signs = VGroup()
        for k, cue in ((1, "second"), (2, "third")):
            self.reach("add-second", cue, 0.4)
            plus = MathTex("+", font_size=90).move_to([(xs[k - 1] + xs[k]) / 2, y, 0])
            better = sheet(self._sum_of(k + 1), wide, high).move_to(whole)
            now = words(f"{shares[k]:.0%}", 76).move_to(number)
            self.go(FadeIn(sheets[k], shift=0.3 * RIGHT), Write(plus), FadeIn(better),
                    ReplacementTransform(number, now), most=0.8)  # fmt: skip
            self.remove(whole)
            whole, number = better, now
            signs.add(plus)
        self.three = Group(self.first, *sheets[1:])
        self.sum_, self.true = whole, true
        self.extra = VGroup(about, equal, name, number, signs)

    def _seven(self) -> None:
        """All seven sheets with their sizes."""
        wide, high, y = 1.15, 3.4, 2.05
        xs = [-6.3 + 1.42 * k for k in range(COLUMNS)]
        self.reach("after-seven", None, 0.4)
        self.go(FadeOut(self.extra, self.true),
                *(s.animate.stretch_to_fit_width(wide).stretch_to_fit_height(high)
                  .move_to([x, y, 0]) for s, x in zip(self.three, xs, strict=False)),
                self.sum_.animate.stretch_to_fit_width(2.5).stretch_to_fit_height(high)
                .move_to([5.55, y, 0]), most=0.8)  # fmt: skip
        signs = VGroup(*(MathTex("+" if k < 6 else "=", font_size=50).move_to([x + 0.71, y, 0])
                         for k, x in enumerate(xs)))  # fmt: skip
        signs[6].shift(0.2 * RIGHT)
        rest = [sheet(self.parts[k], wide, high).move_to([xs[k], y, 0]) for k in range(3, 7)]
        exact = sheet(self.facts.sheet, 2.5, high).move_to(self.sum_)
        self.go(LaggedStart(*(FadeIn(s, shift=0.3 * RIGHT) for s in rest), lag_ratio=0.4),
                Write(signs), most=1.4)  # fmt: skip
        done = words("exact", 60).move_to([5.55, -0.1, 0])
        self.go(FadeIn(exact), Write(done), most=0.8)
        self.reach("svd", None, 0.1)
        name = words("singular value decomposition", 64).move_to([0, -1.9, 0])
        frames = VGroup(*(Rectangle(width=wide + 0.1, height=high + 0.1, stroke_width=6)
                          .move_to(s) for s in (*self.three, *rest)))  # fmt: skip
        self.go(Write(name), LaggedStart(*(Create(f) for f in frames), lag_ratio=0.3), most=2.0)
        self.close(FadeOut(*self.three, *rest, self.sum_, exact, signs, done, frames, name),
                   most=0.5)  # fmt: skip


class Best(FilmScene):
    """No pair is better together, and what is left out is exactly the error."""

    begins = ("not-obvious",)
    ends = ("on-paper",)

    def construct(self) -> None:
        self.facts: Facts = load_facts()
        left = float((self.facts.sizes[CUT:] ** 2).sum())
        self.error = float(((self.facts.sheet - self.facts.rebuilt(CUT)) ** 2).sum())
        if abs(left - self.error) > 1e-6:
            raise ValueError("the sizes that are left out do not add up to the error")
        self._plane()
        self._tips()
        self._cut()
        self.finish()

    # A pair of arrows spans a plane; it tips every way, and none catches more.

    def _plane(self) -> None:
        self.points = self.facts.along[:, :3]
        self.dots = VGroup(*(Dot(radius=0.085, color=PALE) for _ in self.points)).set_z_index(2)
        self.feet = VGroup(*(Dot(radius=0.05, color=SENDER) for _ in self.points))
        self.misses = VGroup(*(Line(stroke_width=3, color=LOSS) for _ in self.points))
        self.grid = VGroup(*(Line(stroke_width=2, color=SENDER, stroke_opacity=0.35)
                             for _ in range(18)))  # fmt: skip
        self.pair, self.level = VGroup().set_z_index(3), VGroup()
        self.place = (0.0, 0.0, 0.2)
        # How much of the second arrow is there.
        self.second = 0.0
        self.number, self.shown_share = words("0%", 76), ""
        self._draw(*self.place)
        best = float(self.facts.shares[:CUT].sum())
        self.frame = Rectangle(width=1.08, height=5.68, stroke_width=4).move_to([5.9, 0.2, 0])
        self.best = DashedLine([5.05, -2.6 + 5.6 * best, 0], [6.75, -2.6 + 5.6 * best, 0],
                               stroke_width=6)  # fmt: skip

    def _tips(self) -> None:
        frame, mark, number = self.frame, self.best, self.number
        self.go(FadeIn(self.dots, self.pair), most=0.8)
        # The cloud turns while the voice doubts, and shows that the second arrow has room.
        self.reach("not-obvious", "obvious", 0.0)
        self._tip(
            (0.0, 0.0, 0.75), self.at("a-pair", "then") - 0.4 - self.now, self.dots, self.pair
        )
        self.go(FadeIn(self.grid, self.misses, self.feet), self._grow(), most=1.0)
        self.go(Create(frame), FadeIn(self.level), Write(number), Create(mark), most=0.8)
        self.add(self.pair)
        self.reach("a-pair", "maybe", 0.3)
        self._tip((0.75, 0.3, 0.55), 1.1)
        self._tip((-0.5, 0.65, 0.6), 1.1)
        self._tip((0.35, -0.6, 0.62), 1.0)
        self.reach("there-isnt", None, 0.2)
        self._tip((0.0, 0.0, 0.6), 1.0)
        self.go(pulse(number, 1.3), most=0.35)
        self.space = VGroup(self.dots, self.feet, self.misses, self.grid, self.pair, self.level,
                            frame, mark, number)  # fmt: skip

    def _draw(self, one: float, two: float, turn: float) -> None:
        view = View(turn=turn, tilt=0.3, middle=(-0.2, 0.0))
        a = unit((cos(one), 0.0, sin(one)))
        b = unit((-sin(one) * sin(two), cos(two), cos(one) * sin(two)))
        for i, p in enumerate(self.points):
            here, foot = view.place(p), view.place(a * float(p @ a) + b * float(p @ b))
            self.dots[i].move_to(here)
            self.feet[i].move_to(foot)
            self.misses[i].put_start_and_end_on(here, foot + np.array([0.001, 0, 0]))
        lines = iter(self.grid)
        for side in np.linspace(-1, 1, 9):
            for this, other, long, wide in ((a, b, 6.6, 4.0), (b, a, 4.0, 6.6)):
                next(lines).put_start_and_end_on(
                    view.place(other * wide * side - this * long),
                    view.place(other * wide * side + this * long),
                )
        middle = view.place((0.0, 0.0, 0.0))
        self.pair.become(
            VGroup(
                arrow_to(middle, view.place(a * 2.9), SENDER),
                arrow_to(middle, view.place(b * 2.4 * self.second), SECOND),
            )
        )
        self.pair.set_z_index(3)
        spreads = self.facts.spreads
        share = float(((a**2 + b**2) * spreads[:3]).sum() / spreads.sum())
        self.level.become(VGroup(stand(slab(1.0, 5.6 * share, SENDER), 5.9, -2.6)))
        text = f"{share:.0%}"
        if text != self.shown_share:
            self.shown_share = text
            self.number.become(words(text, 76).move_to([5.9, -3.12, 0]))

    def _grow(self) -> Any:
        """The second arrow comes out of the middle."""

        def grow(_: Any, alpha: float) -> None:
            self.second = alpha
            self._draw(*self.place)

        return UpdateFromAlphaFunc(self.pair, grow)

    def _tip(self, target: tuple[float, float, float], seconds: float, *things: Any) -> None:
        """The pair of arrows turns to a new place, with the cloud and all that hangs on it."""
        start = self.place
        everything = (
            self.dots,
            self.feet,
            self.misses,
            self.grid,
            self.pair,
            self.level,
            self.number,
        )
        group = VGroup(*(things or everything))

        def move(_: Any, alpha: float) -> None:
            k = smooth(alpha)
            self._draw(*(a + (b - a) * k for a, b in zip(start, target, strict=True)))

        self.go(UpdateFromAlphaFunc(group, move, rate_func=linear), most=seconds)
        self.place = target

    def _cut(self) -> None:
        self.reach("eckart", None, 0.2)
        self._tip((0.0, 0.0, 0.2), 1.6)
        self.close(FadeOut(self.space), most=0.6)
