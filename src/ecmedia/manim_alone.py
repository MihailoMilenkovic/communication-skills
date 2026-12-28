"""Section 3, first part: only one of the two is wrong, and nobody can tell.

He knows that it is Monday and she thinks that it is Friday. Each string that he sends is
on her list too, so every lunch comes out as another lunch. The lists have no holes: their
names fill the line from 0 to 1, and in a code without waste every string means something.
"""

import random
from typing import Any

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Create,
    DashedVMobject,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    SurroundingRectangle,
    Transform,
    TransformFromCopy,
    VGroup,
    Write,
)

from ecmedia.film_lunch import DISHES, FRIDAY_NAMES, MONDAY, MONDAY_NAMES, WEEK, read, write
from ecmedia.manim_kit import (
    CALM,
    LISTENER,
    LOSS,
    SENDER,
    FilmScene,
    calendar,
    on_line,
    talkers,
    turn_page,
    words,
)
from ecmedia.manim_line import HIGH, WIDE, frame, put, x_of
from ecmedia.manim_menu import fraction
from ecmedia.manim_picture import heads, minds
from ecmedia.manim_wrong_day import code_card

LINE_Y = 0.35
ROW_TOP, ROW = 1.05, 0.86


def two_heads() -> tuple[Any, Any, Any, float]:
    """The last picture of the section before: two heads, two models and two pages."""
    pair = heads()
    y = float(pair[0][0].get_y())
    pages = VGroup(calendar("FRIDAY", SENDER, 1.5).move_to([-0.85, y, 0]),
                   calendar("?", LISTENER, 1.5).move_to([0.85, y, 0]))  # fmt: skip
    return pair, minds(pair), pages, y


class Alone(FilmScene):
    begins = ("i-know",)
    ends = ("with-sentences",)

    def construct(self) -> None:
        self._two_days()
        self._every_lunch_wrong()
        self._both_or_one()
        self._never_a_wrong_string()
        self._full_line()
        self._without_waste()
        self.finish()

    def _two_days(self) -> None:
        self.people, minds, pages, _ = two_heads()
        self.add(self.people, minds, pages)
        self.reach("i-know", "Monday", 0.4)
        self.go(turn_page(pages[0], "MONDAY"), most=0.7)
        self.reach("you-think", "Friday", 0.4)
        self.go(turn_page(pages[1], "FRIDAY"), most=0.7)
        # Each page opens into the list of names of that day.
        self.reach("send-zero", "I", 0.45)
        self.cards = VGroup(
            code_card("MONDAY", MONDAY_NAMES, SENDER).move_to([-5.1, -1.7, 0]),
            code_card("FRIDAY", FRIDAY_NAMES, LISTENER).move_to([5.1, -1.7, 0]),
        )
        self.go(
            *(Transform(p, t) for p, t in zip(self.people, talkers(0.62, 5.1), strict=True)),
            FadeOut(minds, scale=0.4), *(ReplacementTransform(p, c) for p, c in
                                         zip(pages, self.cards, strict=True)), most=1.1,
        )  # fmt: skip

    def _light(self, side: int, row: int) -> Any:
        """The frame around a row of a card."""
        color = SENDER if side == 0 else LISTENER
        return SurroundingRectangle(self.cards[side][2][row], color=color, corner_radius=0.08,
                                    buff=0.1)  # fmt: skip

    def _send(self, k: int, seconds: tuple[float, float, float]) -> None:
        """One lunch: the dish that he had, its string, and what the string is on her list."""
        dish = DISHES.index(WEEK[k])
        name = MONDAY_NAMES[dish]
        heard = DISHES.index(read(name, FRIDAY_NAMES)[0])
        y = ROW_TOP - ROW * k
        his = words(DISHES[dish].value, 52, SENDER).move_to([-1.75, y, 0])
        code = MathTex(name, font_size=62).move_to([0, y + 0.1, 0])
        hers = words(DISHES[heard].value, 52, LISTENER).move_to([1.75, y, 0])
        on_line([his, hers], y - 0.12, 52)
        lights = (self._light(0, dish), self._light(1, heard))
        self.go(Write(his), Create(lights[0]), most=seconds[0])
        self.go(TransformFromCopy(self.cards[0][2][dish][1], code), most=seconds[1])
        self.go(Create(lights[1]), TransformFromCopy(self.cards[1][2][heard][0], hers),
                most=seconds[2])  # fmt: skip
        self.rows.add(VGroup(his, code, hers))
        self.go(*(FadeOut(light) for light in lights), most=0.25)

    def _every_lunch_wrong(self) -> None:
        self.rows = VGroup()
        self.reach("send-zero", "pizza", 0.3)
        self._send(0, (0.9, 1.0, 1.2))
        self.reach("have-soup", "soup", 0.3)
        self._send(1, (0.7, 0.8, 0.9))
        self.reach("whole-week", "A", 0.2)
        for k in range(2, len(WEEK)):
            self._send(k, (0.4, 0.4, 0.4))

    def _both_or_one(self) -> None:
        """The two mistakes side by side: a shared one costs bits, and this one costs the lunch."""
        self.reach("both-wrong", "both", 0.4)
        shared = VGroup(
            words("pizza", 60, SENDER), MathTex("111", font_size=72), words("pizza", 60)
        )
        for part, x in zip(shared, (-1.9, 0, 1.9), strict=True):
            part.move_to([x, 0.55, 0])
        on_line([shared[0], shared[2]], 0.42, 60)
        monday = self.cards[0]
        both = code_card("FRIDAY", FRIDAY_NAMES).move_to(monday)
        self.go(FadeOut(self.rows, shift=0.3 * DOWN), ReplacementTransform(monday, both),
                most=0.9)  # fmt: skip
        self.go(LaggedStart(*(Write(part) for part in shared), lag_ratio=0.4), most=1.3)
        self.reach("both-wrong", "seven", 0.3)
        price = MathTex("+0.875", r"\text{ bits}", font_size=68, color=LOSS).move_to([0, -0.7, 0])
        self.go(Write(price), most=1.0)
        self.reach("only-you", "Now", 0.2)
        monday = code_card("MONDAY", MONDAY_NAMES, SENDER).move_to(both)
        self.go(FadeOut(shared, price), ReplacementTransform(both, monday), FadeIn(self.rows),
                most=0.9)  # fmt: skip
        self.cards.submobjects[0] = monday
        self.reach("only-you", "nothing", 0.3)
        strikes = VGroup()
        for row in self.rows:
            word = row[2]
            strikes.add(Line(word.get_left() + 0.08 * LEFT, word.get_right() + 0.08 * RIGHT,
                             color=LOSS, stroke_width=8))  # fmt: skip
        self.go(LaggedStart(*(Create(s) for s in strikes), lag_ratio=0.25), most=1.3)
        self.strikes = strikes

    def _never_a_wrong_string(self) -> None:
        """What she sees: strings that are all on her list."""
        self.reach("cant-tell", "can't", 0.4)
        his = VGroup(self.people[0], self.cards[0], *(row[0] for row in self.rows))
        self.go(his.animate.fade(0.88), FadeOut(self.strikes), most=0.9)
        self.reach("never-come", "never", 0.2)
        for k, dish in enumerate(WEEK):
            name = MONDAY_NAMES[DISHES.index(dish)]
            heard = DISHES.index(read(name, FRIDAY_NAMES)[0])
            light = self._light(1, heard)
            ring = SurroundingRectangle(self.rows[k][1], color=LISTENER, corner_radius=0.08,
                                        buff=0.1)  # fmt: skip
            self.go(Create(ring), Create(light), most=0.42)
            self.go(FadeOut(ring), FadeOut(light), most=0.26)

    def _full_line(self) -> None:
        self.reach("strip-again", "Draw", 0.3)
        self.line = frame(LINE_Y)
        ends = VGroup(MathTex("0", font_size=60).move_to([x_of(0), LINE_Y - 1.1, 0]),
                      MathTex("1", font_size=60).move_to([x_of(1), LINE_Y - 1.1, 0]))  # fmt: skip
        self.go(FadeOut(self.people, self.cards, self.rows), Create(self.line), Write(ends),
                most=1.2)  # fmt: skip
        self.parts = VGroup()
        left = 0.0
        cues = (("took-half", "Pizza"), ("took-half", "soup"), ("took-half", "other"),
                ("took-half", "each"))  # fmt: skip
        for k, (p, name, cue) in enumerate(zip(MONDAY, MONDAY_NAMES, cues, strict=True)):
            slab = Rectangle(width=1, height=HIGH, stroke_color=WHITE, stroke_width=3,
                             fill_color=CALM, fill_opacity=1)  # fmt: skip
            put(slab, left, left + p, LINE_Y).set_stroke(opacity=1)
            middle = x_of(left + p / 2)
            dish = words(DISHES[k].value, 46).move_to([middle, 0, 0])
            on_line([dish], LINE_Y + 0.88, 46)
            code = MathTex(name, font_size=64).move_to([middle, LINE_Y, 0])
            share = fraction(p, 44).move_to([middle, LINE_Y - 1.25, 0])
            part = VGroup(slab, code, dish, share)
            self.reach(*cue, 0.3)
            self.go(GrowFromEdge(slab, LEFT), Write(code), FadeIn(dish, shift=0.15 * DOWN),
                    Write(share), most=0.8)  # fmt: skip
            self.parts.add(part)
            left += p
        self.reach("took-half", "full", 0.3)
        self.go(self.line.animate.set_stroke(width=9), most=0.5)
        self.go(self.line.animate.set_stroke(width=4), most=0.4, by=("a-hole", "If"))
        self.ends_ = ends

    def _hole(self) -> Any:
        gap = Rectangle(width=WIDE / 8 - 0.12, height=HIGH - 0.12, color=LOSS, stroke_width=5)
        return DashedVMobject(gap.move_to([x_of(15 / 16), LINE_Y, 0]), num_dashes=26)

    def _without_waste(self) -> None:
        self.reach("a-hole", "row", 0.2)
        last = self.parts[3]
        hole = self._hole()
        self.go(last[0].animate.set_fill(opacity=0), FadeOut(last[2], last[3]),
                last[1].animate.set_color(LOSS), Create(hole), most=1.1)  # fmt: skip
        self.reach("a-hole", "used", 0.3)
        # Salad takes the free eighth, and its name loses a digit.
        salad = self.parts[2]
        wider = put(salad[0].copy(), 0.75, 1.0, LINE_Y).set_stroke(opacity=1)
        middle = x_of(7 / 8)
        shorter = MathTex("11", font_size=64).move_to([middle, LINE_Y, 0])
        before = salad.copy()
        self.go(
            FadeOut(hole, last[0], last[1]), Transform(salad[0], wider),
            Transform(salad[1], shorter), salad[2].animate.set_x(middle),
            Transform(salad[3], fraction(1 / 4, 44).move_to([middle, LINE_Y - 1.25, 0])),
            most=1.5,
        )  # fmt: skip
        self.reach("without-waste", "So", 0.5)
        full = VGroup(*(part.copy() for part in self.parts))
        full.submobjects[2] = before
        fish = VGroup(last[0].copy().set_fill(opacity=1), last[1].copy().set_color(WHITE),
                      last[2].copy().set_opacity(1), last[3].copy().set_opacity(1))  # fmt: skip
        full.submobjects[3] = fish
        self.go(ReplacementTransform(salad, before), FadeIn(fish), most=0.7)
        self._any_bits_mean_lunch()
        self.close(FadeOut(self.parts[0], self.parts[1], before, fish, self.ends_, self.stream),
                   most=0.6)  # fmt: skip

    def _any_bits_mean_lunch(self) -> None:
        """Random digits: wherever they are cut, a dish comes out."""
        chance = random.Random(17)
        lunches = [chance.choices(DISHES, MONDAY)[0] for _ in range(9)]
        digits = write(lunches, MONDAY_NAMES)
        if read(digits, MONDAY_NAMES) != lunches:
            raise ValueError("the digits do not give the lunches")
        row = VGroup(*(MathTex(MONDAY_NAMES[DISHES.index(d)], font_size=58) for d in lunches))
        row.arrange(RIGHT, buff=0.04).move_to([0, -2.55, 0])
        apart = row.copy().arrange(RIGHT, buff=0.62).move_to([0, -2.4, 0])
        names = [
            words(d.value, 36, LISTENER).move_to(c) for d, c in zip(lunches, apart, strict=True)
        ]
        on_line(names, -3.15, 36)
        self.reach("without-waste", "code", 0.2)
        self.go(LaggedStart(*(Write(c) for c in row), lag_ratio=0.2), most=1.2)
        self.reach("without-waste", "whatever", 0.4)
        self.go(Transform(row, apart), LaggedStart(*(FadeIn(n, shift=0.2 * UP) for n in names),
                lag_ratio=0.15), most=1.5)  # fmt: skip
        self.stream = VGroup(row, *names)
