"""Section 4: what the margin costs, on the one message of the list.

A twin would have stopped after two coin tosses, and the safe rule needs four. The two extra
ones are the price of a listener who is not a twin, and each doubling of alpha adds two more.
"""

from math import log2
from typing import Any

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Brace,
    FadeIn,
    FadeOut,
    LaggedStart,
    MathTex,
    RoundedRectangle,
    TransformFromCopy,
    VGroup,
    Write,
)

from ecmedia.film_rule import ALPHA, MEANINGS, MINE
from ecmedia.manim_alpha import EARLY, SAFE
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    FilmScene,
    person,
    pulse,
    words,
)

TILE = 1.25
ALPHAS = (1, 2, 4, 8)


def blank(color: str, side: float) -> Any:
    return RoundedRectangle(width=side, height=side, corner_radius=0.12 * side, stroke_width=0,
                            fill_color=color, fill_opacity=1)  # fmt: skip


def tile(text: str, color: str) -> Any:
    return VGroup(blank(color, TILE), MathTex(text, font_size=100, color=BLACK))


def price_of(alpha: float) -> int:
    """The extra bits of the safe rule on average, rounded: two for each doubling of alpha."""
    return round(2 * log2(alpha))


class Price(FilmScene):
    begins = ("what-cost",)
    ends = ("tried-it",)

    def construct(self) -> None:
        if price_of(ALPHA) != SAFE - EARLY:
            raise ValueError("the example does not show the price of its alpha")
        self._message()
        self._two_and_four()
        self._doubles()
        self._press()
        self.finish()

    def _message(self) -> None:
        """The same message to two listeners: a second sender, and somebody else."""
        self.said = words(MEANINGS[MINE].words, 76, SENDER).move_to([0, 3.2, 0])
        self.go(Write(self.said), most=1.1)
        self.who, self.names = VGroup(), VGroup()
        for y, color, name in ((0.95, SENDER, "a twin"), (-2.0, LISTENER, "you")):
            self.who.add(person(color, 0.75).move_to([-5.3, y, 0]))
            self.names.add(words(name, 56, color).move_to([-3.4, y, 0]))
        self.reach("what-cost", "not", 0.3)
        self.go(LaggedStart(*(FadeIn(p, shift=0.3 * RIGHT) for p in self.who), lag_ratio=0.4),
                LaggedStart(*(Write(n) for n in self.names), lag_ratio=0.4), most=1.3)  # fmt: skip

    def _tiles(self, count: int, y: float) -> Any:
        row = VGroup(*(tile(t, SENDER) for t in MEANINGS[MINE].tosses[:count]))
        row.arrange(RIGHT, buff=0.2).move_to([0, y, 0])
        return row.align_to([-1.6, 0, 0], LEFT)

    def _two_and_four(self) -> None:
        few, many = self._tiles(EARLY, 0.95), self._tiles(SAFE, -2.0)
        self.reach("twin-two", "two", 0.3)
        self.go(LaggedStart(*(TransformFromCopy(self.said, t) for t in few), lag_ratio=0.4),
                most=1.4)  # fmt: skip
        self.reach("you-four", None, 0.1)
        self.go(LaggedStart(*(TransformFromCopy(self.said, t) for t in many), lag_ratio=0.3),
                most=1.7)  # fmt: skip
        self.reach("price", None, 0.2)
        extra = many[EARLY:]
        self.go(*(t[0].animate.set_fill(LOSS) for t in extra), most=0.6)
        brace = Brace(extra, UP, buff=0.1)
        more = words("the price", 60, LOSS).next_to(brace, UP, buff=0.1)
        self.go(FadeIn(brace), Write(more), most=0.8)
        self.reach("price", "twins", 0.3)
        self.go(pulse(extra, 1.1), most=0.8)
        self.gone = VGroup(self.said, self.who, self.names, few, many[:EARLY], brace, more)
        self.extra = extra

    def _doubles(self) -> None:
        """A step of two tiles for each doubling."""
        base, side = -1.7, 0.78
        columns, labels = VGroup(), VGroup()
        for i, alpha in enumerate(ALPHAS):
            x = -4.8 + 3.2 * i
            column = VGroup()
            for k in range(price_of(alpha)):
                block = blank(LOSS, side)
                column.add(block.move_to([x, base + (side + 0.1) * (k + 0.5), 0]))
            columns.add(column)
            labels.add(MathTex(rf"\alpha = {alpha}", font_size=84).move_to([x, base - 0.65, 0]))
        self.reach("doubles", None, 0.3)
        self.go(FadeOut(self.gone),
                *(t.animate.become(b) for t, b in zip(self.extra, columns[1], strict=True)),
                Write(labels[1]), most=1.0)  # fmt: skip
        self.go(Write(labels[0]), most=0.5)
        self.reach("doubles", "every", 0.2)
        before: Any = self.extra
        for i in (2, 3):
            step = columns[i]
            kept, new = step[: len(before)], step[len(before) :]
            self.go(TransformFromCopy(before, kept), Write(labels[i]), most=0.8)
            self.go(LaggedStart(*(FadeIn(b, shift=0.5 * DOWN) for b in new), lag_ratio=0.4),
                    most=0.7)  # fmt: skip
            before = VGroup(*step)
        # The numbers belong to the average message, so the formula has no case of its own.
        law = MathTex(r"2 \log_2 \alpha", font_size=110, color=LOSS).move_to([-3.2, 1.6, 0])
        self.go(Write(law), most=0.8)
        self.steps, self.labels, self.law = VGroup(self.extra, *columns[2:]), labels, law

    def _press(self) -> None:
        """A weight comes down on the tallest step, and the step does not give way."""
        name = words("Mark Braverman and Brendan Juba, 2019", 52, QUIET).move_to([0, -3.45, 0])
        self.reach("braverman", "Braverman", 0.2)
        self.go(Write(name), most=1.0)
        self.reach("braverman", "can't", 0.6)
        tall = self.steps[-1]
        weight = RoundedRectangle(width=1.7, height=0.3, corner_radius=0.08, stroke_width=0,
                                  fill_color=WHITE, fill_opacity=1)  # fmt: skip
        weight.move_to([tall.get_x(), 3.85, 0])
        self.go(FadeIn(weight), most=0.3)
        rest = float(tall.get_top()[1]) + 0.17
        self.go(weight.animate.set_y(rest), most=0.5)
        for _ in range(2):
            self.go(weight.animate(rate_func=_push).shift(0.14 * DOWN),
                    tall.animate(rate_func=_push).stretch(0.97, 1, about_edge=DOWN),
                    most=0.8)  # fmt: skip
        self.close(FadeOut(self.steps, self.labels, self.law, name, weight), most=0.6)


def _push(t: float) -> float:
    """Down, and all the way back."""
    return 4 * t * (1 - t)
