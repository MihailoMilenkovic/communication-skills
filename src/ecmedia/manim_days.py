"""Section 2, middle: Friday's menu, a day that nobody knows, and conditional entropy.

On Friday the menu turns round and costs the same. When the day is unknown, the menu is
the average of the two and costs 1.95 bits; knowing the day brings that down to 1.75.
"""

import random
from typing import Any

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    WHITE,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    FadeTransform,
    GrowFromPoint,
    Indicate,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    Tex,
    Transform,
    TransformFromCopy,
    VGroup,
    Write,
)

from ecmedia.film_lunch import (
    EITHER_DAY,
    FRIDAY,
    FRIDAY_NAMES,
    MONDAY,
    MONDAY_NAMES,
    entropy,
    surprises,
)
from ecmedia.manim_kit import CALM, LISTENER, SENDER, FilmScene, calendar, pulse, turn_page, words
from ecmedia.manim_menu import (
    ASIDE,
    Place,
    day_page,
    ground,
    level,
    mark,
    named,
    people,
    reshape,
    scale,
    slabs,
    tops,
    under,
)

# Two menus side by side.
LEFT_MENU = Place(left=-7.0, wide=6.75, base=-2.35, bit=1.15, label_size=33)
RIGHT_MENU = Place(left=0.25, wide=6.75, base=-2.35, bit=1.15, label_size=33)
PAGES = 190


def knows(who: Any, page: Any, color: str) -> Any:
    """A line from a person to the page of the calendar."""
    side = page[0].get_left() if who.get_x() < 0 else page[0].get_right()
    head = who[0].get_right() if who.get_x() < 0 else who[0].get_left()
    return Line(head, side, color=color, stroke_width=4, buff=0.12)


def given(first: str, *rest: str, size: float = 60) -> Any:
    """H(X) or H(X | K) with X in the color of the sender."""
    formula = MathTex(first, *rest, font_size=size)
    for part in formula:
        if part.tex_string == "X":
            part.set_color(SENDER)
    return formula


class Days(FilmScene):
    begins = ("fridays",)
    ends = ("both-friday",)

    def construct(self) -> None:
        self.people = people().set_opacity(ASIDE)
        self.page, self.scale = day_page("MONDAY"), scale()
        self.chances, self.dishes = under(MONDAY)
        self.ground = ground()
        self.add(self.people, self.ground, self.page, self.scale, self.chances, self.dishes)
        self._friday()
        self._side_by_side()
        self._unknown()
        self._known()
        self._parts()
        self._everything_read()
        self.finish()

    def _friday(self) -> None:
        low = slabs(MONDAY, [0.16] * 4, CALM)
        self.go(FadeIn(low), most=0.45)
        self.reach("fridays", "Fridays", 0.2)
        self.go(turn_page(self.page, "FRIDAY"), most=0.7)
        chances, dishes = under(FRIDAY)
        turned = slabs(FRIDAY, [0.16] * 4, CALM)
        self.go(ReplacementTransform(low, turned), Transform(self.chances, chances),
                Transform(self.dishes, dishes), most=1.0, by=("friday-menu", "Fish"))  # fmt: skip
        self.columns = named(FRIDAY, FRIDAY_NAMES, SENDER)
        for i, word in ((3, "Fish"), (2, "salad"), (1, "soup"), (0, "pizza")):
            self.reach("friday-menu", word, 0.3)
            column = self.columns[i]
            self.go(ReplacementTransform(turned[i], column.boxes), Write(column.digits),
                    most=0.85, by=("other-list", "Still"))  # fmt: skip
        self.reach("other-list", "one", 0.4)
        flat, mean = level(FRIDAY, entropy(FRIDAY)), mark(entropy(FRIDAY), "1.75")
        self.go(*reshape(self.columns, flat), Create(mean[0]), Write(mean[1]), most=1.1)
        self.reach("other-list", "with", 0.3)
        self.flat, self.mean = flat, mean

    def _side_by_side(self) -> None:
        """Monday's menu comes out of Friday's, and each keeps its own list of names."""
        small = {}
        for day, menu, names, place in (("MONDAY", MONDAY, MONDAY_NAMES, LEFT_MENU),
                                        ("FRIDAY", FRIDAY, FRIDAY_NAMES, RIGHT_MENU)):  # fmt: skip
            bars = slabs(menu, [len(name) for name in names], SENDER, place)
            page = calendar(day, WHITE, 1.5)
            page.move_to([place.left + (1.05 if day == "MONDAY" else 5.6), 0.55, 0])
            small[day] = VGroup(bars, *under(menu, place), tops(menu, names, place, 42),
                                ground(place), page)  # fmt: skip
        self.monday, self.friday = small["MONDAY"], small["FRIDAY"]
        # Names that cross each other cannot be read, so they go before the bars part.
        self.go(FadeOut(self.chances, self.dishes, self.mean), most=0.35)
        self.go(
            ReplacementTransform(self.flat.copy(), self.monday[0]),
            ReplacementTransform(self.flat, self.friday[0]),
            ReplacementTransform(self.ground.copy(), self.monday[4]),
            ReplacementTransform(self.ground, self.friday[4]),
            FadeOut(self.scale),
            most=1.1,
        )
        self.go(FadeIn(self.monday[1:3], self.friday[1:3]), Write(self.monday[3]),
                Write(self.friday[3]), FadeIn(self.monday[5]), FadeIn(self.friday[5]),
                most=0.8)  # fmt: skip
        self.reach("which-day", "both", 0.3)
        lines = [knows(who, self.page, color) for who, color in
                 zip(self.people, (SENDER, LISTENER), strict=True)]  # fmt: skip
        self.go(self.people.animate.set_opacity(1), *(Create(line) for line in lines), most=0.9)
        self.reach("which-day", "day", 0.2)
        self.go(pulse(self.friday[5], 1.15), pulse(self.page, 1.08), most=1.0)
        self.reach("day-unknown", "all", 0.2)
        self.go(turn_page(self.page, "?"), *(FadeOut(line) for line in lines),
                self.people.animate.set_opacity(ASIDE), most=0.8)  # fmt: skip

    def _unknown(self) -> None:
        for word, one, other in (("Monday", self.monday, self.friday),
                                 ("Friday", self.friday, self.monday)):  # fmt: skip
            self.reach("day-unknown", word, 0.3)
            self.go(other.animate.set_opacity(0.25), one.animate.set_opacity(1), most=0.8)
        self.reach("day-unknown", "likely", 0.3)
        self.go(self.monday.animate.set_opacity(1), most=0.7)
        # Each dish gets half of both of its columns.
        self.reach("day-unknown", "average", 0.8)
        mixed = slabs(EITHER_DAY, surprises(EITHER_DAY))
        chances, dishes = under(EITHER_DAY)
        self.ground, self.scale = ground(), scale()
        both = (self.monday, self.friday)
        self.go(*(FadeOut(a[1:4], a[5]) for a in both), most=0.35)
        self.go(
            *(ReplacementTransform(a[0], mixed) for a in (self.monday, self.friday)),
            *(ReplacementTransform(a[4], self.ground) for a in (self.monday, self.friday)),
            FadeIn(self.scale), most=1.1,
        )  # fmt: skip
        self.go(FadeIn(chances, dishes), most=0.35)
        self.chances, self.dishes = chances, dishes
        self.reach("day-unknown", "entropy", 0.2)
        flat = level(EITHER_DAY, entropy(EITHER_DAY))
        self.high = mark(entropy(EITHER_DAY), "1.95", lift=0.12)
        self.first = given("H(", "X", ")", "=", "1.95").move_to([-3.0, 2.2, 0])
        self.go(*reshape(mixed, flat), Create(self.high[0]), Write(self.high[1]), most=1.2)
        self.reach("day-unknown", "point", 0.4)
        self.plain = MathTex("H", "=", "1.95", font_size=60).move_to(self.first, aligned_edge=LEFT)
        self.go(Write(self.plain), most=1.0)
        self.flat = flat

    def _known(self) -> None:
        self.reach("day-known", "day", 0.3)
        self.go(turn_page(self.page, "MONDAY"), most=0.7)
        chances, dishes = under(MONDAY)
        flat = level(MONDAY, entropy(MONDAY))
        self.low = mark(entropy(MONDAY), "1.75", SENDER, lift=-0.2)
        dashed = DashedLine(self.high[0].get_start(), self.high[0].get_end(), stroke_width=4,
                            dash_length=0.14)  # fmt: skip
        self.go(
            *reshape(self.flat, flat), Transform(self.chances, chances),
            Transform(self.dishes, dishes), ReplacementTransform(self.high[0], dashed),
            Create(self.low[0]), Write(self.low[1]), most=1.4,
        )  # fmt: skip
        self.dashed, self.flat = dashed, flat

    def _parts(self) -> None:
        """X and K get their letters, and only then the formula is written around them."""
        columns = named(MONDAY, MONDAY_NAMES, SENDER)
        self.reach("x-is", None, 0.1)
        self.go(self.people[0].animate.set_opacity(1), Indicate(self.dishes, 1.1, SENDER),
                *reshape(self.flat, columns), most=1.1)  # fmt: skip
        self.reach("x-is", "X", 0.4)
        self.go(ReplacementTransform(self.plain[0], self.first[0]), FadeIn(self.first[1:3]),
                ReplacementTransform(self.plain[1:], self.first[3:]), most=0.8)  # fmt: skip
        self.go(Indicate(self.first[1], 1.6, SENDER), most=0.6)
        self.second = given("H(", "X", r"\mid", "K", ")", "=", "1.75").next_to(
            self.first, DOWN, buff=0.22, aligned_edge=LEFT)  # fmt: skip
        self.reach("k-is", None, 0.1)
        lines = [knows(who, self.page, color) for who, color in
                 zip(self.people, (SENDER, LISTENER), strict=True)]  # fmt: skip
        self.go(pulse(self.page, 1.1), self.people[1].animate.set_opacity(1),
                *(Create(line) for line in lines), most=0.9)  # fmt: skip
        self.reach("k-is", "K", 0.3)
        self.go(FadeTransform(self.page[3].copy().set_color(WHITE), self.second[3]), most=0.7)
        self.reach("write-h", "written", 0.2)
        self.go(*(TransformFromCopy(self.first[k], self.second[k]) for k in (0, 1)), most=0.7)
        self.go(Write(self.second[2]), Write(self.second[4:]), most=0.8)
        self.reach("conditional", "average", 0.3)
        flat = level(MONDAY, entropy(MONDAY))
        self.go(*reshape(columns, flat), *(FadeOut(line) for line in lines),
                self.people.animate.set_opacity(ASIDE), most=1.3)  # fmt: skip
        self.flat = flat
        self.reach("conditional", "conditional", 0.2)
        name = words("conditional entropy", 46).next_to(self.second, RIGHT, buff=0.55)
        self.go(Write(name), most=1.2)
        self.rest = VGroup(name)

    def _everything_read(self) -> None:
        """The page of the calendar becomes all pages, and K is as large as the picture."""
        self.reach("ever-read", "K", 0.3)
        letter = self.second[3].copy()
        gone = VGroup(self.first, self.second, self.rest, self.high[1], self.dashed, self.low,
                      self.flat, self.chances, self.dishes, self.scale, self.ground)  # fmt: skip
        self.go(gone.animate.fade(0.7), letter.animate.scale(1.6), most=0.8)
        sheets = pages()
        self.reach("ever-read", "everything", 0.3)
        spread = [GrowFromPoint(sheet, self.page.get_center()) for sheet in sheets]
        self.go(LaggedStart(*spread, lag_ratio=0.006), FadeIn(cover()), most=2.1)
        self.close(ReplacementTransform(letter.set_z_index(9), big_k()), most=0.8)


def pages() -> Any:
    """Written pages that cover the whole picture; always the same ones."""
    chance, sheets = random.Random(5), VGroup()
    for _ in range(PAGES):
        sheet = _sheet(chance).scale(chance.uniform(0.9, 1.2)).rotate(chance.uniform(-0.3, 0.3))
        sheets.add(sheet.move_to([chance.uniform(-7.2, 7.2), chance.uniform(-4.1, 4.1), 0]))
    return sheets.set_z_index(7)


def cover() -> Any:
    """Black between the pages, so that nothing shows through while the picture changes."""
    black = Rectangle(width=15, height=9, stroke_width=0, fill_color=BLACK, fill_opacity=1)
    return black.set_z_index(6)


def big_k() -> Any:
    letter = Tex(r"$K$", font_size=380, color=BLACK).set_z_index(9)
    return letter.set_stroke(WHITE, width=26, background=True)


def _sheet(chance: random.Random) -> Any:
    """A written page: a white sheet with lines."""
    paper = Rectangle(width=0.95, height=1.25, stroke_color="#8b98a5", stroke_width=1.5,
                      fill_color="#f4f1e8", fill_opacity=1)  # fmt: skip
    lines = VGroup()
    for k in range(8):
        y, end = 0.45 - 0.13 * k, -0.36 + chance.uniform(0.35, 0.72)
        lines.add(Line([-0.36, y, 0], [end, y, 0], color="#7d8b99", stroke_width=2))
    return VGroup(paper, lines)
