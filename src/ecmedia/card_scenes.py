"""Draw the picture of each card: a before and an after of one familiar thing.

A half is 301 x 500 units, 0.1 mm to a unit. `ecmedia.card_kit` has the rules of the style:
things are true to life, and people are simple. No word is smaller than 2 mm, so that it can
be read on the printed card.
The sizes are those of real things: a hob is 592 x 522 mm with rings of 145, 180 and 210 mm,
a filing cabinet 470 x 1321 mm, a fridge 595 x 1850 mm, a toy brick 8 mm to a stud and
9.6 mm high.
For example, `cooker(Knobs.SQUARE)` draws the hob whose knobs lie like its rings.

`python -m ecmedia.card_scenes` writes the files into `media/cards/glyphs/`.
"""

import math
import sys
from enum import StrEnum
from pathlib import Path

from ecmedia.card_kit import (
    AMBER,
    BERRY,
    BLUE,
    CHALK,
    CREAM,
    FLAME,
    GREEN,
    HEAD,
    INK,
    INNER,
    IRON,
    LAGOON,
    LEAF,
    LEATHER,
    MOUTHS,
    OUTER,
    PULP,
    RED,
    SAND,
    SEA,
    SKIN,
    SLATE,
    SOUP,
    STEEL,
    Elbow,
    Mood,
    Shade,
    Side,
    View,
    arm,
    arrow,
    bubble,
    bust,
    cap_from_behind,
    cook_hat,
    ellipse,
    face,
    mitten,
    napkin,
    path,
    person,
    placed,
    pointing_hand,
    polygon,
    question,
    rect,
    rod,
    slab,
    steam,
    words,
)

GLYPHS = Path("media/cards/glyphs")
HALF_WIDTH, HEIGHT, AFTER_X = 301, 500, 309


class Half(StrEnum):
    """The half of a card's picture: what goes wrong, and what works."""

    WRONG = "wrong"
    RIGHT = "right"


# --- the cooker -----------------------------------------------------------------------------


class Knobs(StrEnum):
    ROW = "row"
    # In the same square as the rings.
    SQUARE = "square"


# Units to a millimetre of the cooker.
_MM = 0.39
# Each ring of the hob: how far right and how far back its middle is, and its width, in mm.
BACK_LEFT, BACK_RIGHT, FRONT_LEFT, FRONT_RIGHT = (
    (150, 395, 145), (435, 372, 180), (160, 140, 210), (440, 120, 145),
)  # fmt: skip


def knob(x: float, y: float, on: bool) -> str:
    """A knob seen from the front. Its bar points up when it is off."""
    out = ellipse(x + 3, y + 4, 18, 18, IRON.side) + ellipse(x, y, 18, 18, STEEL.front)
    out += ellipse(x - 1, y - 1, 13.5, 13.5, STEEL.top, 0)
    bar = rect(-5, -18, 10, 35, FLAME.front if on else CHALK.top, 4, INNER + 0.6)
    bar += path("M0,-14 v8", width=3)
    return out + placed(bar, x, y, 90 if on else 0)


def cooker(knobs: Knobs) -> str:
    """A cooker from above and in front, with a pan of soup on the ring at the front left."""
    view = View(20, 210, 0.13, 0.72)
    wide, deep = 592 * _MM, 522 * _MM
    hot = BACK_RIGHT if knobs is Knobs.ROW else FRONT_LEFT
    out = view.box(0, 0, -330, wide, deep, 318, CHALK)
    out += view.box(-3, -3, -12, wide + 6, deep + 6, 12, IRON)
    for ring in (BACK_LEFT, BACK_RIGHT, FRONT_LEFT, FRONT_RIGHT):
        x, y, r = ring[0] * _MM, ring[1] * _MM, ring[2] * _MM / 2
        if ring is hot:
            out += polygon(view.ring(x, y, 0, r + 9), "#8f3a1e", 0)
            out += polygon(view.ring(x, y, 0, r), FLAME.front)
            for part, tone in ((0.72, "#ffd08a"), (0.55, FLAME.front), (0.3, "#ffd08a")):
                out += polygon(view.ring(x, y, 0, r * part), tone, 0)
        else:
            out += polygon(view.ring(x, y, 0, r), IRON.front)
            out += polygon(view.ring(x, y, 0, r), "#525e6b", 0)
            out += path("M" + " ".join(f"{a:.1f},{b:.1f}" for a, b in view.ring(x, y, 0, r)) + "Z",
                        width=2.4, stroke=STEEL.front)  # fmt: skip
    x, y, r = FRONT_LEFT[0] * _MM, FRONT_LEFT[1] * _MM, 30.0
    px, py = view.at(x, y, 32)
    out += rod(f"M{px - 22:.1f},{py + 12:.1f} L{px - 48:.1f},{py + 34:.1f}", 8, IRON)
    out += view.pan(x, y, 0, r, 34, STEEL)
    # The panel, and the oven under it.
    left, right = view.x, view.x + wide
    out += path(f"M{left:g},336 H{right:g}", width=OUTER)
    out += rod(f"M{left + 24:g},358 H{right - 24:g}", 7, STEEL)
    out += rect(left + 24, 382, wide - 48, 130, IRON.front, 8)
    out += path(f"M{left + 44:g},500 L{left + 108:g},392 h26 L{left + 70:g},500 Z", IRON.top, 0)
    if knobs is Knobs.ROW:
        row = [left + 34 + 54 * i for i in range(4)]
        for i, kx in enumerate(row):
            out += knob(kx, 268, on=i == 1)
        # The hand has turned a knob, and another ring glows than the one under the pan.
        return out + pointing_hand(112, 280, -26, LAGOON)
    for kx, ky in ((82, 251), (192, 251), (192, 306)):
        out += knob(kx, ky, on=False)
    out += knob(82, 306, on=True) + pointing_hand(98, 316, -32, LAGOON)
    return out + steam(px, py - 26)


# --- the filing cabinet and the fridge ------------------------------------------------------


def invitation(wide: float) -> str:
    """An invitation to a party, `wide` across, its top left corner at (0, 0)."""
    k = wide / 84
    out = rect(0, 0, 84, 104, CREAM.top, 2) + path("M74,2 H82 V102 H74 Z", CREAM.front, 0)
    for x, y, tone in ((24, 26, FLAME), (60, 26, LAGOON), (42, 20, FLAME)):
        out += path(f"M{x},{y + 13} Q{(x + 42) / 2},{y + 26} 42,56", width=INNER)
        out += ellipse(x, y, 11, 13, tone.front, INNER + 0.4)
        out += path(f"M{x - 5},{y - 2} q1,-6 5,-6", width=2.4, stroke="#ffffff")
    out += words(42, 77, "PARTY", 23) + words(42, 96, "Sat 8:00", 16, RED)
    return placed(out, 0, 0, 0, k)


# How much larger than elsewhere people are beside a cabinet or a fridge, for a true size.
GROWN = 1.6


def cabinet() -> str:
    """An invitation among the folders of an open drawer, behind somebody who does not know."""
    view = View(156, 664, 0.12, 0.36)
    wide, deep, high = 124.0, 130.0, 364.0
    out = view.box(0, 0, 0, wide, deep, high, STEEL)
    drawer = high / 4
    for i in range(3):
        out += drawer_front(view, 0, drawer * i + 4, wide, drawer - 8)
    # The top drawer is out by `pull`; the dark hole behind it comes first.
    base, pull = drawer * 3 + 4, 124.0
    tall = drawer - 8
    hole = [view.at(6, 0, base), view.at(wide - 6, 0, base), view.at(wide - 6, 0, base + tall),
            view.at(6, 0, base + tall)]  # fmt: skip
    out += polygon(hole, IRON.side)
    near = -pull
    brim, end = base + tall - 14, wide - 6
    side = [view.at(end, near, base), view.at(end, 0, base), view.at(end, 0, brim),
            view.at(end, near, brim)]  # fmt: skip
    floor = [view.at(6, near, brim), view.at(end, near, brim), view.at(end, 0, brim),
             view.at(6, 0, brim)]  # fmt: skip
    out += polygon(side, STEEL.side) + polygon(floor, IRON.side)
    for i in range(9):
        y = -10.0 - 12.5 * i
        if i == 5:
            card = view.at(30, y, base + tall + 60)
            out += placed(invitation(66), card[0], card[1], 7)
        x, line = view.at(10, y, base + tall - 4)
        across = wide - 20
        tab = 10 + (i * 37) % 62
        out += path(f"M{x:.1f},{line:.1f} h{tab} l3,-9 h24 l3,9 H{x + across:.1f} v34 H{x:.1f} Z",
                    SAND.front if i % 2 else SAND.top, INNER)  # fmt: skip
    out += drawer_front(view, near, base, wide, tall)
    # A grown-up beside it: the cabinet comes up to the chin.
    grown = person(0, 0, FLAME, Mood.TALKING, look=(-9, 0), line=OUTER / GROWN)
    out += placed(grown, 74, 304, 0, GROWN)
    return out + bubble(16, 176, 116, "Party?", (74, 248), RED)


def drawer_front(view: View, y: float, z: float, wide: float, high: float) -> str:
    """A steel drawer front with a label holder and a handle, `y` away from the cabinet's face."""
    out = view.box(4, y, z, wide - 8, 5, high, Shade(CHALK.front, STEEL.top, STEEL.side))
    x, top = view.at(wide / 2, y, z + high)
    out += rect(x - 21, top + 14, 42, 17, CHALK.top, 2, INNER + 0.4)
    out += path(f"M{x - 13:.1f},{top + 23:.1f} h26", width=2.6, stroke=SLATE.top)
    out += rect(x - 26, top + 44, 52, 11, IRON.front, 4, INNER + 0.6)
    return out + path(f"M{x - 20:.1f},{top + 47:.1f} h40", width=2.6, stroke=IRON.top)


def fridge() -> str:
    """The same invitation on a fridge door, which somebody reads in passing."""
    view = View(140, 662, 0.12, 0.3)
    out = view.box(0, 0, 0, 142, 130, 472, CHALK)
    # The fridge above and the freezer below, each with its handle, and the seal between them.
    out += path("M140,474 H282 L297,435", width=7) + path("M140,474 H282 L297,435", width=2,
                                                          stroke=STEEL.top)  # fmt: skip
    out += rod("M160,262 V452", 9, STEEL) + rod("M160,496 V540", 9, STEEL)
    out += placed(invitation(94), 185, 236, 3)
    out += rect(213, 226, 34, 16, BLUE.front, 5, INNER + 0.6)
    # A child's drawing, with a magnet of its own.
    out += placed(rect(0, 0, 58, 48, CHALK.top, 1, INNER + 0.6), 202, 392, -6)
    out += placed(path("M8,40 V24 L20,14 L32,24 V40 Z M42,40 V26", width=2.6, stroke=BERRY.front)
                  + ellipse(42, 20, 8, 8, LEAF.front, 0), 202, 392, -6)  # fmt: skip
    out += rect(220, 384, 24, 12, AMBER.front, 4, INNER)
    # A grown-up in front of it, with the invitation at eye level.
    grown = person(0, 0, LAGOON, Mood.HAPPY, look=(10, 0), line=OUTER / GROWN)
    return out + placed(grown, 66, 304, 0, GROWN)


# --- the cook and the guest -----------------------------------------------------------------


def spoon(long: float) -> str:
    """A wooden spoon of soup with its bowl at (0, 0) and its handle to the right."""
    out = rod(f"M12,0 L{long:g},0", 4.5, SAND) + ellipse(0, 0, 16, 9, SAND.front)
    return out + ellipse(0, -2, 11.5, 5.5, SOUP.front, INNER)


def bowl(x: float, y: float, r: float, shade: Shade, full: bool) -> str:
    """A soup bowl whose rim is at height `y`."""
    foot = "C0.4,0.85 0.9,0.8 1,0 Z"
    side = f"M-1,0 C-0.9,0.8 -0.4,0.85 -0.36,0.9 H0.36 {foot}"
    dark = f"M0.5,0.05 C0.5,0.6 0.3,0.8 0.2,0.9 H0.36 {foot}"
    body = path(side, shade.front, 2 * OUTER / r) + path(dark, shade.side, 0)
    flat = r * 0.3
    return (
        placed(body, x, y, scale=r)
        + ellipse(x, y, r, flat, shade.top)
        + ellipse(x, y + 2, r - 7, flat - 4, SOUP.front if full else shade.side, INNER)
    )


def served() -> str:
    """A cook who enjoys his own soup, and below it a guest who cannot eat it."""
    view = View(0, 0, 0.13, 0.3)
    out = person(92, 144, CHALK, Mood.HAPPY, look=(6, 0)) + cook_hat(92, 144)
    out += placed(spoon(38), 118, 163, 12)
    out += arm(92, 144, Side.RIGHT, (164, 174), CHALK, Elbow.CLOCKWISE)
    # The counter, and the pot from which the cook tastes.
    out += rect(-6, 236, 313, 18, SAND.top) + rect(-6, 254, 313, 40, SAND.front)
    out += placed(view.pan(0, 0, 0, 40, 42, IRON), 52, 250) + steam(44, 190, 34)
    # The other room, below a white line.
    out += rect(-6, 280, 313, 240, SEA.top, 0) + rect(-6, 274, 313, 10, "#ffffff", 0, 0)
    out += person(200, 350, LAGOON, Mood.DISGUST, look=(-4, 0), foot=452) + napkin(200, 350)
    out += rect(-6, 440, 313, 26, FLAME.top) + rect(-6, 466, 313, 50, FLAME.front)
    out += bowl(200, 422, 44, CHALK, full=True)
    return (
        out
        + bubble(150, 60, 144, "Perfect!", (128, 130), GREEN)
        + bubble(44, 326, 104, "Yuck!", (166, 348), RED)
    )


def tasted() -> str:
    """The guest tastes a spoonful at the stove, and the cook waits for the answer."""
    view = View(0, 0, 0.13, 0.3)
    out = person(70, 226, CHALK, Mood.HAPPY, look=(9, 0)) + cook_hat(70, 226)
    out += person(230, 232, LAGOON, Mood.TALKING, look=(-9, 0))
    # The arm bends behind the stove.
    out += placed(spoon(38), 202, 250, 158)
    out += arm(230, 232, Side.LEFT, (166, 264), LAGOON, Elbow.COUNTER)
    out += napkin(230, 232)
    # The top of the stove and its front, with the knobs.
    out += rect(-6, 338, 313, 40, IRON.top) + rect(-6, 378, 313, 130, CHALK.front)
    for x in (56, 118, 180, 242):
        out += knob(x, 412, on=x == 56)
    out += rod("M24,456 H276", 8, STEEL)
    out += placed(view.pan(0, 0, 0, 54, 56, IRON), 78, 364)
    # The ladle goes into the soup.
    out += rod("M96,308 L130,246", 5, SAND)
    for i in range(3):
        out += bowl(244, 346 - 12 * i, 32, CHALK, full=False)
    return out + bubble(140, 112, 150, "Less salt!", (226, 192), GREEN)


# --- the hot sauce --------------------------------------------------------------------------


def bottle() -> str:
    """A bottle of hot sauce, 236 high, that stands at (0, 0)."""
    glass = (
        "M-46,-8 V-116 C-46,-150 -17,-152 -16,-182 V-196 H16 V-182 C17,-152 46,-150 46,-116 V-8 "
        "Q46,0 38,0 H-38 Q-46,0 -46,-8 Z"
    )
    dark = (
        "M26,0 V-116 C26,-148 6,-150 6,-182 V-196 H16 V-182 C17,-152 46,-150 46,-116 V-8 "
        "Q46,0 38,0 Z"
    )
    out = path(glass, BERRY.front) + path(dark, BERRY.side, 0) + path(glass)
    out += path("M-36,-112 C-34,-138 -12,-146 -9,-172", width=6, stroke=BERRY.top)
    out += rect(-19, -234, 38, 42, LEAF.front, 4) + rect(6, -232.5, 11.5, 39, LEAF.side, 2, 0)
    out += path("M-12,-228 v30 M-4,-228 v30", width=INNER)
    out += rect(-46, -104, 92, 86, CREAM.top) + rect(30, -102.5, 14.5, 83, CREAM.front, 0, 0)
    return out + words(-3, -80, "HEAT", 24) + words(-3, -28, "7", 56, RED)


def ghost_chilli() -> str:
    """A ghost chilli, about 90 long: a wrinkled red pod that ends in a point."""
    pod = (
        "M-40,-14 C-24,-28 6,-22 20,-8 C32,4 46,10 58,26 "
        "C38,26 26,24 12,24 C-12,26 -44,20 -40,-14 Z"
    )
    out = path(pod, BERRY.front)
    out += path(
        "M-34,8 C-18,24 24,16 54,25 C36,26 26,24 12,24 C-8,25 -26,22 -34,8 Z", BERRY.side, 0
    )
    out += path(pod) + path("M-28,-12 q12,-8 22,-3 M2,-9 q10,4 14,10", width=4, stroke=BERRY.top)
    out += path("M-42,-12 C-38,-24 -26,-26 -20,-20 C-28,-16 -30,-8 -32,-2 Z", LEAF.front)
    return out + rod("M-40,-18 C-48,-24 -50,-30 -52,-38", 5, LEAF)


def bell_pepper() -> str:
    """A green bell pepper, 84 high, that stands at (0, 0)."""
    skin = (
        "M-40,-52 C-42,-74 -20,-78 0,-66 C20,-78 42,-74 40,-52 C40,-24 34,2 18,0 C10,-2 6,-4 0,-2 "
        "C-6,-4 -10,-2 -18,0 C-34,2 -40,-24 -40,-52 Z"
    )
    dark = "M22,-70 C40,-74 42,-64 40,-52 C40,-24 34,2 18,0 C26,-16 32,-44 22,-70 Z"
    out = path(skin, LEAF.front) + path(dark, LEAF.side, 0) + path(skin)
    out += path("M-28,-56 C-29,-40 -26,-28 -23,-18", width=6, stroke=LEAF.top)
    out += path("M-10,-60 C-15,-40 -13,-18 -8,-6 M10,-60 C15,-40 13,-18 8,-6", width=INNER)
    return out + rod("M0,-64 C0,-74 2,-80 8,-86", 8, LEAF)


def heat(half: Half) -> str:
    """A bottle that says 7, alone, or between the mildest and the hottest of its kind."""
    if half is Half.WRONG:
        out = person(208, 222, BLUE, Mood.PLAIN, look=(-10, 4), foot=346)
        out += path("M-6,376 L14,312 H287 L307,376 Z", LEATHER.top)
        out += rect(-6, 376, 313, 130, LEATHER.front)
        out += ellipse(96, 356, 50, 11, LEATHER.side, 0) + placed(bottle(), 84, 360, scale=0.9)
        return out + bubble(124, 112, 172, "7... is it hot?", (208, 184), RED)
    # A shelf that is also the scale: each thing stands on its number.
    left, unit, shelf = 32.0, 23.0, 262
    seven, ten = left + 7 * unit, left + 10 * unit
    out = placed(bell_pepper(), left + 2, shelf, scale=0.74) + placed(
        bottle(), seven, shelf, scale=0.62
    )
    out += placed(ghost_chilli(), ten, shelf - 16, -4, 0.54)
    out += rect(-6, shelf, 313, 28, CHALK.front)
    out += rect(-6, shelf, seven + 6, 28, BERRY.front)
    for i in range(11):
        out += path(f"M{left + i * unit:g},{shelf + 28} v-{16 if i in (0, 7, 10) else 9}")
    for value, x, name in ((0, left, "mild"), (7, seven, ""), (10, ten - 7, "hottest")):
        out += words(x, shelf + 76, str(value), 38, RED if value == 7 else INK)
        out += words(x, shelf + 100, name, 20)
    out += person(82, 418, BLUE, Mood.HAPPY, look=(8, -6))
    return out + bubble(130, 392, 160, "Quite hot!", (117, 420), GREEN)


# --- the phones -----------------------------------------------------------------------------


class Icon(StrEnum):
    MAIL = "mail"
    HEART = "heart"
    PLAY = "play"
    CLOCK = "clock"
    STAR = "star"
    NOTE = "note"


SIGNS = {
    Icon.MAIL: rect(-14, -10, 28, 20, "#ffffff", 2, INNER) + path("M-13,-8 L0,3 L13,-8", width=2.4),
    Icon.HEART: path("M0,13 C-24,-4 -10,-18 0,-6 C10,-18 24,-4 0,13 Z", "#ffffff", INNER),
    Icon.PLAY: path("M-8,-12 L13,0 L-8,12 Z", "#ffffff", INNER),
    Icon.CLOCK: ellipse(0, 0, 13, 13, "#ffffff", INNER) + path("M0,-8 V0 H6", width=2.6),
    Icon.STAR: path(
        "M0,-14 L4,-5 L14,-4 L6,3 L9,13 L0,7 L-9,13 L-6,3 L-14,-4 L-4,-5 Z", "#ffffff", INNER
    ),
    Icon.NOTE: path("M-3,9 V-12 L10,-9 V6", width=4, stroke="#ffffff")
    + ellipse(-7, 9, 5, 4, "#ffffff", 0)
    + ellipse(6, 6, 5, 4, "#ffffff", 0),
}
OWN = {Icon.MAIL: BLUE, Icon.HEART: BERRY, Icon.PLAY: LAGOON, Icon.CLOCK: AMBER,
       Icon.STAR: Shade("#b9a2f2", "#8b6be0", "#6548b5"), Icon.NOTE: SLATE}  # fmt: skip


def phone(x: float, y: float, icons: tuple[tuple[Icon, Shade], ...]) -> str:
    """A phone from its top left corner, 130 x 262, with its icons in two columns."""
    out = slab(x, y, 130, 262, IRON, 20) + rect(x + 8, y + 10, 114, 242, "#dcecf5", 13, INNER)
    out += rect(x + 48, y + 16, 34, 8, IRON.side, 4, 0)
    for i, (icon, shade) in enumerate(icons):
        cx, cy = x + 38 + 54 * (i % 2), y + 60 + 60 * (i // 2)
        out += rect(cx - 22, cy - 22, 44, 44, shade.front, 11, 2.4)
        out += placed(SIGNS[icon], cx, cy)
    return out


def update(half: Half) -> str:
    """A phone before and after an update that moves its icons, or that keeps them."""
    old = tuple((icon, OWN[icon]) for icon in (Icon.MAIL, Icon.HEART, Icon.PLAY, Icon.CLOCK))
    if half is Half.RIGHT:
        new = (*old, (Icon.STAR, OWN[Icon.STAR]))
    else:
        new = ((Icon.CLOCK, LAGOON), (Icon.STAR, BERRY), (Icon.NOTE, AMBER), (Icon.PLAY, SLATE),
               (Icon.HEART, BLUE), (Icon.MAIL, SLATE))  # fmt: skip
    out = phone(8, 64, old) + phone(158, 64, new)
    out += path("M138,196 H156 M148,186 L159,196 L148,206", width=12)
    out += path("M138,196 H156 M148,186 L159,196 L148,206", width=6, stroke="#ffffff")
    if half is Half.WRONG:
        out += person(66, 396, FLAME, Mood.SAD, look=(9, 0))
        return out + bubble(100, 344, 196, "My mail?", (104, 398), RED)
    out += person(66, 396, FLAME, Mood.HAPPY, look=(9, 0))
    return out + bubble(108, 344, 184, "Same place!", (104, 398), GREEN)


# --- the lesson about fractions -------------------------------------------------------------


def fraction(
    x: float, y: float, over: str, under: str, size: float, fill: str, line: float = 0.9
) -> str:
    """`over` above `under`, with a line between them that is `line` times the size of the words."""
    return (
        words(x, y - size * 0.24, over, size, fill)
        + path(f"M{x - size * line / 2:g},{y:g} h{size * line:g}", width=size * 0.09, stroke=fill)
        + words(x, y + size * 0.92, under, size, fill)
    )


def blackboard(y: float, high: float) -> str:
    """A blackboard in a wooden frame, with the rule for a sum of fractions."""
    out = slab(10, y, 274, high, LEATHER, 4) + rect(22, y + 12, 250, high - 24, "#1f4a41", 2)
    middle, white = y + high / 2 - 4, "#ffffff"
    for x, over in ((56, "a"), (134, "b"), (228, "a+b")):
        out += fraction(x, middle, over, "c", 38, white, 1.5 if len(over) > 1 else 0.9)
    out += words(95, middle + 12, "+", 38, white) + words(174, middle + 12, "=", 38, white)
    return out + rect(120, y + high - 5, 34, 7, "#ffffff", 2, INNER)


def quarter(x: float, y: float, turn: float, r: float) -> str:
    """A quarter of a pizza with its point at (x, y)."""
    out = path(f"M0,0 V{-r} A{r},{r} 0 0 1 {r},0 Z", LEATHER.top)
    out += path(f"M2,-2 V{-r + 13} A{r - 13},{r - 13} 0 0 1 {r - 13},-2 Z", AMBER.top, INNER)
    for at, far in ((24, 0.42), (66, 0.45), (22, 0.72), (68, 0.74), (45, 0.66)):
        a = math.radians(at)
        out += ellipse(round(r * far * math.sin(a)), round(-r * far * math.cos(a)), 7.5, 7.5,
                       BERRY.front, INNER)  # fmt: skip
    return placed(out, x, y, turn)


def lesson(half: Half) -> str:
    """The rule on its own, or a pizza first and then the rule."""
    if half is Half.WRONG:
        out = blackboard(62, 170)
        # Somebody has nodded off behind a desk, with the head to one side.
        out += bust(142, 306, BLUE, 420) + ellipse(150, 312, HEAD, HEAD, SKIN)
        out += placed(face(0, 0, Mood.ASLEEP), 152, 316, 18)
        out += rect(-6, 406, 313, 30, LEATHER.top) + rect(-6, 436, 313, 76, LEATHER.front)
        # An open notebook, with nothing in it.
        out += path("M82,428 L96,412 H148 V428 Z M148,412 H200 L214,428 H148 Z", CHALK.top)
        return out + words(196, 318, "z", 24) + words(216, 302, "z", 31) + words(241, 284, "z", 38)
    # One pizza: a quarter comes to two quarters, and the last quarter is gone.
    out = ellipse(156, 158, 100, 100, CHALK.side) + ellipse(152, 154, 100, 100, CHALK.top)
    out += ellipse(152, 154, 84, 84, "none", INNER)
    out += quarter(158, 154, 0, 90) + quarter(158, 154, 90, 90) + quarter(142, 148, 270, 90)
    for x, over, sign in ((52, "1", "+"), (150, "2", "="), (248, "3", "")):
        out += fraction(x, 304, over, "4", 40, INK) + words(x + 49, 317, sign, 40)
    return out + blackboard(364, 118)


# --- the calendar ---------------------------------------------------------------------------

BIN_DAYS = (2, 9, 16, 23, 30)


def dates(left: float, top: float, columns: int, dx: float, dy: float, size: float) -> str:
    """The days of a month, with the days that the bins go out in a red ring."""
    out = ""
    for day in range(1, 32):
        x, y = left + dx * ((day - 1) % columns), top + dy * ((day - 1) // columns)
        if day in BIN_DAYS:
            ring = f"M{x - size * 0.82:g},{y - size * 0.36:g} "
            ring += "".join(
                f"a{size * 0.82:g},{size * 0.82:g} 0 1 0 {s * size * 1.64:g},0 " for s in (1, -1)
            )
            out += path(ring, "#fbd5d5", 3.6, RED)
        out += words(x, y, str(day), size, RED if day in BIN_DAYS else "#475569")
    return out


def month(half: Half) -> str:
    """The same ringed dates on a page of a notepad, and on a wall calendar."""
    if half is Half.WRONG:
        out = slab(28, 62, 238, 420, CREAM, 3)
        for i in range(8):
            out += rod(f"M{50 + 28 * i},{50} V{76}", 4, STEEL)
        return out + dates(66, 124, 5, 41, 54, 25)
    out = path("M150,46 L60,74 M150,46 L240,74", width=3) + ellipse(150, 46, 6, 6, STEEL.front)
    out += slab(8, 74, 280, 400, CHALK, 3)
    # The photo of the month, as on any wall calendar.
    out += rect(20, 90, 256, 104, SEA.top)
    out += path("M20,186 L78,112 L112,152 L160,102 L230,186 Z", SLATE.top, INNER)
    out += path("M160,102 L230,186 H180 Z", SLATE.side, 0)
    out += path(("M64,130 L78,112 L93,130 L84,126 L76,133 Z M142,121 "
"L160,102 L176,121 L164,116 L154,124 Z"),
                "#ffffff", INNER)  # fmt: skip
    out += path("M20,194 V178 C80,160 150,192 276,166 V194 Z", LEAF.front, INNER)
    out += rect(20, 90, 256, 104, "none")
    out += rect(54, 204, 38, 262, "#fde4e4", 6, 0)
    for i, name in enumerate("MTWTFSS"):
        out += words(36 + 37.4 * i, 228, name, 24)
    out += path("M14,238 H282", width=INNER)
    return out + dates(36, 272, 7, 37.4, 44, 21)


# --- the player -----------------------------------------------------------------------------


def player(half: Half) -> str:
    """A portable player with invented signs on its keys, or with the usual ones."""
    out = rect(-6, 380, 313, 130, SAND.front) + path("M-6,380 H307")
    out += path("M52,130 V96 Q52,76 72,76 H214 Q234,76 234,96 V130", width=20)
    out += path("M52,130 V96 Q52,76 72,76 H214 Q234,76 234,96 V130", width=14, stroke=SLATE.top)
    view = View(12, 400, 0.4, 0.4)
    out += view.box(0, 0, 0, 256, 44, 274, FLAME)
    # A loudspeaker, a window with the tape, and three keys.
    out += ellipse(78, 206, 52, 52, IRON.side) + ellipse(78, 206, 44, 44, IRON.front, INNER)
    out += ellipse(78, 206, 16, 16, IRON.top, INNER)
    for r in (24, 34):
        out += path((f"M{78 - r},206 a{r},{r} 0 1 0 {2 * r},0 "
f"a{r},{r} 0 1 0 {-2 * r},0"), width=INNER,
                    stroke=IRON.top)  # fmt: skip
    out += rect(144, 160, 112, 92, IRON.side, 6) + rect(152, 174, 96, 60, CREAM.front, 4, INNER)
    for x in (178, 222):
        out += ellipse(x, 206, 15, 15, CHALK.top, INNER) + ellipse(x, 206, 6, 6, IRON.side, 0)
    signs = {
        Half.RIGHT: (
            "M-14,-18 L18,0 L-14,18 Z",
            "M-14,-17 h9 v34 h-9 Z M5,-17 h9 v34 h-9 Z",
            "M-15,-15 h30 v30 h-30 Z",
        ),
        Half.WRONG: (
            "M-12,14 C-26,-14 10,-26 12,-4 C12,10 -8,8 -4,-4",
            "M-16,16 L-8,-14 L0,6 L8,-14 L16,16",
            "M-17,0 a17,17 0 1 0 34,0 a17,17 0 1 0 -34,0 M-17,0 H17",
        ),
    }[half]
    for x, sign in zip((58, 140, 222), signs, strict=True):
        out += rect(x - 35, 282, 70, 74, CHALK.side, 9) + rect(x - 35, 278, 70, 66, CHALK.top, 9)
        fill = INK if half is Half.RIGHT else "none"
        out += placed(path(sign, fill, 6 if half is Half.WRONG else 2), x, 311)
    if half is Half.WRONG:
        out += pointing_hand(150, 366, -30, LAGOON)
        return out + bubble(8, 418, 122, "Play?", (134, 390), RED)
    out += pointing_hand(66, 330, -34, LAGOON)
    for x, y in ((262, 104),):
        out += path(f"M{x},{y} v-34 l22,-6 v34", width=5) + ellipse(x - 7, y, 9, 7, INK, 0)
        out += ellipse(x + 15, y - 6, 9, 7, INK, 0)
    return out


# --- the house plans ------------------------------------------------------------------------


class Layer(StrEnum):
    WATER = "water"
    POWER = "power"


def house(layers: frozenset[Layer]) -> str:
    """A cut through a house, 188 x 152 round (0, 0), with its pipes or its wire, or both."""
    out = path("M-92,76 V-32 L0,-74 L92,-32 V76 Z", CHALK.top, 4)
    out += path("M-92,24 H92 M-92,-32 H92 M0,-32 V76", width=INNER, stroke="#64748b")
    if Layer.WATER in layers:
        # From the street up to the tap, and from the bath down to the drain.
        pipes = "M-88,64 H-22 V-20 H26 M58,14 V72"
        out += path(pipes, width=9) + path(pipes, width=5.4, stroke=BLUE.front)
        out += path("M26,-20 V-8", width=9) + path("M26,-20 V-10", width=5, stroke=STEEL.front)
        out += path("M16,-4 H82 C82,14 74,18 66,18 H32 C24,18 16,14 16,-4 Z", CHALK.front)
    if Layer.POWER in layers:
        wire = "M70,46 H-10 V-27 H-56 V-16"
        out += path(wire, width=5.4) + path(wire, width=3, stroke=FLAME.front)
        out += rect(-62, -16, 12, 9, IRON.front, 1, INNER)
        out += ellipse(-56, 3, 12, 12, AMBER.top, 2.4)
        # The socket.
        out += rect(66, 35, 22, 22, CHALK.top, 4, 2.4)
        out += ellipse(73, 46, 2.2, 2.2, INK, 0) + ellipse(81, 46, 2.2, 2.2, INK, 0)
    return out


def plan(x: float, y: float, wide: float, high: float, layers: frozenset[Layer]) -> str:
    """A sheet of paper with the house on it."""
    k = min(wide / 200, high / 164)
    return slab(x, y, wide, high, SEA, 2) + placed(house(layers), x + wide / 2, y + high / 2, 0, k)


def plans(half: Half) -> str:
    """One plan with everything on it, or a plan of the pipes and a plan of the wires."""
    if half is Half.WRONG:
        out = person(86, 146, BLUE, Mood.SAD, look=(4, 7))
        out += person(216, 146, AMBER, Mood.SAD, look=(-4, 7))
        out += plan(10, 188, 278, 234, frozenset(Layer))
        # Each of them has both hands over the top edge.
        for x in (40, 132, 170, 262):
            out += mitten(x, 190, 180)
        return out + words(151, 142, "?", 50, RED)
    out = ""
    for y, shade, layer in ((46, BLUE, Layer.WATER), (288, AMBER, Layer.POWER)):
        out += person(150, y, shade, Mood.HAPPY, look=(0, 7))
        out += plan(34, y + 36, 230, 164, frozenset({layer}))
        out += mitten(92, y + 38, 180) + mitten(208, y + 38, 180)
    return out


# --- the toy bricks -------------------------------------------------------------------------

# Units to a stud, and the height of a brick.
STUD, BRICK = 27.0, 32.4
# Each brick from the bottom up: its row, its first stud, its studs, and its colour.
TOWER = (
    (0, 0, 4, LAGOON), (0, 4, 4, BLUE), (1, 0, 2, AMBER), (1, 2, 4, BERRY), (1, 6, 2, LAGOON),
    (2, 1, 4, BLUE), (2, 5, 2, AMBER), (3, 1, 2, BERRY), (3, 3, 4, LAGOON), (4, 2, 4, AMBER),
    (5, 2, 2, BLUE), (5, 4, 2, BERRY), (6, 2, 4, LAGOON), (7, 3, 2, AMBER),
)  # fmt: skip
NEW = 11
FADED = Shade("#fbfcfd", "#eef1f4", "#dde3e9")


def brick(view: View, row: int, first: int, long: int, shade: Shade) -> str:
    """A brick of `long` by 2 studs, with its studs."""
    x, z = first * STUD, row * BRICK
    out = view.box(x, 0, z, long * STUD, 2 * STUD, BRICK, shade)
    for deep in (1, 0):
        for i in range(long):
            cx, cy = view.at(x + (i + 0.5) * STUD, (deep + 0.5) * STUD, z + BRICK)
            r, flat, up = STUD * 0.31, STUD * 0.31 * view.up, 6.0
            out += path(
                f"M{cx - r:.1f},{cy - up:.1f} V{cy:.1f} A{r:.1f},{flat:.1f} 0 0 0 "
                f"{cx + r:.1f},{cy:.1f} V{cy - up:.1f} Z",
                shade.front,
                INNER,
            )
            out += placed(ellipse(0, 0, round(r, 1), round(flat, 1), shade.top, INNER), cx, cy - up)
    return out


def tower(half: Half) -> str:
    """A tower of toy bricks in full colour, or faded but for the one new brick."""
    view = View(26, 484, 0.42, 0.4)
    out = ""
    for i, (row, first, long, shade) in enumerate(TOWER):
        faded = half is Half.RIGHT and i != NEW
        out += brick(view, row, first, long, FADED if faded else shade)
    if half is Half.WRONG:
        return out + words(152, 140, "What is new?", 34, RED)
    x, y = view.at(6 * STUD, 0, 5.5 * BRICK)
    out += words(238, 200, "New!", 36, RED)
    return out + arrow(240, 214, x + 26, y - 16, RED)


# --- the traveller --------------------------------------------------------------------------


def station(x: float, y: float, name: str = "") -> str:
    r = 15 if name else 7.5
    return ellipse(x, y, r, r, "#ffffff") + (words(x, y + 8.5, name, 24) if name else "")


def traveller(half: Half) -> str:
    """Somebody who has to go from A to B, with a street map or with a map of the lines."""
    out = slab(14, 62, 272, 242, SAND if half is Half.WRONG else CHALK, 0)
    sheet = ""
    red, blue = (
        "M44,100 C80,92 74,140 112,150 S140,196 180,190 S214,250 254,268",
        ("M52,270 C60,220 100,236 116,196 S170,150 196,140 S220,90 262,92"),
    )
    if half is Half.WRONG:
        streets = (
            "M14,132 L286,96 M14,196 L286,170 M14,250 L286,232 M14,290 L286,276 M48,62 L78,304 "
            "M98,62 L118,304 M150,62 L146,304 M204,62 L186,304 M250,62 L236,304 M14,80 L160,304 "
            "M130,62 L286,206"
        )
        sheet += path("M160,64 h40 l-6,36 l-40,6 Z", LEAF.top, 0) + path(
            "M20,204 l50,-5 l5,42 l-55,4 Z", LEAF.top, 0
        )
        sheet += path(streets, width=9, stroke=SAND.side) + path(streets, width=6, stroke="#ffffff")
        river = "M14,226 C70,190 96,262 150,232 S230,180 286,216"
        sheet += path(river, width=20, stroke=SEA.front)
        for d, tone in ((blue, BLUE.front), (red, BERRY.front)):
            sheet += path(d, width=6, stroke=tone)
        dots = ((112, 150), (180, 190), (217, 220), (100, 222), (140, 168), (196, 140))
        sheet += "".join(station(*dot) for dot in dots)
        sheet += station(52, 270) + station(262, 92)
        sheet += station(44, 100, "A") + station(254, 266, "B")
    else:
        sheet += path("M52,250 L220,100", width=11, stroke=BLUE.front)
        sheet += path("M44,182 H256", width=11, stroke=BERRY.front)
        sheet += "".join(station(x, 182) for x in (86, 172, 214)) + ellipse(
            128, 182, 11, 11, "#ffffff"
        )
        sheet += station(74, 231) + station(182, 134) + station(220, 100) + station(52, 250)
        sheet += station(44, 182, "A") + station(256, 182, "B")
        sheet += words(196, 284, "Not to scale", 24, "#475569")
    # The creases of a map that was folded in four.
    for x in (82, 218):
        sheet += (
            f'<rect x="{x}" y="62" width="68" height="242" fill="{INK}" fill-opacity="0.06"/>\n'
        )
    # An inner document cuts off the streets at the edge of the paper.
    out += f'<svg x="14" y="62" width="272" height="242" viewBox="14 62 272 242">\n{sheet}</svg>\n'
    out += rect(14, 62, 272, 242, "none")
    # We look over the shoulder of the traveller, who holds the map with both hands.
    out = placed(out, 0, 22) + bust(150, 372, FLAME)
    out += arm(150, 372, Side.LEFT, (58, 326), FLAME, Elbow.COUNTER)
    out += arm(150, 372, Side.RIGHT, (242, 326), FLAME, Elbow.CLOCKWISE)
    out += rect(112, 412, 76, 100, LEAF.front, 16) + path("M112,440 H188", width=INNER)
    out += rect(168, 418, 17, 92, LEAF.side, 8, 0) + rect(143, 434, 14, 20, SAND.top, 3, INNER)
    out += cap_from_behind(150, 372, LEAF)
    if half is Half.WRONG:
        return out + question(252, 446)
    return out + ellipse(252, 446, 27, 27, GREEN) + path("M239,447 L249,457 L266,437", width=6,
                                                         stroke="#ffffff")  # fmt: skip


# --- the road sign --------------------------------------------------------------------------


def car(x: float, y: float, braking: bool) -> str:
    """A car from behind, 116 wide, whose wheels stand at height `y`."""
    out = rect(-50, -18, 22, 22, IRON.side, 5) + rect(28, -18, 22, 22, IRON.side, 5)
    out += path("M-42,-50 L-32,-84 Q-30,-90 -22,-90 H22 Q30,-90 32,-84 L42,-50 Z", BLUE.top)
    out += path("M-32,-54 L-25,-80 H25 L32,-54 Z", IRON.front, INNER)
    out += path(
        (
            "M-56,-14 V-38 Q-56,-52 -42,-52 H42 Q56,-52 56,-38 "
            "V-14 Q56,-8 50,-8 H-50 Q-56,-8 -56,-14 Z"
        ),
        BLUE.front,
    )
    out += path("M-54,-20 H54 V-14 Q54,-9.5 50,-9.5 H-50 Q-54,-9.5 -54,-14 Z", BLUE.side, 0)
    out += rect(-18, -36, 36, 14, CREAM.top, 2, INNER)
    for side in (-1, 1):
        if braking:
            out += ellipse(43 * side, -36, 19, 15, "#ff8f8f", 0)
        out += rect(
            43 * side - 9, -44, 18, 14, "#ff2a2a" if braking else BERRY.side, 3, INNER + 0.4
        )
    return placed(out, x, y)


def bridge_sign(half: Half) -> str:
    """The road sign before a bridge without its middle, as a list or with what matters."""
    # The land and the river, and then the bridge from the far side to the near side.
    out = rect(-6, 276, 313, 240, LEAF.top) + rect(-6, 306, 313, 112, SEA.front, 0, INNER)
    out += path("M8,330 h36 M250,322 h40 M14,372 h44 M236,388 h50 M118,372 h36 M150,386 h30",
                width=3, stroke="#ffffff")  # fmt: skip
    # Each part of the bridge is a deck with its thickness below, and a rail on each side.
    for deck, edge, rails in (
        ("M134,276 H166 L176,338 L164,331 L152,340 L140,332 L124,338 Z",
         "M124,338 L140,332 L152,340 L164,331 L176,338 V350 L164,343 L152,352 L140,344 L124,350 Z",
         ((134, 276, 124, 338), (166, 276, 176, 338))),
        ("M112,396 L128,388 L142,398 L158,387 L174,397 L188,390 L228,510 H72 Z", "",
         ((112, 396, 84, 474), (188, 390, 216, 474))),
    ):  # fmt: skip
        out += path(edge, IRON.side) if edge else ""
        out += path(deck, SLATE.front)
        for x0, y0, x1, y1 in rails:
            k = (y0 + y1) / 40
            posts = "".join(
                f"M{x0 + (x1 - x0) * s:.0f},{y0 + (y1 - y0) * s:.0f} v{-k:.0f} "
                for s in (0.06, 0.5, 0.95)
            )
            rail = f"M{x0},{y0 - k:.0f} L{x1},{y1 - k:.0f}"
            out += (
                path(posts, width=4) + path(rail, width=9) + path(rail, width=4, stroke=CHALK.top)
            )
    out += path("M150,408 V420", width=5, stroke="#ffffff")
    for x in (34, 266):
        out += rod(f"M{x},236 V440", 8, STEEL) + rect(x - 11, 438, 22, 7, STEEL.front, 2)
    size = 0.76
    if half is Half.WRONG:
        out += slab(14, 60, 272, 184, CHALK, 8)
        rows = (
            "Scenic route",
            "Open all year",
            "Enjoy your visit",
            "Please keep tidy",
            "Bridge out",
        )
        for i, row in enumerate(rows):
            out += words(150, 95 + 33 * i, row, 27)
        return out + placed(car(0, 0, braking=False), 150, 494, scale=size)
    out += slab(14, 60, 272, 184, AMBER, 8)
    out += words(150, 134, "BRIDGE", 64) + words(150, 198, "OUT", 64)
    out += words(150, 230, "Scenic route", 24)
    return out + placed(car(0, 0, braking=True), 150, 494, scale=size)


# --- the suitcase ---------------------------------------------------------------------------


class Case(StrEnum):
    STUFFED = "stuffed"
    CLOSED = "closed"


def sock() -> str:
    """A striped sock, 84 high, that hangs from (0, 0) with its toe to the right."""
    knit = "M-13,0 H13 V44 C13,50 30,54 32,66 C33,78 24,82 12,82 C-6,82 -13,70 -13,56 Z"
    out = path(knit, BERRY.front) + path("M-12,16 H12 M-12,32 H12", width=7, stroke="#ffffff")
    out += path("M32,66 C33,78 24,82 14,82 C12,74 18,66 28,60 Z", "#ffffff", INNER)
    return out + path(knit)


def suitcase(case: Case) -> str:
    """A cabin case, 124 x 196, that stands at (0, 0): closed, or so full that it bulges."""
    handle = "M-26,-190 V-226 H26 V-190"
    out = path(handle, width=12) + path(handle, width=6, stroke=STEEL.front)
    if case is Case.STUFFED:
        # A pair of socks and a sleeve hang out of the open zip.
        out += placed(sock(), -84, -150, 14) + placed(sock(), 86, -132, -14)
        sleeve = "M-76,-66 C-100,-72 -108,-52 -108,-28"
        out += path(sleeve, width=32) + path(sleeve, width=26, stroke=BLUE.front)
        out += rect(-126, -34, 36, 12, CHALK.top, 3) + ellipse(-98, -28, 2.5, 2.5, INK, 0)
        shell = (
            "M-56,-196 H56 C74,-196 78,-184 82,-150 C90,-100 90,-60 80,-14 Q78,0 62,0 H-62 Q-78,0 "
            "-80,-14 C-90,-60 -90,-100 -82,-150 C-78,-184 -74,-196 -56,-196 Z"
        )
        dark = (
            "M52,-196 H56 C74,-196 78,-184 82,-150 C90,-100 90,-60 "
            "80,-14 Q78,0 62,0 H52 C66,-60 66,-140 52,-196 Z"
        )
        ribs = "M-34,-188 C-48,-120 -48,-70 -38,-8 M0,-188 V-8 M34,-188 C48,-120 48,-70 38,-8"
    else:
        shell = (
            "M-46,-196 H46 Q62,-196 62,-180 V-16 Q62,0 46,0 H-46 "
            "Q-62,0 -62,-16 V-180 Q-62,-196 -46,-196 Z"
        )
        dark = "M44,-196 H46 Q62,-196 62,-180 V-16 Q62,0 46,0 H44 Z"
        ribs = "M-32,-188 V-8 M0,-188 V-8 M32,-188 V-8"
    out += path(shell, LEATHER.front) + path(dark, LEATHER.side, 0) + path(shell)
    return out + path(ribs, width=INNER + 0.6) + path("M-50,-176 V-60", width=5, stroke=LEATHER.top)


def sizer(half: Half) -> str:
    """The box at an airport gate that a cabin bag has to fit into, with its sign."""
    left, wide, deep = 26, 156, 34
    if half is Half.WRONG:
        left = 60
    middle, rim, foot = left + wide / 2 + 6, 366, 478
    # The sign stands on two posts behind the box.
    out = "".join(rod(f"M{x:g},110 V{rim - 18}", 9, STEEL) for x in (left + 18, left + wide + 8))
    out += slab(middle - 90, 58, 180, 70, BLUE, 6)
    out += words(middle, 90, "MAX SIZE", 31, "#ffffff") + words(
        middle, 117, "cabin bag", 24, "#ffffff"
    )
    # The opening, the case in it, and the front of the box over the case.
    slip = 14
    mouth = (
        f"M{left},{rim} L{left + slip},{rim - deep} H{left + wide + slip} L{left + wide},{rim} Z"
    )
    out += path(mouth, IRON.side)
    if half is Half.WRONG:
        out += placed(suitcase(Case.STUFFED), middle + 6, rim + 8, 7)
    else:
        out += placed(suitcase(Case.CLOSED), middle + 2, foot - 8)
    side = f"M{left + wide},{rim} l{slip},{-deep} V{foot - deep} L{left + wide},{foot} Z"
    out += path(side, STEEL.side) + rect(left, rim, wide, foot - rim, STEEL.front, 3)
    out += path(f"M{left + 4},{rim + 5} H{left + wide - 4}", width=5, stroke=STEEL.top)
    # The case on the front says what the box is for.
    cx, cy = left + wide / 2, rim + 44
    icon = rect(-34, 0, 68, 46, "#ffffff", 7, 4) + path(
        "M-13,0 v-13 h26 v13 M-18,2 V44 M18,2 V44", width=4
    )
    out += placed(icon, cx, cy)
    if half is Half.WRONG:
        return out
    # What came out of the case: folded shirts, the top one with its collar, and a sock.
    for i, shade in enumerate((LAGOON, AMBER, BLUE)):
        y = foot - 20 - 20 * i
        out += rect(206, y, 82, 20, shade.front, 6) + rect(272, y + 2, 14, 16, shade.side, 5, 0)
    top = foot - 60
    out += path(f"M206,{top} L222,{top - 44} H276 L288,{top} Z", BLUE.top)
    out += path(f"M236,{top - 44} L249,{top - 26} L262,{top - 44} Z", CHALK.top)
    out += path(f"M249,{top - 26} V{top}", width=INNER)
    for dy in (18, 8):
        out += ellipse(249, top - dy, 2.2, 2.2, INK, 0)
    return out + placed(sock(), 222, top - 6, 0, 0.72)


# --- the meeting about the van --------------------------------------------------------------


def van(x: float, y: float, shade: Shade) -> str:
    """A model van from the side, 104 long, whose wheels stand at height `y`."""
    body = "M-52,-14 V-56 Q-52,-64 -44,-64 H14 Q24,-64 30,-54 L40,-36 Q52,-34 52,-22 V-14 Z"
    out = (
        path(body, shade.front)
        + path("M-50.5,-22 H50.5 V-15.5 H-50.5 Z", shade.side, 0)
        + path(body)
    )
    out += path("M-44,-59 H12", width=4, stroke=shade.top)
    out += path("M10,-56 H15 Q21,-55 24,-49 L31,-36 H10 Z", SEA.top, INNER + 0.4)
    for wx in (-30, 28):
        out += ellipse(wx, -12, 13, 13, IRON.side) + ellipse(wx, -12, 5.5, 5.5, STEEL.top, INNER)
    return placed(out, x, y)


def cup(x: float, y: float) -> str:
    out = path(f"M{x + 12:g},{y - 22:g} q14,0 12,10 q-2,8 -13,7", width=4)
    out += path(
        f"M{x - 14:g},{y - 26:g} L{x - 10:g},{y:g} H{x + 10:g} L{x + 14:g},{y - 26:g} Z",
        CHALK.front,
    )
    return out + ellipse(x, y - 26, 14, 4.5, LEATHER.side, INNER)


def meeting(half: Half) -> str:
    """Two people who only talk about a van, or who choose between two of them."""
    right = half is Half.RIGHT
    out = slab(24, 58, 252, 86, STEEL, 5) + rect(32, 66, 236, 70, "#ffffff", 2, INNER)
    out += words(150, 90, "Meeting today:", 23, "#475569")
    out += words(150, 124, "Red or blue van?" if right else "The van", 26 if right else 32)
    mood = Mood.HAPPY if right else Mood.TALKING
    head = 262
    out += person(78, head, FLAME, mood, look=(6, 0), foot=head + 118)
    out += person(222, head, LAGOON, mood, look=(-6, 0), foot=head + 118)
    # A deep table: what stands on it has a shadow, and nearer things are lower and larger.
    out += path("M-24,450 L26,346 H275 L325,450 Z", LEATHER.top) + rect(
        -6, 450, 313, 60, LEATHER.front
    )
    if right:
        for x, y, shade in ((82, 424, BERRY), (212, 424, BLUE)):
            out += ellipse(x + 4, y - 2, 58, 11, LEATHER.side, 0) + placed(
                van(0, 0, shade), x, y, scale=1.04
            )
        # They chose this one.
        out += ellipse(268, 378, 19, 19, GREEN)
        return out + path("M259,379 L266,386 L278,371", width=5, stroke="#ffffff")
    out += bubble(4, 158, 138, "blah blah", (74, 226))
    out += bubble(158, 158, 138, "blah blah", (226, 226))
    # An hour of cups.
    for x, y, size in (
        (66, 386, 0.95), (122, 380, 0.95), (184, 384, 0.95), (240, 390, 0.95),
        (46, 428, 1.2), (108, 434, 1.2), (176, 430, 1.2), (246, 434, 1.2),
    ):  # fmt: skip
        out += ellipse(x + 4, y - 1, 17 * size, 5 * size, LEATHER.side, 0)
        out += placed(cup(0, 0), x, y, scale=size)
    return out


# --- the delivery ---------------------------------------------------------------------------


def doorway(x: float, inside: str) -> str:
    """A doorway, 72 x 168, on its step at height 354, with what is in it."""
    out = rect(x - 43, 179, 86, 176, CHALK.top)
    # An inner document cuts off what is wider than the opening.
    out += (
        f'<svg x="{x - 36:g}" y="186" width="72" height="168" viewBox="-36 0 72 168">\n'
        f"{inside}</svg>\n"
    )
    return out + rect(x - 36, 186, 72, 168, "none") + rect(x - 47, 354, 94, 12, STEEL.top)


def door(shade: Shade) -> str:
    out = rect(-36, 0, 72, 168, shade.front, 0, 0) + rect(23, 0, 13, 168, shade.side, 0, 0)
    for y in (16, 92):
        out += rect(-25, y, 40, 60, "none", 2, INNER)
    return out + ellipse(25, 86, 4.5, 4.5, AMBER.top, INNER)


def parcel() -> str:
    """A cardboard box with its tape, 84 x 64 round (0, 0)."""
    out = rect(-42, -32, 84, 64, LEATHER.top) + rect(29, -30.5, 11.5, 61, LEATHER.front, 0, 0)
    return out + rect(-9, -32, 18, 64, SAND.top, 0, INNER)


def bricks() -> str:
    """A wall where a door was."""
    mortar, clay = "#ead9c8", "#c07c5f"
    return rect(-36, 0, 72, 168, mortar, 0, 0) + "".join(
        rect(-48 + 28 * column + 14 * (row % 2), 2 + 17 * row, 25, 14, clay, 1, 0)
        for row in range(10)
        for column in range(4)
    )


def delivery(half: Half) -> str:
    """A driver whose note has only steps, or first the purpose and the limit."""
    right = half is Half.RIGHT
    street = doorway(48, door(BERRY)) + doorway(150, bricks())
    if right:
        # Ana has opened the blue door and taken the parcel.
        ana = rect(-36, 0, 72, 168, IRON.side, 0, 0) + rect(22, 0, 16, 168, BLUE.front)
        ana += placed(
            person(0, 0, LEAF, Mood.HAPPY, (-7, 6)) + placed(parcel(), 0, 98)
            + mitten(-40, 100, 90) + mitten(40, 100, -90), -7, 62, 0, 0.7,
        )  # fmt: skip
        street += doorway(252, ana)
    else:
        street += doorway(252, door(BLUE))
    out = rect(-6, -6, 313, 332, SAND.top) + placed(street, 0, -40)
    for x in (48, 150, 252):
        out += rect(x - 28, 50, 56, 50, SEA.front)
        out += path(f"M{x},50 V100 M{x - 28},75 h56", width=INNER)
        out += rect(x - 33, 99, 66, 7, CHALK.top)
    out += rect(222, 112, 60, 25, CHALK.top, 3, INNER) + words(252, 131, "Ana", 20)
    out += rect(-6, 326, 313, 190, STEEL.top)
    # The driver, with the note on a clipboard.
    mood = Mood.HAPPY if right else Mood.SAD
    out += person(52, 386, FLAME, mood, (9, -6) if right else (8, 3))
    if not right:
        out += placed(parcel(), 46, 474, 0, 0.9) + mitten(8, 474, 90)
    out += slab(100, 342, 192, 150, LEATHER, 6) + rect(108, 352, 176, 134, CHALK.top, 1, INNER)
    out += rect(172, 334, 48, 18, STEEL.front, 4)
    if right:
        out += words(196, 377, "Get it to Ana.", 23, GREEN)
        out += words(196, 402, "Never leave it", 22, RED) + words(196, 424, "outside.", 22, RED)
        out += path("M116,432 H276", width=INNER)
        return out + words(196, 453, "1. Second door", 20) + words(196, 474, "2. Ring", 20)
    out += words(196, 405, "1. Second door", 22) + words(196, 449, "2. Ring the bell", 22)
    return out


# --- the eggs -------------------------------------------------------------------------------


def egg(x: float, y: float, turn: float = 0, scale: float = 1) -> str:
    """A brown egg, 46 x 60, with its middle at (x, y)."""
    shell = (
        "M0,-31 C15,-31 24,-6 24,7 C24,22 13,30 0,30 C-13,30 -24,22 -24,7 C-24,-6 -15,-31 0,-31 Z"
    )
    dark = "M8,-27 C19,-18 24,-2 24,7 C24,22 13,30 0,30 C16,20 20,-4 8,-27 Z"
    out = path(shell, "#efc7a0") + path(dark, "#d3a074", 0) + path(shell)
    return placed(
        out + path("M-12,2 C-12,-8 -8,-16 -4,-19", width=5, stroke="#fbe6d2"), x, y, turn, scale
    )


def eggs(half: Half) -> str:
    """Eleven eggs in a bowl, and the same eleven in a box with a cup for each of twelve."""
    if half is Half.WRONG:
        pile = ((112, 238, -14), (166, 226, 10), (216, 244, 22), (76, 276, -30), (134, 266, 6),
                (186, 268, -8), (236, 284, 30), (88, 330, -12),
                (138, 338, 10), (188, 336, -14), (232, 326, 16))  # fmt: skip
        out = ellipse(152, 322, 122, 36, CHALK.side)
        out += "".join(egg(x, y, turn, 1.12) for x, y, turn in pile)
        body = (
            "M30,322 C36,420 92,462 104,466 H200 C212,462 268,420 274,322 C250,368 54,368 30,322 Z"
        )
        out += path(body, SEA.front)
        out += path(
            (
                "M214,354 C216,410 190,450 172,466 H200 C212,462 "
                "268,420 274,322 C262,340 240,350 214,354 Z"
            ),
            SEA.side,
            0,
        )
        out += path(body) + path("M48,366 C56,396 70,418 84,432", width=7, stroke=SEA.top)
        return out + words(152, 148, "All 12?", 46, RED)
    # A box for twelve from above, its lid open to the left, its front end towards the reader.
    out = rect(6, 64, 100, 400, PULP.front, 16) + rect(17, 76, 80, 376, PULP.side, 12, INNER)
    for i in range(6):
        out += rect(26, 88 + 62 * i, 62, 48, PULP.front, 20, INNER)
    out += rect(104, 64, 190, 424, PULP.side, 18) + rect(104, 64, 190, 400, PULP.top, 18)
    out += path("M104,120 V430", width=INNER)
    for x in (128, 176, 224, 270):
        out += path(f"M{x},466 V484", width=INNER)
    gap = (156, 230)
    for row in range(6):
        for x in (156, 242):
            y = 106 + 62 * row
            # The cup, and the egg that stands in it with its blunt end down.
            out += rect(x - 39, y - 27, 78, 55, PULP.front, 22, INNER + 0.6)
            out += rect(x - 32, y - 21, 64, 44, PULP.side, 18, 0)
            if (x, y) != gap:
                out += egg_from_above(x, y - 2)
    # The posts between the cups, which carry the lid.
    for row in range(5):
        y = 137 + 62 * row
        out += ellipse(199, y, 10, 9, PULP.top, INNER + 0.6) + ellipse(
            197, y - 3, 4, 3, CHALK.top, 0
        )
    x, y = gap
    out += (
        f'<rect x="{x - 33}" y="{y - 22}" width="66" height="46" rx="20" fill="{IRON.top}" '
        f'stroke="{RED}" stroke-width="5" stroke-dasharray="9 6"/>\n'
    )
    out += rect(8, 112, 96, 66, CHALK.top, 10)
    out += words(56, 140, "1", 28, RED) + words(56, 166, "missing", 21, RED)
    return out + arrow(60, 182, x - 40, y, RED)


def egg_from_above(x: float, y: float) -> str:
    """The top of an egg that stands in its cup."""
    out = ellipse(0, 0, 27, 26, "#efc7a0")
    out += path("M12,-23 C24,-16 27,-6 27,0 C27,14 15,26 0,26 C16,18 22,-4 12,-23 Z", "#d3a074", 0)
    out += ellipse(0, 0, 27, 26, "none") + ellipse(-9, -11, 7, 5, "#fbe6d2", 0)
    return placed(out, x, y)


# --- the cat --------------------------------------------------------------------------------


def cat(x: float, y: float, mood: Mood) -> str:
    """A cat that sits at height `y`, as simple as the people."""
    tail = "M36,-9 C58,-9 60,-38 48,-50"
    out = path(tail, width=20) + path(tail, width=14, stroke=SLATE.front)
    out += path("M-38,0 C-44,-50 -24,-84 0,-84 C24,-84 44,-50 38,0 Z", SLATE.front)
    out += path("M20,-76 C36,-60 42,-30 38,0 H22 C28,-30 28,-54 20,-76 Z", SLATE.side, 0)
    out += path(
        (
            "M-30,-104 L-32,-144 L-8,-128 H8 L32,-144 L30,-104 C30,-84 "
            "16,-74 0,-74 C-16,-74 -30,-84 -30,-104 Z"
        ),
        SLATE.front,
    )
    out += path("M-12,0 V-30 M12,0 V-30 M0,0 V-12", width=INNER)
    for x in (-13, 13):
        out += ellipse(x, -2, 12, 7, SLATE.top)
    out += ellipse(-12, -108, 3.8, 3.8, INK, 0) + ellipse(12, -108, 3.8, 3.8, INK, 0)
    out += placed(path(MOUTHS[mood], width=3.2), 0, -100, 0, 0.8)
    out += path(
        "M-40,-104 L-24,-100 M-40,-90 L-24,-93 M40,-104 L24,-100 M40,-90 L24,-93", width=INNER
    )
    return placed(out, x, y)


def dish(x: float, y: float, full: bool) -> str:
    """A cat's dish at height `y`."""
    out = path(
        f"M{x - 36:g},{y - 24:g} L{x - 44:g},{y:g} H{x + 44:g} L{x + 36:g},{y - 24:g} Z",
        BERRY.front,
    )
    out += path(
        f"M{x + 20:g},{y - 22:g} L{x + 24:g},{y - 1.5:g} H{x + 42:g} L{x + 34:g},{y - 22:g} Z",
        BERRY.side,
        0,
    )
    out += ellipse(x, y - 24, 36, 9, BERRY.side)
    if full:
        out += path(
            (
                f"M{x - 28:g},{y - 23:g} Q{x:g},{y - 58:g} {x + 28:g},{y - 23:g} "
                f"Q{x:g},{y - 15:g} {x - 28:g},{y - 23:g} Z"
            ),
            LEATHER.front,
        )
    return out


def sitter(half: Half) -> str:
    """A note to whoever feeds the cat: one that needs its writer, and one that does not."""
    rows: tuple[str, ...]
    if half is Half.WRONG:
        rows, high = ("Feed the cat.", "You know how!"), 118
    else:
        rows, high = ("Feed the cat:", "1 cup at 8:00,", "from the blue bag", "under the sink"), 196
    out = slab(14, 60, 272, high, CREAM, 2) + rect(126, 50, 50, 20, SEA.top, 0, INNER)
    for i, row in enumerate(rows):
        out += words(150, 111 + 41 * i, row, 30 if half is Half.WRONG else 27)
    out += rect(-6, 430, 313, 80, SAND.front)
    full = half is Half.RIGHT
    out += placed(cat(0, 0, Mood.HAPPY if full else Mood.SAD), 200, 452, scale=1.24)
    out += placed(dish(0, 0, full), 84, 474, scale=1.3)
    return out if full else out + words(86, 392, "?", 76, RED)


# --- the files ------------------------------------------------------------------------------

CROSS = f'<circle cx="28" cy="28" r="20" fill="{RED}"/>\n' + path(
    "M20 20 L36 36 M36 20 L20 36", width=6, stroke="#ffffff"
)
TICK = f'<circle cx="28" cy="28" r="20" fill="{GREEN}"/>\n' + path(
    "M18 29 L25 36 L38 21", width=6, stroke="#ffffff"
)


def pair(about: str, before: str, after: str) -> str:
    """A picture file: two grounds, and on each a half that ends with its cross or its tick."""

    def cropped(scene: str) -> str:
        # An inner document cuts off whatever runs past its edge.
        return f'<svg width="{HALF_WIDTH}" height="{HEIGHT}">\n{scene}</svg>\n'

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {AFTER_X + HALF_WIDTH} {HEIGHT}">\n'
        f"<!-- {about} Drawn by ecmedia.card_scenes. -->\n"
        f'<rect width="{HALF_WIDTH}" height="{HEIGHT}" rx="16" fill="#fdeceb"/>\n'
        f'<rect x="{AFTER_X}" width="{HALF_WIDTH}" height="{HEIGHT}" rx="16" fill="#e2f4f0"/>\n'
        f"<g>\n{cropped(before)}{CROSS}</g>\n"
        f'<g transform="translate({AFTER_X},0)">\n{cropped(after)}{TICK}</g>\n</svg>\n'
    )


def scenes() -> dict[str, str]:
    """The picture of each card, by pattern number."""
    about: dict[str, tuple[str, str, str]] = {
        "01": (
            "Knobs in a row do not say which ring they turn on; knobs in the rings' square do.",
            cooker(Knobs.ROW), cooker(Knobs.SQUARE),
        ),
        "03": ("One plan with everything on it, and a plan for each trade.",
               plans(Half.WRONG), plans(Half.RIGHT)),
        "04": ("A tower in full colour, and the same tower faded but for its one new brick.",
               tower(Half.WRONG), tower(Half.RIGHT)),
        "05": ("An update that moves the icons of a phone, and one that keeps them.",
               update(Half.WRONG), update(Half.RIGHT)),
        "06": ("The rule alone, and a pizza before the rule.",
               lesson(Half.WRONG), lesson(Half.RIGHT)),
        "07": ("A heat of 7 alone, and between a bell pepper and a ghost chilli.",
               heat(Half.WRONG), heat(Half.RIGHT)),
        "09": ("A street map and a map of the lines, for the same way from A to B.",
               traveller(Half.WRONG), traveller(Half.RIGHT)),
        "11": ("The same invitation, in a drawer that nobody looks into and on the fridge door.",
               cabinet(), fridge()),
        "12": ("A parcel with only a step to follow, and one with the person whom it is for.",
               delivery(Half.WRONG), delivery(Half.RIGHT)),
        "13": ("The same eleven eggs in a bowl and in a box with a cup for each.",
               eggs(Half.WRONG), eggs(Half.RIGHT)),
        "14": ("A road sign as a list, and one with the thing that matters.",
               bridge_sign(Half.WRONG), bridge_sign(Half.RIGHT)),
        "17": ("A case that does not close, and one that fits the frame at the airport.",
               sizer(Half.WRONG), sizer(Half.RIGHT)),
        "18": ("The same dates on a notepad and on a wall calendar.",
               month(Half.WRONG), month(Half.RIGHT)),
        "21": ("A meeting about a van, and a meeting with a question.",
               meeting(Half.WRONG), meeting(Half.RIGHT)),
        "23": ("A player with invented signs, and one with the usual signs.",
               player(Half.WRONG), player(Half.RIGHT)),
        "24": ("A cook who tastes only his own soup, and one who lets a guest taste it first.",
               served(), tasted()),
        "25": ("A note that needs its writer, and one that does not.",
               sitter(Half.WRONG), sitter(Half.RIGHT)),
    }  # fmt: skip
    return {number: pair(*parts) for number, parts in about.items()}


def main() -> int:
    """Usage: `python -m ecmedia.card_scenes`, in the root of the repository."""
    for number, content in scenes().items():
        (GLYPHS / f"{number}.svg").write_text(content, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
