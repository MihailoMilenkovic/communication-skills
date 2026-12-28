"""Section 5, last part: two numbers for each element are a map, and the map needs the arrows.

The colors belong to the three columns of the periodic table that the voice names. Then the
same page lies in two homes, and one arrow points the other way there.
"""

from itertools import zip_longest
from typing import Any

import numpy as np
from manim import (
    BLACK,
    DOWN,
    LEFT,
    PI,
    RIGHT,
    WHITE,
    Circle,
    Create,
    DashedLine,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    Rotate,
    RoundedRectangle,
    TransformFromCopy,
    VGroup,
    Write,
)

from ecmedia.film_elements import (
    CALCIUM_SAID,
    DENSITY,
    FAMILIES,
    MELTS,
    ZERO_CELSIUS,
    Facts,
    load_facts,
)
from ecmedia.manim_cloud import arrow_to
from ecmedia.manim_kit import (
    LISTENER,
    QUIET,
    SENDER,
    FilmScene,
    person,
    pulse,
    words,
)
from ecmedia.manim_picture import arrow, heads, thought
from ecmedia.manim_props import lump
from ecmedia.manim_sheet import chart, sheet

SCALE, ORIGIN = 1.05, np.array([2.5, -1.15, 0.0])
# The voice names three of each line, and the rest of the line follows at once.
SPOKEN = (
    tuple(("lithium", w) for w in ("Lithium", "sodium", "potassium")),
    tuple(("beryllium", w) for w in ("Beryllium", "magnesium", "calcium")),
    tuple(("fluorine", w) for w in ("Fluorine", "chlorine", "bromine")),
)
# Where the symbol stands from its dot, for the dots that are close together.
LABELS = {
    "Li": (-0.42, 0.0), "K": (-0.36, 0.14), "Rb": (0.46, -0.1),
    "Na": (0.0, -0.4), "Be": (-0.35, 0.28), "Mg": (-0.48, -0.1),
    "Ca": (0.3, -0.36), "Sr": (-0.12, 0.36), "Ba": (0.46, -0.28), "Ra": (0.46, 0.02),
    "F": (0.0, 0.36), "Cl": (-0.4, 0.1), "Br": (-0.4, -0.1), "I": (-0.25, -0.38),
}  # fmt: skip
# The other home shows the crowded part of the map: five dots are too far to the left for it.
PAGE_EDGE, PAGE_SCALE = -5.6, 0.82


def full_page(x: float, y: float) -> Any:
    return ORIGIN + SCALE * np.array([x, y, 0.0])


def half_page(left: float, x: float, y: float) -> Any:
    """A page of half the width, whose frame has its left edge at `left`."""
    return np.array([left + 4.7 + PAGE_SCALE * x, -1.15 + PAGE_SCALE * y, 0.0])


class Map(FilmScene):
    begins = ("on-paper",)
    ends = ("same-page",)

    def construct(self) -> None:
        self.facts: Facts = load_facts()
        self._dots()
        self._families()
        self._columns()
        self._untidy()
        self.finish()

    def _dots(self) -> None:
        facts = self.facts
        self.axes = VGroup(Line(full_page(-7.9, 0), full_page(2.2, 0), color=QUIET),
                           Line(full_page(0, -2.4), full_page(0, 4.5), color=QUIET))  # fmt: skip
        self.axes.set_stroke(width=3, opacity=0.7)
        self.names = VGroup(
            words("first number", 44, QUIET).move_to(full_page(-4.3, 0.3)),
            words("second number", 44, QUIET).move_to(full_page(-1.75, 4.35)),
        )
        self.places = [facts.place(s) for s in facts.symbols]
        self.dots = VGroup()
        pairs = VGroup()
        for i, (x, y) in enumerate(self.places):
            self.dots.add(Dot(full_page(x, y), radius=0.09, color="#8c9dac"))
            # Each dot comes out of the two numbers of its row.
            start = np.array([-6.0 + 0.5 * (i % 2), 3.6 - 0.085 * i, 0])
            pairs.add(Rectangle(width=0.4, height=0.06, stroke_width=0, fill_color=SENDER,
                                fill_opacity=1).move_to(start))  # fmt: skip
        self.dots.set_z_index(2)
        self.go(FadeIn(pairs), Create(self.axes), most=0.8)
        self.reach("on-paper", "point", 0.3)
        order = sorted(range(len(pairs)), key=lambda i: (i * 37) % 85)
        self.go(LaggedStart(*(ReplacementTransform(pairs[i], self.dots[i]) for i in order),
                            lag_ratio=0.05), FadeIn(self.names), most=3.6)  # fmt: skip

        # Nothing says yet which of them belong together.
        self.reach("only-columns", None, 0.1)
        given = sheet(facts.sheet, 1.9, 2.9).move_to([-5.5, 2.15, 0])
        self.go(FadeIn(given), most=0.7)
        self.go(LaggedStart(*(pulse(self.dots[i], 1.8) for i in order), lag_ratio=0.05), most=5.0)
        self.reach("lithium", None, 0.6)
        self.go(FadeOut(given), most=0.4)

    def _families(self) -> None:
        self.links, self.marks = VGroup(), VGroup()
        for (color, symbols), cues in zip(FAMILIES, SPOKEN, strict=True):
            before: Any = None
            for symbol, cue in zip_longest(symbols, cues):
                dot = self.dots[self.facts.at(symbol)]
                spot = dot.get_center()
                dx, dy = LABELS.get(symbol, (0.4, 0.1))
                name = words(symbol, 50, color).move_to(spot + np.array([dx, dy, 0]))
                name.set_stroke(BLACK, width=6, background=True).set_z_index(4)
                if cue is not None:
                    sentence, word = cue
                    self.reach(sentence, word, 0.15)
                moves = [dot.animate.set_color(color).scale(1.6), Write(name)]
                if before is not None:
                    link = Line(before, spot, color=color, stroke_width=7).set_z_index(1)
                    self.links.add(link)
                    moves.append(Create(link))
                self.go(*moves, most=0.35 if cue is not None else 0.2)
                self.marks.add(name)
                before = spot

    def _columns(self) -> None:
        """The three lines of the map are three columns of the periodic table."""
        self.reach("are-columns", None, 0.2)
        board, cells = chart(self.facts, 0.3)
        board.move_to([-4.15, 2.4, 0])
        self.go(FadeOut(self.names), LaggedStart(*(FadeIn(c) for c in board), lag_ratio=0.01),
                most=0.8)  # fmt: skip
        self.reach("are-columns", "columns", 0.0)
        lit = VGroup()
        for color, symbols in FAMILIES:
            now = [cells[s].copy().set_fill(color).set_stroke(color) for s in symbols]
            dots = [self.dots[self.facts.at(s)] for s in symbols]
            # Slowly, one after another, so that the eye can follow each dot to its cell.
            self.go(LaggedStart(*(TransformFromCopy(a, b) for a, b in zip(dots, now, strict=True)),
                                lag_ratio=0.35), most=4.4)  # fmt: skip
            for s, cell in zip(symbols, now, strict=True):
                cells[s] = cell
                lit.add(cell)
        # Once more, each line and its column at the same time.
        for _, symbols in FAMILIES:
            self.go(*(pulse(self.dots[self.facts.at(s)], 1.9) for s in symbols),
                    *(pulse(cells[s], 1.35) for s in symbols), most=0.8)  # fmt: skip
        self.board, self.cells = VGroup(board, lit), cells

    def _untidy(self) -> None:
        facts = self.facts
        self.reach("hydrogen", None, 0.2)
        hydrogen, lithium = (self.dots[facts.at(s)] for s in ("H", "Li"))
        ring = Circle(0.26, stroke_width=6).move_to(hydrogen).set_color(WHITE)
        name = words("H", 56).next_to(ring, DOWN, buff=0.12)
        self.go(Create(ring), Write(name), self.cells["H"].animate.set_fill(WHITE), most=0.8)
        self.reach("hydrogen", "nowhere", 0.2)
        far = DashedLine(ring.get_left(), lithium.get_center() + 0.2 * RIGHT, stroke_width=5)
        self.go(Create(far), most=1.0)
        self.reach("crowd", None, 0.2)
        middle = [self.dots[i] for i, e in enumerate(facts.elements)
                  if e.group is None or 3 <= e.group <= 12]  # fmt: skip
        self.go(FadeOut(ring, name, far), LaggedStart(*(pulse(d, 2.0) for d in middle),
                lag_ratio=0.02), most=1.7)  # fmt: skip
        self.close(FadeOut(self.board, self.marks, self.links), *(
            dot.animate.set_color("#8c9dac").match_width(self.dots[facts.at("Fe")])
            for dot in self.dots), most=0.8)  # fmt: skip


class TwoPages(FilmScene):
    """The same page in two homes, and one arrow that points the other way."""

    begins = ("same-page",)
    ends = ("whose-shadow",)

    def construct(self) -> None:
        self.facts: Facts = load_facts()
        if tuple(round(v, 1) for v in self.facts.place("Ca")) != CALCIUM_SAID:
            raise ValueError("calcium is somewhere else")
        if self.facts.nearest_to(CALCIUM_SAID[0], -CALCIUM_SAID[1]) != "Ir":
            raise ValueError("the reversed message does not land on iridium")
        self._pages()
        self._message()
        self._arrows()
        self._read()
        self._answers()
        self.finish()

    def _pages(self) -> None:
        places = [self.facts.place(s) for s in self.facts.symbols]
        dots = VGroup(*(Dot(full_page(*p), radius=0.09, color="#8c9dac") for p in places))
        axes = VGroup(Line(full_page(-7.9, 0), full_page(2.2, 0), color=QUIET),
                      Line(full_page(0, -2.4), full_page(0, 4.5), color=QUIET))  # fmt: skip
        axes.set_stroke(width=3, opacity=0.7)
        self.add(axes, dots)
        self.left, self.right = -6.95, 0.25
        frames = VGroup(
            *(
                RoundedRectangle(
                    width=6.7, height=5.45, corner_radius=0.12, color=color, stroke_width=4
                ).move_to([x + 3.35, -0.35, 0])
                for x, color in ((self.left, SENDER), (self.right, LISTENER))
            )
        )
        near = [i for i, p in enumerate(places) if p[0] >= PAGE_EDGE]
        far = [i for i in range(len(places)) if i not in near]
        his = VGroup(*(Dot(half_page(self.left, *places[i]), radius=0.07, color="#8c9dac")
                       for i in near))  # fmt: skip
        hers = VGroup(*(d.copy().shift((self.right - self.left) * RIGHT) for d in his))
        people = VGroup(person(SENDER, 0.36).move_to([-6.4, 3.2, 0]),
                        person(LISTENER, 0.36).move_to([6.4, 3.2, 0]))  # fmt: skip
        self.go(*(ReplacementTransform(dots[i], d) for i, d in zip(near, his, strict=True)),
                FadeOut(axes, *(dots[i] for i in far)), Create(frames[0]), FadeIn(people[0]),
                most=1.3)  # fmt: skip
        self.reach("same-page", "same", 0.0)
        self.go(
            LaggedStart(
                *(TransformFromCopy(a, b) for a, b in zip(his, hers, strict=True)), lag_ratio=0.02
            ),
            Create(frames[1]),
            FadeIn(people[1]),
            most=1.8,
        )
        self.page = VGroup(frames, his, hers, people)

    def _message(self) -> None:
        self.reach("a-lump", "lump", 0.4)
        self.metal = lump(dull=True).scale(0.46).move_to([-5.2, 3.1, 0])
        self.go(FadeIn(self.metal, scale=0.5), most=0.8)
        self.reach("two-numbers", None, 0.1)
        said = MathTex(f"({CALCIUM_SAID[0]},\\ {CALCIUM_SAID[1]})", font_size=80, color=SENDER)
        said.move_to([-2.5, 3.1, 0])
        self.go(Write(said), most=1.0)
        self.said = said.copy().move_to([2.4, 3.1, 0]).set_color(WHITE)
        self.go(TransformFromCopy(said, self.said, path_arc=-0.5), most=1.2)
        self.first_said = said

    def _pair(self, left: float, color: str, up: float) -> Any:
        """The two arrows of a page, with a mark at one unit of each."""
        middle = half_page(left, 0, 0)
        pair = VGroup(arrow_to(middle, half_page(left, 2.1, 0), color),
                      arrow_to(middle, half_page(left, 0, 2.1 * up), color))  # fmt: skip
        ticks = VGroup()
        for x, y in ((1, 0), (0, up)):
            spot = half_page(left, x, y)
            side = np.array([0.1 * (x == 0), 0.1 * (y == 0), 0])
            ticks.add(Line(spot - side, spot + side, stroke_width=5))
        return VGroup(*pair, ticks[0], ticks[1]).set_z_index(3)

    def _arrows(self) -> None:
        self.reach("need-arrows", "arrows", 0.4)
        self.mine = self._pair(self.left, SENDER, 1)
        self.yours = self._pair(self.right, LISTENER, 1)
        self.go(*(LaggedStart(*(FadeIn(a, scale=0.4) for a in p), lag_ratio=0.2)
                  for p in (self.mine, self.yours)), most=1.2)  # fmt: skip
        self.reach("which-line", "line", 0.5)
        rays = VGroup()
        for left, color in ((self.left, SENDER), (self.right, LISTENER)):
            for a, b in (((-5.6, 0), (2.3, 0)), ((0, -2.3), (0, 4.5))):
                rays.add(DashedLine(half_page(left, *a), half_page(left, *b), color=color,
                                    stroke_width=4))  # fmt: skip
        self.go(Create(rays), most=1.0)
        # The second arrow turns over and back: both ends are right.
        self.reach("which-end", None, 0.2)
        middle = half_page(self.left, 0, 0)
        for angle in (PI, PI):
            self.go(Rotate(VGroup(self.mine[1], self.mine[3]), angle, about_point=middle), most=1.1)
        self.reach("opposite", "second", 0.4)
        self.go(Rotate(VGroup(self.yours[1], self.yours[3]), PI,
                       about_point=half_page(self.right, 0, 0)), most=1.4)  # fmt: skip
        self.reach("opposite", "ways", 0.0)
        self.go(FadeOut(rays), most=0.5)

    def _read(self) -> None:
        """She goes along her own arrows, and lands next to a dot."""
        self.reach("along-yours", None, 0.1)
        x, y = CALCIUM_SAID
        start, turn, stop = (half_page(self.right, *p) for p in ((0, 0), (x, 0), (x, -y)))
        walk = VGroup(Line(start, turn, stroke_width=10), Line(turn, stop, stroke_width=10))
        walk.set_z_index(4)
        self.go(Create(walk[0]), most=0.7)
        self.reach("along-yours", "half", 0.3)
        self.go(Create(walk[1]), most=1.2)
        ring = Circle(0.22, color=WHITE, stroke_width=6).move_to(stop)
        self.go(Create(ring), most=0.5)
        self.walk = VGroup(walk, ring)

    def _found(self, symbol: str, name: str, left: float, color: str) -> Any:
        """A dot with its name beside the page's second arrow."""
        spot = half_page(left, *self.facts.place(symbol))
        dot = Dot(spot, radius=0.14, color=color).set_z_index(5)
        text = words(name, 60, color)
        text.move_to([left + 1.6, spot[1], 0]).set_stroke(BLACK, width=22, background=True)
        line = Line(text.get_right() + 0.12 * RIGHT, spot + 0.2 * LEFT, color=color, stroke_width=4)
        return VGroup(dot, text, line).set_z_index(5)

    def _answers(self) -> None:
        facts = self.facts
        self.reach("iridium", None, 0.2)
        hers = self._found("Ir", "iridium", self.right, LISTENER)
        bar = lump(dull=False).scale(0.46).move_to([5.15, 3.1, 0])
        self.go(FadeIn(hers[0], scale=2), Write(hers[1]), Create(hers[2]), FadeIn(bar), most=0.9)
        self.reach("twice-lead", None, 0.1)
        heavy, lead = (facts.measured(s, DENSITY) for s in ("Ir", "Pb"))
        melts = facts.measured("Ir", MELTS) - ZERO_CELSIUS
        told = VGroup(words(f"{heavy:.1f} g/cm\u00b3, and lead {lead:.1f}", 44, LISTENER),
                      words(f"melts at {melts:,.0f} \u00b0C", 44, LISTENER))  # fmt: skip
        for text in told:
            text.move_to([self.right + 3.35, -3.55, 0])
        self.go(Write(told[0]), most=0.9)
        self.reach("twice-lead", "melts", 0.2)
        self.go(ReplacementTransform(told[0], told[1]), most=0.9)
        self.reach("calcium", "calcium", 0.3)
        mine = self._found("Ca", "calcium", self.left, SENDER)
        self.go(FadeIn(mine[0], scale=2), Write(mine[1]), Create(mine[2]),
                pulse(self.metal, 1.25), most=0.9)  # fmt: skip
        # The picture of the film: two numbers go across, and two metals come out.
        self.reach("real-element", None, 0.1)
        self.go(FadeOut(self.page, self.first_said, self.said, self.mine, self.yours, self.walk,
                        hers, mine, told[1]), most=0.4)  # fmt: skip
        pair = heads()
        things = VGroup(thought(lump(dull=True), pair[0][0]), thought(lump(dull=False), pair[1][0]))
        sent = VGroup(*(MathTex(str(v), font_size=90) for v in CALCIUM_SAID)).arrange(
            DOWN, buff=0.3
        )
        sent.move_to([0, pair[0][0].get_y() + 0.4, 0])
        way = arrow().next_to(sent, DOWN, buff=0.35)
        self.go(*(Create(p, lag_ratio=0.4) for p in pair),
                ReplacementTransform(self.metal, things[0]), ReplacementTransform(bar, things[1]),
                Write(sent), Create(way), most=1.0)  # fmt: skip
        self.close(FadeOut(pair, things, sent, way), most=0.4)
