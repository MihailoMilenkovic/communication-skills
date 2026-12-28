"""The marks, the solid things and the people that the card pictures are drawn with.

Things are true to life: real sizes, and one view, from the front and a little above, so a
front face keeps its shape and the words on it stay level. One light falls from above and the
left: a top is light, a front is middling and a right side is dark. The tones match the solid
drawings of the books.
People are simple, because a face with detail draws the eye from the lesson: a round head with
two dots and a line, and a body of one colour. A hat or a napkin says who somebody is. They
show from the chest up, behind a table or at the edge of the picture, and `person` refuses a
longer body. An arm has an elbow, comes from the shoulder, and is there only if it does
something. People share the outline of the things.
For example, `person(80, 400, LAGOON, Mood.HAPPY, look=(8, 0))` smiles at what is on the right.
"""

import math
from collections.abc import Sequence
from enum import IntEnum, StrEnum
from typing import NamedTuple

INK = "#0f172a"
# The lines round a thing, and the lines within it.
OUTER, INNER = 3.0, 1.7

type Dot = tuple[float, float]


class Shade(NamedTuple):
    """A colour in three tones: the top, the front, and the right side."""

    top: str
    front: str
    side: str


CHALK = Shade("#ffffff", "#eef1f4", "#cfd6de")
STEEL = Shade("#d3dae1", "#a9b4bf", "#7f8c99")
SLATE = Shade("#9aa6b2", "#74818e", "#566370")
IRON = Shade("#6b7683", "#46515d", "#2c353f")
SEA = Shade("#d3e9ee", "#a9d2dc", "#83b7c5")
SAND = Shade("#efe6d3", "#dccfb4", "#c2b290")
FLAME = Shade("#ff9166", "#ff6b35", "#d94f1c")
LAGOON = Shade("#3fa39c", "#1f8480", "#125f60")
CREAM = Shade("#fff8e1", "#fdecb4", "#e3cb82")
SOUP = Shade("#ffb45c", "#f59331", "#cf6f14")
BLUE = Shade("#6c9bf5", "#2f6be0", "#1f4aa8")
AMBER = Shade("#ffd36b", "#f7b32b", "#cc8a12")
BERRY = Shade("#f26d6d", "#dc2f2f", "#a81c1c")
LEAF = Shade("#79c267", "#4d9a3f", "#33702a")
LEATHER = Shade("#d08a55", "#b5652e", "#86461c")
PULP = Shade("#c3c8cd", "#a3aab1", "#7d858e")
SKIN = "#fde7c7"
RED, GREEN = "#dc2626", "#0f766e"


# --- marks ----------------------------------------------------------------------------------


def path(d: str, fill: str = "none", width: float = OUTER, stroke: str = INK) -> str:
    line = f' stroke="{stroke}" stroke-width="{width:g}"' if width else ""
    return f'<path d="{d}" fill="{fill}"{line} stroke-linecap="round" stroke-linejoin="round"/>\n'


def polygon(dots: Sequence[Dot], fill: str, width: float = OUTER) -> str:
    return path("M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in dots) + "Z", fill, width)


def rect(
    x: float, y: float, wide: float, high: float, fill: str, r: float = 0, width: float = OUTER
) -> str:
    line = f' stroke="{INK}" stroke-width="{width:g}"' if width else ""
    return (
        f'<rect x="{x:g}" y="{y:g}" width="{wide:g}" height="{high:g}" rx="{r:g}" '
        f'fill="{fill}"{line}/>\n'
    )


def ellipse(x: float, y: float, rx: float, ry: float, fill: str, width: float = OUTER) -> str:
    line = f' stroke="{INK}" stroke-width="{width:g}"' if width else ""
    return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" fill="{fill}"{line}/>\n'


def words(x: float, y: float, content: str, size: float, fill: str = INK) -> str:
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}" font-weight="800" '
        f'text-anchor="middle">{content}</text>\n'
    )


def placed(content: str, x: float, y: float, turn: float = 0, scale: float = 1) -> str:
    return (
        f'<g transform="translate({x:g},{y:g}) rotate({turn:g}) scale({scale:g})">\n{content}</g>\n'
    )


def rod(d: str, width: float, shade: Shade) -> str:
    """A round bar or a trouser leg along a line, with the light on its upper left."""
    return path(d, width=width + 2 * OUTER) + _tones(d, width, shade)


def _tones(d: str, width: float, shade: Shade) -> str:
    return (
        path(d, width=width, stroke=shade.side)
        + placed(path(d, width=width * 0.72, stroke=shade.front), -width * 0.11, -width * 0.08)
        + placed(path(d, width=width * 0.2, stroke=shade.top), -width * 0.24, -width * 0.18)
    )


def bubble(x: float, y: float, wide: float, content: str, tip: Dot, fill: str = INK) -> str:
    """Speech in a balloon from (x, y), 46 high, with its tail at `tip`."""
    if y < tip[1] < y + 46:
        edge = x + 3 if tip[0] < x else x + wide - 3
        tail = f"M{edge:g},{y + 12:g} L{tip[0]:g},{tip[1]:g} L{edge:g},{y + 32:g}"
    else:
        foot = min(max(tip[0], x + 30), x + wide - 30)
        edge, turn = (y + 43, 1) if tip[1] > y else (y + 3, -1)
        tail = (
            f"M{foot - 11 * turn:g},{edge:g} L{tip[0]:g},{tip[1]:g} L{foot + 11 * turn:g},{edge:g}"
        )
    return (
        rect(x, y, wide, 46, CHALK.top, 15)
        + path(tail, CHALK.top)
        + words(x + wide / 2, y + 32, content, 26, fill)
    )


# --- things ---------------------------------------------------------------------------------


def question(x: float, y: float) -> str:
    """The question that somebody in the picture has."""
    return ellipse(x, y, 25, 25, CHALK.top) + words(x, y + 16, "?", 44, RED)


def slab(x: float, y: float, wide: float, high: float, shade: Shade, r: float = 0) -> str:
    """A flat thing seen from the front, such as a board or a phone, with its thin right side."""
    return (
        rect(x + 5, y + 4, wide, high, shade.side, r)
        + rect(x, y, wide, high, shade.front, r)
        + path(f"M{x + max(r, 5):g},{y + 4.5:g} H{x + wide - max(r, 5):g}", "none", 3, shade.top)
    )


def arrow(x: float, y: float, to_x: float, to_y: float, fill: str) -> str:
    """An arrow to (to_x, to_y), with a white edge so that it stands out from what it crosses."""
    along, size = math.atan2(to_y - y, to_x - x), 16
    a, b = (
        (to_x - size * math.cos(along + s), to_y - size * math.sin(along + s)) for s in (0.7, -0.7)
    )
    d = (
        f"M{x:g},{y:g} L{to_x:g},{to_y:g} "
        f"M{a[0]:.1f},{a[1]:.1f} L{to_x:g},{to_y:g} L{b[0]:.1f},{b[1]:.1f}"
    )
    return path(d, width=11, stroke="#ffffff") + path(d, width=6, stroke=fill)


class View(NamedTuple):
    """From the front and above: where the origin falls, and how depth moves a point."""

    x: float
    y: float
    aside: float
    up: float

    def at(self, x: float, y: float, z: float) -> Dot:
        """A point `x` to the right, `y` away from the reader and `z` up."""
        return self.x + x + self.aside * y, self.y - z - self.up * y

    def box(
        self, x: float, y: float, z: float, wide: float, deep: float, high: float, shade: Shade
    ) -> str:
        far, top = y + deep, z + high
        front = [(x, y, z), (x + wide, y, z), (x + wide, y, top), (x, y, top)]
        lid = [(x, y, top), (x + wide, y, top), (x + wide, far, top), (x, far, top)]
        side = [(x + wide, y, z), (x + wide, far, z), (x + wide, far, top), (x + wide, y, top)]
        return "".join(
            polygon([self.at(*p) for p in face], tone)
            for face, tone in ((lid, shade.top), (side, shade.side), (front, shade.front))
        )

    def ring(self, x: float, y: float, z: float, r: float) -> list[Dot]:
        """A level circle."""
        turns = (math.tau * i / 40 for i in range(40))
        return [self.at(x + r * math.cos(a), y + r * math.sin(a), z) for a in turns]

    def pan(self, x: float, y: float, z: float, r: float, high: float, shade: Shade) -> str:
        """An open pan of soup that stands at (x, y, z)."""
        low, rim = self.ring(x, y, z, r), self.ring(x, y, z + high, r)
        left, right = min(low)[0], max(low)[0]
        foot, top = self.at(x, y, z)[1], self.at(x, y, z + high)[1]
        flat = r * self.up
        wall = (
            f"M{left:.1f},{top:.1f} V{foot:.1f} A{r:g},{flat:.1f} 0 0 0 {right:.1f},{foot:.1f} "
            f"V{top:.1f} Z"
        )

        def band(a: float, b: float) -> str:
            xs = [left + (right - left) * t for t in (a, b)]
            drop = [flat * math.sqrt(1 - (2 * t - 1) ** 2) for t in (a, b)]
            return (
                f"M{xs[0]:.1f},{top:.1f} V{foot + drop[0]:.1f} "
                f"A{r:g},{flat:.1f} 0 0 0 {xs[1]:.1f},{foot + drop[1]:.1f} V{top:.1f} Z"
            )

        return (
            path(wall, shade.front) + path(band(0.7, 0.985), shade.side, 0)
            + path(band(0.1, 0.24), shade.top, 0) + path(wall)
            + polygon(rim, shade.top)
            + polygon(self.ring(x, y, z + high - 4, r - 7), SOUP.front, INNER)
        )  # fmt: skip


def steam(x: float, y: float, high: float = 46) -> str:
    """Three wisps that rise from (x, y)."""
    wisp = f"q-9,{-high / 4:g} 0,{-high / 2:g} t0,{-high / 2:g}"
    return "".join(
        path(f"M{x + dx:g},{y + dy:g} {wisp}", width=5, stroke="#94a3b8")
        for dx, dy in ((-18, 0), (0, -8), (18, 0))
    )


# --- people ---------------------------------------------------------------------------------


class Mood(StrEnum):
    HAPPY = "happy"
    PLAIN = "plain"
    SAD = "sad"
    DISGUST = "disgust"
    TALKING = "talking"
    ASLEEP = "asleep"


MOUTHS = {
    Mood.HAPPY: "M-11,9 Q0,20 11,9",
    Mood.PLAIN: "M-9,13 H9",
    Mood.SAD: "M-11,17 Q0,6 11,17",
    Mood.DISGUST: "M-14,14 Q-9,5 -4,12 T5,12 T14,12",
    Mood.TALKING: "M-7,9 Q0,6 7,9 Q8,19 0,19 Q-8,19 -7,9 Z",
    Mood.ASLEEP: "M-5,13 a5,5 0 1 0 10,0 a5,5 0 1 0 -10,0 Z",
}
HEAD, SHOULDER = 32, 48
# The body below the chin is at most one and a half heads.
BUST = HEAD + 3 * HEAD
# The upper arm and the lower arm are a head each.
LIMB, SLEEVE = 2 * HEAD, 22


def face(x: float, y: float, mood: Mood, look: Dot = (0, 0)) -> str:
    """Two dots and a line on a head at (x, y); `look` moves them to where the head looks."""
    if mood is Mood.ASLEEP:
        eyes = path("M-18,-3 q6,6 12,0 M6,-3 q6,6 12,0", width=3.4)
    else:
        eyes = "".join(ellipse(dx, -5, 3.8, 3.8, INK, 0) for dx in (-11, 11))
    return placed(eyes + path(MOUTHS[mood], width=3.4), x + look[0], y + look[1])


def cap_from_behind(x: float, y: float, shade: Shade) -> str:
    """The back of a head at (x, y), in a cap."""
    out = ellipse(x, y, HEAD, HEAD, SKIN)
    cloth = path("M-33,4 C-36,-46 36,-46 33,4 Q0,14 -33,4 Z", shade.front)
    dark = path("M18,-28 C28,-20 32,-8 32,3 L18,6 C22,-6 22,-18 18,-28 Z", shade.side, 0)
    return out + placed(cloth + dark + path("M0,-32 V8", width=INNER), x, y)


def bust(x: float, y: float, shade: Shade, foot: float | None = None, line: float = OUTER) -> str:
    """The shoulders and the chest below a head at (x, y), down to `foot`.

    `line` is the width of the outline: a person who is drawn larger needs a thinner one.
    """
    end = y + BUST if foot is None else foot
    if end > y + BUST + 1:
        raise ValueError(f"a body from {y:g} to {end:g} is too long: at most {BUST} below the head")
    a, b, top = x - SHOULDER, x + SHOULDER, y + 28
    body = (
        f"M{a:g},{end:g} V{top + 42:g} C{a:g},{top + 14:g} {x - 30:g},{top + 6:g} "
        f"{x - 14:g},{top:g} H{x + 14:g} C{x + 30:g},{top + 6:g} {b:g},{top + 14:g} "
        f"{b:g},{top + 42:g} V{end:g} Z"
    )
    dark = (
        f"M{x + 20:g},{top + 3:g} C{x + 38:g},{top + 10:g} {b:g},{top + 18:g} {b:g},{top + 42:g} "
        f"V{end:g} H{b - 14:g} V{top + 42:g} C{b - 14:g},{top + 24:g} {x + 32:g},{top + 12:g} "
        f"{x + 20:g},{top + 3:g} Z"
    )
    return path(body, shade.front, line) + path(dark, shade.side, 0) + path(body, width=line)


def person(
    x: float,
    y: float,
    shade: Shade,
    mood: Mood,
    look: Dot = (0, 0),
    foot: float | None = None,
    line: float = OUTER,
) -> str:
    """Somebody from the chest up, with the head at (x, y)."""
    head = ellipse(x, y, HEAD, HEAD, SKIN, line)
    return bust(x, y, shade, foot, line) + head + face(x, y, mood, look)


class Side(IntEnum):
    LEFT = -1
    RIGHT = 1


class Elbow(IntEnum):
    """The side of the line from the shoulder to the hand on which the elbow is, seen by us."""

    CLOCKWISE = 1
    COUNTER = -1


def arm(x: float, y: float, side: Side, hand: Dot, shade: Shade, elbow: Elbow) -> str:
    """The arm of somebody whose head is at (x, y), with its mitten at `hand`."""
    sx, sy = x + side * 28, y + 60
    dx, dy = hand[0] - sx, hand[1] - sy
    far = math.hypot(dx, dy)
    if far > 2 * LIMB:
        raise ValueError(f"the hand is {far:.0f} from the shoulder; an arm is {2 * LIMB} long")
    out = math.sqrt(LIMB**2 - far**2 / 4) * elbow
    ex, ey = sx + dx / 2 - dy / far * out, sy + dy / 2 + dx / far * out
    fore = math.atan2(hand[1] - ey, hand[0] - ex)
    wx, wy = hand[0] - 12 * math.cos(fore), hand[1] - 12 * math.sin(fore)
    # The bend of the elbow is round.
    before = ex + (sx - ex) * 0.35, ey + (sy - ey) * 0.35
    after = ex + (wx - ex) * 0.45, ey + (wy - ey) * 0.45
    sleeve = (
        f"M{sx:.1f},{sy:.1f} L{before[0]:.1f},{before[1]:.1f} "
        f"Q{ex:.1f},{ey:.1f} {after[0]:.1f},{after[1]:.1f} L{wx:.1f},{wy:.1f}"
    )
    r = SLEEVE / 2 + OUTER + 0.5
    return (
        path(sleeve, width=SLEEVE + 2 * OUTER)
        + ellipse(round(sx, 1), round(sy, 1), r, r, shade.front, 0)
        + path(sleeve, width=SLEEVE, stroke=shade.front)
        + mitten(hand[0], hand[1], math.degrees(fore) + 90)
    )


def mitten(x: float, y: float, turn: float = 0) -> str:
    """A small hand without fingers that points up."""
    palm = "M-11,12 C-15,2 -13,-15 0,-15 C13,-15 15,2 11,12 Z"
    return placed(path(palm, SKIN), round(x, 1), round(y, 1), round(turn, 1))


def pointing_hand(x: float, y: float, turn: float, shade: Shade) -> str:
    """The reader's own hand, large, with the tip of its one finger at (x, y), and its sleeve."""
    finger, fist = (
        "M0,10 V62",
        "M-14,72 C-16,50 34,46 38,66 C42,88 34,108 28,116 H-2 C-10,104 -13,88 -14,72 Z",
    )
    thumb = "M-6,92 C-18,84 -20,74 -17,64"
    skin = "".join(path(d, width=20 + 2 * OUTER) for d in (finger, thumb))
    skin += path(fist, SKIN, 2 * OUTER) + rect(-2, 108, 32, 40, SKIN)
    skin += "".join(path(d, width=20, stroke=SKIN) for d in (finger, thumb)) + path(fist, SKIN, 0)
    skin += rect(-0.5, 104, 29, 40, SKIN, 0, 0)
    skin += path("M12,62 V74 M24,60 V72", width=INNER)
    sleeve = "M-10,142 H38 L48,420 H-20 Z"
    cloth = path(sleeve, shade.front) + path("M24,143.5 H36.5 L46,420 H30 Z", shade.side, 0)
    cuff = rect(-13, 134, 54, 18, shade.top, 4)
    return placed(skin + cloth + cuff, x, y, turn)


def cook_hat(x: float, y: float) -> str:
    """A cook's hat, for a head at (x, y)."""
    cloth = (
        "M-26,-18 L-28,-46 C-48,-50 -44,-78 -24,-75 C-18,-92 18,-92 24,-75 C44,-78 48,-50 28,-46 "
        "L26,-18 C12,-12 -12,-12 -26,-18 Z"
    )
    dark = (
        "M10,-87 C20,-85 22,-78 24,-75 C44,-78 48,-50 28,-46 L26,-18 L15,-15 "
        "C20,-40 22,-66 10,-87 Z"
    )
    out = path(cloth, CHALK.top) + path(dark, CHALK.side, 0) + path(cloth)
    return placed(out + path("M-27,-33 C-12,-28 12,-28 27,-33", width=INNER), x, y)


def napkin(x: float, y: float) -> str:
    """A napkin tucked in under a head at (x, y): this one eats."""
    cloth = path("M-18,34 Q0,42 18,34 L25,78 L0,92 L-25,78 Z", CHALK.top)
    return placed(cloth, x, y)
