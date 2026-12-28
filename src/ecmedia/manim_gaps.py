"""Section 4, last part: words that people leave out, and what fills the holes.

The sender drops each word that is the own first guess with a chance of at least 30%, and the
listener fills the hole with another first guess: "key" comes back as "room".
"""

from collections.abc import Sequence
from typing import Any

from manim import (
    DOWN,
    UP,
    WHITE,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    GrowFromEdge,
    LaggedStart,
    ReplacementTransform,
    RoundedRectangle,
    Square,
    Transform,
    TransformFromCopy,
    VGroup,
    Write,
)

from ecmedia.film_minds import GappedText, Word, load_news
from ecmedia.manim_alpha import slab, stand
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    SOURCE,
    FilmScene,
    bits,
    paragraph,
    pulse,
    talkers,
    words,
)
from ecmedia.manim_picture import key_and_room
from ecmedia.manim_props import key, room
from ecmedia.manim_trial import spaced

THRESHOLD = 0.3
# The beginning of a seeded coin, for what people do not send.
TOSSES = "0110100110010110100101100110"
MESSAGES, COLUMNS = 126, 14


def is_hole(word: Word) -> bool:
    return word.sure >= THRESHOLD and word.word.strip().isalpha()


def answers(text: GappedText) -> list[str]:
    """The words of the message with the listener's word in each hole."""
    read, index, found = text.read.split(), -1, []
    for word in text.words:
        index += word.word.startswith(" ")
        found.append(" " + read[index].strip("?.") if is_hole(word) else word.word)
    return found


def hole(word: Any, color: str, size: float) -> Any:
    """A frame of the same height for every word, whatever letters it has."""
    frame = RoundedRectangle(width=float(word.width) + 0.16, height=0.0148 * size,
                             corner_radius=0.1, color=color, stroke_width=5)  # fmt: skip
    return frame.set_x(word.get_x())


class Gaps(FilmScene):
    begins = ("people-dont",)
    ends = ("filled-hole",)

    def construct(self) -> None:
        self.news = load_news(SOURCE / "news.json")
        self._drops()
        self._four_in_five()
        self._aunt()
        self.finish()

    def _drops(self) -> None:
        """Above each word, how sure the sender would have been of it; the surest ones go."""
        text, size = self.news.texts[1], 74
        base, unit = -0.4, 5.0
        self.reach("people-dont", None, 0.2)
        line = spaced([w.word for w in text.words], size, SENDER, -1.35)
        tosses = bits(TOSSES, SENDER, 14, 0.6, 0.2).move_to([0, 1.4, 0])
        self.go(LaggedStart(*(Write(w) for w in line), lag_ratio=0.2),
                LaggedStart(*(FadeIn(b, shift=0.3 * DOWN) for b in tosses), lag_ratio=0.03),
                most=1.6)  # fmt: skip
        self.reach("leave-out", None, 0.2)
        self.go(FadeOut(tosses, shift=0.4 * UP), most=0.4)
        bars = VGroup()
        for word, place in zip(text.words, line, strict=True):
            if word.sure > 0:
                color = SENDER if word.sure >= THRESHOLD else QUIET
                bar = stand(slab(place.width, unit * word.sure, color), place.get_x(), base)
                bars.add(bar)
        sure = [place for word, place in zip(text.words, line, strict=True) if is_hole(word)]
        self.go(*(place.animate.set_opacity(0.3) for place in sure), most=0.8)
        self.reach("drops-word", "leaves", 0.35)
        self.go(*(pulse(place, 1.2) for place in sure), most=1.0)
        told = words("how sure he would have been of each word", 46, QUIET).move_to([0, 3.5, 0])
        self.reach("drops-word", "one", 0.3)
        self.go(LaggedStart(*(GrowFromEdge(b, DOWN) for b in bars), lag_ratio=0.3),
                Write(told), most=1.4)  # fmt: skip
        y = base + unit * THRESHOLD
        limit = DashedLine([-6.7, y, 0], [6.7, y, 0], stroke_width=5).set_z_index(3)
        self.reach("drops-word", "guessed", 0.0)
        self.go(Create(limit), most=0.6)
        dropped = [i for i, w in enumerate(text.words) if is_hole(w)]
        frames = VGroup(*(hole(line[i], SENDER, size).set_y(-1.17) for i in dropped))
        self.go(*(line[i].animate.set_opacity(0) for i in dropped), Create(frames), most=1.0)
        found = spaced(answers(text), size, LISTENER, -2.9)
        fills = VGroup()
        for i, frame in zip(dropped, frames, strict=True):
            word = found[i].copy().set_x(frame.get_x())
            fills.add(word)
        self.reach("fills-hole", "fills", 0.2)
        self.go(LaggedStart(*(Write(f) for f in fills), lag_ratio=0.4), most=1.3)
        self.reach("fills-hole", "guess", 0.4)
        raised = [fill.copy() for fill in fills]
        for word in raised:
            word.align_to(line[4], DOWN)
        self.go(*(a.animate.move_to(b) for a, b in zip(fills, raised, strict=True)), most=0.9)
        self.gone = VGroup(line, bars, told, limit, frames, fills)

    def _four_in_five(self) -> None:
        """One square for each message: full where every hole was filled in right."""
        squares = VGroup()
        for i, whole in enumerate(self.news.whole):
            row, column = divmod(i, COLUMNS)
            color = WHITE if whole else LOSS
            square = Square(0.52, color=color, stroke_width=4, fill_color=color)
            square.set_fill(opacity=float(whole))
            squares.add(square.move_to([0.66 * (column - 6.5), 3.3 - 0.66 * row, 0]))
        self.reach("four-in-five", None, 0.4)
        self.go(FadeOut(self.gone), most=0.35)
        self.go(LaggedStart(*(FadeIn(s, scale=0.5) for s in squares),
                lag_ratio=0.01), most=1.2)  # fmt: skip
        count = words("about 4 in 5", 84).move_to([0, -3.1, 0])
        self.go(Write(count), most=0.8)
        self.reach("aunt", None, 0.35)
        self.go(FadeOut(squares, count), most=0.5)

    def _message(self, x: float, texts: Sequence[str], color: str) -> Any:
        """The message in two lines: the first four words, and the rest."""
        rows = VGroup(spaced(list(texts[:4]), 60, color, 1.0, 5.4),
                      spaced(list(texts[4:]), 60, color, -0.1, 5.4))  # fmt: skip
        for row in rows:
            row.set_x(x)
        return rows

    def _aunt(self) -> None:
        """His sentence stands over what he means, and hers over what she sees."""
        text = self.news.texts[0]
        scene = words(text.scene, 54).move_to([0, 3.4, 0])
        both = talkers(0.95, 2.2, -0.2)
        news = words(text.news, 54, SENDER).move_to([0, 2.6, 0])
        self.go(Write(scene), FadeIn(both), most=1.8)
        self.reach("aunt", "locked", 0.5)
        self.go(Write(news), most=1.7)
        his, hers = both
        small = talkers(0.42, 0.74, 0.75)
        self.reach("spare-key", None, 0.4)
        told = paragraph(text.news, 42, SENDER, 5.4).move_to([-4.2, 2.45, 0])
        self.go(ReplacementTransform(news, told), Transform(his, small[0]), FadeOut(hers), most=0.6)
        sent = self._message(-4.2, [w.word for w in text.words], SENDER)
        flat = [w for row in sent for w in row]
        self.go(LaggedStart(*(Write(w) for w in flat), lag_ratio=0.35), most=2.0)
        meant = key().scale(1.15).move_to([-4.1, -2.1, 0]).rotate(-0.15)
        self.reach("spare-key", "key", 0.3)
        self.go(FadeIn(meant, shift=0.5 * UP), most=0.7)
        holes = [i for i, w in enumerate(text.words) if is_hole(w)]
        rows = [1.17 if i < 4 else 0.07 for i in holes]
        frames = VGroup(*(hole(flat[i], SENDER, 60).set_y(y)
                          for i, y in zip(holes, rows, strict=True)))  # fmt: skip
        self.go(Create(frames), *(flat[i].animate.set_opacity(0.35) for i in holes), most=0.7)
        self.reach("not-heard", None, 0.1)
        read = self._message(4.2, answers(text), LISTENER)
        got = [w for row in read for w in row]
        empty = VGroup(*(hole(got[i], LISTENER, 60).set_y(y)
                         for i, y in zip(holes, rows, strict=True)))  # fmt: skip
        hers = small[1]
        self.go(FadeIn(hers), most=0.5)
        kept = [i for i in range(len(got)) if i not in holes]
        self.go(
            *(TransformFromCopy(flat[i], got[i]) for i in kept),
            *(TransformFromCopy(a, b) for a, b in zip(frames, empty, strict=True)),
            most=1.4,
        )
        self.reach("spare-room", "have", 0.2)
        self.go(Write(got[holes[0]]), most=0.6)
        self.reach("spare-room", "room", 0.3)
        guest = room().scale(0.98).move_to([4.0, -2.2, 0])
        self.go(Write(got[holes[1]]), empty[1].animate.set_color(LOSS),
                FadeIn(guest, shift=0.4 * UP), most=1.0)  # fmt: skip
        self.go(pulse(guest, 1.03), most=1.0)
        # What the two think of goes into the two heads of the picture that the film began with.
        self.stand(self.at("spare-room", "room") + 1.8)
        pair, things, between = key_and_room()
        self.go(FadeOut(scene, told, his, hers, sent, frames, read, empty), most=0.4)
        self.go(*(Create(p, lag_ratio=0.4) for p in pair), ReplacementTransform(meant, things[0]),
                ReplacementTransform(guest, things[1]), most=0.9)  # fmt: skip
        self.go(FadeIn(between), most=0.4)
