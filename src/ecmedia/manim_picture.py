"""The one picture of the film: a message goes from one head into another one.

It opens the film with a queen on the left and a suitcase on the right, comes back at each turn
of the story with other thoughts in the same two heads, and ends it with a queen in both.
"""

from collections.abc import Sequence
from typing import Any

from manim import (
    BLACK,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    WHITE,
    Create,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    Rectangle,
    RoundedRectangle,
    TransformFromCopy,
    VGroup,
    there_and_back,
)

from ecmedia.film_minds import load_chess
from ecmedia.manim_kit import (
    LISTENER,
    SENDER,
    SOURCE,
    FilmScene,
    bit,
    network,
    person,
    pulse,
    queen,
)
from ecmedia.manim_props import key, room

RADIUS, APART = 1.75, 4.35
# How wide a model is that stands in a head.
MIND = 2.75


def heads() -> Any:
    """The two people, always at the same places. The first part of each is the head."""
    his, hers = person(SENDER, RADIUS), person(LISTENER, RADIUS)
    return VGroup(his.move_to([-APART, -0.15, 0]), hers.move_to([APART, -0.15, 0]))


def minds(pair: Any) -> Any:
    """The model in each head: the two are alike, and not the same."""
    return VGroup(network(SENDER, MIND).move_to(pair[0][0]),
                  network(LISTENER, MIND, 11, 0.12).move_to(pair[1][0]))  # fmt: skip


def thought(thing: Any, head: Any, share: float = 0.68) -> Any:
    """A thing inside a head, as large as it can be there."""
    room = share * 2 * RADIUS
    thing.scale(room / max(float(thing.width), float(thing.height)))
    return thing.move_to(head).set_z_index(2)


def arrow(length: float = 2.6, width: float = 9) -> Any:
    tip = 0.5 * length * RIGHT
    return VGroup(Line(-tip, tip, stroke_width=width),
                  Line(tip + 0.32 * LEFT + 0.28 * UP, tip, stroke_width=width),
                  Line(tip + 0.32 * LEFT + 0.28 * DOWN, tip, stroke_width=width))  # fmt: skip


def flow(values: str, y: float, rows: int = 3, color: str = WHITE) -> Any:
    """What goes from head to head: bits in rows of four, and an arrow under them."""
    size, pitch = 0.42, 0.55
    strip = VGroup()
    for i, value in enumerate(values[: 4 * rows]):
        row, column = divmod(i, 4)
        strip.add(bit(value, color, size).move_to([pitch * (column - 1.5), -pitch * row, 0]))
    strip.move_to([0, y + 0.25, 0])
    return VGroup(strip, arrow().next_to(strip, DOWN, buff=0.35))


def suitcase(height: float = 2.0) -> Any:
    """A travel case from the front, with a handle, two straps and wheels."""
    body = RoundedRectangle(width=1.5, height=1.9, corner_radius=0.18, color=WHITE, stroke_width=5,
                            fill_color=LISTENER, fill_opacity=1)  # fmt: skip
    straps = VGroup(*(Rectangle(width=0.16, height=1.9, stroke_width=0, fill_color=BLACK,
                                fill_opacity=0.45).set_x(x) for x in (-0.4, 0.4)))  # fmt: skip
    handle = RoundedRectangle(width=0.7, height=0.75, corner_radius=0.12, color=WHITE,
                              stroke_width=9).move_to([0, 1.2, 0])  # fmt: skip
    wheels = VGroup(*(Line([x - 0.12, -1.03, 0], [x + 0.12, -1.03, 0], color=WHITE,
                           stroke_width=14) for x in (-0.5, 0.5)))  # fmt: skip
    return VGroup(handle, wheels, body, straps).scale_to_fit_height(height)


def lost_queen() -> tuple[Any, Any, Any]:
    """The picture as it opens the film: the heads, the two thoughts, and the bits between."""
    pair = heads()
    things = VGroup(thought(queen(SENDER, 2.4), pair[0][0]), thought(suitcase(), pair[1][0]))
    values = load_chess(SOURCE / "chess.yaml").bits
    return pair, things, flow(values, float(pair[0][0].get_y()))


def key_and_room() -> tuple[Any, Any, Any]:
    """The same heads after a message about a spare key."""
    pair = heads()
    things = VGroup(thought(key(), pair[0][0]), thought(room(), pair[1][0]))
    return pair, things, flow("011010011101", float(pair[0][0].get_y()))


def send(scene: FilmScene, source: Any, between: Any, seconds: float) -> None:
    """The bits come out of a thought and stand between the heads."""
    strip, way = between
    scene.go(LaggedStart(*(TransformFromCopy(source, b) for b in strip), lag_ratio=0.08),
             Create(way, lag_ratio=0.3), most=seconds)  # fmt: skip


def ripple(things: Sequence[Any]) -> Any:
    """Each thing gets larger for a moment, one after the other."""
    return LaggedStart(*(t.animate(rate_func=there_and_back).scale(1.25) for t in things),
                       lag_ratio=0.12)  # fmt: skip


class Opening(FilmScene):
    begins = None
    ends = ("twice",)

    def construct(self) -> None:
        pair, things, between = lost_queen()
        self.go(*(Create(part, lag_ratio=0.4) for part in pair), most=0.9)
        self.reach("lost-queen", "chess", 0.2)
        self.go(FadeIn(things[0], scale=0.4), most=0.7)
        self.reach("every-bit", None, 0.2)
        send(self, things[0], between, 1.6)
        self.reach("every-bit", "reads", 0.1)
        self.go(ripple(between[0]), most=1.0)
        self.reach("every-bit", "leaving", 0.2)
        self.go(FadeIn(things[1], scale=0.4), most=0.8)
        self.go(pulse(things[1], 1.12), most=0.8)
        self.reach("nothing-broke", None, 0.0)
        self.go(ripple(between[0]), most=1.4)
        self.close(FadeOut(pair, things, between), most=0.6)
        self.finish()
