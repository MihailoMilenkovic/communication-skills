"""Section 4, middle part: a list of coin tosses, and why the margin is alpha squared.

`film_rule` holds the list and works out what happens. Here the beginning "00" fits four
meanings, and the listener takes "Buy some milk"; with "0011" only the right one is left.
"""

from math import pi, sin
from typing import Any

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    SurroundingRectangle,
    TransformFromCopy,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
    linear,
)

from ecmedia.film_rule import ALPHA, MEANINGS, MINE, bits_needed, heard, left_after
from ecmedia.manim_coins import coin
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    FilmScene,
    on_line,
    pulse,
    words,
)

EARLY, SAFE = bits_needed(MEANINGS, MINE, 1), bits_needed(MEANINGS, MINE, ALPHA**2)
TOP, ROW = 3.35, 0.79
WORDS_X, TOSS_X, TOSS_STEP = -3.95, 0.7, 0.42
LEFT_BARS, RIGHT_BARS, WEIGHT = -4.2, 4.2, 10.5


def slab(width: float, height: float, color: str, opacity: float = 1) -> Any:
    return Rectangle(width=width, height=max(0.01, height), stroke_width=0, fill_color=color,
                     fill_opacity=opacity)  # fmt: skip


def stand(bar: Any, x: float, base: float) -> Any:
    return bar.move_to([x, base, 0], aligned_edge=DOWN)


class Alpha(FilmScene):
    begins = ("juba",)
    ends = ("how-long",)

    def construct(self) -> None:
        self._factor()
        self._list()
        self._send()
        self.finish()

    def _factor(self) -> None:
        """How likely I find a meaning, and how far your chance for it can be from mine."""
        base, height = -2.9, 2.6
        name = words("Juba, Kalai, Khanna and Sudan, 2011", 50).move_to([0, 3.5, 0])
        floor = Line([-3.6, base, 0], [3.6, base, 0], stroke_width=4)
        mine = stand(slab(1.7, height, SENDER), -1.7, base)
        p = MathTex("p", font_size=80, color=SENDER).next_to(mine, UP, buff=0.18)
        self.go(Create(floor), GrowFromEdge(mine, DOWN), Write(p), most=1.0)
        self.reach("juba", "Brendan", 0.2)
        self.go(Write(name), most=1.2)
        yours = stand(slab(1.7, height, LISTENER), 1.7, base)
        what = MathTex("?", font_size=90, color=LISTENER).move_to([1.7, 3.0 - 0.4, 0])
        self.reach("dont-know", None, 0.1)
        self.go(GrowFromEdge(yours, DOWN), Write(what), most=0.7)

        def swing(low: float, high: float) -> Any:
            """The bar goes down to one height, up to another one, and back."""

            def move(bar: Any, alpha: float) -> None:
                way = sin(2 * pi * alpha)
                size = height + (low - height) * way if way > 0 else height + (height - high) * way
                stand(bar.stretch_to_fit_height(size), 1.7, base)

            return UpdateFromAlphaFunc(yours, move, rate_func=linear)

        # Before anybody says how far it can be, the bar could be anywhere.
        self.go(swing(0.2, 4.6), most=2.2)
        lines, letters, numbers = VGroup(), VGroup(), VGroup()
        for factor, letter, number in (
            (ALPHA, r"\alpha p", "2p"),
            (1 / ALPHA, r"p / \alpha", "p / 2"),
        ):
            y = base + height * factor
            lines.add(DashedLine([-3.2, y, 0], [3.4, y, 0], stroke_width=5))
            letters.add(MathTex(letter, font_size=76).move_to([4.3, y, 0]))
            numbers.add(MathTex(number, font_size=76).move_to([4.3, y, 0]))
        self.reach("some-factor", "further", 0.3)
        self.go(Create(lines), FadeOut(what), most=0.9)
        self.go(swing(height / ALPHA, height * ALPHA), most=2.4, by=("alpha", "it"))
        greek = MathTex(r"\alpha", font_size=170).move_to([-5.4, 0, 0])
        self.reach("alpha", "alpha", 0.3)
        self.go(Write(greek), TransformFromCopy(greek, letters), most=1.0)
        self.reach("if-alpha-two", None, 0.1)
        two = MathTex(r"\alpha = 2", font_size=92).move_to([-5.3, 0, 0])
        self.go(ReplacementTransform(greek, two), ReplacementTransform(letters, numbers), most=0.9)
        self.reach("if-alpha-two", "half", 0.5)
        half = stand(slab(1.7, height / ALPHA, LISTENER), 1.7, base)
        self.go(yours.animate.become(half), most=0.9)
        self.reach("if-alpha-two", "twice", 0.9)
        double = stand(slab(1.7, height * ALPHA, LISTENER), 1.7, base)
        self.go(yours.animate.become(double), most=0.9)
        self.reach("share-language", None, 0.4)
        self.go(FadeOut(name, floor, mine, yours, p, lines, numbers, two), most=0.5)

    def _list(self) -> None:
        self.rows = VGroup()
        for i, meaning in enumerate(MEANINGS):
            y = TOP - ROW * i
            line = words(meaning.words, 50).align_to([WORDS_X, 0, 0], LEFT)
            on_line([line], y - 0.16, 54)
            tosses = VGroup(*(MathTex(t, font_size=62).move_to([TOSS_X + TOSS_STEP * j, y, 0])
                              for j, t in enumerate(meaning.tosses)))  # fmt: skip
            his = slab(WEIGHT * meaning.sender, 0.46, SENDER)
            his.move_to([LEFT_BARS, y, 0], aligned_edge=RIGHT)
            hers = slab(WEIGHT * meaning.listener, 0.46, LISTENER)
            hers.move_to([RIGHT_BARS, y, 0], aligned_edge=LEFT)
            self.rows.add(VGroup(line, tosses, his, hers))
        self.go(LaggedStart(*(Write(row[0]) for row in self.rows), lag_ratio=0.12), most=2.2)
        # The coin falls again and again, and each time every string gets one digit longer.
        self.reach("coin-strings", "given", 0.3)
        piece = coin("1").scale(0.9).move_to([5.4, 0.3, 0])
        self.go(FadeIn(piece), most=0.4)
        faces = {v: coin(v).scale(0.9).move_to(piece) for v in "01"}
        columns = range(len(MEANINGS[0].tosses))
        for j in columns:
            now = faces[MEANINGS[MINE].tosses[j]]

            def turn(thing: Any, alpha: float, face: Any = now) -> None:
                thing.become(face.copy().stretch(max(0.05, abs(1 - 2 * alpha)), 1))

            self.go(UpdateFromAlphaFunc(piece, turn, rate_func=linear),
                    FadeIn(VGroup(*(row[1][j] for row in self.rows)), shift=0.15 * LEFT),
                    most=0.36)  # fmt: skip
        self.go(FadeOut(piece), most=0.3)

    def _send(self) -> None:
        mine = self.rows[MINE]
        box = SurroundingRectangle(mine[0], mine[1], color=SENDER, buff=0.1, corner_radius=0.1,
                                   stroke_width=5)  # fmt: skip
        self.reach("send-beginning", None, 0.4)
        self.go(Create(box), *(GrowFromEdge(row[2], RIGHT) for row in self.rows),
                *(GrowFromEdge(row[3], LEFT) for row in self.rows), most=0.9)  # fmt: skip
        self.sent = VGroup()
        self.alive = list(range(len(MEANINGS)))
        self.reach("send-beginning", "beginning", 0.1)
        for _ in range(EARLY):
            self._toss(0.8)
        self.reach("ambiguous", "plenty", 0.2)
        self.go(LaggedStart(*(pulse(self.rows[i][0], 1.15) for i in self.alive), lag_ratio=0.4),
                most=2.2)  # fmt: skip
        self.reach("ambiguous", "take", 0.3)
        guess = self._guess(heard(MEANINGS, MINE, EARLY), LOSS)
        self.go(Create(guess), most=0.8)
        self.reach("throws-out", None, 0.2)
        self.go(FadeOut(guess), most=0.3)
        self._toss(1.2)
        self._toss(1.2)
        right = self._guess(heard(MEANINGS, MINE, SAFE), LISTENER)
        self.go(Create(right), most=0.7)
        self.close(FadeOut(self.rows, box, self.sent, right), most=0.6)

    def _guess(self, i: int, color: str) -> Any:
        bar = self.rows[i][3]
        wide = Line(bar.get_left(), [6.9, bar.get_y(), 0])
        return SurroundingRectangle(wide, bar, color=color, buff=0.09, corner_radius=0.08,
                                    stroke_width=6)  # fmt: skip

    def _toss(self, seconds: float) -> None:
        """One more toss crosses, and the meanings that begin in another way go out."""
        k = len(self.sent)
        digit = self.rows[MINE][1][k]
        copy = digit.copy().set_color(SENDER)
        big = MathTex(MEANINGS[MINE].tosses[k], font_size=96, color=SENDER)
        big.move_to([0.75 * (k - 1.5), -3.35, 0])
        left = left_after(MEANINGS, MINE, k + 1)
        gone = [i for i in self.alive if i not in left]
        self.go(ReplacementTransform(copy, big),
                *(self.rows[i][1][k].animate.set_color(SENDER) for i in left),
                most=0.5 * seconds)  # fmt: skip
        self.go(*(self.rows[i].animate.set_opacity(0.13) for i in gone), most=0.5 * seconds)
        self.alive = left
        self.sent.add(big)


MIDDLE_X = 3.9


class Margin(FilmScene):
    """How long to go on: my meaning and its best rival, for me and for you."""

    begins = ("how-long",)
    ends = ("what-cost",)

    def construct(self) -> None:
        self.base, self.unit = -2.35, 24.0
        # The first pair stands in the middle until the second one comes.
        self.aside = MIDDLE_X
        self._for_a_twin()
        self._on_your_side()
        self._further()
        self.finish()

    def _bar(self, x: float, value: float, color: str) -> Any:
        return stand(slab(1.45, self.unit * value, color), x + self.aside * (x < 0), self.base)

    def _to(self, bar: Any, x: float, value: float, color: str) -> Any:
        return bar.animate.become(self._bar(x, value, color))

    def _for_a_twin(self) -> None:
        self.mine = 0.12
        self.floor = Line([-6.3, self.base, 0], [-1.5, self.base, 0], stroke_width=4)
        self.his = self._bar(-5.2, self.mine, SENDER)
        self.rival = self._bar(-3.0, 0.185, QUIET)
        self.names = VGroup(words(MEANINGS[MINE].words, 41, SENDER), words("best rival", 41))
        self.names[0].align_to([-3.6, 0, 0], RIGHT)
        self.names[1].align_to([-3.3, 0, 0], LEFT)
        on_line(self.names, self.base - 0.55, 44)
        VGroup(self.floor, self.names).shift(MIDDLE_X * RIGHT)
        self.go(Create(self.floor), GrowFromEdge(self.his, DOWN), GrowFromEdge(self.rival, DOWN),
                Write(self.names), most=1.4)  # fmt: skip
        self.reach("for-a-twin", "stop", 0.2)
        y = self.base + self.unit * self.mine
        self.level = DashedLine([-6.3, y, 0], [-1.5, y, 0], stroke_width=5)
        self.p = MathTex("p", font_size=76, color=SENDER).move_to([-1.1, y, 0])
        VGroup(self.level, self.p).shift(MIDDLE_X * RIGHT)
        self.go(Create(self.level), Write(self.p), most=0.7)
        self.reach("for-a-twin", "likeliest", 0.6)
        self.go(self._to(self.rival, -3.0, 0.10, QUIET), most=1.0)

    def _on_your_side(self) -> None:
        """At you, mine can be down by alpha and the rival up by alpha."""
        self.floor2 = Line([1.5, self.base, 0], [6.3, self.base, 0], stroke_width=4)
        self.hers = self._bar(2.7, self.mine, LISTENER)
        self.other = self._bar(5.0, 0.10, QUIET)
        self.reach("on-your-side", None, 0.9)
        self.aside = 0.0
        left = VGroup(self.floor, self.his, self.rival, self.names, self.level, self.p)
        self.heads = VGroup(words("for me", 56, SENDER).move_to([-4.1, 3.2, 0]),
                            words("for you", 56, LISTENER).move_to([3.85, 3.2, 0]))  # fmt: skip
        self.go(left.animate.shift(MIDDLE_X * LEFT), Write(self.heads[0]), most=0.9)
        self.go(Write(self.heads[1]), Create(self.floor2), TransformFromCopy(self.his, self.hers),
                TransformFromCopy(self.rival, self.other), most=1.2)  # fmt: skip
        self.signs = VGroup()
        for sign, x in ((r"\div 2", 2.7), (r"\times 2", 5.0)):
            self.signs.add(MathTex(sign, font_size=76).move_to([x, self.base - 0.55, 0]))
        self.reach("on-your-side", "half", 0.4)
        self.go(
            self._to(self.hers, 2.7, self.mine / ALPHA, LISTENER), Write(self.signs[0]), most=1.1
        )
        self.reach("on-your-side", "twice", 0.4)
        self.go(self._to(self.other, 5.0, 0.10 * ALPHA, LOSS), Write(self.signs[1]), most=1.1)

    def _further(self) -> None:
        y = self.base + self.unit * self.mine / ALPHA**2
        low = DashedLine([-6.3, y, 0], [-1.5, y, 0], stroke_width=5)
        goal = MathTex(r"\frac{p}{\alpha^2}", font_size=72).move_to([-0.95, y, 0])
        self.reach("beats-by", None, 0.1)
        for value in (0.07, 0.045):
            color = LOSS if value * ALPHA > self.mine / ALPHA else QUIET
            self.go(self._to(self.rival, -3.0, value, QUIET),
                    self._to(self.other, 5.0, value * ALPHA, color), most=0.9)  # fmt: skip
        self.reach("beats-by", "alpha", 0.5)
        self.go(ReplacementTransform(self.level, low), ReplacementTransform(self.p, goal), most=0.8)
        self.go(self._to(self.rival, -3.0, 0.026, QUIET),
                self._to(self.other, 5.0, 0.026 * ALPHA, QUIET), most=1.0)  # fmt: skip
        self.reach("worst-case", "mine", 0.3)
        top = self.base + self.unit * self.mine / ALPHA
        over = DashedLine([1.5, top, 0], [6.3, top, 0], color=LISTENER, stroke_width=5)
        self.go(Create(over), most=0.8)
        self.reach("get-it-right", None, 0.1)
        ring = SurroundingRectangle(self.hers, color=WHITE, buff=0.1, corner_radius=0.1,
                                    stroke_width=6)  # fmt: skip
        heard_ = words(MEANINGS[MINE].words, 64, LISTENER).move_to([3.85, 1.2, 0])
        self.go(Create(ring), TransformFromCopy(self.names[0], heard_), most=1.3)
        self.close(FadeOut(self.floor, self.floor2, self.his, self.hers, self.rival, self.other,
                           self.names, low, goal, over, ring, heard_, self.signs, self.heads),
                   most=0.7)  # fmt: skip
