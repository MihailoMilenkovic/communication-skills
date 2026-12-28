"""Section 7: a language model as the listener with the biggest K.

The chances of the words after "The meeting is on" are the model's own. It has to write
something, so one of them is drawn, and the chance itself is not printed.
"""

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
    Polygon,
    RoundedRectangle,
    TransformFromCopy,
    VGroup,
    Write,
)

from ecmedia.film_minds import load_minds
from ecmedia.manim_alpha import slab, stand
from ecmedia.manim_kit import (
    DARK,
    LISTENER,
    LOSS,
    SENDER,
    SOURCE,
    FilmScene,
    calendar,
    draw_network,
    network,
    on_line,
    person,
    queen,
    think,
    words,
)
from ecmedia.manim_line import frame, needle
from ecmedia.manim_trial import spaced

ORDER = ("Move the meeting", "and tell everyone.")
UNSAID = ("which meeting", "which day", "who is everyone")
BEGUN, DAY = "The meeting is on", " Tuesday"


def screen(width: float, height: float) -> Any:
    return RoundedRectangle(width=width, height=height, corner_radius=0.25, color=LISTENER,
                            stroke_width=5, fill_color=DARK, fill_opacity=1)  # fmt: skip


class BiggestK(FilmScene):
    begins = ("to-these",)
    ends = ("meeting-is-on",)

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        self._writing()
        self._surprise()
        self._memory()
        self.finish()

    def _writing(self) -> None:
        """A person writes to a model that is much larger than they are."""
        self.his = person(SENDER, 0.85).move_to([-4.9, 0.4, 0])
        box = screen(8.0, 7.0).move_to([2.8, 0, 0])
        model = network(LISTENER, 7.0).move_to(box)
        self.go(FadeIn(self.his), Create(box), most=0.7)
        self.go(draw_network(model), most=1.2)
        self.reach("to-these", "writing", 0.6)
        told = VGroup(*(words(row, 46, SENDER) for row in ORDER)).arrange(DOWN, buff=0.2)
        told.move_to([-4.9, -2.5, 0])
        self.go(Write(told[0]), most=0.8)
        self.go(Write(told[1]), think(model, LISTENER), most=1.1)
        self.gone = VGroup(told, model, box)

    def _surprise(self) -> None:
        """The same bill as in the canteen: each word is as high as it is surprising."""
        steps = [s for s in self.minds.sender if s.token.strip()]
        line = spaced([s.token for s in steps], 60, WHITE, -1.6, 13.2)
        self.reach("trained", None, 0.4)
        self.go(FadeOut(self.gone, self.his), most=0.5)
        base, scale = -0.95, 0.24
        bars = VGroup(
            *(
                stand(
                    slab(max(0.2, float(w.width) - 0.06), scale * s.bits, SENDER), w.get_x(), base
                )
                for w, s in zip(line, steps, strict=True)
            )
        )
        self.go(
            LaggedStart(*(Write(w) for w in line), lag_ratio=0.25),
            LaggedStart(*(GrowFromEdge(b, DOWN) for b in bars), lag_ratio=0.25),
            most=2.0,
        )
        self.reach("trained", "average", 0.3)
        law = MathTex(r"\text{average of}\ ", r"\log_2 \frac{1}{q}", font_size=72)
        law[1][-1].set_color(LISTENER)
        law.move_to([0, -2.75, 0])
        self.go(Write(law), most=0.7)
        # The average is one height for all of them, and training brings it down.
        mean = sum(s.bits for s in steps) / len(steps)
        level = DashedLine([-6.7, base + scale * mean, 0], [6.7, base + scale * mean, 0],
                           stroke_width=6).set_z_index(3)  # fmt: skip
        self.go(Create(level), most=0.5)
        self.reach("trained", "small", 0.6)
        lower = [stand(slab(float(b.width), max(0.02, 0.45 * float(b.height)), SENDER), b.get_x(),
                       base) for b in bars]  # fmt: skip
        self.go(*(b.animate.become(low) for b, low in zip(bars, lower, strict=True)),
                level.animate.set_y(base + 0.45 * scale * mean), most=1.3)  # fmt: skip
        self.reach("enormous-k", None, 0.4)
        self.go(FadeOut(line, bars, law, level), most=0.4)

    def _memory(self) -> None:
        """What the model has, and the one thing that only you have."""
        box = screen(8.2, 7.2).move_to([2.7, 0, 0])
        k = MathTex("K", font_size=90, color=LISTENER).move_to([2.7, 1.9, 0])
        self.go(FadeIn(box, self.his), Write(k), most=0.7)
        self.reach("enormous-k", "enormous", 0.2)
        self.go(k.animate.scale(2.6), most=1.0)
        chess = queen("#e8e2d2", 2.6).move_to([0.0, -1.7, 0])
        cross = Polygon(
            [-0.25, 0.75, 0], [0.25, 0.75, 0], [0.25, 0.25, 0], [0.75, 0.25, 0], [0.75, -0.25, 0],
            [0.25, -0.25, 0], [0.25, -0.75, 0], [-0.25, -0.75, 0], [-0.25, -0.25, 0],
            [-0.75, -0.25, 0], [-0.75, 0.25, 0], [-0.25, 0.25, 0], stroke_width=0, fill_color=LOSS,
            fill_opacity=1,
        )  # fmt: skip
        sign = RoundedRectangle(width=2.0, height=2.0, corner_radius=0.2, stroke_width=0,
                                fill_color=WHITE, fill_opacity=1)  # fmt: skip
        hospital = VGroup(sign, cross).move_to([2.5, -1.7, 0])
        car = _car().move_to([5.2, -1.9, 0])
        for thing, cue in ((chess, "chess"), (hospital, "hospitals"), (car, "Volvos")):
            self.reach("chess-volvo", cue, 0.3)
            self.go(FadeIn(thing, shift=0.4 * UP), most=0.6)
        self.reach("not-tuesday", None, 0.1)
        page = calendar("TUESDAY", SENDER, 2.4).move_to([-4.9, 2.55, 0])
        self.go(FadeIn(page, shift=0.3 * UP), most=0.7)
        self.reach("not-tuesday", "calendar", 0.3)
        way = DashedLine(page.get_right() + 0.15 * RIGHT, box.get_left() + 1.05 * UP + 1.5 * UP,
                         color=SENDER, stroke_width=5)  # fmt: skip
        stop = Line([-1.4, 2.0, 0], [-1.4, 3.1, 0], color=LOSS, stroke_width=14).set_z_index(4)
        self.go(Create(way), most=0.6)
        self.go(Create(stop), most=0.3)
        self.close(FadeOut(box, self.his, k, chess, hospital, car, page, way, stop), most=0.6)


def _car() -> Any:
    """A boxy estate car from the side."""
    body = Polygon([-1.3, -0.3, 0], [-1.3, 0.15, 0], [-1.15, 0.2, 0], [-1.05, 0.65, 0],
                   [0.35, 0.65, 0], [0.7, 0.2, 0], [1.25, 0.1, 0], [1.3, -0.3, 0], color=WHITE,
                   stroke_width=4, fill_color="#c0504d", fill_opacity=1)  # fmt: skip
    glass = VGroup(
        *(
            Polygon(*points, stroke_width=0, fill_color="#bfd9e8", fill_opacity=1)
            for points in (
                ([-0.98, 0.22, 0], [-0.9, 0.55, 0], [-0.4, 0.55, 0], [-0.4, 0.22, 0]),
                ([-0.32, 0.22, 0], [-0.32, 0.55, 0], [0.3, 0.55, 0], [0.55, 0.22, 0]),
            )
        )
    )
    wheels = VGroup()
    for x in (-0.75, 0.8):
        tyre = RoundedRectangle(width=0.5, height=0.5, corner_radius=0.249, color=WHITE,
                                stroke_width=4, fill_color="#20262c", fill_opacity=1)  # fmt: skip
        wheels.add(tyre.move_to([x, -0.35, 0]))
    return VGroup(body, glass, wheels)


class Meeting(FilmScene):
    """The next word after "The meeting is on"."""

    begins = ("meeting-is-on",)
    ends = ("big-ones",)

    def construct(self) -> None:
        minds = load_minds(SOURCE / "minds.json")
        found = [(w, p) for w, p in minds.meeting if w.strip().isalpha()]
        if found[0][0] != DAY or round(found[0][1], 2) != 0.12:
            raise ValueError(f"the likeliest word is {found[0]}")
        # Monday and Friday are equally likely to a hundredth; the voice names Monday first.
        order = {DAY: 0, " Monday": 1, " Friday": 2}
        self.words = sorted(found[:7], key=lambda word: order.get(word[0], len(order)))
        self._bars()
        self._draw_one()
        self._a_clear_sentence()
        self.finish()

    def _bars(self) -> None:
        self.line = words(BEGUN, 84).move_to([-1.7, 3.1, 0])
        self.go(Write(self.line), most=1.2)
        self.day = words("Tuesday.", 84)
        self.day.next_to(self.line, RIGHT, buff=0.35)
        # Both have a letter that goes below the line, so their feet are equally low.
        self.day.align_to(self.line, DOWN)
        self.gap = RoundedRectangle(width=float(self.day.width) + 0.3, height=1.0,
                                    corner_radius=0.12,
                                    color=LISTENER, stroke_width=5)  # fmt: skip
        self.gap.move_to([self.day.get_x(), self.line.get_y() - 0.05, 0])
        self.reach("meeting-is-on", "after", 0.2)
        self.go(Create(self.gap), most=0.7)
        base, unit = -2.45, 32.0
        self.columns = VGroup()
        cues = ("Tuesday", "Monday", "Friday")
        for i, (word, chance) in enumerate(self.words):
            x = -5.7 + 1.9 * i
            bar = stand(slab(1.5, unit * chance, LISTENER), x, base)
            share = words(f"{chance:.0%}", 50).next_to(bar, UP, buff=0.12)
            name = words(word.strip(), 34).set_x(x)
            on_line([name], base - 0.5, 34)
            self.columns.add(VGroup(bar, share, name))
            if i < len(cues):
                self.reach("tuesday-twelve", cues[i], 0.2)
                self.go(GrowFromEdge(bar, DOWN), FadeIn(share), Write(name), most=0.6)
        self.go(LaggedStart(*(LaggedStart(GrowFromEdge(c[0], DOWN), FadeIn(c[1:]), lag_ratio=0)
                              for c in self.columns[3:]), lag_ratio=0.2), most=1.0)  # fmt: skip

    def _draw_one(self) -> None:
        """A mark runs over the bars and stops: one of them is drawn."""
        self.reach("draws-one", "draws", 0.3)
        mark = Polygon([-0.2, 0.35, 0], [0.2, 0.35, 0], [0, 0, 0], stroke_width=0, fill_color=WHITE,
                       fill_opacity=1)  # fmt: skip
        spots = [c[1].get_top() + 0.12 * UP for c in self.columns]
        mark.move_to(spots[5], aligned_edge=DOWN)
        self.go(FadeIn(mark), most=0.2)
        for k, seconds in ((2, 0.35), (6, 0.35), (3, 0.35), (0, 0.5)):
            self.go(mark.animate.move_to(spots[k], aligned_edge=DOWN), most=seconds)
        self.go(*(c.animate.set_opacity(0.3) for c in self.columns[1:]), most=0.4)
        self.reach("draws-one", "see", 0.2)
        self.go(TransformFromCopy(self.columns[0][2], self.day), FadeOut(self.gap), most=1.0)
        self.reach("not-printed", None, 0.1)
        self.go(FadeOut(self.columns, mark, shift=0.8 * DOWN), most=1.2)

    def _a_clear_sentence(self) -> None:
        """The day that the person has in mind stays with the person."""
        self.reach("clear-sentence", None, 0.1)
        sentence = VGroup(self.line, self.day)
        self.go(sentence.animate.move_to([0, 2.4, 0]), most=0.7)
        his = person(SENDER, 0.72).move_to([-5.3, -1.0, 0])
        open_ = VGroup(RoundedRectangle(width=3.0, height=1.0, corner_radius=0.14, color=SENDER,
                                        stroke_width=5), words(UNSAID[1], 60, SENDER))  # fmt: skip
        open_.move_to([-2.5, -0.8, 0])
        model = network(LISTENER, 4.4).move_to([4.2, -1.0, 0])
        self.go(FadeIn(his), Create(open_[0]), Write(open_[1]), draw_network(model), most=1.0)
        way = DashedLine([-0.8, -0.8, 0], [0.9, -0.8, 0], color=SENDER, stroke_width=6)
        stop = Line([1.1, -1.7, 0], [1.1, 0.1, 0], color=LOSS, stroke_width=12)
        self.go(Create(way), most=0.5)
        self.go(Create(stop), most=0.3)
        self.reach("clear-sentence", "expected", 0.4)
        frame_ = RoundedRectangle(width=float(self.day.width) + 0.3, height=1.05,
                                  corner_radius=0.12,
                                  color=LISTENER, stroke_width=6)  # fmt: skip
        frame_.move_to([self.day.get_x(), self.line.get_y() - 0.05, 0])
        self.go(think(model, LISTENER), TransformFromCopy(model[1], frame_),
                self.day.animate.set_color(LISTENER), most=1.3)  # fmt: skip
        self.close(FadeOut(sentence, his, open_, model, way, stop, frame_), most=0.6)


class Large(FilmScene):
    """A large model: no rule with an alpha for it, and gaps that only K can fill."""

    begins = ("big-ones",)
    ends = ("so-how-little",)

    def construct(self) -> None:
        model = network(LISTENER, 6.6).move_to([0, 1.2, 0])
        self.go(draw_network(model), most=1.2)
        # The training after the first step: more and more on top of what was there.
        self.reach("big-ones", "lot", 0.3)
        behind = VGroup()
        for n in (1, 2, 3):
            layer = network(LISTENER, 6.6, seed=4 + n).move_to([0.32 * n, 1.2 + 0.3 * n, 0])
            layer.set_stroke(opacity=0.28).set_z_index(-n)
            behind.add(layer)
            self.go(FadeIn(layer, shift=0.3 * DOWN + 0.3 * LEFT), most=0.6)
        self.go(think(model, LISTENER), most=1.6)
        self.reach("big-ones", "needle", 0.4)
        line = VGroup(frame(0.0), needle(0.61, 0.0)).scale(0.42).move_to([-3.6, -2.7, 0])
        self.go(FadeIn(line), most=0.6)
        cross = Line(line.get_corner(DOWN + LEFT), line.get_corner(UP + RIGHT), color=LOSS,
                     stroke_width=10).set_z_index(6)  # fmt: skip
        self.go(Create(cross), most=0.5)
        self.reach("big-ones", "alpha", 0.3)
        unknown = MathTex(r"\alpha = \,?", font_size=120).move_to([3.4, -2.6, 0])
        self.go(Write(unknown), most=0.8)
        self.reach("only-fill", None, 0.2)
        self.go(FadeOut(line, cross, unknown), most=0.5)
        # The holes of an order get their words from the network, and from nowhere else.
        parts = spaced(["Move", " the", " team meeting", " to", " Tuesday", "."], 76, SENDER, -3.0)
        for k in (2, 4):
            parts[k].set_color(LISTENER)
        holes = VGroup(*(RoundedRectangle(width=float(parts[k].width) + 0.2, height=0.95,
                                          corner_radius=0.12, color=LISTENER, stroke_width=5)
                         .move_to([parts[k].get_x(), -2.78, 0]) for k in (2, 4)))  # fmt: skip
        self.go(*(Write(parts[k]) for k in (0, 1, 3, 5)), Create(holes), most=0.9)
        self.reach("only-fill", "what", 0.4)
        self.go(think(model, LISTENER), *(FadeIn(parts[k], shift=1.6 * DOWN) for k in (2, 4)),
                most=1.5)  # fmt: skip
        self.close(FadeOut(model, behind, parts, holes), most=0.6)
        self.finish()
