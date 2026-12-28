"""What every scene of the Manim film shares: its clock, its colors and its things.

A scene never holds a time. It names a word of the script, `self.reach("texts", "queen")`,
and the kit waits until that word is said; `self.go(..., until=("squeezes", "bits"))`
ends an animation no later than another word. All times come from the timetable, so a
recorded voice moves every animation with it. For example, when "He texts her" gets one
second shorter, the message is written one second sooner and everything after it follows.

Orange is what the sender has, teal is what the listener has, white is what both have,
and red is a loss. This module needs Manim, which lives in its own environment: see
`media/video/README.md`.
"""

import math
import random
import re
from collections.abc import Iterator, Sequence
from itertools import pairwise
from pathlib import Path
from textwrap import wrap
from typing import Any

import numpy as np
from manim import (
    BLACK,
    DEGREES,
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    WHITE,
    AnimationGroup,
    Circle,
    Create,
    CubicBezier,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Scene,
    ShowPassingFlash,
    SingleStringMathTex,
    Square,
    Tex,
    TexTemplate,
    Transform,
    VGroup,
    VMobject,
    config,
    logger,
    there_and_back,
)

from ecmedia.film_parts import Cue, span
from ecmedia.film_references import load_references, mark_at, shown_at
from ecmedia.film_script import Timetable, load_script

SOURCE = Path("media/video/communication")
SENDER, LISTENER, SHARED, LOSS = "#ff9a3c", "#4fd6c8", WHITE, "#ff4d6d"
CALM, QUIET, DARK = "#2f6690", "#9aa7b2", "#0d1b26"
# The shortest time in which the eye can still follow a movement.
SHORTEST = 0.25
# A picture that is this far behind its word is worth a warning.
LATE = 0.3
# And so is a picture that stands still for this many seconds.
STILL = 7.0

TEMPLATE = TexTemplate(
    documentclass=r"\documentclass[12pt]{article}",
    preamble=(
        r"\usepackage[english]{babel}\usepackage{amsmath}\usepackage{amssymb}\pagestyle{empty}"
        # Text in the half-bold, narrow sans of Computer Modern. Formulas keep their own fonts.
        r"\renewcommand{\familydefault}{\sfdefault}\renewcommand{\mddefault}{sbc}"
    ),
)


# Text has to stay inside of this.
EDGE_X, EDGE_Y = 7.05, 3.97


def texts(thing: Any) -> Iterator[Any]:
    """The pieces of text in a picture, each one whole."""
    if isinstance(thing, SingleStringMathTex):
        yield thing
        return
    for part in thing.submobjects:
        yield from texts(part)


def visible(text: Any) -> float:
    """The opacity of the letter that shows most."""
    return max((p.get_fill_opacity() for p in text.family_members_with_points()), default=0.0)


class FilmScene(Scene):
    """A part of the film between two words of the script."""

    begins: Cue | None
    ends: Cue | None

    def setup(self) -> None:
        # Manim resets its settings between two scenes of one run.
        config.tex_template = TEMPLATE
        config.background_color = BLACK
        self.table = Timetable(load_script(SOURCE / "script.yaml"))
        self.part = span(self.table, self.begins, self.ends)
        self.rate = float(config.frame_rate)
        self.drawn = 0
        self.faults: set[str] = set()
        self.cited = shown_at(load_references(SOURCE / "references.yaml"), self.table)
        self.mark = VGroup()
        self.marked = ""

    def at(self, sentence: str, word: str | None = None) -> float:
        """When a word is said, counted from the start of this scene."""
        return self.table.at(sentence, word) - self.part.start

    @property
    def now(self) -> float:
        return self.drawn / self.rate

    @property
    def length(self) -> float:
        return self.part.end - self.part.start

    def reach(self, sentence: str, word: str | None = None, early: float = 0.15) -> None:
        """Stand still until a word; by default a moment before it, as the eye is ahead."""
        moment = self.at(sentence, word) - early
        if self.now - moment > LATE:
            logger.warning("%s %s comes %.2f s late", sentence, word, self.now - moment)
        self.stand(moment)

    def stand(self, moment: float) -> None:
        frames = round((moment - self.now) * self.rate)
        if frames > 0:
            self._check_text()
            if frames > STILL * self.rate:
                logger.warning("STILL %.1f s: for %.1f s", self.now, frames / self.rate)
        while frames > 0:
            self._cite()
            # A number of a reference may come or go while the picture stands.
            now = self.part.start + self.now
            changes = [t - now for start, stop, _ in self.cited for t in (start, stop) if t > now]
            part = min(frames, max(1, math.ceil(min(changes, default=60.0) * self.rate)))
            # Manim rounds down here, so a hair more than the whole frames is right.
            self.wait((part + 0.01) / self.rate, frozen_frame=True)
            self.drawn += part
            frames -= part

    def _cite(self) -> None:
        """The numbers of the references for what is said now stand in the corner."""
        text = mark_at(self.cited, self.part.start + self.now)
        if text == self.marked and (not text or self.mark in self.mobjects):
            return
        self.remove(self.mark)
        self.marked, self.mark = text, words(text, 38, QUIET) if text else VGroup()
        if text:
            self.mark.move_to([0, -3.72, 0]).align_to([6.9, 0, 0], RIGHT).set_z_index(30)
            self.add(self.mark)

    def _check_text(self) -> None:
        """Report text that lies on other text, or leaves the picture, while nothing moves."""
        boxes = [(t.tex_string, t.get_left()[0], t.get_right()[0], t.get_bottom()[1],
                  t.get_top()[1]) for thing in self.mobjects for t in texts(thing)
                 if visible(t) > 0.15]  # fmt: skip
        faults = set()
        for i, (name, left, right, low, high) in enumerate(boxes):
            if left > EDGE_X or right < -EDGE_X or low > EDGE_Y or high < -EDGE_Y:
                continue
            if max(-left, right) > EDGE_X or max(-low, high) > EDGE_Y:
                faults.add(f"{name} leaves the picture")
            for other, a, b, c, d in boxes[i + 1 :]:
                if min(right, b) - max(left, a) > 0.03 and min(high, d) - max(low, c) > 0.03:
                    faults.add(f"{name} lies on {other}")
        for fault in sorted(faults - self.faults):
            logger.warning("TEXT %.1f s: %s", self.now, fault)
        self.faults |= faults

    def go(self, *moves: Any, most: float = 1.0, by: Cue | None = None) -> None:
        """Play the moves together in `most` seconds, or faster when a word comes sooner.

        `most` is for the pace at which the film was drawn. A quicker voice makes it shorter.
        """
        seconds = most if most <= SHORTEST else max(SHORTEST, most * self.table.pace)
        if by is not None:
            seconds = min(most, max(SHORTEST, self.at(*by) - self.now))
        self._play(moves, seconds)

    def close(self, *moves: Any, most: float) -> None:
        """The last moves of a scene, which end when the next scene takes over."""
        self.stand(self.length - most)
        self._play(moves, min(most, self.length - self.now))

    def _play(self, moves: Sequence[Any], seconds: float) -> None:
        self._cite()
        frames = max(1, round(seconds * self.rate))
        # Manim draws a frame at 0, at 1, and so on while the time is less than this.
        self.play(*moves, run_time=(frames - 0.5) / self.rate)
        self.drawn += frames

    def drop(self, *things: Any) -> None:
        """Take things out of the picture with all their parts."""
        for thing in things:
            self.remove(*thing.get_family())

    def finish(self) -> None:
        """Hold the last picture until the next scene takes over."""
        self.stand(self.length)
        late = self.now - self.length
        if late > 1.5 / self.rate:
            raise RuntimeError(f"{type(self).__name__} is {late:.2f} s too long for its words")


# Words and formulas.

IN_TEX = str.maketrans(
    {
        "\u2019": "'", "\u2018": "`", "\u201c": "``", "\u201d": "''", "\u2026": r"\ldots{}",
        "\u2013": "--", "\u00d7": r"$\times$", "\u00b0": r"$^\circ$", "%": r"\%", "&": r"\&",
        "#": r"\#", "_": r"\_", ">": "$>$", "<": "$<$",
    }
)  # fmt: skip


# How wide a letter of the text is on average, for a size of 1.
LETTER = 0.0050


def words(text: str, size: float = 40, color: str = WHITE) -> Any:
    """Any text that is not a formula. The template sets it in a half-bold sans, because the
    thin serifs of the formulas get lost on a phone."""
    # A straight quotation mark at the start of a word opens, and another one closes.
    marked = re.sub(r'(^|[\s(])"', r"\1``", text)
    return Tex(marked.translate(IN_TEX), font_size=size, color=color)


def paragraph(text: str, size: float, color: str, room: float) -> Any:
    """Text in rows that are not wider than the room, from the left."""
    rows = [words(row, size, color) for row in wrap(text, int(room / (LETTER * size)))]
    return fit(lines(rows, 0.0145 * size, size), room)


def fit(thing: Any, width: float) -> Any:
    """The thing, made smaller if it is wider than that."""
    return thing.scale(min(1.0, width / thing.width))


def on_line(things: Sequence[Any], y: float, size: float) -> None:
    """Put labels on one baseline: a letter such as p reaches below it."""
    drop = Tex("p", font_size=size).height - Tex("x", font_size=size).height
    for thing in things:
        deep = any(letter in thing.tex_string for letter in "gjpqy,")
        thing.align_to([0, y - (drop if deep else 0), 0], DOWN)


def lines(rows: Sequence[Any], pitch: float, size: float) -> Any:
    """Rows of text under one another, with the same distance from baseline to baseline."""
    for k, row in enumerate(rows):
        row.align_to(ORIGIN, LEFT)
        on_line([row], -pitch * k, size)
    return VGroup(*rows)


# People, a calendar, a pencil and a queen: flat shapes with an outline.


def person(color: str, radius: float = 0.34) -> Any:
    """A head and shoulders. The first part is the head."""
    head = Circle(radius, color=color, stroke_width=4, fill_color=DARK, fill_opacity=1)
    r = radius
    body = VMobject(color=color, stroke_width=4, fill_color=DARK, fill_opacity=1)
    low = -2.3 * r
    body.set_points(
        np.vstack(
            [
                CubicBezier([-1.5 * r, low, 0], [-1.45 * r, -1.25 * r, 0],
                            [-0.6 * r, -1.2 * r, 0], [0, -1.2 * r, 0]).points,
                CubicBezier([0, -1.2 * r, 0], [0.6 * r, -1.2 * r, 0],
                            [1.45 * r, -1.25 * r, 0], [1.5 * r, low, 0]).points,
            ]
        )
    )  # fmt: skip
    return VGroup(head, body)


def calendar(word: str, color: str = WHITE, width: float = 2.0) -> Any:
    """A page of a calendar: sheet, line, rings, and the word as its last part."""
    height = 0.48 * width
    sheet = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.09 * width / 2,
        stroke_color=color,
        stroke_width=2,
        fill_color=color,
        fill_opacity=1,
    )
    line = Line([-width / 2, 0.29 * height, 0], [width / 2, 0.29 * height, 0], color=BLACK,
                stroke_width=2.5)  # fmt: skip
    rings = VGroup()
    for x in (-0.28 * width, 0.28 * width):
        ring = RoundedRectangle(width=0.045 * width, height=0.24 * height, corner_radius=0.02,
                                stroke_color=BLACK, stroke_width=2.5, fill_color=color,
                                fill_opacity=1)  # fmt: skip
        rings.add(ring.move_to([x, 0.48 * height, 0]))
    text = page_word(word, width).move_to([0, -0.13 * height, 0])
    return VGroup(sheet, line, rings, text)


def page_word(word: str, width: float) -> Any:
    text = words(word, 100, BLACK)
    return text.scale(min(0.30 * width / text.height * 0.72, 0.8 * width / text.width))


def turn_page(page: Any, word: str) -> Any:
    """The word of a page gives way to another one."""
    old = page.submobjects[3]
    new = page_word(word, page[0].width).move_to(old)
    page.submobjects[3] = new
    return AnimationGroup(FadeOut(old, shift=DOWN * 0.15), FadeIn(new, shift=DOWN * 0.15))


def pencil(length: float = 2.6) -> Any:
    """A sharpened pencil that stands on its point at the origin."""
    w, tip = 0.115, 0.42
    sides = VGroup()
    for a, b, tone in ((-1, -0.42, "#ffcf70"), (-0.42, 0.42, "#f4ad3d"), (0.42, 1, "#c07a22")):
        sides.add(Polygon([a * w, tip, 0], [b * w, tip, 0], [b * w, length, 0], [a * w, length, 0],
                          stroke_width=0, fill_color=tone, fill_opacity=1))  # fmt: skip
    wood = Polygon([0, 0, 0], [w, tip, 0], [-w, tip, 0], stroke_width=0, fill_color="#ecd0a6",
                   fill_opacity=1)  # fmt: skip
    lead = Polygon([0, 0, 0], [0.3 * w, 0.3 * tip, 0], [-0.3 * w, 0.3 * tip, 0], stroke_width=0,
                   fill_color="#4a525c", fill_opacity=1)  # fmt: skip
    band = Rectangle(width=2 * w, height=0.2, stroke_width=0, fill_color="#c3cbd2",
                     fill_opacity=1).move_to([0, length + 0.1, 0])  # fmt: skip
    rubber = RoundedRectangle(width=2 * w, height=0.24, corner_radius=0.06, stroke_width=0,
                              fill_color="#e0888f", fill_opacity=1)  # fmt: skip
    return VGroup(sides, wood, lead, band, rubber.move_to([0, length + 0.3, 0]))


# Half the outline of a Staunton queen: height and half width, as shares of the height.
QUEEN = (
    (0.00, 0.232), (0.035, 0.240), (0.075, 0.228), (0.095, 0.196), (0.13, 0.215), (0.165, 0.198),
    (0.195, 0.150), (0.22, 0.164), (0.25, 0.128), (0.32, 0.099), (0.42, 0.078), (0.52, 0.067),
    (0.60, 0.064), (0.635, 0.112), (0.66, 0.128), (0.685, 0.084), (0.71, 0.096), (0.735, 0.078),
    (0.80, 0.090), (0.86, 0.112), (0.905, 0.134),
)  # fmt: skip


def queen(color: str, height: float = 1.4) -> Any:
    """The piece from the side: a turned body, a crown with five points and a ball."""
    right = [np.array([x, y, 0]) * height for y, x in QUEEN]
    crown = [
        np.array([x, y, 0]) * height
        for x, y in ((0.150, 0.955), (0.098, 0.915), (0.072, 0.968), (0.035, 0.918))
    ]
    half = [*right, *crown]
    outline = [*half, *(p * np.array([-1, 1, 1]) for p in reversed(half))]
    body = Polygon(*outline, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.9)
    body.round_corners(0.012 * height)
    rings = VGroup(
        *(
            Line([-x * height, y * height, 0], [x * height, y * height, 0], color=BLACK,
                 stroke_width=2.5)
            for y, x in ((0.095, 0.196), (0.195, 0.150), (0.25, 0.128), (0.62, 0.075),
                         (0.685, 0.084), (0.735, 0.078))
        )
    )  # fmt: skip
    ball = Circle(0.036 * height, color=color, stroke_width=2, fill_color=color, fill_opacity=1)
    return VGroup(body, rings, ball.move_to([0, 0.975 * height, 0])).move_to(ORIGIN)


# The language model as a network.

LAYERS = (5, 7, 7, 7, 5)


def network(color: str, width: float = 4.2, seed: int = 4, drift: float = 0.0) -> Any:
    """Edges first and nodes after them, each in one group for each layer.

    The same seed gives the same model. With `drift` its nodes leave the regular grid.
    """
    chance = random.Random(seed)
    height, last = 0.45 * width, len(LAYERS) - 1
    places = [
        [
            np.array([width * (i / last - 0.5) + chance.uniform(-drift, drift),
                      height * ((j + 0.5) / count - 0.5) + chance.uniform(-drift, drift), 0])
            for j in range(count)
        ]
        for i, count in enumerate(LAYERS)
    ]  # fmt: skip
    edges = VGroup()
    for left, right in pairwise(places):
        layer = VGroup()
        for a in left:
            for b in right:
                weight = chance.random() ** 2.2
                layer.add(Line(a, b, color=color, stroke_width=0.8 + 2.4 * weight,
                               stroke_opacity=0.18 + 0.75 * weight))  # fmt: skip
        edges.add(layer)
    nodes = VGroup(
        *(
            VGroup(*(Circle(0.016 * width, color=color, stroke_width=2.6, fill_color=BLACK,
                            fill_opacity=1).move_to(p) for p in layer))
            for layer in places
        )
    )  # fmt: skip
    return VGroup(edges, nodes)


def as_head(outline: Any, person_: Any) -> Any:
    """The box that turns into a head: a square whose corners are as round as a circle."""
    radius = person_[0].width / 2
    return RoundedRectangle(
        width=2 * radius, height=2 * radius, corner_radius=radius * 0.999,
        color=outline.get_stroke_color(), stroke_width=4, fill_color=DARK, fill_opacity=1,
    ).move_to(person_[0])  # fmt: skip


def talkers(radius: float = 0.62, x: float = 4.6, y: float = 2.5) -> Any:
    """The two people at the sides, large enough to speak."""
    his, hers = person(SENDER, radius), person(LISTENER, radius)
    return VGroup(his.move_to([-x, y, 0]), hers.move_to([x, y, 0]))


def draw_network(model: Any) -> Any:
    """The network appears from left to right."""
    edges, nodes = model
    steps = [Create(nodes[0], lag_ratio=0.1)]
    for layer, column in zip(edges, nodes[1:], strict=True):
        steps.append(AnimationGroup(Create(layer, lag_ratio=0.01), Create(column, lag_ratio=0.1)))
    return LaggedStart(*steps, lag_ratio=0.45)


def think(model: Any, color: str) -> Any:
    """A wave of light through the layers."""
    edges, nodes = model
    steps = []
    for i, column in enumerate(nodes):
        lights = [node.animate(rate_func=there_and_back).set_fill(color, 1) for node in column]
        if i < len(edges):
            flash = edges[i].copy().set_stroke(color, width=2.4, opacity=1)
            lights.append(ShowPassingFlash(flash, time_width=0.6))
        steps.append(AnimationGroup(*lights))
    return LaggedStart(*steps, lag_ratio=0.35)


# Bits.


def bit(value: str, color: str, size: float = 0.27) -> Any:
    """A bit as a square: full for 1, and empty for 0."""
    square = Square(size, stroke_color=color, stroke_width=2.5, fill_color=color)
    return square.set_fill(opacity=1.0 if value == "1" else 0.0)


def bits(values: str, color: str, columns: int, size: float = 0.27, gap: float = 0.07) -> Any:
    strip = VGroup(*(bit(value, color, size) for value in values))
    return strip.arrange_in_grid(cols=columns, buff=gap)


def dim(strip: Any, share: float) -> list[Any]:
    """The bits step back; an empty one stays empty."""
    return [
        square.animate.set_stroke(opacity=share).set_fill(
            opacity=share if square.get_fill_opacity() > 0 else 0
        )
        for square in strip
    ]


def pulse(thing: Any, factor: float = 1.12) -> Any:
    """The thing gets larger for a moment, and keeps its colors."""
    return thing.animate(rate_func=there_and_back).scale(factor)


def glow(outline: Any) -> Any:
    """The line around a thing gets thicker for a moment."""
    return outline.animate(rate_func=there_and_back).set_stroke(width=11)


def fly(things: Sequence[Any], targets: Sequence[Any], lag: float = 0.04, arc: float = 0.0) -> Any:
    """Each thing moves to its target, one after the other."""
    return LaggedStart(
        *(Transform(a, b, path_arc=arc * DEGREES) for a, b in zip(things, targets, strict=True)),
        lag_ratio=lag,
    )
