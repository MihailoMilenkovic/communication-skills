"""Section 5, first part: from two heads to a sheet of 85 elements by 7 facts.

The periodic table lights up the 85 elements that have all seven facts. Chlorine comes out
of it and shows what each fact is, and its row becomes one line of a sheet of 595 numbers.
Then every column slides and stretches until its middle is at 0 and its typical distance is 1.
"""

from math import cos, pi, sin
from typing import Any

import numpy as np
from manim import (
    BLACK,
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
    GrowFromEdge,
    ImageMobject,
    LaggedStart,
    Line,
    MathTex,
    MoveAlongPath,
    Rectangle,
    ReplacementTransform,
    RoundedRectangle,
    Square,
    Transform,
    TransformFromCopy,
    UpdateFromAlphaFunc,
    VGroup,
    Write,
    linear,
    there_and_back,
)

from ecmedia.film_elements import Array, Facts, load_facts
from ecmedia.manim_alpha import slab
from ecmedia.manim_kit import (
    CALM,
    DARK,
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    FilmScene,
    fit,
    on_line,
    pulse,
    words,
)
from ecmedia.manim_picture import arrow, key_and_room, ripple, thought
from ecmedia.neighbors import table_cell

ROWS, COLUMNS = 85, 7
CHLORINE = "Cl"
SHORT_NAMES = ("pull", "radius", "ionize", "melts", "boils", "density", "charge")
UNITS = ("", "pm", "eV", "K", "K", "g/cm\u00b3", "")
LOGS = (3, 4, 5)
FACT_CUES = ("hard", "big", "energy", "melts", "boils", "dense", "most")
# The two ends of the scale of a cell: far below the average and far above it.
BELOW, MIDDLE, ABOVE = (120, 198, 255), (22, 40, 58), (255, 224, 138)
# How many dots of the picture one cell takes, with the dark line between two cells.
DOTS_WIDE, DOTS_HIGH, LINE = 24, 12, 2


def shade(value: float) -> tuple[int, ...]:
    """The color of a scaled number: 0 is dark, and 2 is full."""
    strength = min(1.0, abs(value) / 2.0) ** 0.8
    end = ABOVE if value > 0 else BELOW
    return tuple(round(m + (e - m) * strength) for m, e in zip(MIDDLE, end, strict=True))


def sheet(values: Array, width: float, height: float) -> Any:
    """A table as cells, blue below the average and yellow above it, as one picture."""
    rows, columns = values.shape
    pixels = np.zeros((rows * DOTS_HIGH, columns * DOTS_WIDE, 4), dtype=np.uint8)
    pixels[..., 3] = 255
    for i in range(rows):
        for j in range(columns):
            top, left = i * DOTS_HIGH, j * DOTS_WIDE
            pixels[top : top + DOTS_HIGH - LINE, left : left + DOTS_WIDE - LINE, :3] = shade(
                float(values[i, j])
            )
    picture = ImageMobject(pixels)
    picture.stretch_to_fit_width(width).stretch_to_fit_height(height)
    return picture


def unroll(picture: Any) -> Any:
    """The rows of a sheet appear from the top to the bottom."""
    full = picture.pixel_array.copy()

    def show(image: Any, alpha: float) -> None:
        cut = round(alpha * len(full))
        image.pixel_array[:cut, :, 3] = full[:cut, :, 3]
        image.pixel_array[cut:, :, 3] = 0

    return UpdateFromAlphaFunc(picture, show, rate_func=linear)


def written(value: float) -> str:
    """A measured number with three digits, as a table prints it."""
    if value >= 100 or value == int(value):
        return f"{value:.0f}"
    if value >= 10:
        return f"{value:.1f}"
    return f"{value:.2f}" if value >= 0.1 else f"{value:.2g}"


def chart(facts: Facts, size: float) -> tuple[Any, dict[str, Any]]:
    """The periodic table as empty cells, and each cell by its symbol."""
    cells: dict[str, Any] = {}
    for element in facts.every:
        row, column = table_cell(element)
        x = size * (column - 1 if row < 9 else column + 2)
        y = -size * (row - 1 if row < 9 else row - 1.6)
        cell = Square(size - 0.05, color=CALM, stroke_width=2, fill_color=DARK, fill_opacity=1)
        cells[element.symbol] = cell.move_to([x, y, 0])
    return VGroup(*cells.values()), cells


def atom(radius: float = 0.36) -> Any:
    shell = Circle(radius, color=QUIET, stroke_width=3)
    return VGroup(shell, Dot(radius=0.13, color=SENDER))


class SheetScene(FilmScene):
    begins = ("filled-hole",)
    ends = ("few-numbers",)

    def construct(self) -> None:
        self.facts: Facts = load_facts()
        self._both_heads()
        self._periodic_table()
        self._seven_facts()
        self._all_rows()
        self.finish()

    # What is worth having in both heads.

    def _both_heads(self) -> None:
        """The key and the room go, and an idea takes their place: a table that both can use."""
        pair, things, between = key_and_room()
        self.add(pair, things, between)
        self.reach("filled-hole", "hole", 0.3)
        self.go(pulse(things[1], 1.15), most=1.2)
        self.reach("worth-having", None, 0.1)
        ask = VGroup(*(words("?", 170).move_to(p[0]) for p in pair))
        self.go(FadeOut(things, scale=0.5), most=0.4)
        self.go(Write(ask), most=0.7)
        self.reach("an-idea", "message", 0.2)
        self.go(ripple(between[0]), most=1.2)
        self.reach("an-idea", "What", 0.2)
        self.go(FadeOut(between, ask), most=0.5)
        tables = [thought(chart(self.facts, 0.3)[0], p[0], 0.8) for p in pair]
        for cell in (*tables[0], *tables[1]):
            cell.set_stroke(WHITE, 1).set_fill(CALM, opacity=1)
        self.reach("an-idea", "idea", 0.6)
        self.go(LaggedStart(*(FadeIn(c, scale=0.4) for c in tables[0]), lag_ratio=0.02), most=1.2)
        # Two numbers cross, and the whole table stands in the other head.
        self.reach("rebuild-lot", None, 0.0)
        few = VGroup(*(slab(0.5, 0.5, SENDER) for _ in range(2))).arrange(RIGHT, buff=0.25)
        few.move_to([0, pair[0][0].get_y() + 0.3, 0])
        way = arrow().next_to(few, DOWN, buff=0.35)
        self.go(*(TransformFromCopy(tables[0], f) for f in few), Create(way), most=1.0)
        self.reach("rebuild-lot", "lot", 0.3)
        self.go(few.copy().animate.scale(0.3).move_to(pair[1][0]).set_opacity(0),
                LaggedStart(*(FadeIn(c, scale=0.4) for c in tables[1]), lag_ratio=0.02),
                most=1.3)  # fmt: skip
        self.reach("a-table", None, 0.1)
        self.gone = VGroup(pair, few, way, tables[1])
        self.small = tables[0]

    # The elements.

    def _periodic_table(self) -> None:
        size, facts = 0.7, self.facts
        self.cells: dict[str, Any] = {}
        everything = VGroup()
        for element in facts.every:
            row, column = table_cell(element)
            x = -6.3 + size * (column - 1 if row < 9 else column + 2) + 0.35
            y = 3.1 - size * (row - 1 if row < 9 else row - 1.6)
            box = Square(size - 0.07, color=CALM, stroke_width=2.5, fill_color=DARK, fill_opacity=1)
            name = fit(words(element.symbol, 38), size - 0.14).set_z_index(1)
            cell = VGroup(box, name).move_to([x, y, 0])
            self.cells[element.symbol] = cell
            everything.add(cell)
        self.go(FadeOut(self.gone), ReplacementTransform(self.small, everything), most=1.6)
        # Chlorine is like the ones above it and below it.
        self.reach("a-table", "stands", 0.3)
        known = self.cells[CHLORINE]
        self.go(known[0].animate.set_fill(SENDER).set_stroke(WHITE, 5), most=0.8)
        self.reach("a-table", "guess", 0.2)
        near = [self.cells[s] for s in ("F", "Br", "I")]
        self.go(LaggedStart(*(c[0].animate.set_fill(LISTENER) for c in near), lag_ratio=0.5),
                most=1.8)  # fmt: skip
        self.reach("a-table", "take", 0.2)
        self.go(
            *(c[0].animate.set_fill(DARK).set_stroke(CALM, 2.5) for c in (known, *near)), most=0.6
        )
        self.reach("eighty-five", None, 0.1)
        full = set(facts.symbols)
        self.go(
            LaggedStart(*(self.cells[s][0].animate.set_fill(CALM) for s in facts.symbols),
                        lag_ratio=0.02),
            *(self.cells[e.symbol].animate.set_opacity(0.22) for e in facts.every
              if e.symbol not in full), most=1.5,
        )  # fmt: skip
        count = words("85", 110).move_to([-2.2, 2.9, 0])
        self.go(Write(count), most=0.6)
        self.reach("seven-facts", None, 0.7)
        hero = self.cells[CHLORINE]
        others = VGroup(*(c for s, c in self.cells.items() if s != CHLORINE))
        self.hero = VGroup(
            RoundedRectangle(width=1.5, height=1.5, corner_radius=0.12, color=WHITE, stroke_width=4,
                             fill_color=CALM, fill_opacity=1),
            words("Cl", 96),
        ).move_to([0, 2.95, 0])  # fmt: skip
        self.go(FadeOut(others, count), ReplacementTransform(hero, self.hero), most=0.7)

    def _seven_facts(self) -> None:
        """For chlorine, a small picture and the number of each fact."""
        name = words("chlorine", 50).next_to(self.hero, RIGHT, buff=0.35)
        self.go(FadeIn(name), most=0.3)
        self.names, self.numbers, pictures = VGroup(), VGroup(), VGroup()
        for j, cue in enumerate(FACT_CUES):
            x = -5.94 + 1.98 * j
            label = words(SHORT_NAMES[j], 46).set_x(x)
            on_line([label], -1.15, 46)
            value = written(self.facts.measured(CHLORINE, j))
            number = words(value, 54, SENDER).set_x(x)
            on_line([number], -2.0, 54)
            unit = words(UNITS[j], 40, QUIET).move_to([x, -2.6, 0]) if UNITS[j] else VGroup()
            picture, moves = self._fact(j, np.array([x, 0.55, 0.0]))
            self.reach("seven-facts", cue, 0.35)
            self.go(FadeIn(picture), Write(label), Write(number), FadeIn(unit), most=0.35)
            self.go(*moves, most=0.65)
            self.names.add(label)
            self.numbers.add(number)
            pictures.add(picture, unit)
        self.extra = VGroup(name, pictures)

    def _fact(self, j: int, at: Any) -> tuple[Any, list[Any]]:
        """What the fact means, as a small picture that moves once."""
        if j == 0:
            core, electron = atom().move_to(at + 0.45 * LEFT), Dot(at + 0.75 * RIGHT, radius=0.1)
            pull = Arrow(at + 0.6 * RIGHT, at, buff=0, stroke_width=5, color=LISTENER)
            return VGroup(core, electron, pull), [electron.animate.move_to(core[0].get_right())]
        if j == 1:
            core = atom(0.62).move_to(at)
            line = Line(core[1].get_center(), core[0].get_right(), color=LISTENER, stroke_width=5)
            return VGroup(core, line), [core[0].animate(rate_func=there_and_back).scale(1.15)]
        if j == 2:
            core = atom(0.42).move_to(at + 0.25 * LEFT)
            electron = Dot(core[0].get_top(), radius=0.1)
            path = Line(electron.get_center(), at + 0.85 * RIGHT + 0.75 * UP)
            return VGroup(core, electron), [MoveAlongPath(electron, path)]
        if j == 3:
            block = Square(0.75, color=WHITE, stroke_width=3, fill_color=CALM, fill_opacity=1)
            block.move_to(at)
            pool = RoundedRectangle(width=1.5, height=0.24, corner_radius=0.12, color=WHITE,
                                    stroke_width=3, fill_color=CALM, fill_opacity=1)  # fmt: skip
            pool.move_to(at + 0.26 * DOWN)
            floor = Line(at + 0.8 * LEFT + 0.42 * DOWN, at + 0.8 * RIGHT + 0.42 * DOWN,
                         color=QUIET)  # fmt: skip
            return VGroup(floor, block), [Transform(block, pool)]
        if j == 4:
            pot = Rectangle(width=1.2, height=0.7, color=WHITE, stroke_width=3, fill_color=CALM,
                            fill_opacity=0.8).move_to(at + 0.25 * DOWN)  # fmt: skip
            bubbles = VGroup(*(Circle(0.08, color=WHITE, stroke_width=3)
                               .move_to(at + 0.3 * (k - 1) * RIGHT + (0.08 * k - 0.42) * UP)
                               for k in range(3)))  # fmt: skip
            rise = [b.animate.shift(0.95 * UP).set_stroke(opacity=0.2) for b in bubbles]
            return VGroup(pot, bubbles), [LaggedStart(*rise, lag_ratio=0.25)]
        if j == 5:
            box = Square(1.05, color=WHITE, stroke_width=4).move_to(at)
            grid = VGroup(*(Dot(at + 0.24 * (a - 1.5) * RIGHT + 0.24 * (b - 1.5) * UP, radius=0.06,
                                color=SENDER) for a in range(4) for b in range(4)))  # fmt: skip
            return VGroup(box), [LaggedStart(*(FadeIn(g) for g in grid), lag_ratio=0.05)]
        core = Dot(at, radius=0.16, color=SENDER)
        ring = VGroup(*(Dot(at + 0.42 * np.array([cos(2 * pi * k / 7), sin(2 * pi * k / 7), 0]),
                            radius=0.09) for k in range(7)))  # fmt: skip
        away = [d.animate.move_to(at + (d.get_center() - at) * 1.75) for d in ring]
        return VGroup(core, ring), away

    # All of them.

    def _all_rows(self) -> None:
        """The row of chlorine becomes one line of the sheet."""
        self.reach("numbers-595", None, 0.35)
        wide, high = 4.6, 7.4
        whole = sheet(self.facts.sheet, wide, high).move_to([-1.2, 0, 0])
        y = high / 2 - high * (self.facts.at(CHLORINE) + 0.5) / ROWS
        places = [[-1.2 - wide / 2 + wide * (j + 0.5) / COLUMNS, y, 0] for j in range(COLUMNS)]
        self.go(FadeOut(self.names, self.extra, *self.pictures_left(), scale=0.8),
                self.hero.animate.scale(0.09).move_to([-3.7, y, 0]),
                *(n.animate.scale(0.14).move_to(p) for n, p in
                  zip(self.numbers, places, strict=True)), most=0.8)  # fmt: skip
        self.add(whole)
        self.go(unroll(whole), most=1.0)
        self.drop(self.numbers, self.hero)
        sum_ = VGroup(words("85", 100), words("\u00d7 7", 100), words("= 595", 100))
        sum_[0].move_to([-4.6, 0, 0])
        sum_[1].move_to([2.2, 0.8, 0]).align_to([1.6, 0, 0], LEFT)
        sum_[2].move_to([2.2, -0.6, 0]).align_to([1.6, 0, 0], LEFT)
        self.go(LaggedStart(*(Write(s) for s in sum_), lag_ratio=0.4), most=1.2)
        self.close(FadeOut(whole, sum_), most=0.5)

    def pictures_left(self) -> list[Any]:
        """Parts of the small pictures that came in alone, such as the dots in the box."""
        kept = {id(m) for g in (self.hero, self.numbers, self.names, self.extra)
                for m in g.get_family()}  # fmt: skip
        return [m for m in self.mobjects if id(m) not in kept]


class FewNumbers(FilmScene):
    """A few numbers for each element, what comes back, and how wrong it is."""

    begins = ("few-numbers",)
    ends = ("a-point",)

    def construct(self) -> None:
        self.facts: Facts = load_facts()
        self._rebuild()
        self._squares()
        self._one_each()
        self.finish()

    def _column(self, k: int, x: float, high: float) -> Any:
        """One number for each element: a bar to the left or to the right of the middle."""
        bars = VGroup()
        step = high / ROWS
        for i, value in enumerate(self.facts.along[:, k]):
            long = max(0.01, 0.085 * abs(float(value)))
            bar = slab(long, 0.8 * step, SENDER)
            edge = LEFT if value > 0 else RIGHT
            bars.add(bar.move_to([x, high / 2 - step * (i + 0.5), 0], aligned_edge=edge))
        return bars

    def _rebuild(self) -> None:
        wide, high = 3.4, 7.2
        true = sheet(self.facts.sheet, wide, high).move_to([-4.9, 0, 0])
        self.go(FadeIn(true), most=0.7)
        self.reach("few-numbers", "few", 0.3)
        columns = VGroup(self._column(0, -1.35, high), self._column(1, 0.35, high))
        for column in columns:
            self.go(LaggedStart(*(FadeIn(b, shift=1.2 * RIGHT) for b in column), lag_ratio=0.02),
                    most=1.1)  # fmt: skip
        self.reach("few-numbers", "rebuild", 0.2)
        back = sheet(self.facts.rebuilt(2), wide, high).move_to([4.6, 0, 0])
        frame = Rectangle(width=wide + 0.1, height=high + 0.1, color=LISTENER, stroke_width=5)
        frame.move_to(back)
        self.add(back)
        self.go(Create(frame), unroll(back), most=1.8)
        self.reach("few-numbers", "exact", 0.8)
        about = MathTex(r"\approx", font_size=130).move_to([2.0, 0, 0])
        about.set_stroke(BLACK, width=8, background=True)
        self.go(Write(about), most=0.7)
        # One row of both sheets is the row of chlorine.
        self.reach("squared-error", None, 0.4)
        row = self.facts.at(CHLORINE)
        y = high / 2 - high * (row + 0.5) / ROWS
        marks = VGroup(*(Rectangle(width=wide + 0.2, height=0.2, stroke_width=5).move_to([x, y, 0])
                         for x in (-4.9, 4.6)))  # fmt: skip
        self.go(Create(marks), most=0.5)
        self.go(FadeOut(true, back, columns, frame, about, marks), most=0.4)

    def _squares(self) -> None:
        """One row, true and rebuilt: each miss is the side of a red square."""
        row = self.facts.at(CHLORINE)
        true, said = self.facts.sheet[row], self.facts.rebuilt(2)[row]
        zero, unit = -0.1, 0.95
        axis = Line([-6.7, zero, 0], [6.7, zero, 0], color=QUIET, stroke_width=3)
        names, dots, ticks, squares = VGroup(), VGroup(), VGroup(), VGroup()
        for j in range(COLUMNS):
            x = -5.9 + 1.85 * j
            a, b = zero + unit * float(true[j]), zero + unit * float(said[j])
            names.add(words(SHORT_NAMES[j], 46).set_x(x + 0.1))
            dots.add(Dot([x, a, 0], radius=0.13))
            ticks.add(Line([x - 0.36, b, 0], [x + 0.36, b, 0], color=LISTENER, stroke_width=9))
            side = max(0.02, abs(a - b))
            square = Square(side, color=LOSS, stroke_width=4, fill_color=LOSS, fill_opacity=0.45)
            squares.add(square.move_to([x + side / 2, (a + b) / 2, 0]))
        on_line(names, -3.55, 46)
        who = VGroup(words("chlorine", 54), words("measured", 46), words("rebuilt", 46, LISTENER))
        who.arrange(RIGHT, buff=0.9).move_to([0.6, 3.45, 0])
        self.go(Create(axis), Write(names), LaggedStart(*(FadeIn(d, scale=2) for d in dots),
                lag_ratio=0.1), Write(who), most=0.9)  # fmt: skip
        signs = VGroup(Dot(who[1].get_left() + 0.28 * LEFT, radius=0.13),
                       Line(who[2].get_left() + 0.65 * LEFT, who[2].get_left() + 0.15 * LEFT,
                            color=LISTENER, stroke_width=9))  # fmt: skip
        self.go(LaggedStart(*(Create(t) for t in ticks), lag_ratio=0.1), FadeIn(signs), most=0.7)
        self.reach("squared-error", "squared", 0.4)
        self.go(LaggedStart(*(GrowFromEdge(s, LEFT) for s in squares), lag_ratio=0.15), most=1.3)
        self.reach("which-one", None, 0.4)
        self.go(FadeOut(axis, names, dots, ticks, squares, who, signs), most=0.4)

    def _one_each(self) -> None:
        """The arrow could be any mix of the columns, so many columns could be the one."""
        wide, high = 3.4, 7.2
        true = sheet(self.facts.sheet, wide, high).move_to([-3.6, 0, 0])
        ask = words("?", 190, SENDER).move_to([0.2, 0, 0])
        self.go(FadeIn(true), most=0.4)
        shown: Any = None
        self.reach("which-one", "one", 0.3)
        for k, column in enumerate((0, 3, 1)):
            values = self.facts.sheet[:, column]
            bars = VGroup()
            for i, value in enumerate(values):
                bar = slab(max(0.01, 0.42 * abs(float(value))), 0.8 * high / ROWS, SENDER)
                edge = LEFT if value > 0 else RIGHT
                bars.add(bar.move_to([3.6, high / 2 - high / ROWS * (i + 0.5), 0],
                                     aligned_edge=edge))  # fmt: skip
            box = Rectangle(width=wide / COLUMNS, height=high + 0.1, color=SENDER, stroke_width=6)
            box.move_to([-3.6 - wide / 2 + wide * (column + 0.5) / COLUMNS, 0, 0])
            now = VGroup(box, bars)
            if shown is None:
                self.go(Create(box), TransformFromCopy(box, bars), most=0.7)
            else:
                self.go(ReplacementTransform(shown[0], box), ReplacementTransform(shown[1], bars),
                        *([Write(ask)] if k == 1 else []), most=0.7)  # fmt: skip
            shown = now
        self.close(FadeOut(true, ask, shown), most=0.6)
