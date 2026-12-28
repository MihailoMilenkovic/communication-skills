"""Section 5: seven facts make a point, and an arrow catches a shadow.

The cloud has seven dimensions; the picture shows the three widest of them, which hold 91% of
it. All lengths in the picture are true in those three. The meter counts in all seven: the
share of the sheet that is known from how far each element is along the arrow.
"""

from dataclasses import dataclass, field, replace
from math import cos, sin
from typing import Any

import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Arrow,
    Circle,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    RightAngle,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
    linear,
    smooth,
)

from ecmedia.film_elements import Array, Facts, load_facts
from ecmedia.manim_alpha import slab
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    FilmScene,
    words,
)
from ecmedia.manim_sheet import CHLORINE, COLUMNS, SHORT_NAMES

# An arrow that catches a seventh of the sheet, as an arrow in any direction does on average.
ANY_ARROW = (0.2, 0.473, 0.858)
FIRST_ARROW = (0.45, 0.6, 0.66)
HERO = "Cs"
PALE = "#c3d0da"
SECOND, THIRD = "#ffc58c", "#ffe3c4"
LONG = 2.9


def unit(vector: Any) -> Array:
    v = np.asarray(vector, dtype=np.float64)
    return np.asarray(v / np.linalg.norm(v))


@dataclass(frozen=True)
class View:
    """From where the cloud is seen, and what is drawn on it."""

    turn: float = 0.35
    tilt: float = 0.24
    scale: float = 0.8
    middle: tuple[float, float] = (0.75, 0.35)
    arrow: tuple[float, float, float] = FIRST_ARROW
    # How long the arrow and the drops are, and how much of the first direction is taken out.
    grown: float = 1.0
    drops: float = 0.0
    squash: float = 0.0
    second: tuple[float, float, float] = (0.0, -0.45, 0.89)
    long_second: float = 0.0
    long_third: float = 0.0

    def place(self, p: Any) -> Any:
        """Where a point is in the picture."""
        across = p[0] * cos(self.turn) + p[2] * sin(self.turn)
        back = p[0] * sin(self.turn) - p[2] * cos(self.turn)
        up = p[1] * cos(self.tilt) + back * sin(self.tilt)
        size = self.scale / (1 + 0.028 * back * cos(self.tilt))
        return np.array([self.middle[0] + across * size, self.middle[1] + up * size, 0.0])

    def toward(self, other: "View", alpha: float) -> "View":
        """A view between this one and another one."""
        mixed: dict[str, Any] = {}
        for name in self.__dataclass_fields__:
            a, b = getattr(self, name), getattr(other, name)
            if isinstance(a, tuple):
                mixed[name] = tuple(x + (y - x) * alpha for x, y in zip(a, b, strict=True))
            else:
                mixed[name] = a + (b - a) * alpha
        return View(**mixed)


def arrow_to(start: Any, stop: Any, color: str) -> Any:
    if float(np.linalg.norm(stop - start)) < 0.05:
        return VGroup()
    return Arrow(
        start,
        stop,
        buff=0,
        color=color,
        stroke_width=9,
        tip_length=0.32,
        max_tip_length_to_length_ratio=0.4,
        max_stroke_width_to_length_ratio=20,
    )


@dataclass
class Cloud:
    """The 85 points with the arrows and the drops; `show` draws it for a view."""

    points: Array
    view: View
    drops: Any = field(default_factory=VGroup)
    feet: Any = field(default_factory=VGroup)
    dots: Any = field(default_factory=VGroup)
    line: Any = field(default_factory=VGroup)
    arrows: Any = field(default_factory=VGroup)
    # Dots on a line below the cloud: the shadow alone.
    strip: Any = field(default_factory=VGroup)
    # What is in the picture: the cloud, and the strip where a scene adds it.
    moving: Any = field(default_factory=VGroup)

    def __post_init__(self) -> None:
        for _ in self.points:
            self.drops.add(Line([0, 0, 0], [0.1, 0, 0], color=QUIET, stroke_width=2))
            self.feet.add(Dot(radius=0.055, color=SENDER))
            self.dots.add(Dot(radius=0.085, color=PALE))
            self.strip.add(Dot(radius=0.1, color=SENDER, fill_opacity=0.55))
        self.line = Line([0, 0, 0], [1, 0, 0], color=SENDER, stroke_width=3, stroke_opacity=0.6)
        self.dots.set_z_index(2)
        self.arrows.set_z_index(3)
        self.moving = VGroup(self.whole)
        self.show(self.view)

    @property
    def whole(self) -> Any:
        return VGroup(self.line, self.drops, self.feet, self.dots, self.arrows)

    def show(self, view: View) -> None:
        self.view = view
        w = unit(view.arrow)
        far = self.points @ w
        points = self.points - view.squash * np.outer(far, w)
        middle = view.place((0.0, 0.0, 0.0))
        self.line.put_start_and_end_on(view.place(-6.6 * w), view.place(4.8 * w))
        self.line.set_stroke(opacity=0.6 * min(1.0, view.grown) * (1 - view.squash))
        shadow = far * (1 - view.long_second)
        shadow = shadow + view.long_second * (self.points @ unit(view.second))
        for i, p in enumerate(points):
            here = view.place(p)
            self.dots[i].move_to(here)
            foot = view.place(p + (w * far[i] - p) * view.drops)
            if view.drops > 0.01:
                self.drops[i].put_start_and_end_on(here, foot + np.array([0.001, 0, 0]))
            self.drops[i].set_stroke(opacity=0.8 * (view.drops > 0.01))
            self.feet[i].move_to(foot).set_opacity(min(1.0, 2 * view.drops))
            self.strip[i].move_to([view.middle[0] + view.scale * shadow[i], -3.55, 0])
        self.arrows.become(VGroup(
            arrow_to(middle, view.place(w * LONG * view.grown), SENDER),
            arrow_to(middle, view.place(unit(view.second) * 2.46 * view.long_second), SECOND),
            arrow_to(middle, view.place(np.array([0, 0, 0.7 * LONG * view.long_third])), THIRD),
        ))  # fmt: skip
        self.arrows.set_z_index(3)

    def to(self, *stops: View) -> Any:
        """The cloud goes through these views, one after the other."""
        start = self.view

        def move(_: Any, alpha: float) -> None:
            place = min(alpha, 0.99999) * len(stops)
            k = int(place)
            before = start if k == 0 else stops[k - 1]
            self.show(before.toward(stops[k], smooth(place - k)) if alpha < 1 else stops[-1])

        return UpdateFromAlphaFunc(self.moving, move, rate_func=linear)


def triangle(view: View, p: Array) -> Any:
    """The long side, the way along the arrow, and the miss, for one point of the cloud."""
    w = unit(view.arrow)
    middle, true = view.place((0.0, 0.0, 0.0)), view.place(p)
    foot = view.place(w * float(p @ w))
    return VGroup(
        Line(middle, true, color=WHITE, stroke_width=9),
        Line(middle, foot, color=SENDER, stroke_width=11),
        Line(foot, true, color=LOSS, stroke_width=9),
        Dot(true, radius=0.15), Dot(foot, radius=0.15, color=LISTENER), Dot(middle, radius=0.12),
    ).set_z_index(5)  # fmt: skip


TRIANGLE_VIEW = View(turn=0.55, scale=0.8, drops=1.0)


class Point(FilmScene):
    begins = ("a-point",)
    ends = ("right-triangle",)

    def construct(self) -> None:
        self.facts: Facts = load_facts()
        self._seven_steps()
        self._arrow()
        self._miss()
        self.finish()

    def _seven_steps(self) -> None:
        """The seven numbers of chlorine as seven steps along seven axes."""
        view = View(turn=0.35, scale=1.15, middle=(0.0, -0.3))
        axes = self.facts.arrows[:3].T
        middle = view.place((0.0, 0.0, 0.0))
        lines, names = VGroup(), VGroup()
        for j in range(COLUMNS):
            tip = view.place(axes[j] * 3.2)
            lines.add(Line(middle, tip, color=QUIET, stroke_width=4))
            way = (tip - middle) / np.linalg.norm(tip - middle)
            names.add(words(SHORT_NAMES[j], 44, QUIET).move_to(tip + 0.45 * way))
        self.apart(names)
        note = words("7 dimensions, drawn in 3", 40, QUIET).move_to([0, -3.7, 0])
        note.align_to([-6.9, 0, 0], LEFT)
        self.note = note
        self.go(LaggedStart(*(Create(line) for line in lines), lag_ratio=0.1), FadeIn(names, note),
                most=1.0)  # fmt: skip
        values = self.facts.sheet[self.facts.at(CHLORINE)]
        spot, steps = np.zeros(3), VGroup()
        for j in range(COLUMNS):
            there = spot + axes[j] * float(values[j])
            step = Line(view.place(spot), view.place(there), color=SENDER, stroke_width=8)
            self.go(Create(step), names[j].animate.set_color(SENDER), most=0.27)
            steps.add(step)
            spot = there
        dot = Dot(view.place(spot), radius=0.17).set_z_index(3)
        name = words("chlorine", 56).next_to(dot, LEFT, buff=0.25)
        self.go(FadeIn(dot, scale=2), Write(name), most=0.5)
        # The same point among the others.
        self.reach("arrow-idea", None, 0.2)
        self.cloud = Cloud(self.facts.along[:, :3], View(grown=0.0))
        home = self.cloud.dots[self.facts.at(CHLORINE)]
        rest = VGroup(*(d for d in self.cloud.dots if d is not home))
        self.go(FadeOut(lines, names, steps, name), most=0.35)
        self.go(ReplacementTransform(dot, home),
                LaggedStart(*(FadeIn(d) for d in rest), lag_ratio=0.02), most=1.0)  # fmt: skip

    @staticmethod
    def apart(names: Any) -> None:
        """Move names that lie on each other up and down until each has room."""
        for _ in range(60):
            for i, a in enumerate(names):
                for b in names[i + 1 :]:
                    wide = 0.5 * (a.width + b.width) + 0.15 - abs(a.get_x() - b.get_x())
                    high = 0.55 - abs(a.get_y() - b.get_y())
                    if wide > 0 and high > 0:
                        way = 1.0 if a.get_y() >= b.get_y() else -1.0
                        a.shift(0.5 * way * high * UP)
                        b.shift(-0.5 * way * high * UP)

    def _arrow(self) -> None:
        self.reach("arrow-idea", "arrow", 0.3)
        self.add(self.cloud.whole)
        self.go(self.cloud.to(replace(self.cloud.view, grown=1.0)), most=1.0)
        self.reach("arrow-idea", "far", 0.5)
        self.go(self.cloud.to(TRIANGLE_VIEW), most=1.9)

    def _miss(self) -> None:
        """The listener goes the same way along the arrow, and stands there."""
        self.reach("go-that-far", None, 0.1)
        i, view, cloud = self.facts.at(HERO), self.cloud.view, self.cloud
        parts = triangle(view, cloud.points[i])
        others = [m for k in range(len(cloud.points)) if k != i
                  for m in (cloud.dots[k], cloud.drops[k], cloud.feet[k])]  # fmt: skip
        self.go(*(m.animate.fade(0.8) for m in others), FadeIn(parts[3]), most=0.8)
        self.reach("go-that-far", "go", 0.2)
        walker = Dot(parts[5].get_center(), radius=0.15, color=LISTENER).set_z_index(6)
        self.go(walker.animate.move_to(parts[4]), Create(parts[1]), most=1.4)
        self.reach("off-by", None, 0.1)
        self.go(Create(parts[2]), most=0.9)
        self.reach("off-by", "distance", 0.0)
        word = words("miss", 60, LOSS).next_to(parts[2], RIGHT, buff=0.25)
        self.go(Write(word), most=0.6)
        self.close(FadeOut(cloud.whole, self.note, word), Create(parts[0]), FadeIn(parts[4:]),
                   most=0.7)  # fmt: skip


class RightTriangle(FilmScene):
    """The triangle laid flat. The foot of the drop runs on a circle, because the angle there
    is always right, so the two squares always add up to the same."""

    begins = ("right-triangle",)
    ends = ("turn-arrow",)

    def construct(self) -> None:
        facts = load_facts()
        old = triangle(TRIANGLE_VIEW, facts.along[facts.at(HERO), :3])
        self.add(old)
        self.middle, self.point = np.array([-5.6, -1.75, 0]), np.array([0.4, 1.75, 0])
        self.sides = self._sides(0.17)
        self.go(*(ReplacementTransform(a, b) for a, b in zip(old, self.sides, strict=True)),
                most=1.3)  # fmt: skip
        self.corner = self._corner(0.17)
        self.go(Create(self.corner), most=0.6)
        self.reach("long-side", None, 0.0)
        self._light(0, 1.0)
        self.reach("legs", None, 0.1)
        along = words("along", 60, SENDER).move_to([-2.0, -1.8, 0])
        miss = words("miss", 60, LOSS).move_to([1.55, 0.35, 0])
        self._light(1, 0.8, Write(along))
        self.reach("legs", "miss", 0.4)
        self._light(2, 0.8, Write(miss))
        self._bar(along, miss)
        self._turn()
        self.finish()

    def _foot(self, angle: float) -> Any:
        way = np.array([cos(angle), sin(angle), 0])
        return self.middle + way * float((self.point - self.middle) @ way)

    def _sides(self, angle: float) -> Any:
        foot = self._foot(angle)
        return VGroup(
            Line(self.middle, self.point, color=WHITE, stroke_width=9),
            Line(self.middle, foot, color=SENDER, stroke_width=11),
            Line(foot, self.point, color=LOSS, stroke_width=9),
            Dot(self.point, radius=0.15), Dot(foot, radius=0.15, color=LISTENER),
            Dot(self.middle, radius=0.12),
        ).set_z_index(5)  # fmt: skip

    def _corner(self, angle: float) -> Any:
        foot = self._foot(angle)
        return RightAngle(Line(foot, self.middle), Line(foot, self.point), length=0.36,
                          quadrant=(1, 1), stroke_width=5)  # fmt: skip

    def _light(self, side: int, seconds: float, *more: Any) -> None:
        line = self.sides[side]
        width = float(line.get_stroke_width())
        self.go(line.animate(rate_func=lambda t: 4 * t * (1 - t)).set_stroke(width=2.2 * width),
                *more, most=seconds)  # fmt: skip

    def _squares(self, angle: float) -> Any:
        """The two squares as parts of a bar whose length never changes."""
        whole = float(np.linalg.norm(self.point - self.middle)) ** 2
        share = float(np.linalg.norm(self._foot(angle) - self.middle)) ** 2 / whole
        wide = 6.0
        bar = VGroup(slab(wide * share, 0.7, SENDER), slab(wide * (1 - share), 0.7, LOSS))
        bar[0].move_to([0.8, -3.0, 0], aligned_edge=LEFT)
        bar[1].move_to([0.8 + wide * share, -3.0, 0], aligned_edge=LEFT)
        return bar

    def _bar(self, along: Any, miss: Any) -> None:
        self.reach("pythagoras", None, 0.0)
        self.circle = Circle(float(np.linalg.norm(self.point - self.middle)) / 2, color=QUIET,
                             stroke_width=3).move_to((self.point + self.middle) / 2)  # fmt: skip
        self.bar = self._squares(0.17)
        frame = Rectangle(width=6.08, height=0.78, stroke_width=4).move_to([3.8, -3.0, 0])
        formula = MathTex(r"\text{along}^2", "+", r"\text{miss}^2", font_size=64)
        formula[0].set_color(SENDER)
        formula[2].set_color(LOSS)
        formula.move_to([3.8, -2.1, 0])
        self.go(
            ReplacementTransform(along, formula[0]),
            ReplacementTransform(miss, formula[2]),
            Write(formula[1]),
            FadeIn(self.bar),
            Create(frame),
            Create(self.circle),
            most=1.4,
        )
        self.extra = VGroup(frame, formula)

    def _go_to(self, start: float, stop: float, seconds: float) -> None:
        group = VGroup(self.sides, self.corner, self.bar)

        def move(_: Any, alpha: float) -> None:
            angle = start + (stop - start) * alpha
            self.sides.become(self._sides(angle))
            self.corner.become(self._corner(angle))
            self.bar.become(self._squares(angle))

        self.go(UpdateFromAlphaFunc(group, move, rate_func=smooth), most=seconds)

    def _turn(self) -> None:
        self.reach("pythagoras", "Pythagoras", 0.2)
        self._go_to(0.17, 0.42, 1.2)
        self._go_to(0.42, -0.25, 1.6)
        # The longest shadow: the arrow points almost at the element.
        self.reach("longest-shadow", None, 0.0)
        self._go_to(-0.25, 0.54, 2.4)
        self.close(FadeOut(self.sides, self.corner, self.bar, self.circle, self.extra), most=0.5)


class Widest(FilmScene):
    """The arrow turns until the cloud's shadow is as wide as it gets; then what is left."""

    begins = ("turn-arrow",)
    ends = ("as-table",)

    def construct(self) -> None:
        self.facts: Facts = load_facts()
        spread = self.facts.spreads[:3]
        caught = float((unit(ANY_ARROW) ** 2 * spread).sum() / self.facts.spreads.sum())
        if round(caught, 2) != 0.14:
            raise ValueError(f"the arrow in any direction catches {caught:.3f}")
        self._turn()
        self._meter()
        self._again()
        self.finish()

    def _turn(self) -> None:
        start = View(turn=0.45, drops=1.0)
        cloud = self.cloud = Cloud(self.facts.along[:, :3], start)
        cloud.moving.add(cloud.strip)
        self.axis = Line([-5.6, -3.55, 0], [3.6, -3.55, 0], color=QUIET, stroke_width=3)
        self.go(FadeIn(cloud.whole, cloud.strip), Create(self.axis), most=0.7)
        self.go(cloud.to(
            replace(start, arrow=(0.1, -0.35, 0.93), turn=0.4),
            replace(start, arrow=(0.75, 0.1, -0.55), turn=0.35),
            replace(start, arrow=(0.98, -0.12, 0.1), turn=0.3),
        ), most=5.2)  # fmt: skip

    def _share(self) -> float:
        w = unit(self.cloud.view.arrow)
        return float((w**2 * self.facts.spreads[:3]).sum() / self.facts.spreads.sum())

    def _level(self, *parts: float) -> Any:
        """The meter: one part for each arrow."""
        bars, base = VGroup(), -2.6
        for part, color in zip(parts, (SENDER, SECOND, THIRD), strict=False):
            bar = slab(1.0, 5.6 * part, color)
            bars.add(bar.move_to([5.9, base, 0], aligned_edge=DOWN))
            base += 5.6 * part
        return bars

    def _percent(self, value: float) -> Any:
        return words(f"{value:.0%}", 76).move_to([5.9, -3.4, 0])

    def _meter(self) -> None:
        cloud, view = self.cloud, self.cloud.view
        frame = Rectangle(width=1.08, height=5.68, stroke_width=4).move_to([5.9, 0.2, 0])
        bars, number = self._level(self._share()), self._percent(self._share())
        self.reach("any-arrow", None, 0.3)
        self.go(Create(frame), FadeIn(bars, number), most=0.7)

        def follow(target: View, seconds: float) -> None:
            nonlocal number
            move = cloud.to(target)

            def level(group: Any, _: float) -> None:
                group.become(self._level(self._share()))

            self.go(move, UpdateFromAlphaFunc(bars, level), FadeOut(number), most=seconds)
            number = self._percent(self._share())
            self.go(FadeIn(number), most=0.3)

        follow(replace(view, arrow=ANY_ARROW, turn=0.4), 1.8)
        self.reach("best-arrow", None, 0.4)
        follow(replace(view, arrow=(1.0, 0.0, 0.0), turn=0.3), 1.7)
        self.bars, self.number, self.frame = bars, number, frame

    def _again(self) -> None:
        """At right angles to the first arrow, the widest shadow of what is left, and a third."""
        cloud, view = self.cloud, self.cloud.view
        shares = [float(s) for s in self.facts.shares]
        self.reach("again-left", "what's", 0.4)
        flat = replace(view, squash=1.0, drops=0.0, turn=0.9)
        self.go(cloud.to(flat), most=1.3)
        self.reach("again-left", "right", 0.4)
        found = replace(flat, long_second=1.0, turn=0.95)
        self.go(cloud.to(found, replace(found, second=(0.0, 1.0, 0.0))), most=1.8)
        self.reach("twenty-two", None, 0.1)
        self._raise(shares[:2], 0.9)
        self.close(FadeOut(cloud.whole, cloud.strip, self.axis, self.bars, self.number, self.frame),
                   most=0.6)  # fmt: skip

    def _raise(self, parts: list[float], seconds: float) -> None:
        bars = self._level(*parts)
        number = self._percent(sum(parts))
        plus = words(f"+{parts[-1]:.0%}", 56, (SENDER, SECOND, THIRD)[len(parts) - 1])
        plus.next_to(bars[-1], LEFT, buff=0.25)
        self.go(FadeIn(bars[-1], shift=0.3 * UP), Write(plus),
                ReplacementTransform(self.number, number), most=seconds)  # fmt: skip
        self.bars.add(bars[-1])
        self.number = VGroup(number)
        self.stand(self.now + 0.4)
        self.go(FadeOut(plus), most=0.25)
