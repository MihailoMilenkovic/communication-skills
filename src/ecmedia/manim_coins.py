"""Section 3, still the line: coin tosses come out as English.

A point drawn by chance falls into a slice as often as the slice is wide, and the width is
how likely the model finds the word. So a decoder that gets coin tosses writes a random
sample of its own model. The tosses and the text are of a real run.
"""

import random
from math import cos, pi
from typing import Any

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    MathTex,
    Rectangle,
    ReplacementTransform,
    TransformFromCopy,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
)

from ecmedia.film_minds import load_chess, load_minds
from ecmedia.manim_alone import LINE_Y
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
    network,
    think,
    words,
)
from ecmedia.manim_line import HIGH, Level, flight, frame, needle, said, x_of

DARTS = 420
SILVER, GOLD = "#c9d1d8", "#e2b65a"
# How many bits of the tosses and of the message stand under each other.
SHOWN = 56


def coin(value: str) -> Any:
    """A coin from the front: a gold rim around a silver middle, and a 0 or a 1."""
    rim = Circle(0.75, color="#a9812f", stroke_width=4, fill_color=GOLD, fill_opacity=1)
    middle = Circle(0.55, color="#8b949c", stroke_width=3, fill_color=SILVER, fill_opacity=1)
    return VGroup(rim, middle, MathTex(value, font_size=84, color="#2b3238"))


def letters(text: str) -> int:
    return len("".join(text.split()))


class Coins(FilmScene):
    begins = ("why-english",)
    ends = ("thirteen",)

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        self.message = load_chess(SOURCE / "chess.yaml").bits
        self.tosses = self.minds.coins[1].tosses[:SHOWN]
        self.path = self.minds.coin_path
        self._no_sender()
        self._toss()
        self._darts()
        self._writes()
        self._alike()
        self._own_words()
        self.finish()

    def _no_sender(self) -> None:
        self.level = Level(self.minds.listener[0], LINE_Y)
        self.outline = frame(LINE_Y)
        old = Level(self.minds.listener[0], -1.25)
        self.add(old.slices, old.names, frame_ := frame(-1.25))
        self.reach("why-english", "What", 0.45)
        self.go(ReplacementTransform(old.whole, self.level.whole),
                ReplacementTransform(frame_, self.outline), most=1.0)  # fmt: skip
        read = words(self.minds.messages[12].read, 60, LISTENER).move_to([0, 2.7, 0])
        self.reach("why-english", "English", 1.2)
        self.go(Write(read), most=1.3)
        self.reach("sender-away", "Take", 0.2)
        self.go(FadeOut(read, shift=1.2 * LEFT), most=0.8)

    def _toss(self) -> None:
        """A coin turns in the air; each time that it comes down, one bit is known."""
        self.row = bits(self.tosses, WHITE, 28, 0.31, 0.09).move_to([0, -2.6, 0])
        for square in self.row:
            square.save_state()
            square.set_stroke(opacity=0.2).set_fill(opacity=0)
        self.reach("toss-coin", "Toss", 0.3)
        piece = coin("1").move_to([0, 2.55, 0])
        self.go(FadeIn(piece, shift=0.4 * DOWN), FadeIn(self.row), most=0.5)
        faces = {value: coin(value).move_to(piece) for value in "01"}
        order = [self.tosses[k] for k in range(0, 24, 3)]

        def turn(thing: Any, alpha: float) -> None:
            turns = alpha * len(order)
            now = order[min(len(order) - 1, int(turns))]
            flat = abs(cos(pi * (turns % 1)))
            up = 0.35 * (1 - (2 * (turns % 1) - 1) ** 2)
            thing.become(faces[now].copy().stretch(max(0.05, flat), 1).shift(up * UP))

        lit = LaggedStart(*(square.animate.restore() for square in self.row), lag_ratio=0.12)
        self.go(UpdateFromAlphaFunc(piece, turn, rate_func=lambda t: t), lit, most=3.6)
        self.pin = needle(self.path[0].needle, LINE_Y)
        self.reach("random-point", "random", 0.4)
        self.go(FadeOut(piece, scale=0.4), TransformFromCopy(self.row, self.pin), most=1.2)

    def _darts(self) -> None:
        """As many points fall into a slice as it is wide."""
        chance = random.Random(3)
        _, low, high = max(self.level.step.slices, key=lambda s: s[2] - s[1])
        places = [chance.random() for _ in range(DARTS)]
        inside = [low <= p < high for p in places]
        dots = VGroup()
        for p, here in zip(places, inside, strict=True):
            y = LINE_Y + chance.uniform(-0.42, 0.42) * HIGH
            dots.add(Dot([x_of(p), y, 0], radius=0.05, color=LISTENER if here else WHITE))
        dots.set_z_index(4)
        self.reach("chance-lands", "lands", 0.6)
        self.go(FadeOut(self.pin), most=0.3)
        falls = [FadeIn(dot, shift=(3.6 - LINE_Y) * DOWN) for dot in dots]
        self.go(LaggedStart(*falls, lag_ratio=0.012), most=2.4)
        edges = VGroup(*(Rectangle(width=0.03, height=HIGH + 0.5, stroke_width=0, fill_opacity=1,
                                   fill_color=LISTENER).move_to([x_of(p), LINE_Y, 0])
                         for p in (low, high)))  # fmt: skip
        middle = x_of((low + high) / 2)
        line = words(f"{high - low:.0%} of the line", 50, LISTENER)
        line.move_to([middle, LINE_Y + 1.35, 0])
        share = words(f"{sum(inside) / DARTS:.0%} of the points", 50)
        share.move_to([middle, LINE_Y - 1.35, 0])
        self.reach("chance-lands", "width", 0.2)
        self.go(Create(edges), Write(line), most=1.0)
        self.go(Write(share), most=1.0)
        # The same holds for the next slice.
        self.reach("random-sample", "what", 0.3)
        _, low, high = sorted(self.level.step.slices, key=lambda s: s[2] - s[1])[-2]
        there = [low <= p < high for p in places]
        middle = x_of((low + high) / 2)
        next_line = words(f"{high - low:.0%} of the line", 50, LISTENER)
        next_share = words(f"{sum(there) / DARTS:.0%} of the points", 50)
        next_line.move_to([middle, LINE_Y + 1.35, 0])
        next_share.move_to([middle, LINE_Y - 1.35, 0])
        self.go(*(edge.animate.set_x(x_of(p)) for edge, p in zip(edges, (low, high), strict=True)),
                *(dot.animate.set_color(LISTENER if now else WHITE)
                  for dot, was, now in zip(dots, inside, there, strict=True) if was != now),
                ReplacementTransform(line, next_line), ReplacementTransform(share, next_share),
                most=1.4)  # fmt: skip
        line, share = next_line, next_share
        self.extra = VGroup(dots, edges, line, share)

    def _writes(self) -> None:
        story = self.minds.messages[0].listener_story
        first, second = story.split(". ")
        rows = lines([words(first + ".", 44, LISTENER), words(second, 44, LISTENER)], 0.6, 44)
        rows.move_to([0, 3.05, 0])
        self.reach("savings-bank", None, 0.3)
        self.go(FadeOut(self.extra), most=0.6)
        self.reach("savings-bank", "woman", 0.4)
        self.go(Write(rows[0]), most=1.8)
        self.reach("savings-bank", "where", 0.3)
        self.go(Write(rows[1]), most=1.8)
        level = Level(self.path[0], LINE_Y)
        self.pin = needle(self.path[0].needle, LINE_Y)
        self.go(ReplacementTransform(self.level.whole, level.whole), FadeIn(self.pin), most=0.7)
        note = words("2 of 8 tries; all 8 are in the description", 32, QUIET)
        note.move_to([0, -3.75, 0]).align_to([6.8, 0, 0], RIGHT)
        self.go(self.row.animate.scale(0.8).move_to([0, -3.05, 0]), FadeIn(note), most=0.5)
        self.reach("coin-writes", "it", 0.4)
        end = next(i for i, step in enumerate(self.path) if step.token == "?") + 1
        written = self._reading(end)
        shown = 0
        room = self.at("like-tosses", "And") - 0.9 - self.now
        for k in range(end):
            below = Level(self.path[k + 1], LINE_Y)
            upto = letters(said(self.path, k + 1))
            self.go(*flight(level, below, self.pin), FadeIn(VGroup(*written[shown:upto])),
                    most=room / end)  # fmt: skip
            self.drop(level.whole)
            self.add(below.slices, below.names)
            level, shown = below, upto
        self.gone = VGroup(rows, level.whole, self.outline, self.pin, VGroup(*written), note)

    def _reading(self, count: int) -> list[Any]:
        """The letters of what the decoder writes, in two rows and in reading order."""
        text = said(self.path, count)
        cut = text.index("should")
        rows = [words(part, 58, LISTENER) for part in (text[:cut].strip(), text[cut:])]
        block = fit(lines(rows, 0.72, 58), 13.4).align_to([0, -1.0, 0], UP).set_x(0)
        glyphs = [glyph for row in block for glyph in row[0]]
        if len(glyphs) != letters(text):
            raise ValueError("the letters do not match the text")
        return glyphs

    def _alike(self) -> None:
        self.reach("like-tosses", "And", 0.5)
        packed = bits(self.message, SENDER, 28, 0.36, 0.1).move_to([0, 1.5, 0])
        tossed = bits(self.tosses, WHITE, 28, 0.36, 0.1).move_to([0, -1.6, 0])
        self.go(FadeOut(self.gone), ReplacementTransform(self.row, tossed), most=0.9)
        names = VGroup(words("message", 52, SENDER).next_to(packed, UP, buff=0.3),
                       words("coin", 52).next_to(tossed, UP, buff=0.3))  # fmt: skip
        self.go(LaggedStart(*(FadeIn(b) for b in packed), lag_ratio=0.02), Write(names), most=1.2)
        counts = VGroup()
        for row, text, color in ((packed, self.message, SENDER), (tossed, self.tosses, WHITE)):
            ones = text.count("1")
            count = words(f"{ones} ones, {len(text) - ones} zeros", 46, color)
            counts.add(count.next_to(row, DOWN, buff=0.3))
        self.reach("like-tosses", "lot", 0.3)
        self.go(Write(counts), most=1.0)
        # A window goes over the message and finds nothing that repeats.
        self.reach("any-pattern", "pattern", 0.3)
        window = Rectangle(width=1.95, height=0.48, color=LOSS, stroke_width=5)
        window.move_to(packed[1]).align_to(packed[0], LEFT).shift(0.05 * LEFT)
        self.go(Create(window), most=0.4)
        for row in (0, 1):
            near = packed[28 * row].get_left()[0] + window.width / 2 - 0.05
            far = packed[28 * row + 27].get_right()[0] - window.width / 2 + 0.05
            y = packed[28 * row].get_y()
            if row:
                self.go(window.animate.move_to([near, y, 0]), most=0.3)
            self.go(window.animate.move_to([far, y, 0]), most=1.0)
        self.picture = VGroup(packed, tossed, names, counts, window)

    def _own_words(self) -> None:
        """Bits go in at one side, and what the model expects anyway comes out."""
        self.reach("own-expectations", "So", 0.35)
        model = network(LISTENER, 6.6).move_to([0.6, 0.75, 0])
        stream = VGroup(*(MathTex(t, font_size=56) for t in self.minds.coins[0].tosses[:18]))
        stream.arrange_in_grid(cols=3, buff=0.22).move_to([-5.2, 0.75, 0])
        self.go(FadeOut(self.picture), FadeIn(model), most=0.9)
        self.go(LaggedStart(*(FadeIn(d, shift=0.6 * RIGHT) for d in stream), lag_ratio=0.05),
                most=0.9)  # fmt: skip
        self.reach("own-expectations", "step", 0.4)
        self.go(stream.animate.shift(2.2 * RIGHT).set_opacity(0), think(model, LISTENER), most=1.6)
        read = self.minds.coins[0].read.strip('" ').strip()
        text = words(read, 60, LISTENER).move_to([0, -2.6, 0])
        self.go(Write(text), most=2.0)
        self.close(FadeOut(model, text), most=0.5)
