"""Section 2, last part: the price of a wrong belief that both share, and what it assumes.

It is Monday and both believe that it is Friday. With Friday's names a Monday lunch costs
2.625 bits, 0.875 more than it has to. The message still arrives, because both use the
same list. The scene ends where that assumption breaks: one page for two heads becomes two.
"""

import random
from collections.abc import Sequence
from typing import Any

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Create,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    Indicate,
    LaggedStart,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    RoundedRectangle,
    SurroundingRectangle,
    Transform,
    TransformFromCopy,
    TransformMatchingTex,
    VGroup,
    Write,
)

from ecmedia.film_lunch import (
    DISHES,
    FRIDAY,
    FRIDAY_NAMES,
    MONDAY,
    MONDAY_NAMES,
    average,
    entropy,
    lengths_of,
    surprises,
)
from ecmedia.manim_days import big_k, cover, given, pages
from ecmedia.manim_kit import (
    DARK,
    LISTENER,
    LOSS,
    SENDER,
    FilmScene,
    calendar,
    draw_network,
    on_line,
    pulse,
    talkers,
    turn_page,
    words,
)
from ecmedia.manim_lunch import bill_formula
from ecmedia.manim_menu import (
    FORMULA_Y,
    all_of,
    day_page,
    ground,
    level,
    mark,
    named,
    paint,
    people,
    reshape,
    scale,
    slab,
    under,
)
from ecmedia.manim_picture import heads, minds

LENGTHS = lengths_of(FRIDAY_NAMES)
EXTRA = tuple(round(b - a) for a, b in zip(surprises(MONDAY), surprises(FRIDAY), strict=True))
# What somebody believes about pizza as the guess gets worse: 1/8, 1/64 and 1/1024.
GUESSES = (3, 6, 10)


def divergence_formula(*tail: str) -> Any:
    formula = MathTex("D(", "P", r"\|", "Q", ")", "=", *tail, font_size=60)
    formula[1].set_color(SENDER)
    return formula


def code_card(day: str, names: Sequence[str], color: str = WHITE) -> Any:
    """The list of names of a day: the frame, the title, and one row for each dish."""
    frame = RoundedRectangle(width=2.9, height=3.5, corner_radius=0.14, color=color,
                             stroke_width=3, fill_color=DARK, fill_opacity=1)  # fmt: skip
    title = words(day, 40, color).move_to([0, 1.38, 0])
    rows = VGroup()
    for i, (dish, name) in enumerate(zip(DISHES, names, strict=True)):
        y = 0.72 - 0.68 * i
        row = VGroup(words(dish.value, 42), MathTex(name, font_size=50))
        row[0].move_to([0, y, 0]).align_to([-1.2, 0, 0], LEFT)
        on_line([row[0]], y - 0.12, 42)
        row[1].move_to([0.85, y, 0]).align_to([0, y - 0.12, 0], DOWN)
        rows.add(row)
    return VGroup(frame, title, rows)


class WrongDay(FilmScene):
    begins = ("both-friday",)
    ends = ("i-know",)

    def construct(self) -> None:
        self._pages_become_fridays()
        self._bill()
        self._excess()
        self._message()
        self._only_the_surprise()
        self._bad_guess()
        self._assumption()
        self.finish()

    def _pages_become_fridays(self) -> None:
        """What both have read gives both of them the same wrong day."""
        sheets, letter = pages(), big_k()
        self.people, self.scale, self.ground = people(), scale(), ground()
        self.chances, self.dishes = under(MONDAY)
        self.columns = named(MONDAY, MONDAY_NAMES)
        self.truth_page = day_page("MONDAY", SENDER)
        self.beliefs = VGroup(
            *(calendar("FRIDAY", WHITE, 1.35).move_to([p.get_x(), 3.38, 0]) for p in self.people)
        )
        behind = VGroup(self.people, self.scale, self.ground, self.chances, self.dishes,
                        self.truth_page, all_of(self.columns))  # fmt: skip
        black = cover()
        self.add(behind, black, sheets, letter)
        self.reach("both-friday", "Now", 0.4)
        half = len(sheets) // 2
        order = sorted(sheets, key=lambda sheet: float(sheet.get_x()))
        self.go(
            FadeOut(letter, scale=0.6), FadeOut(black),
            *(sheet.animate.scale(0.12).move_to(self.beliefs[k // half % 2])
              for k, sheet in enumerate(order)),
            most=1.0,
        )  # fmt: skip
        self.go(FadeOut(sheets), FadeIn(self.beliefs), most=0.4)
        self.reach("both-friday", "Monday", 0.2)
        self.go(pulse(self.truth_page, 1.12), most=0.8)
        self.reach("both-friday", "both", 0.2)
        self.go(*(pulse(b, 1.15) for b in self.beliefs), most=0.9)

    def _bill(self) -> None:
        self.reach("three-bit-name", "Pizza", 0.2)
        self.go(paint(self.columns[0], SENDER), Indicate(self.chances[0], 1.4, SENDER), most=0.8)
        wrong = named(MONDAY, FRIDAY_NAMES, SENDER)
        self.reach("three-bit-name", "three-bit", 0.6)
        self.go(*reshape(self.columns[:1], wrong[:1]), most=1.1)
        self.reach("bill", "goes", 0.5)
        bill = bill_formula(MONDAY, LENGTHS)
        self.go(*reshape(self.columns[1:], wrong[1:]), most=0.9)
        self.go(LaggedStart(*(TransformFromCopy(self.chances[i], bill[3 * i]) for i in range(4)),
                            *(Write(bill[k]) for k in (1, 2, 4, 5, 7, 8, 10)), lag_ratio=0.06),
                most=1.3)  # fmt: skip
        price = average(MONDAY, LENGTHS)
        flat = level(MONDAY, price)
        self.high = mark(price, "2.625", SENDER, lift=0.05)
        self.go(Write(bill[11:]), *reshape(wrong, flat), Create(self.high[0]),
                Write(self.high[1]), most=1.2)  # fmt: skip
        self.reach("bill", "seven", 0.2)
        self.low = mark(entropy(MONDAY), "1.75")
        self.body = level(MONDAY, entropy(MONDAY))
        waste = VGroup(*(slab(MONDAY, i, price, LOSS, foot=entropy(MONDAY)) for i in range(4)))
        self.waste = waste.set_stroke(width=0)
        excess = MathTex("0.875", font_size=58).move_to(self.waste).set_z_index(6)
        self.drop(flat)
        self.add(self.body, self.waste)
        self.go(FadeIn(self.waste, shift=0.4 * UP), Create(self.low[0]), Write(self.low[1]),
                Write(excess), most=1.2)  # fmt: skip
        self.bill, self.excess = bill, excess

    def _excess(self) -> None:
        self.reach("excess", "excess", 0.2)
        formula = divergence_formula("0.875").move_to([0, FORMULA_Y + 0.12, 0])
        formula[-1].set_color(LOSS)
        self.go(FadeOut(self.bill, shift=0.3 * UP), most=0.35)
        self.go(TransformFromCopy(self.excess, formula[-1]),
                Write(formula[:-1]), most=1.0)  # fmt: skip
        self.reach("excess", "Kullback-Leibler", 0.2)
        name = words("Kullback--Leibler divergence", 44).next_to(formula, DOWN, buff=0.25)
        self.go(Write(name), most=1.3)
        self.reach("p-and-q", "two", 0.2)
        self.go(Indicate(formula[3], 1.7, WHITE), *(pulse(b, 1.2) for b in self.beliefs), most=1.2)
        self.reach("p-and-q", "really", 0.3)
        ring = SurroundingRectangle(self.chances, color=SENDER, corner_radius=0.12, buff=0.09)
        self.go(Indicate(formula[1], 1.7, SENDER), pulse(self.truth_page, 1.1),
                Create(ring), most=1.1)  # fmt: skip
        self.go(FadeOut(ring), most=0.3)
        self.formula, self.name = formula, name

    # The message arrives all the same.

    def _message(self) -> None:
        self.reach("fine", "But", 0.3)
        self.talkers = talkers()
        self.cards = [
            code_card("FRIDAY", FRIDAY_NAMES).move_to([p.get_x(), -1.55, 0]) for p in self.talkers
        ]
        self.go(
            FadeOut(self.body, self.waste, self.excess, self.high, self.low, self.formula,
                    self.name, self.scale, self.ground, self.chances, self.dishes,
                    self.truth_page, self.beliefs, shift=0.3 * DOWN),
            *(Transform(p, t) for p, t in zip(self.people, self.talkers, strict=True)),
            *(FadeIn(card, shift=0.3 * UP) for card in self.cards), most=1.4,
        )  # fmt: skip
        said = words("pizza", 60, SENDER).next_to(self.talkers[0][0], RIGHT, buff=0.4)
        self.reach("look-up", "pizza", 0.3)
        self.go(Write(said), most=0.8)
        self.reach("look-up", "send", 0.3)
        lights = [
            SurroundingRectangle(card[2][0], color=color, corner_radius=0.08, buff=0.12)
            for card, color in zip(self.cards, (SENDER, LISTENER), strict=True)
        ]
        self.go(Create(lights[0]), most=0.6)
        sent = VGroup(*(MathTex("1", font_size=80, color=SENDER) for _ in range(3)))
        sent.arrange(RIGHT, buff=0.28).move_to([0, 2.3, 0])
        digits = self.cards[0][2][0][1]
        self.go(LaggedStart(*(TransformFromCopy(digits, d) for d in sent), lag_ratio=0.3), most=1.2)
        self.reach("look-up", "look", 0.3)
        glyphs = self.cards[1][2][0][1][0]
        self.go(*(ReplacementTransform(digit[0], glyph.copy()) for digit, glyph in
                  zip(sent, glyphs, strict=True)), Create(lights[1]), most=1.1)  # fmt: skip
        self.drop(sent)
        read = words("pizza", 60).next_to(self.talkers[1][0], LEFT, buff=0.4)
        self.reach("look-up", "read", 0.4)
        self.go(TransformFromCopy(self.cards[1][2][0][0], read), most=0.9)
        # The three digits again: one would have been enough.
        self.reach("some-bits", "cost", 0.6)
        tiles = VGroup()
        for color in (SENDER, LOSS, LOSS):
            square = RoundedRectangle(width=0.95, height=0.95, corner_radius=0.12, stroke_width=0,
                                      fill_color=color, fill_opacity=1)  # fmt: skip
            tiles.add(VGroup(square, MathTex("1", font_size=70)))
        tiles.arrange(RIGHT, buff=0.16).move_to([0, -0.6, 0])
        self.go(LaggedStart(*(FadeIn(t, shift=0.3 * UP) for t in tiles), lag_ratio=0.2), most=0.9)
        more = words("+2 for pizza", 54, LOSS).next_to(tiles[1:], DOWN, buff=0.25)
        self.go(Write(more), most=0.7)
        self.reach("only-surprise", "So", 0.3)
        self.gone = VGroup(said, read, tiles, more, *lights, *self.cards)

    def _only_the_surprise(self) -> None:
        """A note as bars for its words: the white ones are in both heads, the rest cross."""
        chance, lacking = random.Random(7), {3, 9, 14, 21}
        his, hers, holes = VGroup(), VGroup(), VGroup()
        missing = []
        count = 0
        for row in range(5):
            x = 0.0
            while x < 4.3:
                width = min(chance.uniform(0.4, 1.1), 4.75 - x)
                y = 0.2 - 0.55 * row
                bar = RoundedRectangle(width=width, height=0.24, corner_radius=0.07, stroke_width=0,
                                       fill_color=SENDER, fill_opacity=1)  # fmt: skip
                bar.move_to([-6.4 + x + width / 2, y, 0])
                twin = bar.copy().shift(8.05 * RIGHT)
                his.add(bar)
                if count in lacking:
                    holes.add(twin.copy().set_fill(opacity=0).set_stroke(LISTENER, 2.5))
                    missing.append((bar, twin.set_fill(WHITE)))
                else:
                    hers.add(twin.set_fill(WHITE))
                x += width + 0.13
                count += 1
        self.go(FadeOut(self.gone), most=0.4)
        self.go(LaggedStart(*(GrowFromEdge(b, LEFT) for b in his),
                lag_ratio=0.05), most=1.5)  # fmt: skip
        self.reach("only-surprise", "work", 0.2)
        known = [b for b in his if all(b is not m for m, _ in missing)]
        self.go(
            *(b.animate.set_fill(WHITE) for b in known),
            LaggedStart(*(TransformFromCopy(a, b) for a, b in zip(known, hers, strict=True)),
                        lag_ratio=0.03),
            most=1.8,
        )  # fmt: skip
        self.go(Create(holes), most=0.6)
        self.reach("only-surprise", "send", 0.4)
        formula = given("H(", "X", r"\mid", "K", ")", size=72).move_to([0, 2.3, 0])
        self.go(
            LaggedStart(*(TransformFromCopy(a, b, path_arc=-0.7) for a, b in missing),
                        lag_ratio=0.25),
            Write(formula), most=2.0,
        )  # fmt: skip
        self.reach("guess-badly", "If", 0.3)
        landed = [twin for _, twin in missing]
        self.gone = VGroup(his, hers, holes, formula, *landed)

    def _bad_guess(self) -> None:
        """The name of pizza grows with every halving, and has no end when the chance is 0."""
        base, unit = -3.35, 0.36
        start = Line([-3.6, base, 0], [3.9, base, 0], stroke_width=7)
        dish = words("pizza", 40).next_to(start, LEFT, buff=0.25)
        self.go(FadeOut(self.gone, shift=0.4 * UP), Create(start), Write(dish), most=0.8)
        tower: Any = VGroup()
        formula: Any = None
        for cue, bits in zip(("badly", "more", "lot"), GUESSES, strict=True):
            self.reach("guess-badly", cue, 0.3)
            new = VGroup()
            for k in range(len(tower), bits):
                box = Rectangle(width=0.5, height=unit * 0.86, stroke_width=0, fill_color=SENDER,
                                fill_opacity=1)  # fmt: skip
                new.add(box.move_to([-3.1, base + unit * (k + 0.62), 0]))
            nxt = MathTex("q", "=", rf"\frac{{1}}{{{2**bits}}}", r"\quad", str(bits),
                          r"\text{ bits}", font_size=66)  # fmt: skip
            nxt[4:].set_color(SENDER)
            nxt.move_to([-1.7, base + 1.4, 0]).align_to([-1.9, 0, 0], LEFT)
            change = Write(nxt) if formula is None else TransformMatchingTex(formula, nxt)
            self.go(LaggedStart(*(GrowFromEdge(b, DOWN) for b in new), lag_ratio=0.25), change,
                    most=1.0)  # fmt: skip
            tower.add(*new)
            formula = nxt
        self.reach("guess-badly", "still", 0.2)
        arrived = words("pizza", 60).next_to(self.talkers[1][0], LEFT, buff=0.4)
        flying = tower.copy()
        self.go(ReplacementTransform(flying, arrived), most=1.1)
        self.reach("guess-badly", "ruled", 0.3)
        never = MathTex("q", "=", "0", r"\quad", r"\infty", r"\text{ bits}", font_size=66)
        never[2:].set_color(LOSS)
        never.move_to(formula).align_to(formula, LEFT)
        endless = VGroup(
            *(tower[0].copy().set_fill(LOSS).move_to([-3.1, base + unit * (k + 0.62), 0])
              for k in range(24))
        )  # fmt: skip
        self.go(
            tower.animate.set_fill(LOSS), TransformMatchingTex(formula, never), FadeOut(arrived),
            LaggedStart(*(FadeIn(b) for b in endless[len(tower):]), lag_ratio=0.1), most=1.3,
        )  # fmt: skip
        self.tower = VGroup(start, dish, tower, never, endless[len(tower) :])

    def _assumption(self) -> None:
        """One page for two heads, and then it is two pages."""
        self.reach("assumption", "And", 0.4)
        pair = heads()
        self.go(FadeOut(self.tower), most=0.35)
        self.go(*(Transform(p, h) for p, h in zip(self.people, pair, strict=True)), most=0.8)
        own = minds(pair)
        y = float(pair[0][0].get_y())
        page = calendar("FRIDAY", WHITE, 2.0).move_to([0, y, 0])
        threads = [Line(h[0].get_right() if k == 0 else h[0].get_left(),
                        page.get_left() if k == 0 else page.get_right(), color=c, stroke_width=4,
                        buff=0.08) for k, (h, c) in
                   enumerate(zip(pair, (SENDER, LISTENER), strict=True))]  # fmt: skip
        self.go(*(draw_network(m) for m in own), FadeIn(page), *(Create(x) for x in threads),
                most=1.3)  # fmt: skip
        self.reach("assumption", "assumption", 0.2)
        his = calendar("FRIDAY", SENDER, 1.5).move_to([-0.85, y, 0])
        hers = calendar("FRIDAY", LISTENER, 1.5).move_to([0.85, y, 0])
        self.go(FadeOut(*threads), TransformFromCopy(page, hers), ReplacementTransform(page, his),
                most=1.3)  # fmt: skip
        self.go(turn_page(hers, "?"), most=0.8)
