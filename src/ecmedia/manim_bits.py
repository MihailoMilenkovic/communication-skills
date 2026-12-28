"""Section 6: whose error it is, and what it is wanted for.

For somebody who knows the elements around the missing one, much less is left to send, and
for somebody with another question another direction counts.
"""

from dataclasses import replace
from typing import Any

import numpy as np
from manim import (
    BLACK,
    DOWN,
    LEFT,
    UP,
    WHITE,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Group,
    GrowFromEdge,
    LaggedStart,
    Line,
    MoveAlongPath,
    Rectangle,
    Square,
    TransformFromCopy,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
)

from ecmedia.film_elements import FURNACE, bits_at, level_for, load_facts
from ecmedia.manim_alpha import slab, stand
from ecmedia.manim_cloud import PALE, Cloud, View, arrow_to
from ecmedia.manim_kit import (
    LISTENER,
    QUIET,
    SENDER,
    FilmScene,
    on_line,
    person,
    pulse,
    words,
)
from ecmedia.manim_picture import thought
from ecmedia.manim_sheet import COLUMNS, SHORT_NAMES, chart, sheet

HIDDEN = "Ga"
# The error with two directions, as the voice says it: 18% of the whole.
LEFT_OVER = 0.18


class Whose(FilmScene):
    """One missing element: what is left to send to somebody who knows its neighbors."""

    begins = ("whose-shadow",)
    ends = ("want-for",)

    def construct(self) -> None:
        facts = self.facts = load_facts()
        left = LEFT_OVER * float(facts.spreads.sum())
        self.nothing, self.around = facts.spreads, facts.spreads_from_neighbors
        self.levels = (level_for(self.nothing, left), level_for(self.around, left))
        self.bits = tuple(bits_at(s, level) for s, level in
                          zip((self.nothing, self.around), self.levels, strict=True))  # fmt: skip
        if [round(v, 2) for v in (*self.levels, *self.bits)] != [0.24, 0.37, 4.33, 0.95]:
            raise ValueError(f"the lines are at {self.levels} and cost {self.bits}")
        self._nothing()
        self._missing()
        self._two_readers()
        self.finish()

    def _nothing(self) -> None:
        """The cloud and its shadow, and a listener with an empty head."""
        view = View(turn=0.3, drops=1.0, scale=0.62, middle=(-1.3, 0.35), arrow=(1.0, 0.0, 0.0))
        cloud = Cloud(self.facts.along[:, :3], view)
        cloud.moving.add(cloud.strip)
        self.go(FadeIn(cloud.whole, cloud.strip), most=0.8)
        self.go(cloud.to(replace(view, turn=0.55)), most=2.6)
        reader = person(LISTENER, 1.25).move_to([5.1, 0.4, 0])
        ask = words("?", 130, LISTENER).move_to(reader[0])
        self.reach("knows-nothing", None, 0.1)
        self.go(FadeIn(reader), Write(ask), most=0.9)
        self.go(cloud.to(replace(view, turn=0.3)), most=2.4)
        self.reach("one-missing", None, 0.4)
        self.go(FadeOut(cloud.whole, cloud.strip, reader, ask), most=0.4)

    def _missing(self) -> None:
        """One covered cell, its neighbors, their average, and the seven leftovers."""
        facts = self.facts
        board, cells = chart(facts, 0.5)
        board.move_to([0, 1.55, 0])
        names = {s: words(s, 28).move_to(cells[s]) for s in (*facts.filled_from(HIDDEN), HIDDEN)}
        self.go(LaggedStart(*(FadeIn(c) for c in board), lag_ratio=0.005), most=0.7)
        self.reach("one-missing", "missing", 0.3)
        hole = Square(0.52, color=SENDER, stroke_width=6, fill_color=BLACK, fill_opacity=1)
        hole.move_to(cells[HIDDEN])
        ask = words("?", 40, SENDER).move_to(hole)
        self.go(FadeIn(hole, scale=1.8), Write(ask), most=0.6)
        self.reach("one-missing", "ones", 0.2)
        around = facts.filled_from(HIDDEN)
        self.go(*(cells[s].animate.set_fill(LISTENER) for s in around),
                *(FadeIn(names[s].set_color(BLACK)) for s in around), most=0.7)  # fmt: skip
        rows = [facts.at(s) for s in around]
        strips = Group()
        labels = VGroup()
        for n, i in enumerate(rows):
            strip = sheet(facts.sheet[i : i + 1], 9.1, 0.5).move_to([0.4, -1.55 - 0.56 * n, 0])
            strips.add(strip)
            labels.add(words(around[n], 46, LISTENER).next_to(strip, LEFT, buff=0.25))
        self.reach("their-average", None, 0.1)
        self.go(*(FadeIn(s, target_position=cells[a].get_center(), scale=0.1) for s, a in
                  zip(strips, around, strict=True)), FadeIn(labels), most=1.0)  # fmt: skip
        guess = facts.sheet[rows].mean(0)
        mean = sheet(guess[None, :], 9.1, 0.62).move_to([0.4, -1.75, 0])
        self.reach("their-average", "average", 0.2)
        self.go(*(s.animate.move_to(mean).set_opacity(0.3) for s in strips), FadeOut(labels),
                FadeIn(mean), most=1.2)  # fmt: skip
        self.remove(strips, *strips)
        self.reach("their-average", "send", 0.4)
        zero = Line([-4.2, -3.0, 0], [5.0, -3.0, 0], color=QUIET, stroke_width=3)
        misses = VGroup()
        for j in range(COLUMNS):
            miss = float(facts.sheet[facts.at(HIDDEN), j] - guess[j])
            bar = slab(0.36, max(0.02, 0.8 * abs(miss)), SENDER)
            x = 0.4 - 4.55 + 1.3 * (j + 0.5)
            misses.add(bar.move_to([x, -3.0, 0], aligned_edge=DOWN if miss > 0 else UP))
        self.go(Create(zero), LaggedStart(*(GrowFromEdge(m, DOWN) for m in misses), lag_ratio=0.1),
                most=1.1)  # fmt: skip
        self.go(*(TransformFromCopy(m, hole) for m in misses), most=1.0)
        self.reach("fewer-bits", None, 0.4)
        self.go(FadeOut(board, hole, ask, *(names[s] for s in around), mean, zero, misses),
                most=0.4)  # fmt: skip

    def _two_readers(self) -> None:
        """The same quality for two listeners: one bar is less than a quarter of the other."""
        unit = 8.2 / self.bits[0]
        rows = VGroup()
        for y, many, name, color in ((1.75, self.bits[0], "knows nothing about it", WHITE),
                                     (-1.85, self.bits[1], "knows the ones around it",
                                      LISTENER)):  # fmt: skip
            reader = person(color, 0.95).move_to([-5.6, y, 0])
            inside = (words("?", 90, color).move_to(reader[0]) if many == self.bits[0]
                      else thought(chart(self.facts, 0.3)[0], reader[0], 0.42))  # fmt: skip
            bar = slab(unit * many, 0.95, SENDER).move_to([-3.9, y - 0.25, 0], aligned_edge=LEFT)
            text = words(name, 56, color).move_to([0, y + 0.75, 0]).align_to(bar, LEFT)
            rows.add(VGroup(reader, inside, bar, text))
        for row, word in zip(rows, ("same", "less"), strict=True):
            self.reach("fewer-bits", word, 0.5)
            self.go(FadeIn(row[:2]), Write(row[3]), GrowFromEdge(row[2], LEFT), most=1.2)
        self.close(FadeOut(rows), most=0.5)


class Furnace(FilmScene):
    """Another question, and another arrow."""

    begins = ("want-for",)
    ends = ("tishby",)

    def construct(self) -> None:
        facts = self.facts = load_facts()
        wide, high, y = 3.0, 6.3, 0.35
        whole = sheet(facts.sheet, wide, high).move_to([-5.2, y, 0])
        self.go(FadeIn(whole), most=0.7)
        self.points = facts.along[:, :3]
        self.view = View(turn=-0.42, tilt=0.3, scale=0.72, middle=(0.55, 0.5))
        dots = VGroup(*(Dot(self.view.place(p), radius=0.07, color=PALE, fill_opacity=0.7)
                        for p in self.points))  # fmt: skip
        self.middle = self.view.place((0.0, 0.0, 0.0))
        first = arrow_to(self.middle, self.view.place((5.0, 0.0, 0.0)), SENDER).set_z_index(3)
        self.go(LaggedStart(*(FadeIn(d) for d in dots), lag_ratio=0.02), FadeIn(first), most=1.2)
        self.reach("furnace", "melt", 0.4)
        axes = facts.arrows[:3].T
        columns, lines = Group(), VGroup()
        step = wide / COLUMNS
        for j in FURNACE:
            x = -5.2 - wide / 2 + step * (j + 0.5)
            columns.add(sheet(facts.sheet[:, [j]], step, high).move_to([x, y, 0]))
            lines.add(Line(self.middle, self.view.place(axes[j] * 6.4), color=LISTENER,
                           stroke_width=6))  # fmt: skip
        names = words(", ".join(SHORT_NAMES[j] for j in FURNACE), 46, LISTENER)
        names.move_to([0, -3.3, 0]).align_to([-6.9, 0, 0], LEFT)
        self.go(whole.animate.set_opacity(0.25), Write(names), most=0.6)
        for k, cue in enumerate(("melt", "boil", "dense")):
            self.reach("furnace", cue, 0.3)
            self.go(FadeIn(columns[k]), Create(lines[k]), most=0.6)
        self._meters(first)
        self.close(FadeOut(whole, columns, dots, lines, names, self.arrow, self.meters,
                           self.ghost), most=0.6)  # fmt: skip
        self.finish()

    def _level(self, arrow: Any) -> Any:
        """How much the arrow answers about the furnace, and about all seven columns."""
        made = VGroup()
        for x, columns, color, name in (
            (4.9, FURNACE, LISTENER, "furnace"), (6.3, tuple(range(COLUMNS)), WHITE, "all 7")
        ):  # fmt: skip
            share = self.facts.answers(arrow, columns)
            frame = Rectangle(width=0.98, height=5.08, stroke_width=4).move_to([x, 0.75, 0])
            bar = stand(slab(0.9, 5.0 * share, color), x, -1.75)
            made.add(VGroup(bar, frame, words(name, 46, color).move_to([x, -2.3, 0])))
        return made

    def _meters(self, first: Any) -> None:
        facts = self.facts
        start, best = facts.arrows[0], facts.furnace_arrow
        self.meters, self.arrow = self._level(start), first
        self.reach("seventy-eight", None, 0.2)
        self.go(FadeIn(self.meters), most=1.0)
        self.reach("ninety-two-turn", None, 0.1)
        self.ghost = arrow_to(self.middle, self.view.place((5.0, 0.0, 0.0)), QUIET)
        self.ghost.set_opacity(0.5)
        self.add(self.ghost)

        def turn(_: Any, alpha: float) -> None:
            now = start * (1 - alpha) + best * alpha
            now = now / np.linalg.norm(now)
            tip = self.view.place(np.asarray(facts.arrows[:3] @ now) * 5.0)
            self.arrow.become(arrow_to(self.middle, tip, SENDER)).set_z_index(3)
            self.meters.become(self._level(now))

        self.go(UpdateFromAlphaFunc(VGroup(self.arrow, self.meters), turn), most=1.9)
        self.go(pulse(self.meters[0], 1.1), most=0.8)


class Bottleneck(FilmScene):
    """What I know, as few bits as can be, and what you want to find out."""

    begins = ("tishby",)
    ends = ("to-these",)

    TOP, HIGH = 2.55, 4.3

    def construct(self) -> None:
        facts = load_facts()
        middle = self.TOP - self.HIGH / 2
        name = words("Naftali Tishby, Fernando Pereira, William Bialek, 1999", 46)
        name.move_to([0, 3.5, 0])
        whole = sheet(facts.sheet, 3.0, self.HIGH).move_to([-5.1, middle, 0])
        self.go(FadeIn(whole), Write(name), most=1.4)
        x = words("what I know", 50, SENDER).set_x(-5.1)
        t = words("what I say", 50).set_x(0)
        y = words("what you ask", 50, LISTENER).set_x(4.8)
        on_line([x, t, y], -2.4, 50)
        self.neck = self.HIGH
        self.bar = Rectangle(width=0.8, height=self.neck, stroke_width=0, fill_color=WHITE,
                             fill_opacity=1).move_to([0, middle, 0])  # fmt: skip
        self.reach("tishby", "general", 0.4)
        self.left = self._rays(-3.5, -0.45, SENDER, narrow_right=True)
        self.go(LaggedStart(*(Create(r) for r in self.left), lag_ratio=0.02), Write(x), most=1.2)
        self.go(FadeIn(self.bar), Write(t), most=0.6)
        self.reach("bottleneck", "little", 0.3)
        few = words("few bits in", 62, SENDER).set_x(-2.6)
        many = words("many answers out", 62, LISTENER).set_x(2.6)
        on_line([few, many], -3.5, 62)
        self.go(self._squeeze(0.62), Write(few), most=1.4)
        self._flow(self.left, SENDER, 1.0)
        self.reach("bottleneck", "much", 0.3)
        self.right = self._rays(0.45, 3.7, LISTENER, narrow_right=False)
        asked = sheet(facts.sheet[:, FURNACE], 2.0, self.HIGH).move_to([4.8, middle, 0])
        frame = Rectangle(width=2.12, height=self.HIGH + 0.12, color=LISTENER, stroke_width=6)
        frame.move_to(asked)
        self.go(LaggedStart(*(Create(r) for r in self.right), lag_ratio=0.02), Write(many),
                most=1.2)  # fmt: skip
        self.go(FadeIn(asked), Create(frame), Write(y), most=0.8)
        self._flow(self.right, LISTENER, 1.2)
        # Without the question there is nothing to keep.
        self.reach("cant-start", None, 0.1)
        ask = words("?", 170, LISTENER).move_to(frame)
        self.go(FadeOut(asked, self.right), Write(ask), whole.animate.set_opacity(0.3),
                self.left.animate.set_stroke(opacity=0.12), self.bar.animate.set_opacity(0.3),
                many.animate.set_opacity(0.3), most=1.0)  # fmt: skip
        self.reach("cant-start", "told", 0.2)
        self.go(pulse(ask, 1.2), most=0.9)
        self.close(FadeOut(name, whole, x, t, y, self.left, self.bar, few, many, ask, frame),
                   most=0.6)  # fmt: skip
        self.finish()

    def _rays(self, a: float, b: float, color: str, narrow_right: bool) -> Any:
        rays, middle = VGroup(), self.TOP - self.HIGH / 2
        for i in range(43):
            far = self.HIGH * ((i + 0.5) / 43 - 0.5)
            near = far * self.neck / self.HIGH
            ends = (far, near) if narrow_right else (near, far)
            rays.add(Line([a, middle + ends[0], 0], [b, middle + ends[1], 0], color=color,
                          stroke_width=2, stroke_opacity=0.55))  # fmt: skip
        return rays

    def _squeeze(self, neck: float) -> Any:
        start, middle = self.neck, self.TOP - self.HIGH / 2

        def move(_: Any, alpha: float) -> None:
            self.neck = start + (neck - start) * alpha
            self.bar.stretch_to_fit_height(self.neck).move_to([0, middle, 0])
            self.left.become(self._rays(-3.5, -0.45, SENDER, narrow_right=True))

        return UpdateFromAlphaFunc(VGroup(self.bar, self.left), move)

    def _flow(self, rays: Any, color: str, seconds: float) -> None:
        """Some dots go along the rays."""
        chosen = rays[::4]
        dots = [Dot(r.get_start(), radius=0.08, color=color) for r in chosen]
        self.go(LaggedStart(*(MoveAlongPath(d, r) for d, r in zip(dots, chosen, strict=True)),
                            lag_ratio=0.08), most=seconds)  # fmt: skip
        self.go(*(FadeOut(d) for d in dots), most=0.2)
