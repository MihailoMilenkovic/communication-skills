"""Section 4: the rule of 2011 on the thirteen messages, word by word.

First one word of one message, with the model's own numbers: the sender adds bits until
"piano" is sixteen times likelier than every other word that fits. On the listener's side
"plan" also fits, and there it is the likelier one. Then the margin alpha grows, and more
messages arrive.
"""

from math import log2
from typing import Any

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    LaggedStart,
    Line,
    MathTex,
    ReplacementTransform,
    RoundedRectangle,
    Square,
    SurroundingRectangle,
    VGroup,
    Write,
)

from ecmedia.film_minds import Minds, load_minds
from ecmedia.manim_alpha import slab, stand
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    SOURCE,
    FilmScene,
    bits,
    fit,
    on_line,
    words,
)
from ecmedia.manim_thirteen import HOSPITAL

ALPHAS = (1, 2, 4, 8)
PIANO, WORD, BUILD = 1, 1, 5
MARGIN = 4**2


def stop_mark(count: int) -> int:
    """How many bits it takes to say that a word has `count` bits (an Elias gamma code)."""
    return 2 * int(log2(count + 1)) + 1


def spaced(tokens: list[str], size: float, color: str, y: float, room: float = 13.2) -> Any:
    """The words of a message as separate parts on one line."""
    parts = VGroup(*(words(token.strip(), size, color) for token in tokens))
    x = 0.0
    for part, token in zip(parts, tokens, strict=True):
        x += 0.0052 * size if token.startswith(" ") else 0.0012 * size
        part.align_to([x, 0, 0], LEFT)
        x += float(part.width)
    fit(parts, room)
    scale = min(1.0, room / x)
    on_line(parts, y, size * scale)
    return parts.set_x(0)


def check(minds: Minds) -> None:
    step = minds.piano[WORD]
    if step.chance <= MARGIN * step.rivals[-1].chance:
        raise ValueError("the sender stopped too early")
    spent = sum(len(s.bits) + stop_mark(len(s.bits)) for s in minds.piano)
    if spent != minds.messages[PIANO].rule[4].bits:
        raise ValueError("the words do not add up to the bill of the message")


class Trial(FilmScene):
    begins = ("tried-it",)
    ends = ("not-cheap",)

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        check(self.minds)
        self._word_by_word()
        self._small_margins()
        self._piano()
        self._volvo()
        self._eight()
        self.finish()

    def _word_by_word(self) -> None:
        steps = self.minds.piano[:-1]
        self.line = spaced([s.token for s in steps], 62, SENDER, 3.1)
        story = self.minds.messages[PIANO].sender_story
        first, second = story.split(". ")
        his = VGroup(words(first + ".", 46, SENDER), words(second, 46, SENDER))
        his[0].move_to([0, -1.3, 0])
        his[1].move_to([0, -1.95, 0])
        self.reach("tried-it", None, 0.2)
        self.go(LaggedStart(*(Write(w) for w in self.line), lag_ratio=0.2), most=1.6)
        self.go(Write(his), most=0.9)
        hers = RoundedRectangle(width=9.4, height=1.0, corner_radius=0.16, color=LISTENER,
                                stroke_width=5).move_to([0, -3.1, 0])  # fmt: skip
        what = words("?", 70, LISTENER).move_to(hers)
        self.stacks = VGroup()
        for word, step in zip(self.line, steps, strict=True):
            stack = bits(step.bits, SENDER, 1, 0.21, 0.055)
            stack.move_to([word.get_center()[0], 2.65, 0], aligned_edge=UP)
            self.stacks.add(stack)
        self.reach("tried-it", "word", 0.3)
        self.go(LaggedStart(*(FadeIn(s, shift=0.25 * DOWN) for s in self.stacks), lag_ratio=0.35),
                most=1.9)  # fmt: skip
        self.reach("tried-it", "nothing", 0.3)
        self.go(Create(hers), Write(what), most=0.8)
        self.reach("alpha-one", None, 0.4)
        self.go(FadeOut(self.line, self.stacks, his, hers, what), most=0.4)

    # The dial, and which of the thirteen arrive.

    def _small_margins(self) -> None:
        self.left, self.step, self.dial_y = -2.9, 1.9, 2.75
        track = Line([self.left, self.dial_y, 0], [self.left + 3 * self.step, self.dial_y, 0],
                     color=QUIET, stroke_width=8)  # fmt: skip
        marks, self.values = VGroup(), VGroup()
        for i, value in enumerate(ALPHAS):
            x = self.left + self.step * i
            marks.add(Dot([x, self.dial_y, 0], radius=0.11, color=QUIET))
            self.values.add(MathTex(str(value), font_size=72).move_to([x, self.dial_y + 0.62, 0]))
        sign = MathTex(r"\alpha", font_size=120).move_to([-4.3, self.dial_y + 0.1, 0])
        self.knob = Dot([self.left, self.dial_y, 0], radius=0.26, color=WHITE).set_z_index(3)
        self.boxes = VGroup(*(Square(0.78, color=QUIET, stroke_width=4, fill_color=WHITE)
                              for _ in range(13))).arrange(RIGHT, buff=0.2)  # fmt: skip
        self.boxes.move_to([0, 1.0, 0])
        self.go(Create(track), FadeIn(marks, self.knob, self.boxes), Write(self.values),
                Write(sign), most=1.0)  # fmt: skip
        self.dial = VGroup(track, marks, self.values, sign, self.knob, self.boxes)
        self.full = [False] * 13
        self.count: Any = None
        self.reach("alpha-one", "stops", 0.5)
        self._turn_to(1, 2.2)
        self.reach("the-feds", None, 0.1)
        message = self.minds.messages[HOSPITAL]
        sent = words(message.sent, 53, SENDER).move_to([0, -1.6, 0])
        read = words(message.rule[1].read, 53, LISTENER).move_to([0, -2.75, 0])
        self.go(Write(sent), most=1.3)
        self.reach("the-feds", "it's", 0.2)
        self.go(Write(read), most=2.4)
        self.reach("alpha-four-ten", None, 0.4)
        self.go(FadeOut(sent, read), most=0.4)
        self._turn_to(4, 1.4)
        wrong = [m.rule[4].read for m in self.minds.messages if m.rule[4].read != m.sent]
        self.wrong = VGroup()
        for i, text in enumerate(wrong):
            line = words(" ".join(text.split()), 48, LISTENER)
            self.wrong.add(line.move_to([0, -1.6 - 0.85 * i, 0]))
        self.reach("alpha-four-ten", "arrive", 0.2)
        self.go(LaggedStart(*(Write(line) for line in self.wrong), lag_ratio=0.3), most=1.8)
        self.reach("alpha-four-ten", "one", 0.1)
        chosen = next(line for line, text in zip(self.wrong, wrong, strict=True) if "plan" in text)
        self.go(*(line.animate.set_opacity(0.25) for line in self.wrong if line is not chosen),
                most=0.6)  # fmt: skip
        self.chosen = chosen

    def _turn_to(self, alpha: int, seconds: float) -> None:
        place = ALPHAS.index(alpha)
        arrived = self.minds.arrives(alpha)
        moves = [self.knob.animate.move_to([self.left + self.step * place, self.dial_y, 0])]
        moves += [value.animate.set_opacity(1.0 if i == place else 0.4)
                  for i, value in enumerate(self.values)]  # fmt: skip
        self.go(*moves, most=0.7)
        flips = [box.animate.set_fill(WHITE if new else LOSS, opacity=float(new))
                 for box, new, old in zip(self.boxes, arrived, self.full, strict=True)
                 if new != old]  # fmt: skip
        count = words(f"{sum(arrived)} of 13", 92).move_to([0, -0.35, 0])
        change = Write(count) if self.count is None else ReplacementTransform(self.count, count)
        self.go(LaggedStart(*flips, lag_ratio=0.2), change, most=seconds - 0.7)
        self.count, self.full = count, arrived

    def _piano(self) -> None:
        """The piano that turned into a plan: which word is likelier, for him and for her."""
        message = self.minds.messages[PIANO]
        self.reach("moving-house", None, 0.3)
        self.go(FadeOut(self.dial, self.count, *(w for w in self.wrong if w is not self.chosen)),
                self.chosen.animate.set_opacity(0), most=0.6)  # fmt: skip
        first, second = message.sender_story.split(". ")
        story = VGroup(words(first + ".", 42, SENDER), words(second, 42, SENDER))
        story[0].move_to([0, 3.65, 0])
        story[1].move_to([0, 3.1, 0])
        self.go(Write(story), most=1.4)
        tokens = [s.token for s in self.minds.piano[:-1]]
        sent = spaced(tokens, 66, SENDER, 2.0)
        read = spaced([t.replace("piano", "plan") for t in tokens], 66, LISTENER, 1.05)
        self.reach("moving-house", "piano", 0.4)
        self.go(LaggedStart(*(Write(w) for w in sent), lag_ratio=0.3), most=2.2)
        step = self.minds.piano[WORD]
        his = (step.chance, step.rivals[-1].chance)
        hers = (self.minds.piano_listener[" piano"], self.minds.piano_listener[" plan"])
        base, high = -2.4, 2.2
        charts = VGroup()
        for x, pair, unit, color in (
            (-3.6, his, high / max(his), SENDER), (3.6, hers, high / max(hers), LISTENER)
        ):  # fmt: skip
            chart = VGroup(Line([x - 2.5, base, 0], [x + 2.5, base, 0], stroke_width=4))
            for j, (chance, word) in enumerate(zip(pair, ("piano", "plan"), strict=True)):
                best = chance == max(pair)
                shade = (color if color == SENDER else LOSS) if best else QUIET
                bar = stand(slab(1.7, unit * chance, shade), x - 1.15 + 2.3 * j, base)
                name = words(word, 54).set_x(bar.get_x())
                on_line([name], base - 0.55, 54)
                chart.add(VGroup(bar, name))
            title = "how likely for him" if color == SENDER else "how likely for her"
            who = words(title, 46, color)
            chart.add(who.move_to([x, base - 1.2, 0]))
            charts.add(chart)
        self.go(Create(charts[0][0]), *(GrowFromEdge(charts[0][j][0], DOWN) for j in (1, 2)),
                FadeIn(charts[0][1][1], charts[0][2][1]), Write(charts[0][3]), most=1.1,
                by=("the-plan", "She"))  # fmt: skip
        self.reach("the-plan", None, 0.1)
        self.go(LaggedStart(*(Write(w) for w in read), lag_ratio=0.3), most=1.6)
        self.go(Create(charts[1][0]), *(GrowFromEdge(charts[1][j][0], DOWN) for j in (1, 2)),
                FadeIn(charts[1][1][1], charts[1][2][1]), Write(charts[1][3]),
                most=1.1)  # fmt: skip
        rings = VGroup()
        for line, color in ((sent, SENDER), (read, LOSS)):
            rings.add(SurroundingRectangle(line[WORD], color=color, buff=0.08, stroke_width=5))
        self.go(Create(rings), most=0.6)
        self.reach("notice-volvo", None, 0.35)
        self.go(FadeOut(story, sent, charts, rings, self.chosen), read.animate.shift(2.0 * DOWN),
                most=0.6)  # fmt: skip
        self.read = read

    def _volvo(self) -> None:
        """The two wrong readings: the one that she would notice, and the other one."""
        tokens = self.minds.messages[HOSPITAL].rule[1].read.split()
        line = spaced([" " + t for t in tokens], 66, LISTENER, 1.05)
        self.go(FadeIn(line, shift=0.3 * DOWN), most=0.5)
        ring = SurroundingRectangle(line[-1], color=LOSS, buff=0.1, stroke_width=6)
        self.go(Create(ring), most=0.5)
        self.reach("notice-volvo", "plan", 0.4)
        second = SurroundingRectangle(self.read, color=LOSS, buff=0.15, stroke_width=6)
        self.go(ReplacementTransform(ring, second), line.animate.set_opacity(0.35), most=0.7)
        self.reach("alpha-eight", None, 0.5)
        self.go(FadeOut(line, second, self.read), FadeIn(self.dial, self.count), most=0.5)

    def _eight(self) -> None:
        self._turn_to(8, 1.7)
        tokens = [" " + t for t in self.minds.messages[BUILD].sent.split()]
        line = spaced(tokens, 58, SENDER, -1.9)
        word = tokens.index(" merge")
        self.reach("alpha-eight", "partly", 0.2)
        self.go(FadeIn(line), most=0.5)
        ring = SurroundingRectangle(line[word], color=LOSS, buff=0.1, stroke_width=6)
        apart = words("further apart than 8", 56, LOSS).next_to(ring, DOWN, buff=0.25)
        self.go(Create(ring), Write(apart), most=0.8)
        self.close(FadeOut(self.dial[:-1], self.count, line, ring, apart), most=0.5)
