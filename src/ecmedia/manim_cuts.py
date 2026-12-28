"""Section 3, middle: a language model cuts the line, and a hair is enough to get lost.

The sentence is a point on the line, inside the slice of each of its words. Fifty-six bits
name that point. The listener's model makes almost the same cuts, but not the same ones,
and after one word the needle stands in another sentence.
"""

from typing import Any

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Brace,
    Create,
    DashedLine,
    DecimalNumber,
    FadeIn,
    FadeOut,
    Line,
    MathTex,
    Rectangle,
    ReplacementTransform,
    Transform,
    VGroup,
    Write,
)

from ecmedia.film_minds import Step, load_chess, load_minds
from ecmedia.manim_alone import LINE_Y
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    SOURCE,
    FilmScene,
    bits,
    words,
)
from ecmedia.manim_line import (
    HIGH,
    LEFT_EDGE,
    WIDE,
    Level,
    flight,
    frame,
    needle,
    put,
    said,
    set_needle,
    x_of,
)

TOP_Y, LOW_Y = 1.25, -1.25
SAID_Y = 3.1


def product(steps: list[Step], count: int) -> float:
    """The bits of the first words: log2 of 1 over the width of their slice."""
    return sum(step.bits for step in steps[:count])


class Cuts(FilmScene):
    begins = ("with-sentences",)
    ends = ("same-cuts",)

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        self.steps = self.minds.sender
        self.outline = frame(LINE_Y)
        self.add(self.outline)
        self._first_cuts()
        self._into_the_words()
        self._to_the_end()
        self.finish()

    def _first_cuts(self) -> None:
        self.level = Level(self.steps[0], LINE_Y)
        self.reach("with-sentences", "language", 0.2)
        who = words("the next word", 46, QUIET).move_to([0, SAID_Y - 0.4, 0])
        ends = VGroup(MathTex("0", font_size=60).move_to([x_of(0), LINE_Y - 1.1, 0]),
                      MathTex("1", font_size=60).move_to([x_of(1), LINE_Y - 1.1, 0]))  # fmt: skip
        self.go(FadeIn(ends), Write(who), most=1.0)
        self.reach("cuts-line", "cuts", 0.2)
        fills = self.level.slices
        starts = [put(slab.copy(), low, low + 0.0005, LINE_Y) for slab, (low, _) in
                  zip(fills, self.level.ends, strict=True)]  # fmt: skip
        self.go(*(ReplacementTransform(a, b) for a, b in zip(starts, fills, strict=True)), most=2.0)
        self.go(FadeIn(self.level.names), most=0.8)
        mark = next(s for s in self.steps[0].slices if s[0].strip() == '"')
        spot = Line([x_of(mark[1]), LINE_Y - 0.75, 0], [x_of(mark[2]), LINE_Y - 0.75, 0])
        brace = Brace(spot, DOWN, buff=0.05)
        note = words("an opening quotation mark", 42).next_to(brace, DOWN, buff=0.12)
        self.reach("cuts-line", "next", 0.2)
        self.go(Create(brace), Write(note), most=1.0)
        self.reach("likely-wide", "wide", 0.6)
        shares = VGroup()
        for word, low, high in self.steps[0].slices:
            if high - low > 0.06 and word.strip():
                number = MathTex(rf"{100 * (high - low):.0f}\%", font_size=50)
                shares.add(number.move_to([x_of((low + high) / 2), LINE_Y + 1.02, 0]))
        self.go(Write(shares), most=0.9)
        self.reach("word-i", "I", 0.3)
        self.go(FadeOut(shares, brace, note, who, ends), most=0.6)

    def _count(self, value: float) -> Any:
        number = DecimalNumber(value, num_decimal_places=1, font_size=72, color=SENDER)
        return number.next_to(self.law, RIGHT, buff=0.25)

    def _into_the_words(self) -> None:
        step = self.steps[0]
        self.pin = needle(step.needle, LINE_Y)
        self.go(FadeIn(self.pin, shift=0.5 * DOWN), self.level.taken.animate.set_fill(SENDER),
                most=0.7)  # fmt: skip
        self.law = MathTex(r"\log_2 \frac{1}{\text{width}} =", font_size=64)
        self.law.move_to([-1.0, -1.45, 0])
        self.count = self._count(0.0)
        self.strip = bits(load_chess(SOURCE / "chess.yaml").bits, SENDER, 28, 0.31, 0.09)
        self.strip.move_to([0, -3.0, 0])
        for square in self.strip:
            square.save_state()
            square.set_stroke(opacity=0.25).set_fill(opacity=0)
        self.written: Any = None
        self.done = 0
        self.reach("word-i", "go", 0.3)
        self.go(FadeIn(self.law, self.count, self.strip), most=0.5)
        self._next(1.7)
        self.reach("word-i", "after", 0.6)
        self._next(1.5)
        self.reach("and-again", "And", 0.3)
        self._next(1.4)

    def _next(self, seconds: float) -> None:
        """One word further: into its slice, and the message and the bill get longer."""
        k = self.done
        below = Level(self.steps[k + 1], LINE_Y)
        if k:
            self.go(self.level.taken.animate.set_fill(SENDER), most=min(0.3, 0.25 * seconds))
            seconds -= min(0.3, 0.25 * seconds)
        total = product(self.steps, k + 1)
        line = words(said(self.steps, k + 1), 64, SENDER).move_to([0, SAID_Y, 0])
        lit = [square.animate.restore() for square in self.strip[int(product(self.steps, k)) :
               min(56, int(total))]]  # fmt: skip
        change = Write(line) if k == 0 else ReplacementTransform(self.written, line)
        self.go(*flight(self.level, below, self.pin), change,
                self.count.animate.set_value(total), *lit, most=seconds)  # fmt: skip
        self.drop(self.level.whole)
        self.add(below.slices, below.names)
        self.level, self.written, self.done = below, line, k + 1

    def _to_the_end(self) -> None:
        self.reach("thin-slice", "end", 0.5)
        for _ in range(self.done, len(self.steps) - 1):
            self._next(0.62)
        # The whole line again: the slice of the whole message is thinner than a hair.
        self.reach("thin-slice", "What", 0.2)
        whole = Level(self.steps[0], LINE_Y)
        total = product(self.steps, len(self.steps))
        spot = set_needle(self.pin.copy(), self.steps[0].needle)
        self.go(FadeOut(self.level.whole), FadeIn(whole.whole), Transform(self.pin, spot),
                self.count.animate.set_value(total),
                *(square.animate.restore() for square in self.strip), most=1.5)  # fmt: skip
        self.reach("same-bill", None, 0.3)
        price = words("56 bits", 72).next_to(self.count, RIGHT, buff=0.9)
        self.go(Write(price), most=0.8)
        self.level = whole
        self.close(FadeOut(price, self.law, self.count, self.written, self.strip), most=0.5)


def spelled(text: str, y: float, color: str) -> Any:
    line = words(text, 60, color)
    return line.move_to([0, y, 0]).align_to([LEFT_EDGE, 0, 0], LEFT)


class Apart(FilmScene):
    begins = ("same-cuts",)
    ends = ("why-english",)

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        self._same()
        self._a_hair()
        self._next_door()
        self.finish()

    def _same(self) -> None:
        first = self.minds.sender[0]
        level = Level(first, LINE_Y)
        level.taken.set_fill(SENDER)
        pin, outline = needle(first.needle, LINE_Y), frame(LINE_Y)
        self.add(level.slices, level.names, outline, pin)
        self.reach("same-cuts", "one", 0.3)
        self.his = Level(first, TOP_Y)
        self.hers = Level(first, LOW_Y)
        self.his.taken.set_fill(SENDER)
        self.hers.taken.set_fill(LISTENER)
        self.pins = VGroup(needle(first.needle, TOP_Y), needle(first.needle, LOW_Y))
        self.frames = VGroup(frame(TOP_Y), frame(LOW_Y))
        self.go(
            *(ReplacementTransform(a.copy(), b) for a, b in
              zip((level.whole, outline, pin),
                  (self.hers.whole, self.frames[1], self.pins[1]), strict=True)),
            *(ReplacementTransform(a, b) for a, b in
              zip((level.whole, outline, pin),
                  (self.his.whole, self.frames[0], self.pins[0]), strict=True)),
            most=1.4,
        )  # fmt: skip
        self.texts: list[Any] = [None, None]
        for k, cue in enumerate(("looks", "reads", "words")):
            self.reach("same-cuts", cue, 0.35)
            self._both(k, k, (self.minds.sender, self.minds.sender), 1.25)
        self.reach("have-to-be", "But", 0.3)
        self._home(1.3)

    def _both(self, i: int, j: int, steps: tuple[list[Step], list[Step]], seconds: float) -> None:
        """Both go into the slice where the needle is, each on the own line."""
        colors, heights = (SENDER, LISTENER), (SAID_Y, -SAID_Y)
        levels, moves = [self.his, self.hers], []
        below = []
        for side, k in enumerate((i, j)):
            new = Level(steps[side][k + 1], (TOP_Y, LOW_Y)[side])
            below.append(new)
            moves += flight(levels[side], new, self.pins[side])
            text = spelled(said(steps[side], k + 1), heights[side], colors[side])
            old = self.texts[side]
            moves.append(Write(text) if old is None else ReplacementTransform(old, text))
            self.texts[side] = text
        self.go(*(level.taken.animate.set_fill(color) for level, color in
                  zip(levels, colors, strict=True)), most=0.3)  # fmt: skip
        self.go(*moves, most=seconds - 0.3)
        self.drop(self.his.whole, self.hers.whole)
        self.his, self.hers = below
        self.add(*(part for level in below for part in (level.slices, level.names)))

    def _home(self, seconds: float) -> None:
        """Back to the whole line on both sides."""
        first = self.minds.sender[0]
        his, hers = Level(first, TOP_Y), Level(first, LOW_Y)
        spots = [set_needle(pin.copy(), first.needle) for pin in self.pins]
        self.go(
            FadeOut(self.his.whole, self.hers.whole, *self.texts), FadeIn(his.whole, hers.whole),
            *(Transform(pin, spot) for pin, spot in zip(self.pins, spots, strict=True)),
            most=seconds,
        )  # fmt: skip
        self.his, self.hers, self.texts = his, hers, [None, None]

    def _a_hair(self) -> None:
        self.reach("by-a-hair", "semifinal", 0.4)
        tags = VGroup()
        for text, y, color in (("final", SAID_Y, SENDER), ("semifinal", -SAID_Y, LISTENER)):
            tags.add(words(text, 64, color).move_to([0, y, 0]).align_to([x_of(1), 0, 0], RIGHT))
        self.go(Write(tags), most=0.8)
        # Each cut of his line, and where the same cut is on hers.
        self.reach("by-a-hair", "cuts", 0.4)
        moved = Level(self.minds.listener[0], LOW_Y)
        places = {word: (low, high) for word, low, high in self.minds.listener[0].slices}
        threads = VGroup()
        for word, low, high in self.minds.sender[0].slices:
            if word in places and high - low > 0.012:
                for a, b in zip((low, high), places[word], strict=True):
                    threads.add(Line([x_of(a), TOP_Y - HIGH / 2 - 0.05, 0],
                                     [x_of(b), LOW_Y + HIGH / 2 + 0.05, 0], color=QUIET,
                                     stroke_width=3))  # fmt: skip
        slides = []
        for (word, _, _), slab in zip(self.minds.sender[0].slices, self.hers.slices, strict=True):
            if word in places:
                slides.append(slab.animate.become(put(slab.copy(), *places[word], LOW_Y)))
            else:
                slides.append(FadeOut(slab))
        self.go(*slides, FadeOut(self.hers.names), FadeIn(moved.names), Create(threads), most=1.7)
        self.drop(self.hers.whole)
        self.hers = moved
        self.add(moved.slices, moved.names)
        self.reach("bits-fine", "needle", 0.2)
        self.go(self.his.taken.animate.set_fill(SENDER), self.hers.taken.animate.set_fill(LISTENER),
                *(pin.animate(rate_func=lambda t: 4 * t * (1 - t)).shift(0.12 * UP)
                  for pin in self.pins), most=1.0)  # fmt: skip
        self.extra = VGroup(threads, tags)

    def _maps(self) -> Any:
        """Each whole line, small, with the slice that fills the picture now, and how much
        larger it is drawn. The needle is at the same place in both."""
        maps = VGroup()
        for step, y, edge in ((self.minds.sender[0], 3.72, TOP_Y + HIGH / 2),
                              (self.minds.listener[0], -3.72, LOW_Y - HIGH / 2)):  # fmt: skip
            side = 1 if y > 0 else -1
            bar = Rectangle(width=WIDE, height=0.2, stroke_width=0, fill_color=QUIET,
                            fill_opacity=0.55).move_to([0, y, 0])  # fmt: skip
            a, b = x_of(step.low), x_of(step.high)
            box = Rectangle(width=b - a + 0.06, height=0.36, color=WHITE, stroke_width=4)
            box.move_to([(a + b) / 2, y, 0])
            pin = Line([x_of(step.needle), y - 0.22, 0], [x_of(step.needle), y + 0.22, 0],
                       color=LOSS, stroke_width=5)  # fmt: skip
            rays = VGroup()
            for near, far in ((a, x_of(0)), (b, x_of(1))):
                rays.add(Line([near, y - 0.18 * side, 0], [far, edge, 0], stroke_width=2,
                              stroke_opacity=0.45))  # fmt: skip
            times = MathTex(rf"\times {1 / (step.high - step.low):.0f}", font_size=54)
            times.move_to([6.1, y - 0.5 * side, 0])
            maps.add(VGroup(bar, rays, box, pin, times))
        return maps

    def _next_door(self) -> None:
        sent, got = self.minds.sender, self.minds.listener
        self.reach("bits-fine", "hair", 0.7)
        maps = self._maps()
        self.go(FadeOut(self.extra), most=0.4)
        self._both(0, 0, (sent, got), 1.6)
        self.go(FadeIn(maps), most=0.6, by=("next-door", "lands"))
        # The same point, in the slice of one word above and of another word below.
        self.reach("next-door", "lands", 0.2)
        link = DashedLine(self.pins[0][0].get_end(), self.pins[1][1].get_center(), stroke_width=4)
        names = VGroup()
        for side, (step, color) in enumerate(((sent[1], SENDER), (got[1], LISTENER))):
            pin = self.pins[side]
            name = words(step.token.strip(), 66, color)
            y = TOP_Y + 1.42 if side == 0 else LOW_Y - 1.2
            names.add(name.move_to([pin[0].get_center()[0], y, 0]))
        self.go(Create(link), self.his.taken.animate.set_fill(SENDER),
                self.hers.taken.animate.set_fill(LISTENER), Write(names), most=1.0)  # fmt: skip
        self.reach("next-door", "from", 0.3)
        self.go(FadeOut(link, names, maps), most=0.35)
        for k in range(1, 5):
            self._both(k, k, (sent, got), 1.0)
        bar = Line(self.texts[1].get_corner(UP + LEFT), self.texts[1].get_corner(DOWN + LEFT),
                   color=LOSS, stroke_width=9).shift(0.18 * LEFT)  # fmt: skip
        self.go(Create(bar), most=0.4)
        self.reach("why-english", "What", 0.95)
        self.close(FadeOut(self.his.whole, self.frames[0], self.pins, self.texts[1], bar,
                           self.texts[0]), most=0.5)  # fmt: skip
