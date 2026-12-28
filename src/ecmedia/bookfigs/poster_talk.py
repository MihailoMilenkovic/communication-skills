"""The poster of Do You Copy?: six messages, each in the head it came from and in the other one,
with two lines that say what happened, for somebody who hasn't read the book.

It is 2000 x 1414 units, the shape of a spread and of a sheet of A3, with the fold at 1000. As on
the cover, the one who speaks is orange and the one who hears is green.
"""

import math
from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.covers_talk import NIGHT, ORANGE, SOFT, TEAL, WHITE
from ecmedia.bookfigs.draw import (
    Anchor,
    Draw,
    Weight,
    circle,
    line,
    lines,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.fuelpanel import fuel_gauge

WIDTH, HEIGHT = 2000, 1414
# Where the pages start, and how wide what stands on them is. The fold is 85 units away.
PAGES = (62.0, 1085.0)
ACROSS = 853.0
TOP, PITCH = 218.0, 394.0
# A bubble, and the line round everything.
WIDE, HIGH = 372.0, 162.0
STROKE = 5.0
GOLD, SKY, CLOTH = "#e9b949", "#cfe6ed", "#eadfca"

# A picture in a bubble, centred at (0, 0), about 300 by 140 units.
Picture = Callable[[], str]


def _at(x: float, y: float, drawing: str, scale: float = 1.0) -> str:
    return f'<g transform="translate({x:g} {y:g}) scale({scale:g})">{drawing}</g>'


def _gun(fill: str) -> str:
    """A field gun from the side, pointing right, its wheel on (0, 0)."""
    out = path("M-46,2 L-6,-24 L2,-14 L-40,8 Z", NIGHT, NIGHT, 3)
    out += path("M-16,-34 L52,-46 L54,-34 L-12,-16 Z", fill, NIGHT, 4)
    out += circle(0, -18, 20, WHITE, NIGHT, 5)
    for k in range(3):
        a = math.pi * k / 3
        x, y = 20 * math.cos(a), 20 * math.sin(a)
        out += line(-x, -18 - y, x, -18 + y, NIGHT, 2.5)
    return out


def _ridge() -> str:
    hill = path("M-150,64 C-110,60 -96,4 -50,2 L70,2 C104,4 118,60 150,64 Z", "#cdd6c3", NIGHT,
                STROKE)  # fmt: skip
    return hill + _at(-34, 0, _gun(GOLD), 0.95) + _at(48, 0, _gun(GOLD), 0.95)


def _valley() -> str:
    left = path("M-150,64 V-56 C-104,-52 -92,40 -52,60 L-48,64 Z", "#cdd6c3", NIGHT, STROKE)
    right = path("M150,64 V-56 C104,-52 92,40 52,60 L48,64 Z", "#cdd6c3", NIGHT, STROKE)
    ground = line(-150, 64, 150, 64, NIGHT, STROKE)
    guns = _at(38, 62, f'<g transform="scale(-1 1)">{_gun("#8d99a6")}</g>', 0.95)
    return left + right + guns + _at(-24, 62, f'<g transform="scale(-1 1)">{_gun("#8d99a6")}</g>',
                                     0.95) + ground  # fmt: skip


def _train() -> str:
    """A train from the front."""
    out = line(-92, 66, 92, 66, NIGHT, STROKE)
    out += path("M-52,54 V-34 C-52,-62 -30,-70 0,-70 C30,-70 52,-62 52,-34 V54 Z", ORANGE, NIGHT,
                STROKE)  # fmt: skip
    out += rect(-38, -46, 34, 44, WHITE, NIGHT, 4, rx=6) + rect(4, -46, 34, 44, WHITE, NIGHT, 4,
                                                                rx=6)  # fmt: skip
    out += circle(-32, 28, 8, GOLD, NIGHT, 3.5) + circle(32, 28, 8, GOLD, NIGHT, 3.5)
    return out + line(-30, 54, -44, 66, NIGHT, 7) + line(30, 54, 44, 66, NIGHT, 7)


def _bus() -> str:
    """A bus from the side."""
    out = line(-140, 66, 140, 66, NIGHT, STROKE)
    out += rect(-112, -56, 224, 104, TEAL, NIGHT, STROKE, rx=14)
    for x in (-98, -52, -6, 40):
        out += rect(x, -40, 38, 34, WHITE, NIGHT, 3.5, rx=4)
    out += rect(86, -40, 26, 48, WHITE, NIGHT, 3.5, rx=4)
    for x in (-64, 62):
        out += circle(x, 48, 19, NIGHT) + circle(x, 48, 8, WHITE)
    return out


def _key() -> str:
    out = path("M-20,-11 H104 V11 H92 V28 H76 V11 H62 V24 H46 V11 H-20 Z", GOLD, NIGHT, STROKE)
    out += circle(-58, 0, 44, GOLD, NIGHT, STROKE) + circle(-70, 0, 14, WHITE, NIGHT, STROKE)
    return out


def _bed() -> str:
    out = rect(-128, -52, 14, 116, "#c98a4b", NIGHT, STROKE, rx=4)
    out += rect(116, -8, 14, 72, "#c98a4b", NIGHT, STROKE, rx=4)
    out += rect(-114, 4, 230, 40, WHITE, NIGHT, STROKE, rx=4)
    out += rect(-104, -22, 66, 30, WHITE, NIGHT, STROKE, rx=12)
    return out + path("M-26,44 V-2 C-26,-10 -20,-12 -12,-12 H116 V44 Z", TEAL, NIGHT, STROKE)


def _gauge() -> str:
    return fuel_gauge(0, 0, 74)


def _landing() -> str:
    """An aeroplane that comes in to land, in good order."""
    out = line(-140, 60, 140, 60, NIGHT, 7)
    out += "".join(line(x, 60, x + 22, 60, WHITE, 2.5) for x in range(-126, 130, 42))
    body = path("M-84,4 C-74,-14 40,-16 76,-12 C92,-10 98,2 88,8 C70,16 -50,14 -84,4 Z", WHITE,
                NIGHT, STROKE)  # fmt: skip
    tail = path("M-80,2 L-96,-38 H-76 L-50,-8 Z", TEAL, NIGHT, STROKE)
    wing = path("M-6,4 L-46,40 H-24 L34,6 Z", TEAL, NIGHT, STROKE)
    windows = "".join(circle(x, -4, 3.4, NIGHT) for x in range(-34, 62, 15))
    return out + f'<g transform="translate(0 -12) rotate(7)">{tail}{body}{windows}{wing}</g>'


def _carton(dear: bool) -> str:
    """Six of the eggs in their box, from the front."""
    eggs = "".join(
        f'<ellipse cx="{x}" cy="6" rx="17" ry="24" fill="{WHITE}" stroke="{NIGHT}" '
        f'stroke-width="4"/>'
        for x in range(-90, 91, 36)
    )
    box = path("M-116,14 H116 L104,58 H-104 Z", CLOTH, NIGHT, STROKE)
    tag = rect(24, -66, 104, 44, WHITE, NIGHT, 4, rx=8)
    tag += text(76, -35, "$31" if dear else "$ ?", 30, "#c2410c", Anchor.MIDDLE, Weight.BOLD)
    return _at(0, 10, eggs + box) + tag


def _look() -> str:
    """Only looking: a glass over the price."""
    glass = circle(76, -43, 36, "none", NIGHT, 8) + line(50, -17, 20, 14, NIGHT, 12)
    return _carton(False) + glass


def _bought() -> str:
    mark = circle(-84, -48, 24, TEAL, NIGHT, 4)
    return _carton(True) + mark + path("M-95,-48 L-87,-39 L-72,-58", "none", WHITE, 7)


def _force(x: float, y: float, long: float, colour: str) -> str:
    """An arrow from (x, y), `long` units up, or down when it is less than nothing."""
    way = 1 if long > 0 else -1
    shaft = max(abs(long) - 16, 0) * way
    tip = path(f"M{x},{y - long} l-11,{16 * way} h22 Z", colour, colour, 1)
    return tip + (line(x, y, x, y - shaft, colour, 8) if shaft else "")


def _ball(x: float, y: float) -> str:
    out = circle(x, y, 25, "#e58a3c", NIGHT, 4)
    out += path(f"M{x - 25},{y} H{x + 25} M{x},{y - 25} V{y + 25}", "none", NIGHT, 2.5)
    for s in (-1, 1):
        out += path(f"M{x + 17 * s},{y - 18} Q{x + 4 * s},{y} {x + 17 * s},{y + 18}", "none",
                    NIGHT, 2.5)  # fmt: skip
    return out


# Where the ball is on its way up: the last is the highest.
RISING = ((-104.0, 40.0), (-6.0, -18.0), (98.0, -40.0))


def _pull() -> str:
    """The same pull, all the way."""
    out = ""
    for x, y in RISING:
        out += _ball(x, y) + _force(x + 44, y - 24, -56, NIGHT)
    return out


def _push() -> str:
    """A push that gets used up."""
    out = ""
    for (x, y), far in zip(RISING, (66.0, 40.0, 17.0), strict=True):
        out += _ball(x, y) + _force(x + 44, y + 26, far, "#c2410c")
    return out


class Message(BaseModel):
    """One message: what was said, what each of the two had in mind, and what happened."""

    model_config = ConfigDict(frozen=True)

    said: str
    meant: Picture
    meaning: tuple[str, ...]
    arrived: Picture
    understood: tuple[str, ...]
    story: tuple[str, ...]


MESSAGES: tuple[Message, ...] = (
    Message(said="at the station", meant=_train, meaning=("the train", "station"),
            arrived=_bus, understood=("the bus", "station"),
            story=("Two friends agree to meet \u201cat the station\u201d.",
                   "Each of them waits at a different one.")),
    Message(said="her spare \u2026", meant=_key, meaning=("her spare", "key"),
            arrived=_bed, understood=("her spare", "room"),
            story=("Your aunt is locked out, and you ask your brother for her spare.",
                   "He hasn\u2019t heard about the door, and makes the bed.")),
    Message(said="the guns", meant=_ridge, meaning=("our guns,", "on the ridge"),
            arrived=_valley, understood=("their guns,", "in the valley"),
            story=("In 1854 a British general on a hill sends an order about \u201cthe guns\u201d.",
                   "His cavalry, down in the valley, attacks the wrong ones.")),
    Message(said="priority", meant=_gauge, meaning=("It\u2019s an", "emergency."),
            arrived=_landing, understood=("We\u2019d like", "to land soon."),
            story=("In 1990 a pilot who is running out of fuel asks for \u201cpriority\u201d.",
                   "The controllers think that he can wait. The plane crashes.")),
    Message(said="find cheap eggs", meant=_look, meaning=("Tell me what", "they cost."),
            arrived=_bought, understood=("Buy them", "for me."),
            story=("In 2025 a man asks an AI to find cheap eggs, to test it.",
                   "It buys a dozen with his credit card, for $31.")),
    Message(said="only gravity", meant=_pull, meaning=("the same pull", "all the way"),
            arrived=_push, understood=("a push that", "gets used up"),
            story=("A film explains that only gravity acts on a ball in the air.",
                   "Students say that it was clear, and remember the opposite.")),
)  # fmt: skip


def _head(x: float, y: float, colour: str) -> str:
    """A head and shoulders in one colour, as on the cover."""
    return circle(x, y, 27, colour) + path(f"M{x - 46},{y + 66} a46,34 0 0 1 92,0 Z", colour,
                                           "none", 0)  # fmt: skip


def _bubble(x: float, y: float, head: float, picture: Picture) -> str:
    out = rect(x, y, WIDE, HIGH, WHITE, NIGHT, STROKE, rx=52)
    out += circle(head, y + HIGH + 15, 7.5, WHITE, NIGHT, STROKE * 0.8)
    return out + _at(x + WIDE / 2, y + HIGH / 2, picture(), 0.93)


def _message(message: Message, x: float, y: float) -> str:
    speaker, hearer, middle = x + 254, x + ACROSS - 254, x + ACROSS / 2
    out = _bubble(x, y, speaker, message.meant)
    out += _bubble(x + ACROSS - WIDE, y, hearer, message.arrived)
    low = y + HIGH + 52
    out += _head(speaker, low, ORANGE) + _head(hearer, low, TEAL)
    wide = 30 + 14.6 * len(message.said)
    out += rect(middle - wide / 2, low - 24, wide, 46, NIGHT, rx=16)
    out += path(f"M{middle - wide / 2 + 3:.1f},{low - 8} l-17,12 l20,4 Z", NIGHT, NIGHT, 1)
    out += text(middle, low + 8, message.said, 25, WHITE, Anchor.MIDDLE, Weight.BOLD)
    out += lines(x, low + 104, list(message.story), 25, SOFT, gap=1.32)
    top = low + 14 if len(message.meaning) == 1 else low
    out += lines(speaker - 62, top, list(message.meaning), 25, NIGHT, Anchor.END, Weight.BOLD, 1.2)
    top = low + 14 if len(message.understood) == 1 else low
    return out + lines(hearer + 62, top, list(message.understood), 25, NIGHT, Anchor.START,
                       Weight.BOLD, 1.2)  # fmt: skip


def poster(root: Path) -> str:
    left, right = PAGES
    out = text(left - 6, 142, "Do You Copy?", 116, NIGHT, weight=Weight.BOLD)
    out += lines(right, 98, ["Six messages: what was meant,", "and what arrived"], 45, NIGHT,
                 weight=Weight.BOLD, gap=1.24)  # fmt: skip
    for k, message in enumerate(MESSAGES):
        out += _message(message, PAGES[k // 3], TOP + PITCH * (k % 3))
    return svg(WIDTH, HEIGHT, rect(0, 0, WIDTH, HEIGHT, WHITE, rx=0), out)


FIGURES: dict[str, Draw] = {"poster.svg": poster}
