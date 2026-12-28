"""Section 8, last part: the picture of the film twice more, and the chess message arrives.

First the picture comes back with a queen and a suitcase, and with what lies below both heads.
Then the chess message goes once more, with 59 bits instead of 56, as both sides use only the
model that they share. At the end both heads hold a queen.
"""

from typing import Any

from manim import (
    BLACK,
    DOWN,
    RIGHT,
    UP,
    WHITE,
    Create,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    LaggedStart,
    MathTex,
    ReplacementTransform,
    Transform,
    VGroup,
    Write,
)

from ecmedia.film_minds import load_minds
from ecmedia.film_rule import MEANINGS, MINE
from ecmedia.manim_alpha import EARLY, SAFE, slab
from ecmedia.manim_kit import (
    LISTENER,
    LOSS,
    QUIET,
    SENDER,
    SOURCE,
    FilmScene,
    as_head,
    network,
    pulse,
    queen,
    think,
    words,
)
from ecmedia.manim_one_word import BOX_Y, HERS, HIS, SMALL, box, spoken, story
from ecmedia.manim_picture import lost_queen, send, thought
from ecmedia.manim_price import tile

CHESS, ROW, PITCH = 12, 15, 0.38


class HowLittle(FilmScene):
    """The first picture again, and the last thought of the film."""

    begins = ("so-how-little",)
    ends = ("once-more",)

    def construct(self) -> None:
        pair, things, between = lost_queen()
        self.go(FadeIn(pair, things), most=0.7)
        send(self, things[0], between, 1.2)
        self.reach("surprise-you", None, 0.1)
        self.go(FadeOut(between), *(
            VGroup(pair[k], things[k]).animate.scale(0.8).move_to([x, 0.45, 0])
            for k, x in enumerate((-4.9, 4.9))), most=0.9)  # fmt: skip
        codes = VGroup(*(tile(t, SENDER) for t in MEANINGS[MINE].tosses[:SAFE])).scale(0.8)
        codes.arrange(RIGHT, buff=0.18).move_to([0, pair[0][0].get_y(), 0])
        self.reach("surprise-you", "surprise", 0.3)
        self.go(LaggedStart(*(FadeIn(c, shift=0.7 * RIGHT) for c in codes[:EARLY]), lag_ratio=0.4),
                most=1.1)  # fmt: skip
        # A wrong guess is in neither head, so both see a question that nobody asks.
        self.reach("then-more", "guess", 0.2)
        ask = words("?", 150, LOSS).move_to([0, codes.get_y() + 1.5, 0])
        self.go(Write(ask), most=0.8)
        self.reach("then-more", "neither", 0.2)
        self.go(FadeOut(ask), most=0.9)
        self.reach("both-heads", "sure", 0.4)
        ground = slab(11.6, 0.55, WHITE).move_to([0, -2.75, 0])
        told = words("what we both have", 50, BLACK).move_to(ground)
        self.go(GrowFromCenter(ground), most=0.9)
        self.go(FadeIn(told), most=0.4)
        self.reach("both-heads", "rest", 0.3)
        self.go(LaggedStart(*(FadeIn(c, shift=0.7 * RIGHT) for c in codes[EARLY:]), lag_ratio=0.4),
                most=1.1)  # fmt: skip
        self.reach("my-guess", None, 0.1)
        law = MathTex(r"H(X \mid K)", font_size=76).move_to([0, 3.35, 0])
        self.go(Write(law), most=0.9)
        self.reach("my-guess", "you", 0.4)
        self.go(FadeOut(law, shift=0.2 * UP), most=0.35)
        doubt = MathTex(r"\alpha = \,?", font_size=96).move_to([0, 3.35, 0])
        self.go(Write(doubt), most=0.8)
        self.close(FadeOut(pair, things, codes, ground, told, doubt), most=0.6)
        self.finish()


class LastRun(FilmScene):
    """The chess message once more, and neither side uses its own story."""

    begins = ("once-more",)
    ends = None

    def construct(self) -> None:
        self.minds = load_minds(SOURCE / "minds.json")
        self.message = self.minds.messages[CHESS]
        self._two_boxes()
        self._shared()
        self._arrives()
        self.finish()

    def _two_boxes(self) -> None:
        """The first picture of the film: two boxes, two stories, and one word that differs."""
        self.boxes, self.models, self.stories = VGroup(), VGroup(), []
        for color, home, text, special in ((SENDER, HIS, self.message.sender_story, "final"),
                                           (LISTENER, HERS, self.message.listener_story,
                                            "semifinal")):  # fmt: skip
            self.boxes.add(box(color).move_to(home + BOX_Y * UP))
            self.models.add(network(color, 3.6).move_to(home + 1.05 * UP))
            told = story(text, special, WHITE, SMALL)
            told.rows.move_to(home + 2.95 * UP)
            told.special.set_color(color)
            self.stories.append(told)
        self.go(FadeIn(self.boxes, self.models, *(s.rows for s in self.stories)), most=0.9)
        self.his = spoken(self.message.sent, "but", SENDER).move_to(HIS + 0.85 * DOWN)
        self.go(Write(self.his), think(self.models[0], SENDER), most=1.6)

    def _place(self, i: int, home: Any) -> Any:
        row, column = divmod(i, ROW)
        return home + (PITCH * (column - (ROW - 1) / 2)) * RIGHT + (1.85 + PITCH * row) * DOWN

    def _shared(self) -> None:
        """Both stories go pale, and the two models become the same one."""
        self.reach("once-more", "both", 0.2)
        homes = (HIS, HERS)
        same = VGroup(*(network(WHITE, 3.6).move_to(home + 1.05 * UP) for home in homes))
        self.go(*(s.rows.animate.set_opacity(0.25) for s in self.stories), most=0.9)
        self.reach("once-more", "use", 0.2)
        self.go(*(ReplacementTransform(m, n) for m, n in zip(self.models, same, strict=True)),
                most=1.2)  # fmt: skip
        self.models = same
        self.strip = VGroup(*(slab(0.3, 0.3, WHITE).move_to(self._place(i, HIS))
                              for i in range(self.message.bits_no_story)))  # fmt: skip
        self.reach("once-more", "share", 0.2)
        self.go(think(same[0], WHITE), LaggedStart(*(FadeIn(b, shift=0.3 * DOWN) for b in
                self.strip), lag_ratio=0.03), most=1.8)  # fmt: skip
        self.reach("bits-59", None, 0.2)
        self.size = words(f"{self.message.bits_no_story} bits", 64).move_to(HIS + 3.5 * DOWN)
        self.twin = words(f"with the story: {self.message.bits}", 54, QUIET)
        self.twin.move_to(HERS + 2.4 * DOWN)
        self.go(Write(self.size), most=0.8)
        self.reach("bits-59", "fifty-six", 0.3)
        self.go(Write(self.twin), most=0.7)

    def _arrives(self) -> None:
        self.reach("still-win", None, 0.9)
        moved = [square.copy().move_to(self._place(i, HERS)) for i, square in enumerate(self.strip)]
        self.go(FadeOut(self.twin), LaggedStart(*(Transform(a, b) for a, b in
                                                  zip(self.strip, moved, strict=True)),
                                                lag_ratio=0.005),
                self.size.animate.set_x(HERS[0]), most=1.2)  # fmt: skip
        read = spoken(self.message.sent, "but", LISTENER).move_to(HERS + 0.85 * DOWN)
        self.go(think(self.models[1], WHITE), Write(read), most=2.4)
        same = words("=", 90).move_to([0, -0.85, 0])
        self.go(Write(same), *(pulse(m, 1.04) for m in (self.his, read)), most=0.8)
        # The picture of the film for the last time: the same piece in both heads.
        self.reach("still-semifinal", None, 0.1)
        kept = [self.stories[k].special for k in (0, 1)]
        for word, color in zip(kept, (SENDER, LISTENER), strict=True):
            word.set_opacity(1).set_color(color)
        rest = [g for s in self.stories for g in s.letters
                if all(g is not k for word in kept for k in word)]  # fmt: skip
        pair, _, between = lost_queen()
        tags = VGroup(*(VGroup(*(g.copy() for g in word)) for word in kept))
        self.remove(*(g for word in kept for g in word))
        self.add(*tags)
        self.go(
            FadeOut(self.models, self.his, read, same, self.size, *rest),
            *(Transform(b, as_head(b, p)) for b, p in zip(self.boxes, pair, strict=True)),
            *(t.animate.scale_to_fit_height(0.62).move_to([p.get_x(), 3.5, 0])
              for t, p in zip(tags, pair, strict=True)),
            ReplacementTransform(self.strip, between[0]), most=1.5,
        )  # fmt: skip
        self.drop(self.boxes)
        self.add(*(p[0] for p in pair))
        self.go(*(Create(p[1]) for p in pair), Create(between[1]), most=0.7)
        queens = [thought(queen(WHITE, 2.4), p[0]) for p in pair]
        self.reach("still-semifinal", "both", 0.2)
        self.go(*(FadeIn(q, scale=0.4) for q in queens), most=0.9)
        self.go(*(pulse(q, 1.1) for q in queens), most=0.9)
        self.close(*(FadeOut(m) for m in self.mobjects), most=1.3)
