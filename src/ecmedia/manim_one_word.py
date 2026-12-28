"""Section 1: two copies of one model, and one word that differs.

The picture runs on the data of `chess.yaml`: the two stories, the message, the 56 bits
that the model made of it, and what the other copy read.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from manim import (
    DOWN,
    LEFT,
    ORIGIN,
    RIGHT,
    UP,
    WHITE,
    Create,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    Indicate,
    Integer,
    LaggedStart,
    Line,
    ReplacementTransform,
    RoundedRectangle,
    Tex,
    Transform,
    TransformFromCopy,
    VGroup,
    Write,
)

from ecmedia.film_minds import load_chess, plain_bits
from ecmedia.manim_kit import (
    DARK,
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    SOURCE,
    FilmScene,
    as_head,
    bits,
    dim,
    draw_network,
    fit,
    fly,
    glow,
    lines,
    network,
    pencil,
    person,
    queen,
    think,
    words,
)
from ecmedia.manim_picture import MIND, heads

HIS, HERS = 3.52 * LEFT, 3.52 * RIGHT
BOX_WIDTH, BOX_HEIGHT, BOX_Y = 6.75, 3.85, 1.9
TALL = 7.5
STORY_SIZE, MESSAGE_SIZE = 38, 46
COLUMNS = 14
STRIP_Y, COUNT_Y = -2.42, -3.52
SERIES = (
    "How to invent entropy",
    "Cross-entropy: Compression ratios as loss functions",
    "This algorithm changed how I think about compression",
)
# Where the two people stand for the whole next section.
CORNERS = (6.35 * LEFT + 2.35 * UP, 6.35 * RIGHT + 2.35 * UP)
# The line that the pencil draws, on which the menu stands.
GROUND = (-4.44, 4.6, -2.1)


def box(color: str, height: float = BOX_HEIGHT) -> Any:
    return RoundedRectangle(width=BOX_WIDTH, height=height, corner_radius=0.2, color=color,
                            stroke_width=4, fill_color=DARK, fill_opacity=1)  # fmt: skip


def spoken(text: str, breaks: str, color: str) -> Any:
    """A message in two lines, broken before a word, so that it is large enough for a phone."""
    first, second = text.split(f" {breaks}", 1)
    rows = [words(line, MESSAGE_SIZE, color) for line in (first, breaks + second)]
    return lines(rows, 0.56, MESSAGE_SIZE)


def letters_of(message: Any) -> list[Any]:
    return [letter for line in message for letter in line[0]]


# The stories in large rows while nothing else is there, and in three rows above a message.
# The braces hold the word that differs.
LARGE = (
    "He is playing in the",
    "{} of a chess",
    "tournament. She is",
    "waiting at home",
    "for news.",
)
SMALL = ("He is playing in the {}", "of a chess tournament.", "She is waiting at home for news.")


@dataclass
class Story:
    """A story in rows. `special` is the word that differs."""

    rows: Any
    special: Any

    @property
    def letters(self) -> list[Any]:
        return [letter for row in self.rows for part in row for letter in part]


def story(text: str, special: str, color: str, rows: tuple[str, ...]) -> Story:
    if " ".join(rows).format(special) != text:
        raise ValueError(f"the rows do not give the story {text!r}")
    size, pitch = (60, 0.86) if rows is LARGE else (STORY_SIZE, 0.53)
    drawn, found = [], None
    for row in rows:
        before, mark, after = row.partition("{}")
        parts = [part for part in (before, special if mark else "", after) if part]
        line = Tex(*parts, font_size=size, color=color)
        drawn.append(line)
        if mark:
            found = line[parts.index(special)]
    return Story(lines(drawn, pitch, size), found)


class OneWord(FilmScene):
    begins = ("twice",)
    ends = ("mondays",)

    def construct(self) -> None:
        self.chess = load_chess(SOURCE / "chess.yaml")
        self._two_copies()
        self._stories()
        self._message()
        self._no_error()
        self._series()
        self._same_ends()
        self._heads()
        self._pencil()
        self.finish()

    def _two_copies(self) -> None:
        """Two machines that fill the picture until the messages need room."""
        one = network(WHITE, 9.5)
        self.go(draw_network(one), most=2.0, by=("twice", "running"))
        self.reach("twice", "running")
        self.his, self.hers = network(SENDER, 5.0), network(LISTENER, 5.0)
        self.boxes = VGroup(box(SENDER, TALL).move_to(HIS), box(LISTENER, TALL).move_to(HERS))
        for model, home in ((self.his, HIS), (self.hers, HERS)):
            model.move_to(home + 2.15 * DOWN + 0.5 * LEFT).set_z_index(1)
        self.go(TransformFromCopy(one, self.hers), ReplacementTransform(one, self.his), most=1.5)
        self.go(FadeIn(self.boxes), most=0.6, by=("writes", "one"))
        self.reach("writes", "left")
        self.go(think(self.his, SENDER), glow(self.boxes[0]), most=1.6)

    def _stories(self) -> None:
        chess = self.chess
        self.piece = queen(SENDER, 2.5).move_to(self.boxes[0].get_corner(DOWN + RIGHT))
        self.piece.shift(0.72 * LEFT + 1.45 * UP).set_z_index(2)
        self.reach("writes", "man")
        self.go(Create(self.piece), most=1.6, by=("told", "he's"))
        self.mine = story(chess.sender_story, "final", SENDER, LARGE)
        self.yours = story(chess.listener_story, "semifinal", WHITE, LARGE)
        self._put(self.mine, self.boxes[0])
        self._put(self.yours, self.boxes[1])
        self.reach("told", "he's")
        for row, seconds in zip(self.mine.rows[:3], (1.1, 0.9, 0.9), strict=True):
            self.go(Write(row), most=seconds)
        self.reach("told", "at", 0.3)
        self.go(Write(self.mine.rows[3]), most=0.8)
        self.go(Write(self.mine.rows[4]), most=0.7, by=("reads", "one"))
        self.reach("reads", "right")
        self.go(think(self.hers, LISTENER), glow(self.boxes[1]), most=1.6)
        # Her story is a copy of his, and so both turn white. One word is not.
        self.reach("one-word", "exactly")
        plain = story(chess.sender_story, "final", WHITE, LARGE)
        self._put(plain, self.boxes[1])
        self.go(TransformFromCopy(self.mine.rows, plain.rows),
                self.mine.rows.animate.set_color(WHITE), most=1.7)  # fmt: skip
        self.reach("one-word", "changed")
        rest = self.yours.rows[1][1]
        self.go(
            self.mine.special.animate.set_color(SENDER),
            FadeOut(plain.special, shift=0.3 * UP),
            FadeIn(self.yours.special.set_color(LISTENER), shift=0.3 * UP),
            ReplacementTransform(plain.rows[1][1], rest),
            most=0.9,
        )
        self.drop(plain.rows)
        self.add(self.yours.rows)
        self.reach("semifinal", "It")
        self.go(think(self.hers, LISTENER), most=1.7)
        self.reach("semifinal", "semifinal", 0.3)
        self.go(Indicate(self.yours.special, 1.25, LISTENER), most=0.9)

    def _put(self, text: Story, home: Any) -> None:
        text.rows.next_to(home.get_corner(UP + LEFT), DOWN + RIGHT, buff=0.26).set_z_index(3)

    def _make_room(self) -> None:
        """Both machines get lower, and their stories run into three rows."""
        chess = self.chess
        small = VGroup(
            box(SENDER).move_to(HIS + BOX_Y * UP), box(LISTENER).move_to(HERS + BOX_Y * UP)
        )
        mine = story(chess.sender_story, "final", WHITE, SMALL)
        yours = story(chess.listener_story, "semifinal", WHITE, SMALL)
        mine.special.set_color(SENDER)
        yours.special.set_color(LISTENER)
        self._put(mine, small[0])
        self._put(yours, small[1])
        spots = [home + (BOX_Y - 0.85) * UP for home in (HIS, HERS)]
        # The rows break in other places, so the words go and come back instead of crossing.
        self.go(FadeOut(self.mine.rows, self.yours.rows), most=0.3)
        self.go(
            *(Transform(a, b) for a, b in zip(self.boxes, small, strict=True)),
            *(m.animate.scale(4.2 / 5.0).move_to(spot) for m, spot in
              zip((self.his, self.hers), spots, strict=True)),
            self.piece.animate.scale(0.7).move_to(
                small[0].get_corner(DOWN + RIGHT) + 0.62 * LEFT + 1.08 * UP),
            most=0.7,
        )  # fmt: skip
        self.go(FadeIn(mine.rows, yours.rows), most=0.35)
        self.mine, self.yours = mine, yours

    def _message(self) -> None:
        chess = self.chess
        self.reach("texts", "He", 0.35)
        self._make_room()
        self.sent = spoken(chess.message, "but", SENDER)
        self.sent.next_to(self.boxes[0], DOWN, buff=0.2)
        self.reach("texts", "I", 0.3)
        self.go(Write(self.sent), most=2.6, by=("squeezes", "The"))
        # As plain text each letter costs eight bits: one column of dots for each of them.
        self.reach("squeezes", "left", 0.3)
        plain = bits(plain_bits(chess.message), SENDER, 45, 0.085, 0.052).set_stroke(width=1)
        columns = len(chess.message)
        order = [plain[row + 8 * column] for row in range(8) for column in range(columns)]
        plain = VGroup(*order).arrange_in_grid(cols=columns, buff=0.055)
        plain.next_to(self.sent, DOWN, buff=0.22)
        count = Integer(len(plain), font_size=52, color=SENDER)
        unit = words("bits", 48, SENDER)
        total = VGroup(count, unit).arrange(RIGHT, buff=0.16, aligned_edge=DOWN)
        total.move_to(HIS + COUNT_Y * UP)
        self.go(LaggedStart(*(FadeIn(dot, shift=0.3 * DOWN) for dot in plain), lag_ratio=0.002),
                FadeIn(total), most=1.1, by=("squeezes", "squeezes"))  # fmt: skip
        self.strip = bits(chess.bits, SENDER, COLUMNS).move_to(HIS + STRIP_Y * UP)
        self.reach("squeezes", "down", 0.4)
        targets = VGroup(*(self.strip[i * len(self.strip) // len(plain)].copy()
                           for i in range(len(plain))))  # fmt: skip
        few = Integer(len(self.strip), font_size=52, color=SENDER).move_to(count, RIGHT)
        self.go(
            fly(plain, targets, 0.001), Transform(count, few), think(self.his, SENDER), most=1.8
        )
        self.drop(plain)
        self.add(self.strip)
        self.reach("unpacks", "right", 0.5)
        self.arrived = self.strip.copy()
        landed = bits(chess.bits, WHITE, COLUMNS).move_to(HERS + STRIP_Y * UP)
        self.total = total
        self.go(
            fly(list(reversed(self.arrived)), list(reversed(landed)), 0.012, -35),
            *dim(self.strip, 0.22),
            total.animate.set_x(HERS[0]).set_color(WHITE),
            most=2.2, by=("unpacks", "and"),
        )  # fmt: skip
        self.reach("unpacks", "and")
        self.go(think(self.hers, LISTENER), most=1.6, by=("new-york", "I'm"))
        self.read = spoken(chess.read, "New", LISTENER)
        self.read.next_to(self.boxes[1], DOWN, buff=0.2)
        self.reach("new-york", "I'm", 0.2)
        self.go(Write(self.read), *dim(self.arrived, 0.4), most=2.2)

    def _no_error(self) -> None:
        """She sees her side only. Somebody who sees both has to lay the messages together."""
        self.reach("no-error", "There's", 0.3)
        his = VGroup(self.boxes[0], self.his, self.mine.rows, self.piece, self.sent)
        his.save_state()
        self.go(his.animate.fade(0.93), think(self.hers, LISTENER), most=1.6)
        self.reach("go-looking", "looking", 0.4)
        self.go(his.animate.restore(), most=1.1)
        frame = RoundedRectangle(width=5.6, height=1.2, corner_radius=0.12, color=LISTENER)
        frame.move_to(self.read)
        self.go(Create(frame), most=0.6)
        self.go(frame.animate.move_to(self.sent).set_color(SENDER), most=0.9)
        unequal = Tex(r"$\neq$", font_size=90, color=LOSS).move_to([0, self.sent.get_y(), 0])
        self.reach("go-looking", "wrong", 0.3)
        self.go(Write(unequal), FadeOut(frame), most=0.6)
        self.marks = VGroup(unequal)
        # The same happens between two people.
        self.reach("like-people", None, 0.1)
        ends = VGroup(*(person(color, 0.72).move_to(model) for color, model in
                        ((SENDER, self.his), (LISTENER, self.hers))))  # fmt: skip
        models = VGroup(self.his, self.hers)
        models.save_state()
        self.go(models.animate.fade(1), FadeIn(ends), 
                *(m.animate.fade(0.9) for m in (self.mine.rows, self.yours.rows, self.piece)),
                most=0.8)  # fmt: skip
        self.reach("series", "machine", 1.2)
        self.go(FadeOut(ends), models.animate.restore(), most=0.7)

    def _series(self) -> None:
        self.reach("series", "machine", 0.35)
        gone = VGroup(self.boxes, self.mine.rows, self.yours.rows, self.piece, self.sent, self.read,
                      self.strip, self.arrived, self.total, self.marks)  # fmt: skip
        one = network(WHITE, 3.3).move_to(5.15 * LEFT + 0.2 * UP)
        self.go(FadeOut(gone), ReplacementTransform(self.his, one),
                ReplacementTransform(self.hers, one.copy()), most=1.5)  # fmt: skip
        self.clear()
        self.add(one)
        title = Tex(r"\textbf{Compression is Intelligence}", font_size=58)
        by = words("Grant Sanderson, 3Blue1Brown, 2026", 36, QUIET)
        parts = VGroup(*(VGroup(words(str(i + 1), 32, QUIET), words(name, 37)).arrange(
            RIGHT, buff=0.25, aligned_edge=UP) for i, name in enumerate(SERIES)))  # fmt: skip
        parts.arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        link = Tex(r"\texttt{youtube.com/watch?v=l6DKRf-fAAM}", font_size=34)
        page = VGroup(title, by, parts, link).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        fit(page, 9.7).next_to(one, RIGHT, buff=0.5).set_y(0.15)
        self.reach("series", "Compression", 0.3)
        self.go(Write(title), most=1.4)
        self.reach("series", "Intelligence", 0.1)
        self.go(LaggedStart(*(Write(part) for part in parts), lag_ratio=0.45), most=2.6,
                by=("series", "don't"))  # fmt: skip
        self.go(FadeIn(by, shift=0.1 * DOWN), think(one, WHITE), most=1.8)
        self.reach("series", "seen", 0.2)
        line = Line(link.get_corner(DOWN + LEFT), link.get_corner(DOWN + RIGHT), stroke_width=2)
        self.go(Write(link), Create(line.shift(0.06 * DOWN)), most=1.2)
        self.reach("same-ends", None, 1.0)
        self.go(FadeOut(page, line, shift=0.6 * RIGHT), most=0.8)
        self.one = one

    def _same_ends(self) -> None:
        """The same model and the same story at both ends: then the message arrives."""
        chess = self.chess
        self.boxes = VGroup(box(SENDER).move_to(HIS + BOX_Y * UP),
                            box(LISTENER).move_to(HERS + BOX_Y * UP))  # fmt: skip
        self.his, self.hers = network(SENDER), network(LISTENER)
        for model, home in ((self.his, HIS), (self.hers, HERS)):
            model.move_to(home + (BOX_Y - 0.85) * UP).set_z_index(1)
        self.go(TransformFromCopy(self.one, self.hers), ReplacementTransform(self.one, self.his),
                FadeIn(self.boxes), most=1.5, by=("same-ends", "same"))  # fmt: skip
        mine, yours = (story(chess.sender_story, "final", WHITE, SMALL) for _ in range(2))
        self._put(mine, self.boxes[0])
        self._put(yours, self.boxes[1])
        self.reach("same-ends", "model", 0.3)
        self.go(think(self.his, SENDER), think(self.hers, LISTENER), most=1.4)
        self.reach("same-ends", "fed", 0.2)
        self.go(Write(mine.rows), Write(yours.rows), most=1.3)
        self.stories = VGroup(mine.rows, yours.rows)
        self.sent = spoken(chess.message, "but", WHITE).next_to(self.boxes[0], DOWN, buff=0.2)
        self.go(Write(self.sent), most=0.9, by=("same-ends", "then"))
        self.strip = bits(chess.bits, WHITE, COLUMNS).move_to(HIS + STRIP_Y * UP)
        letters = letters_of(self.sent)
        parts = [letters[i * len(letters) // len(self.strip)] for i in range(len(self.strip))]
        self.go(self._become(parts, self.strip), most=0.9)
        landed = self.strip.copy().shift(HERS - HIS)
        self.arrived = self.strip.copy()
        self.go(fly(list(reversed(self.arrived)), list(reversed(landed)), 0.008, -35),
                *dim(self.strip, 0.3), most=1.3)  # fmt: skip
        self.read = self.sent.copy().shift(HERS - HIS)
        letters = letters_of(self.read)
        parts = [self.arrived[i * len(landed) // len(letters)] for i in range(len(letters))]
        self.go(self._become(parts, letters), most=1.0)
        self.add(self.read)

    def _become(self, old: Sequence[Any], new: Sequence[Any]) -> Any:
        """Letters turn into bits, or bits into letters, and the old ones stay."""
        pairs = zip(old, new, strict=True)
        return LaggedStart(*(TransformFromCopy(a, b) for a, b in pairs), lag_ratio=0.01)

    def _heads(self) -> None:
        """The boxes become heads, and no two heads hold the same model."""
        self.reach("different-ends", "and", 0.6)
        gone = VGroup(self.stories, self.sent, self.read, self.strip, self.arrived)
        self.go(FadeOut(gone, shift=0.2 * DOWN), most=0.8)
        self.people = heads()
        self.reach("different-ends", "want", 0.2)
        homes = [p[0].get_center() for p in self.people]
        self.go(
            *(Transform(b, as_head(b, p)) for b, p in zip(self.boxes, self.people, strict=True)),
            self.his.animate.scale_to_fit_width(MIND).move_to(homes[0]),
            self.hers.animate.scale_to_fit_width(MIND).move_to(homes[1]),
            most=1.4,
        )
        self.drop(self.boxes)
        self.add(*(p[0] for p in self.people), self.his, self.hers)
        self.go(*(Create(p[1]) for p in self.people), most=0.9)
        other = network(LISTENER, MIND, 11, 0.12).move_to(homes[1]).set_z_index(1)
        self.reach("different-ends", "different", 0.3)
        self.go(Transform(self.hers, other), most=1.6, by=("different-ends", "nobody"))
        # His model is laid over hers, and it does not fit.
        self.reach("different-ends", "nobody", 0.2)
        ghost = self.his.copy()
        self.go(ghost.animate.move_to(homes[1]), most=1.5)
        self.reach("how-little", "So", 0.3)
        self.go(FadeOut(ghost), most=0.6)
        self.go(think(self.his, SENDER), most=1.3, by=("how-little", "can"))
        few = bits("1011010", SENDER, 7, 0.3).move_to(homes[0])
        path = few.copy().move_to(ORIGIN + homes[0][1] * UP)
        self.go(LaggedStart(*(GrowFromCenter(b) for b in few), lag_ratio=0.1),
                few.animate.move_to(path), most=1.4)  # fmt: skip
        self.reach("how-little", "still", 0.4)
        self.go(few.animate.move_to(homes[1]).set_color(WHITE).scale(0.6).set_opacity(0),
                most=1.2)  # fmt: skip
        self.remove(few)
        self.go(think(self.hers, LISTENER), most=1.4)

    def _pencil(self) -> None:
        """The two step aside, and a pencil draws the line for the menu."""
        self.reach("pencil", "There's", 0.3)
        small = [person(color, 0.34).move_to(place)
                 for color, place in zip((SENDER, LISTENER), CORNERS, strict=True)]  # fmt: skip
        self.go(
            FadeOut(self.his, scale=0.3, target_position=small[0]),
            FadeOut(self.hers, scale=0.3, target_position=small[1]),
            *(Transform(p, s) for p, s in zip(self.people, small, strict=True)),
            most=1.4,
        )
        left, right, low = GROUND
        tool = pencil().rotate(-0.55, about_point=ORIGIN).shift([left, low, 0])
        self.reach("pencil", "pencil", 1.7)
        self.go(FadeIn(tool, shift=0.6 * DOWN), most=0.6)
        line = Line([left, low, 0], [right, low, 0], stroke_width=3)
        self.go(Create(line), tool.animate.shift((right - left) * RIGHT), most=1.9)
        self.close(FadeOut(tool, shift=0.8 * UP + 0.5 * RIGHT), most=0.6)
