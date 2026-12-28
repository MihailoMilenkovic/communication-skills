"""Section 4: what the margin costs in practice, and a bigger test of two ways around it.

The bills are drawn bit by bit. The margin is paid once for each word, together with a mark
that says where the word stops, so a message with many words pays it many times. Then 126
messages to somebody who has not heard the news: with the needle none arrives, and with the
list of coin tosses each bit of safety lets more of them through.
"""

import random
from math import pi
from typing import Any

from manim import (
    DOWN,
    RIGHT,
    WHITE,
    Create,
    FadeIn,
    FadeOut,
    LaggedStart,
    ReplacementTransform,
    Rotate,
    RoundedRectangle,
    Square,
    VGroup,
    Write,
)

from ecmedia.film_minds import load_minds, load_news
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    SOURCE,
    FilmScene,
    fit,
    paragraph,
    talkers,
    words,
)
from ecmedia.manim_props import dial
from ecmedia.manim_trial import ALPHAS, PIANO

# What the model is told at both ends when no private story is used.
NO_STORY = "They know each other."
MESSAGES, COLUMNS = 126, 14
CELL, PITCH, ROW_OF = 0.26, 0.33, 28
SHEET_Y = -1.3


def cells(count: int, color: str, left: float, top: float, across: int = ROW_OF) -> Any:
    """That many bits of a bill, in rows from the left."""
    made = VGroup()
    for i in range(count):
        row, column = divmod(i, across)
        square = Square(CELL, stroke_width=0, fill_color=color, fill_opacity=1)
        made.add(square.move_to([left + PITCH * (column + 0.5), top - PITCH * (row + 0.5), 0]))
    return made


def pour(blocks: Any, lag: float = 0.05) -> Any:
    return LaggedStart(*(FadeIn(b, shift=0.35 * DOWN) for b in blocks), lag_ratio=lag)


class Bill(FilmScene):
    begins = ("not-cheap",)
    ends = ("bigger-test",)

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        ten = self.minds.messages[:10]
        self.safe = self.minds.mean_bits(ALPHAS[-1])
        self.twins = sum(m.bits for m in ten) / 10
        self.shared = sum(m.bits_no_story for m in ten) / 10
        self._two_bills()
        self._forget()
        self._saved()
        self.finish()

    def _row(
        self, name: str, bits: float, color: str, top: float, digits: int = 0
    ) -> tuple[Any, Any, Any]:
        count = round(bits)
        blocks = cells(count, color, -3.7, top)
        rows = (count - 1) // ROW_OF + 1
        middle = top - PITCH * rows / 2
        label = words(name, 52, color).move_to([0, middle, 0]).align_to([-3.95, 0, 0], RIGHT)
        number = (
            words(f"{bits:.{digits}f}", 60 if digits else 72)
            .move_to([6.8, middle, 0])
            .align_to([7.0, 0, 0], RIGHT)
        )
        return label, blocks, number

    def _two_bills(self) -> None:
        """Every bit of an average message as a square, for the safe rule and for twins."""
        boxes = VGroup(*(Square(0.78, stroke_width=4, color=WHITE, fill_color=WHITE, fill_opacity=1)
                         for _ in range(13)))  # fmt: skip
        boxes.arrange(RIGHT, buff=0.2).move_to([0, 1.0, 0])
        self.add(boxes)
        label, blocks, _ = self._row("safe rule", self.safe, LISTENER, 3.2)
        self.reach("not-cheap", None, 0.1)
        self.go(ReplacementTransform(boxes, blocks), Write(label), most=1.5)
        twin = self._row("twins", self.twins, SENDER, 0.2)[:2]
        self.reach("not-cheap", "three", 0.3)
        self.go(Write(twin[0]), pour(twin[1], 0.03), most=1.2)
        self.reach("simpler", None, 0.3)
        self.go(FadeOut(label, blocks, *twin), most=0.45)

    def _forget(self) -> None:
        """The two private stories go, and both sides start from the same line."""
        message = self.minds.messages[PIANO]
        cards, stories = VGroup(), []
        for x, color, story in ((-3.6, SENDER, message.sender_story),
                                (3.6, LISTENER, message.listener_story)):  # fmt: skip
            card = RoundedRectangle(width=6.4, height=2.9, corner_radius=0.2, color=color,
                                    stroke_width=5).move_to([x, 0.5, 0])  # fmt: skip
            cards.add(card)
            stories.append(paragraph(story, 46, color, 5.8).move_to(card))
        self.go(Create(cards), *(FadeIn(s) for s in stories), most=1.0)
        self.reach("both-forget", "forget", 0.2)
        letters = [glyph for story in stories for row in story for glyph in row[0]]
        random.Random(2).shuffle(letters)
        self.go(LaggedStart(*(FadeOut(g, shift=0.5 * DOWN) for g in letters), lag_ratio=0.02),
                most=1.5)  # fmt: skip
        self.reach("both-forget", "only", 0.3)
        same = [fit(words(NO_STORY, 56), 5.8).move_to(card) for card in cards]
        middle = fit(words(NO_STORY, 56), 5.8).move_to([0, 3.0, 0])
        self.go(Write(middle), most=0.9)
        self.go(FadeOut(middle, shift=0.6 * DOWN), most=0.4)
        self.go(*(FadeIn(s, shift=0.6 * DOWN) for s in same), cards.animate.set_color(WHITE),
                most=0.8)  # fmt: skip
        self.reach("few-more", None, 0.3)
        self.go(FadeOut(cards, *same), most=0.4)

    def _saved(self) -> None:
        more = round(self.shared - self.twins)
        shared = self._row("no stories", round(self.twins) + more, WHITE, 1.4)[:2]
        self.go(Write(shared[0]), pour(shared[1], 0.02), most=1.3)
        twin = self._row("twins", self.twins, SENDER, -0.6)[:2]
        self.reach("few-more", "only", 0.2)
        self.go(Write(twin[0]), pour(twin[1], 0.02), most=1.1)
        extra = shared[1][round(self.twins) :]
        saved = words(f"+{more} bits", 90, LOSS).move_to([0.6, -2.6, 0])
        self.reach("few-more", "eight", 0.2)
        self.go(extra.animate.set_fill(LOSS), Write(saved), most=0.9)
        self.close(FadeOut(*shared, *twin, saved), most=0.5)


def sheet_of_messages(side: float, y: float) -> Any:
    """An empty square for each message."""
    squares = VGroup()
    for i in range(MESSAGES):
        row, column = divmod(i, COLUMNS)
        place = [1.22 * side * (column - (COLUMNS - 1) / 2), y - 1.22 * side * (row - 4), 0]
        squares.add(Square(side, color=QUIET, stroke_width=3).move_to(place))
    return squares


class BiggerTest(FilmScene):
    begins = ("bigger-test",)
    ends = ("people-dont",)

    def construct(self) -> None:
        self.news = load_news(SOURCE / "news.json")
        self._messages()
        self.finish()

    def _messages(self) -> None:
        frames = sheet_of_messages(0.58, 0.35)
        self.go(LaggedStart(*(FadeIn(f, scale=0.5) for f in frames[:13]), lag_ratio=0.1), most=0.9)
        self.reach("bigger-test", "bigger", 0.3)
        self.go(LaggedStart(*(FadeIn(f, scale=0.5) for f in frames[13:]), lag_ratio=0.02),
                most=1.4)  # fmt: skip
        count = words("126", 80).move_to([0, -3.4, 0])
        self.reach("bigger-test", "hundred", 0.1)
        self.go(Write(count), most=0.7)
        # One of them: what both know is white, and the news is only his.
        text = self.news.texts[1]
        self.reach("bigger-test", "messages", 0.0)
        people = talkers(0.75, 5.3, 0.4)
        scene = fit(words(text.scene, 52), 13).move_to([0, 3.2, 0])
        news = paragraph(text.news, 58, SENDER, 7.4).move_to([0, 1.15, 0])
        self.go(FadeOut(frames, count), FadeIn(people), Write(scene), most=1.0)
        marks, knob = dial()
        VGroup(marks, knob).move_to([0, -1.6, 0])
        knob.rotate(3 * pi / 4)
        self.go(Write(news), FadeIn(marks, knob), most=0.8)
        self.go(Rotate(knob, -1.05 * pi), most=1.2)
        self.reach("bigger-test", "hasn't", 0.3)
        what = words("?", 90, LISTENER).move_to(people[1][0])
        self.go(Write(what), most=0.6)
        self.close(FadeOut(people, scene, news, what, marks, knob), most=0.5)
