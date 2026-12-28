"""Section 3: the thirteen messages, and whether the listener could notice.

Everything on the screen is the model's own output, the ugly readings and the two empty ones
included. For the chess pair the chart shows how far apart the two sides are at each word:
never more than a factor of about three, and near one for the words of the message.
"""

from typing import Any

from manim import (
    DOWN,
    LEFT,
    RIGHT,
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
    RoundedRectangle,
    Square,
    Transform,
    TransformFromCopy,
    VGroup,
    Write,
)

from ecmedia.film_minds import Message, excerpt, load_minds
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    SOURCE,
    FilmScene,
    bits,
    fit,
    lines,
    on_line,
    paragraph,
    person,
    words,
)

HOSPITAL, CHESS = 2, 12
DIFFERENT = 10
# The messages that are written out, and those with the readings that make no sense.
SHOWN, MESSES = (0, 1, 4, 7, 8), (3, 7, 6)
# Shannon's own example of 1951: the text, and which guess of a reader was right for each letter.
TEXT = "THERE IS NO REVERSE ON A MOTORCYCLE "
GUESSES = (
    1, 1, 1, 5, 1, 1, 2, 1, 1, 2, 1, 1, 15, 1, 17, 1, 1, 1, 2, 1, 3, 2, 1, 2, 2, 7, 1, 1, 1, 1, 4,
    1, 1, 1, 1, 1,
)  # fmt: skip


def different_words(message: Message) -> tuple[str, str]:
    """The first word in which the two stories differ."""
    pairs = zip(message.sender_story.split(), message.listener_story.split(), strict=True)
    return next((mine, yours) for mine, yours in pairs if mine != yours)


class Thirteen(FilmScene):
    begins = ("thirteen",)
    ends = ("three-surprised",)

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        self._list()
        self._table()
        self._hospital()
        self.finish()

    def _list(self) -> None:
        """A square for each message, and five of them in full."""
        messages = self.minds.messages
        self.squares = self._row(3.3, WHITE)
        shown = [fit(words(messages[i].sent, 54, SENDER), 13.2) for i in SHOWN]
        for i, line in enumerate(shown):
            line.align_to([-6.6, 0, 0], LEFT)
            on_line([line], 1.75 - 1.15 * i, 56)
        self.reach("thirteen", None, 0.1)
        self.go(LaggedStart(*(Create(s) for s in self.squares), lag_ratio=0.1),
                LaggedStart(*(Write(line) for line in shown), lag_ratio=0.3), most=3.0)  # fmt: skip
        self._ten(shown)
        self._three()
        self._both_ways()

    def _row(self, y: float, color: str) -> Any:
        row = VGroup(*(Square(0.62, color=color, stroke_width=4, fill_color=color, fill_opacity=0)
                       for _ in self.minds.messages))  # fmt: skip
        return row.arrange(RIGHT, buff=0.26).move_to([0, y, 0])

    def _ten(self, shown: list[Any]) -> None:
        """Two different stories to the same message."""
        message = self.minds.messages[HOSPITAL]
        cards, stories = VGroup(), VGroup()
        for x, color, text in ((-3.55, SENDER, message.sender_story),
                               (3.55, LISTENER, message.listener_story)):  # fmt: skip
            card = RoundedRectangle(width=6.6, height=4.7, corner_radius=0.2, color=color,
                                    stroke_width=5).move_to([x, -0.6, 0])  # fmt: skip
            cards.add(card)
            stories.add(paragraph(text, 50, color, 5.9).move_to(card))
        self.reach("ten-three", None, 0.3)
        self.go(FadeOut(*shown), most=0.35)
        self.go(self.squares[:DIFFERENT].animate.set_fill(QUIET, opacity=0.7), Create(cards),
                *(FadeIn(s) for s in stories), most=1.2)  # fmt: skip
        self.cards = VGroup(cards, stories)

    def _three(self) -> None:
        pairs = VGroup()
        for i, message in enumerate(self.minds.messages[DIFFERENT:]):
            mine, yours = different_words(message)
            y = 1.1 - 1.6 * i
            left = words(mine, 90, SENDER).align_to([-0.45, 0, 0], RIGHT)
            right = words(yours, 90, LISTENER).align_to([0.45, 0, 0], LEFT)
            on_line([left, right], y - 0.2, 90)
            pairs.add(VGroup(left, right))
        self.reach("ten-three", "three", 0.5)
        self.go(
            FadeOut(self.cards),
            self.squares[:DIFFERENT].animate.set_fill(opacity=0),
            self.squares[DIFFERENT:].animate.set_fill(QUIET, opacity=0.7),
            most=0.5,
        )
        self.go(LaggedStart(*(Write(pair) for pair in pairs), lag_ratio=0.3), most=1.5)
        self.pairs = pairs

    def _both_ways(self) -> None:
        count = len(self.minds.messages)
        other = self._row(-1.6, LOSS)
        names = VGroup(words("the same story", 60), words("different stories", 60, LOSS))
        counts = VGroup(words(f"{count} of {count}", 90), words(f"0 of {count}", 90, LOSS))
        for name, number, y in zip(names, counts, (2.55, -0.45), strict=True):
            name.move_to([0, y, 0]).align_to(other, LEFT)
            number.move_to([0, y + 0.05, 0]).align_to(other, RIGHT)
        self.reach("all-arrive", None, 0.4)
        self.go(FadeOut(self.pairs), self.squares.animate.set_fill(opacity=0).set_y(1.4),
                Write(names[0]), most=0.8)  # fmt: skip
        self.reach("all-arrive", "all", 0.4)
        self.go(LaggedStart(*(s.animate.set_fill(WHITE, opacity=1) for s in self.squares),
                lag_ratio=0.12), most=1.1)  # fmt: skip
        self.go(Write(counts[0]), most=0.5)
        self.reach("none-do", None, 0.1)
        self.go(LaggedStart(*(Create(s) for s in other), lag_ratio=0.12), Write(names[1]), most=1.1)
        self.go(Write(counts[1]), most=0.5)
        self.beside = VGroup(self.squares, other, names, counts)

    def _table(self) -> None:
        """Three messages and what came out of them."""
        self.reach("a-mess", None, 0.3)
        self.go(FadeOut(self.beside), most=0.4)
        rows = VGroup()
        for k, i in enumerate(MESSES):
            message, y = self.minds.messages[i], 2.55 - 2.5 * k
            sent = paragraph(message.sent, 54, SENDER, 6.2).move_to([0, y, 0])
            got = paragraph(excerpt(message.read), 54, LISTENER, 6.2).move_to([0, y, 0])
            sent.align_to([-6.8, 0, 0], LEFT)
            got.align_to([0.5, 0, 0], LEFT)
            rows.add(VGroup(sent, got))
        for row in rows:
            self.go(FadeIn(row[0], shift=0.2 * RIGHT), FadeIn(row[1], shift=0.2 * RIGHT), most=0.9)
        self.reach("this-one", None, 0.1)
        self.go(rows.animate.set_opacity(0.25), most=0.8)
        self.table_ = rows

    def _story(self, text: str, y: float, color: str) -> Any:
        first, second = text.split(". ")
        rows = lines([words(first + ".", 44, color), words(second, 44, color)], 0.62, 44)
        for row in rows:
            row.set_x(0)
        return fit(rows, 13.4).move_to([0, y, 0])

    def _hospital(self) -> None:
        message = self.minds.messages[HOSPITAL]
        his = self._story(message.sender_story, 3.0, SENDER)
        hers = self._story(message.listener_story, -1.55, LISTENER)
        sent = fit(words(message.sent, 62, SENDER), 13.2).move_to([0, 1.65, 0])
        read = fit(words(message.read, 62, LISTENER), 13.2).move_to([0, -2.95, 0])
        code = bits(self.minds.volvo, WHITE, 30, 0.3, 0.09).move_to([0, 0.2, 0])
        self.reach("hospital", None, 0.3)
        self.go(FadeOut(self.table_), FadeIn(his[0]), most=0.9)  # fmt: skip
        self.go(Write(his[1]), most=1.6)
        self.reach("hospital", "writes", 0.2)
        self.go(Write(sent), most=2.2)
        self.reach("used-car", None, 0.9)
        self.go(LaggedStart(*(FadeIn(b, shift=0.2 * DOWN) for b in code), lag_ratio=0.02),
                most=1.0)  # fmt: skip
        self.go(Write(hers), most=2.2)
        self.reach("volvo", "gets", 0.1)
        self.go(LaggedStart(*(b.animate(rate_func=lambda t: 4 * t * (1 - t)).shift(0.12 * DOWN)
                              for b in code), lag_ratio=0.03), Write(read), most=2.6)  # fmt: skip
        self.close(FadeOut(his, hers, sent, read, code), most=0.5)


class Twins(FilmScene):
    begins = ("three-surprised",)
    ends = ("people-too",)

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        self._factors()
        self._twin()
        self.finish()

    def _factors(self) -> None:
        """One word of difference, and how far it moves every chance."""
        pairs = VGroup()
        for i, message in enumerate(self.minds.messages[DIFFERENT:]):
            mine, yours = different_words(message)
            y = 1.7 - 1.7 * i
            left = words(mine, 90, SENDER).move_to([0, y, 0]).align_to([-0.35, 0, 0], RIGHT)
            right = words(yours, 90, LISTENER).move_to([0, y, 0]).align_to([0.35, 0, 0], LEFT)
            on_line([left, right], y - 0.2, 90)
            pairs.add(VGroup(left, right))
        self.reach("three-surprised", "three", 0.5)
        self.go(LaggedStart(*(Write(pair) for pair in pairs), lag_ratio=0.3), most=1.6)
        base, unit, left, step = -2.55, 1.75, -5.6, 0.88
        axes = VGroup()
        for factor in (1, 2, 3):
            y = base + unit * (factor - 1)
            axes.add(Line([left, y, 0], [left + step * 14, y, 0], color=QUIET, stroke_width=2))
            axes.add(MathTex(rf"\times {factor}", font_size=56).move_to([left - 0.65, y, 0]))
        self.reach("any-word", "chess", 0.4)
        self.go(FadeOut(pairs[:2]), pairs[2].animate.scale(0.8).move_to([0, 3.35, 0]),
                Create(axes, lag_ratio=0.1), most=1.1)  # fmt: skip
        slabs, tokens = VGroup(), VGroup()
        for i, gap in enumerate(self.minds.factors):
            x = left + step * (i + 0.5)
            slab = Rectangle(width=0.5, height=unit * (gap.largest - 1), stroke_width=0,
                             fill_color=LISTENER, fill_opacity=0.8)  # fmt: skip
            slabs.add(slab.move_to([x, base, 0], aligned_edge=DOWN))
            token = words(gap.token.strip() or "(end)", 33, SENDER).set_x(x)
            on_line([token], base - 0.5, 33)
            tokens.add(token)
        key = words("how far apart the two models can be", 52, LISTENER)
        key.move_to([0, 2.15, 0]).align_to([left, 0, 0], LEFT)
        self.reach("any-word", "word", 0.3)
        grown = LaggedStart(*(GrowFromEdge(slab, DOWN) for slab in slabs), lag_ratio=0.35)
        named = LaggedStart(*(FadeIn(token) for token in tokens), lag_ratio=0.35)
        self.go(Write(key), grown, named, most=5.0)
        top = max(gap.largest for gap in self.minds.factors)
        y = base + unit * (top - 1)
        limit = DashedLine([left, y, 0], [left + step * 14, y, 0], stroke_width=5)
        number = MathTex(rf"\times {top:.1f}", font_size=70)
        number.move_to([left + step * 14 - 0.7, y + 0.42, 0])
        self.reach("any-word", "two", 0.6)
        self.go(Create(limit), Write(number), most=1.0)
        self.reach("shannon-noticed", None, 0.4)
        self.go(FadeOut(pairs[2], axes, slabs, tokens, key, limit, number), most=0.7)

    def _twin(self) -> None:
        """A text rebuilt from somebody's guesses."""
        step = 13.4 / len(TEXT)
        letters, again, counts = VGroup(), VGroup(), VGroup()
        for i, (letter, count) in enumerate(zip(TEXT, GUESSES, strict=True)):
            x = -6.7 + step * (i + 0.5)
            if letter != " ":
                letters.add(words(letter, 50, SENDER).move_to([x, 2.6, 0]))
                again.add(words(letter, 50, LISTENER).move_to([x, -2.6, 0]))
            number = MathTex(str(count), font_size=40 if count > 9 else 48)
            counts.add(number.move_to([x, 0, 0]).set_opacity(0.45 if count == 1 else 1.0))
        name = words("Claude Shannon, 1951", 48, QUIET).move_to([0, 3.6, 0])
        self.go(Write(name), most=0.8)
        self.reach("twin", "In", 0.3)
        self.go(LaggedStart(*(Write(letter) for letter in letters), lag_ratio=0.05), most=1.1)
        his = person(SENDER, 0.5).move_to([-5.9, 1.2, 0])
        hers = person(LISTENER, 0.5).move_to([5.9, -1.3, 0])
        self.go(FadeIn(his, shift=0.3 * RIGHT), most=0.6)
        self.reach("twin", "text", 0.6)
        told = words("how many guesses each letter took", 46).move_to([0, 0.85, 0])
        self.go(Write(told), LaggedStart(*(TransformFromCopy(his[0], n) for n in counts),
                lag_ratio=0.06), most=2.4)  # fmt: skip
        self.reach("twin", "need", 0.2)
        self.go(TransformFromCopy(his, hers), most=1.4)
        self.reach("twin", "mathematically", 0.2)
        self.go(LaggedStart(*(TransformFromCopy(counts[i], letter) for i, letter in
                              zip([k for k, c in enumerate(TEXT) if c != " "], again, strict=True)),
                            lag_ratio=0.1), most=2.8)  # fmt: skip
        self.close(FadeOut(letters, again, counts, name, his, told),
                   Transform(hers, person(LISTENER, 0.62).move_to([5.9, -0.4, 0])),
                   most=0.7)  # fmt: skip
