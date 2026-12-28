"""Section 3, last part: what the tapper hears, and what the listener gets.

A melody is a row of bars, higher for a higher note. The listener gets only when each note
starts. The tune is "Twinkle, Twinkle, Little Star", from a French song of the 18th century.
The 120 dots are the 120 songs of Newton's study.
"""

from typing import Any

from manim import (
    LEFT,
    RIGHT,
    Circle,
    Dot,
    FadeIn,
    FadeOut,
    Indicate,
    LaggedStart,
    Line,
    MathTex,
    ReplacementTransform,
    RoundedRectangle,
    Transform,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
    linear,
)

from ecmedia.manim_kit import LISTENER, QUIET, SENDER, FilmScene, draw_network, person, words
from ecmedia.manim_picture import heads, minds

# Steps of the scale above the first note, and lengths in beats.
TUNE = (0, 0, 4, 4, 5, 5, 4, 3, 3, 2, 2, 1, 1, 0)
BEATS = (1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 2)
LEFT_EDGE, BEAT, LOW_NOTE, STEP = -4.4, 0.55, 1.35, 0.36
TAP_Y = -0.4
SONGS, EXPECTED, RIGHT_ONES = 120, 60, (17, 58, 101)
COLUMNS, DOT = 20, 0.62


class Tapping(FilmScene):
    begins = ("people-too",)
    ends = ("cant-see",)

    def construct(self) -> None:
        self.hers = person(LISTENER, 0.62).move_to([5.9, -0.4, 0])
        self.add(self.hers)
        self._first_tune()
        self._songs()
        self._again()
        self._own_k()
        self.finish()

    def _build(self) -> None:
        self.bars, self.taps, self.threads = VGroup(), VGroup(), VGroup()
        x = LEFT_EDGE
        for degree, length in zip(TUNE, BEATS, strict=True):
            y = LOW_NOTE + STEP * degree
            bar = RoundedRectangle(width=BEAT * length - 0.08, height=0.27, corner_radius=0.08,
                                   stroke_width=0, fill_color=SENDER, fill_opacity=1)  # fmt: skip
            bar.move_to([x, y, 0], aligned_edge=LEFT)
            tap = Dot([x + 0.1, TAP_Y, 0], radius=0.12, color=LISTENER)
            thread = Line([x + 0.1, y - 0.2, 0], [x + 0.1, TAP_Y + 0.18, 0], color=QUIET,
                          stroke_width=2, stroke_opacity=0.6)  # fmt: skip
            self.bars.add(bar)
            self.taps.add(tap)
            self.threads.add(thread)
            x += BEAT * length

    def _play_tune(self, seconds: float, first: bool) -> None:
        """A line plays the tune: a note lights up when the line comes to it."""
        total = sum(BEATS)
        line = Line([LEFT_EDGE, LOW_NOTE + 6 * STEP, 0], [LEFT_EDGE, TAP_Y - 0.35, 0],
                    stroke_width=3)  # fmt: skip
        starts = [sum(BEATS[:k]) for k in range(len(BEATS))]
        homes = [tap.copy() for tap in self.taps]

        def play(group: Any, alpha: float) -> None:
            beat = alpha * total
            group[-1].set_x(LEFT_EDGE + BEAT * beat)
            for k, start in enumerate(starts):
                since = beat - start
                seen = 1.0 if since >= 0 or not first else 0.0
                light = max(0.0, 1 - since / (BEATS[k] + 0.6)) if since >= 0 else 0.0
                self.bars[k].set_fill(SENDER, opacity=seen * (0.55 + 0.45 * light))
                self.threads[k].set_stroke(opacity=0.5 * seen)
                self.taps[k].become(homes[k].copy().scale(1 + 0.9 * light).set_opacity(seen))

        group = VGroup(self.bars, self.threads, self.taps, line)
        self.go(UpdateFromAlphaFunc(group, play, rate_func=linear), most=seconds)
        self.go(FadeOut(line), most=0.2)

    def _first_tune(self) -> None:
        self._build()
        self.his = person(SENDER, 0.62).move_to([-5.9, 2.0, 0])
        self.reach("people-too", None, 0.2)
        self.go(FadeIn(self.his, shift=0.3 * RIGHT), most=0.7)
        name = words("Elizabeth Newton, 1990", 50).move_to([0, -2.3, 0])
        self.reach("newton", "Elizabeth", 0.2)
        self.go(Write(name), most=1.0)
        self.reach("newton", "tap", 0.4)
        self._play_tune(5.2, first=True)
        self.name = name

    def _songs(self) -> None:
        left = -DOT * (COLUMNS - 1) / 2
        songs = VGroup()
        for i in range(SONGS):
            row, column = divmod(i, COLUMNS)
            spot = Circle(0.2, color=QUIET, stroke_width=3).move_to(
                [left + DOT * column, 1.2 - DOT * row, 0]
            )
            songs.add(spot)
        self.reach("half-they-said", None, 0.75)
        tune = VGroup(self.bars, self.threads, self.taps)
        self.go(FadeOut(tune, self.name, self.his, self.hers), most=0.35)
        self.go(LaggedStart(*(FadeIn(s) for s in songs), lag_ratio=0.005), most=0.6)  # fmt: skip
        half = words("50%", 92, SENDER).move_to([0, 2.55, 0])
        guess = VGroup(*(songs[i].copy().set_color(SENDER).set_stroke(width=7)
                         for i in range(EXPECTED)))  # fmt: skip
        self.go(LaggedStart(*(FadeIn(g, scale=0.5) for g in guess), lag_ratio=0.03), Write(half),
                most=1.3)  # fmt: skip
        self.reach("three-of", "three", 0.2)
        hits = VGroup(
            *(Dot(songs[i].get_center(), radius=0.24, color=LISTENER) for i in RIGHT_ONES)
        )
        count = words(f"{len(RIGHT_ONES)} of {SONGS}", 92, LISTENER).move_to([0, -3.0, 0])
        self.go(LaggedStart(*(FadeIn(h, scale=3) for h in hits), lag_ratio=0.4), most=1.0)
        self.go(Write(count), most=0.9)
        self.grid = VGroup(songs, guess, half, count, hits)

    def _again(self) -> None:
        self.reach("hear-tune", None, 0.4)
        self.go(FadeOut(self.grid), most=0.35)
        self.go(FadeIn(self.his, self.hers), most=0.35)
        self._play_tune(3.9, first=True)

    def _own_k(self) -> None:
        """The two heads again: the K in the formula is his own, and hers is another one."""
        self.reach("own-k", None, 0.2)
        pair = heads()
        own = minds(pair)
        self.go(FadeOut(self.bars, self.threads, self.taps),
                Transform(self.his, pair[0]), Transform(self.hers, pair[1]), most=0.9)  # fmt: skip
        self.go(*(draw_network(m) for m in own), most=0.9)
        formula = MathTex("H(", "X", r"\mid", "K", ")", font_size=84).move_to([0, 1.35, 0])
        formula[1].set_color(SENDER)
        self.go(Write(formula), most=0.9)
        letters = [MathTex("K", font_size=190, color=c).move_to(p[0]) for p, c in
                   zip(pair, (SENDER, LISTENER), strict=True)]  # fmt: skip
        self.reach("own-k", "own", 0.8)
        self.go(FadeIn(letters[0], scale=0.5), own[0].animate.set_opacity(0.25), most=0.6)
        mine = formula[3].copy().set_color(SENDER)
        path = letters[0].copy()
        self.go(ReplacementTransform(path, mine), formula[3].animate.set_opacity(0), most=0.8)
        self.reach("own-k", "theirs", 0.3)
        self.go(FadeIn(letters[1], scale=0.5), own[1].animate.set_opacity(0.25),
                Indicate(mine, 1.3, SENDER), most=0.8)  # fmt: skip
        self.close(FadeOut(formula, mine, *letters, own, self.his, self.hers), most=0.6)
