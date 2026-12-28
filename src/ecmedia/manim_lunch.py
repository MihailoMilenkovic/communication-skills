"""Section 2, first half: names in bits for Monday's lunches, and the entropy.

The chances become the widths of columns, each column gets a name that is as high as the
dish is surprising, and the average height of the columns is the entropy: 1.75 bits.
"""

from math import log2
from typing import Any

import numpy as np
from manim import (
    DL,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    UR,
    WHITE,
    Axes,
    Circumscribe,
    Create,
    DecimalNumber,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    LaggedStart,
    MathTex,
    Rectangle,
    ReplacementTransform,
    Transform,
    TransformFromCopy,
    TransformMatchingTex,
    ValueTracker,
    VGroup,
    Write,
    always_redraw,
)

from ecmedia.film_lunch import DISHES, MONDAY, MONDAY_NAMES, WEEK, Menu, average, entropy, surprises
from ecmedia.manim_kit import CALM, SENDER, FilmScene, bits, on_line, words
from ecmedia.manim_menu import (
    ASIDE,
    FORMULA_Y,
    FULL,
    all_of,
    day_page,
    fraction,
    ground,
    level,
    mark,
    named,
    paint,
    people,
    reshape,
    scale,
    slabs,
    tops,
    under,
)

# Two other lists of names that can be cut apart; on Monday each of them costs 2 bits.
OTHERS = (("00", "01", "10", "11"), ("10", "0", "110", "111"))
# The chance bars of the first picture: their width, pitch and height of a chance of 1.
BAR, PITCH, TALL = 1.0, 2.25, 5.2


def entropy_formula(value: str) -> Any:
    formula = MathTex("H", "=", r"\sum", "p", r"\log_2", r"\frac{1}{p}", "=", value, font_size=60)
    formula[3].set_color(SENDER)
    formula[5][-1].set_color(SENDER)
    return formula.move_to([0, FORMULA_Y, 0])


def bill_formula(menu: Menu, lengths: tuple[int, ...]) -> Any:
    """The chance of each dish times the length of its name, and the sum."""
    parts: list[str] = []
    for p, length in zip(menu, lengths, strict=True):
        parts += [rf"\tfrac{{1}}{{{round(1 / p)}}}", rf"\cdot {length}", "+"]
    total = f"{average(menu, lengths):g}"
    formula = MathTex(*parts[:-1], "=", total, font_size=60)
    for i in range(0, 12, 3):
        formula[i].set_color(SENDER)
    return formula.move_to([0, FORMULA_Y, 0])


class Lunch(FilmScene):
    begins = ("mondays",)
    ends = ("fridays",)

    def construct(self) -> None:
        self.people, self.line = people(), ground()
        self.add(self.people, self.line)
        self._chances()
        self._pay_by_the_bit()
        self._names()
        self._week()
        self._costs()
        self._curve()
        self._average()
        self._entropy()
        self.finish()

    def _chances(self) -> None:
        self.page = day_page("MONDAY")
        self.reach("mondays", "Mondays", 0.25)
        self.go(FadeIn(self.page, shift=0.5 * DOWN), self.people.animate.set_opacity(ASIDE),
                most=0.8)  # fmt: skip
        self.bars, self.shares, self.dishes = VGroup(), VGroup(), VGroup()
        base = FULL.base
        for i, (p, dish) in enumerate(zip(MONDAY, DISHES, strict=True)):
            x = PITCH * (i - 1.5)
            bar = Rectangle(width=BAR, height=TALL * p, stroke_color=WHITE, stroke_width=2,
                            fill_color=CALM, fill_opacity=0.92)  # fmt: skip
            self.bars.add(bar.move_to([x, base + TALL * p / 2, 0]))
            share = fraction(p, 38).next_to([x, base, 0], DOWN, buff=0.14)
            self.shares.add(share)
            self.dishes.add(words(dish.value, 40).move_to([x, 0, 0]))
        on_line(self.dishes, self.shares.get_bottom()[1] - 0.44, 40)
        cues = (("mondays", "pizza"), ("others", "soup"), ("others", "salad"), ("others", "fish"))
        for i, cue in enumerate(cues):
            self.reach(*cue, 0.35)
            self.go(GrowFromEdge(self.bars[i], DOWN), Write(self.shares[i]),
                    FadeIn(self.dishes[i], shift=0.15 * UP), most=0.95)  # fmt: skip

    def _pay_by_the_bit(self) -> None:
        """The word as plain text is forty squares."""
        self.reach("by-the-bit", "text", 0.3)
        word = words("pizza", 50, SENDER).next_to(self.people[0], RIGHT, buff=0.35)
        self.go(self.people[0].animate.set_opacity(1), Write(word), most=0.9)
        plain = "".join(f"{byte:08b}" for byte in b"pizza")
        row = bits(plain, SENDER, len(plain), 0.17, 0.055).move_to([0.55, 2.3, 0])
        self.reach("by-the-bit", "pay", 0.4)
        letters = word[0]
        self.go(LaggedStart(*(ReplacementTransform(letters[k], VGroup(*row[8 * k : 8 * k + 8]))
                              for k in range(5)), lag_ratio=0.12), most=1.3)  # fmt: skip
        count = words("40 bits", 50, SENDER).next_to(row, DOWN, buff=0.25)
        self.go(Write(count), most=0.7)
        self.reach("short-name", "So", 0.1)
        self.go(FadeOut(row, count, shift=0.3 * UP), self.people[0].animate.set_opacity(ASIDE),
                most=0.6)  # fmt: skip

    def _names(self) -> None:
        """What was the height of a bar becomes its width. The common dish is broad and low."""
        self.chances, dishes = under(MONDAY)
        low = slabs(MONDAY, [0.16] * 4, CALM)
        self.reach("short-name", "common", 0.3)
        self.go(
            *(ReplacementTransform(a, b) for a, b in zip(self.bars, low, strict=True)),
            Transform(self.shares, self.chances), Transform(self.dishes, dishes),
            most=1.5,
        )  # fmt: skip
        self.scale = scale()
        self.go(Create(self.scale), most=0.7, by=("name-pizza", "Pizza"))
        self.columns, self.tops = named(MONDAY, MONDAY_NAMES), tops(MONDAY, MONDAY_NAMES)
        for i, cue in enumerate((("name-pizza", "zero"), ("name-soup", "one"),
                                 ("name-rest", "one"), ("name-rest", "is"))):  # fmt: skip
            self.reach(*cue, 0.35)
            column = self.columns[i]
            self.go(ReplacementTransform(low[i], column.boxes), Write(column.digits),
                    Write(self.tops[i]), most=0.85)  # fmt: skip

    def _week(self) -> None:
        """Five lunches in a row of bits, which come apart again without a comma."""
        order = [DISHES.index(dish) for dish in WEEK]
        self.reach("no-commas", "write", 0.5)
        self.go(FadeOut(self.page, shift=0.4 * UP), most=0.4)
        line = VGroup(*(MathTex(MONDAY_NAMES[i], font_size=66, color=SENDER) for i in order))
        line.arrange(RIGHT, buff=0.05).move_to([0, 2.95, 0])
        copies = [TransformFromCopy(self.tops[i], g) for i, g in zip(order, line, strict=True)]
        self.go(LaggedStart(*copies, lag_ratio=0.35), most=1.7)
        cut = line.copy().arrange(RIGHT, buff=0.75).move_to([0, 2.95, 0]).set_color(WHITE)
        meant = VGroup(
            *(words(DISHES[i].value, 34).move_to(g) for i, g in zip(order, cut, strict=True))
        )
        on_line(meant, cut.get_bottom()[1] - 0.45, 34)
        self.go(Transform(line, cut), LaggedStart(*(FadeIn(m, shift=0.15 * DOWN) for m in meant),
                lag_ratio=0.25), most=1.4)  # fmt: skip
        self.reach("costs", None, 0.5)
        self.go(FadeOut(line, meant, self.tops), FadeIn(self.page, shift=0.4 * DOWN), most=0.5)

    def _costs(self) -> None:
        marks = [
            words(text, 54, SENDER).next_to(self.columns[i].boxes, UP, buff=0.2)
            for i, text in enumerate(("1 bit", "2 bits"))
        ]
        self.reach("costs", "half", 0.2)
        self.go(paint(self.columns[0], SENDER), Write(marks[0]), most=0.8)
        self.reach("costs", "quarter", 0.2)
        self.go(paint(self.columns[1], SENDER), paint(self.columns[0], CALM), Write(marks[1]),
                FadeOut(marks[0]), most=0.8)  # fmt: skip
        self.cost = marks[1]

    def _curve(self) -> None:
        """All columns at the left edge: their corners lie on one curve."""
        axis = Axes([0, 1, 1], [0, 4, 1], x_length=FULL.wide, y_length=4 * FULL.bit, tips=False)
        axis.shift(np.array([FULL.left, FULL.base, 0]) - axis.c2p(0, 0))
        nested = VGroup()
        for p, high in zip(MONDAY, surprises(MONDAY), strict=True):
            step = Rectangle(width=FULL.wide * p, height=FULL.bit * high, stroke_color=WHITE,
                             stroke_width=2, fill_color=CALM, fill_opacity=0.35)  # fmt: skip
            nested.add(step.align_to(axis.c2p(0, 0), DL))
        places = VGroup(*(fraction(p, 38).next_to(axis.c2p(p, 0), DOWN, buff=0.14) for p in MONDAY))
        names = VGroup(*(words(d.value, 30).move_to([p.get_x(), FULL.base - 1.3, 0])
                         for d, p in zip(DISHES, places, strict=True)))  # fmt: skip
        on_line(names, places.get_bottom()[1] - 0.4, 30)
        names[3].set_opacity(0)
        end = MathTex("1", font_size=42).next_to(axis.c2p(1, 0), DOWN, buff=0.2)
        chance = MathTex("p", font_size=56, color=SENDER).next_to(axis.c2p(1, 0), RIGHT, buff=0.25)
        tall = scale(high=4)
        self.reach("halve", "Halve", 0.5)
        self.go(
            *(ReplacementTransform(c.boxes, s) for c, s in zip(self.columns, nested, strict=True)),
            *(FadeOut(c.digits) for c in self.columns), Transform(self.shares, places),
            Transform(self.dishes, names), Transform(self.scale, tall), FadeOut(self.cost),
            Write(end), Write(chance), most=1.1,
        )  # fmt: skip
        p = ValueTracker(0.5)
        hero = always_redraw(lambda: self._area(axis, p.get_value()))
        spot = always_redraw(lambda: self._reading(axis, p.get_value()))
        self.go(FadeIn(hero, spot), most=0.35)
        self.go(p.animate.set_value(1 / 4), most=0.9)
        self.go(p.animate.set_value(1 / 8), most=0.9, by=("log", "So"))
        self.reach("log", "something", 0.2)
        curve = axis.plot(lambda x: np.log2(1 / x), x_range=[1 / 16, 1, 0.005], color=WHITE)
        self.go(Create(curve), p.animate.set_value(1 / 14), most=1.6)
        law = MathTex(r"\log_2", r"\frac{1}{p}", font_size=96).move_to([2.7, 1.15, 0])
        law[1][-1].set_color(SENDER)
        self.go(Write(law), p.animate.set_value(0.4), most=2.2, by=("nearly-free", "If"))
        self.reach("nearly-free", "nearly", 0.2)
        self.go(p.animate.set_value(0.9), most=2.2)
        self.reach("average", "On", 0.55)
        self.drop(hero, spot)
        self.columns = named(MONDAY, MONDAY_NAMES)
        chances, dishes = under(MONDAY)
        self.go(
            *reshape(nested, self.columns), Transform(self.shares, chances),
            Transform(self.dishes, dishes), Transform(self.scale, scale()),
            FadeOut(curve, law, end, chance), most=0.95,
        )  # fmt: skip

    def _area(self, axis: Any, p: float) -> Any:
        area = Rectangle(width=FULL.wide * p, height=FULL.bit * log2(1 / p), stroke_color=SENDER,
                         stroke_width=3, fill_color=SENDER, fill_opacity=0.65)  # fmt: skip
        return area.align_to(axis.c2p(0, 0), DL)

    def _reading(self, axis: Any, p: float) -> Any:
        dot = Dot(axis.c2p(p, log2(1 / p)), radius=0.1, color=SENDER)
        number = DecimalNumber(log2(1 / p), num_decimal_places=2, font_size=48, color=SENDER)
        text = VGroup(number, words("bits", 48, SENDER)).arrange(RIGHT, buff=0.15)
        return VGroup(dot, text.next_to(dot, UR, buff=0.1))

    def _average(self) -> None:
        """Each area flies up as a term, and the columns run together to one height."""
        bill = bill_formula(MONDAY, (1, 2, 3, 3))
        self.bill = bill
        cues = ("one", "two", "three", "rest")
        for i, cue in enumerate(cues):
            self.reach("average", cue, 0.3)
            before = [Write(bill[3 * i - 1])] if i else []
            self.go(paint(self.columns[i], SENDER), TransformFromCopy(self.shares[i], bill[3 * i]),
                    Write(bill[3 * i + 1]), *before, most=0.85)  # fmt: skip
        self.reach("one-seventy-five", "One", 0.3)
        self.flat = level(MONDAY, entropy(MONDAY))
        self.mean = mark(entropy(MONDAY), "1.75")
        self.go(Write(bill[11:]), *reshape(self.columns, self.flat), Create(self.mean[0]),
                Write(self.mean[1]), most=1.4)  # fmt: skip

    def _entropy(self) -> None:
        formula = entropy_formula("1.75")
        self.reach("entropy", "entropy", 0.3)
        self.go(TransformMatchingTex(self.bill, formula), most=1.4)
        name = words("Claude Shannon, 1948", 42)
        name.move_to([0, FULL.base + 2.5 * FULL.bit, 0]).align_to([FULL.left + 0.25, 0, 0], LEFT)
        self.reach("entropy", "Claude", 0.2)
        self.go(Write(name), most=1.1)
        now: Any = self.flat
        other = mark(2, "2", SENDER, lift=0.28)
        for cue, names in zip(("no", "without"), OTHERS, strict=True):
            self.reach("entropy", cue, 0.1)
            new = named(MONDAY, names, SENDER)
            grow = [Create(other[0]), Write(other[1])] if cue == "no" else []
            self.go(*reshape(now, new), *grow, most=1.05)
            now = new
        self.reach("entropy", "better", 0.1)
        self.columns = named(MONDAY, MONDAY_NAMES, SENDER)
        self.go(*reshape(now, self.columns), FadeOut(other), most=1.0)
        self.go(Circumscribe(formula, color=SENDER), most=0.8)
        self.reach("fridays", "On", 0.95)
        self.close(FadeOut(formula, name, self.mean, all_of(self.columns)), most=0.5)
