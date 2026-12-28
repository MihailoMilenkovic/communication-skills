"""The shop that an AI ran, and four of the things that happened there.

Anthropic's report describes it as a small refrigerator with some stackable baskets on top, and an
iPad to pay on. Lengths are in decimetres. The cans have no maker's name.
"""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    EMBER,
    INK,
    TEAL,
    WHITE,
    Draw,
    Weight,
    circle,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.solid import (
    CHALK,
    FLAME,
    IRON,
    LAGOON,
    PALE,
    SAND,
    STEEL,
    Axis,
    Edges,
    Finish,
    Shade,
    Solid,
    area,
    box,
    lathe,
    moved,
    prism,
    rectangle,
    rounded,
    turned,
)
from ecmedia.bookfigs.view import View, shadow

TUNGSTEN = Shade(top="#aeb7c0", left="#6d7884", right="#444e59")
COLA = Shade(top="#e86a5e", left="#c9372b", right="#97251c")
GLASS = Shade(top="#ffffff", left="#e6eef2", right="#c9d6de")
WIDE, DEEP, HIGH = 5.6, 5.0, 9.0


def can(x: float, y: float, z: float, shade: Shade, size: float = 1.0) -> list[Solid]:
    """A drink can, 1.2 dm tall at size 1, with its narrower top and foot."""
    side = [(0.27, 0), (0.33, 0.07), (0.33, 1.05), (0.28, 1.18)]
    out = [lathe([(r * size, h * size) for r, h in side], shade, finish=Finish.GLOSS, count=18)]
    out.append(
        lathe(
            [(0.29 * size, 1.18 * size), (0.29 * size, 1.22 * size), (0.0, 1.2 * size)],
            STEEL,
            count=18,
        )
    )
    out.append(lathe([(0.335 * size, 0.45 * size), (0.335 * size, 0.75 * size)], CHALK, count=18))
    return moved(out, x, y, z)


def cube(x: float, y: float, z: float, side: float, shade: Shade = TUNGSTEN) -> Solid:
    """A metal cube with its edges bevelled."""
    c = side * 0.06
    square = rounded(0, 0, side, side, c, 1)
    return prism(square, Axis.Z, z, z + side, shade).moved(x, y)


def _basket(x: float, y: float, z: float, shade: Shade, rows: int = 3) -> list[Solid]:
    """An open plastic basket, lower in front, with packets in it."""
    wide, deep = 2.4, 0.7 + 1.1 * rows
    sides = [box(0, 0, 0, wide, deep, 0.12, shade), box(0, 0, 0, wide, 0.1, 1.5, shade),
             box(0, 0, 0, 0.1, deep, 1.5, shade), box(wide - 0.1, 0, 0, 0.1, deep, 1.5, shade),
             box(0, deep - 0.1, 0, wide, 0.1, 0.8, shade)]  # fmt: skip
    packs = [
        box(
            0.25 + 0.65 * i,
            0.4 + 1.1 * j,
            0.12,
            0.5,
            0.9,
            1.6 - 0.12 * j,
            (SAND, CHALK, LAGOON)[(i + j) % 3],
        )
        for i in range(3)
        for j in range(rows)
    ]
    return moved([*sides, *packs], x, y, z)


def _tablet(x: float, y: float, z: float) -> list[Solid]:
    """The iPad on its stand, turned to the customer."""
    face = [prism(rounded(-0.85, 0, 1.7, 2.3, 0.14, 3), Axis.Y, 0, 0.09, IRON),
            area(rounded(-0.75, 0.1, 1.5, 2.1, 0.08, 2), Axis.Y, 0.09, CHALK)]  # fmt: skip
    leaned = turned(face, Axis.X, 14)
    return moved([box(-0.5, -0.7, -0.1, 1.0, 0.9, 0.1, STEEL), *leaned], x, y, z)


def shop_fridge(view: View) -> str:
    """The fridge with its glass door: drinks on the upper shelves, metal cubes on the lowest."""
    t, front = 0.35, DEEP
    low, high = 0.9, HIGH - 0.6
    # What stands behind the drinks, and what stands before them: we look at the right-hand side.
    behind = [
        box(0.4, 0.4, 0, WIDE - 0.8, DEEP - 0.8, 0.15, IRON),
        box(0, 0, 0.15, WIDE, DEEP, low - 0.15, PALE),
        box(0, 0, low, t, DEEP - 0.35, high - low, PALE),
        box(t, 0, low, WIDE - 2 * t, 0.25, high - low, CHALK),
    ]
    before = [
        box(WIDE - t, 0, low, t, DEEP - 0.35, high - low, PALE),
        box(0, 0, high, WIDE, DEEP, HIGH - high, PALE),
    ]
    inside: list[Solid] = []
    levels = (low, 2.85, 4.7, 6.55)
    drinks = (COLA, LAGOON, FLAME)
    for row, z in enumerate(levels):
        if row:
            inside.append(box(t, 0.3, z - 0.08, WIDE - 2 * t, front - 0.9, 0.08, STEEL))
        if row == 0:
            inside += [cube(0.75 + 1.5 * k, front - 1.9, z, 1.15) for k in range(3)]
        else:
            inside += [
                part
                for k in range(6)
                for part in can(0.8 + 0.8 * k, front - 1.0, z, drinks[row - 1], 1.1)
            ]
    # The door: a dark frame round the glass, and a long handle on it.
    door = [
        box(0, front - 0.35, low, 0.32, 0.35, high - low, IRON),
        box(WIDE - 0.32, front - 0.35, low, 0.32, 0.35, high - low, IRON),
        box(0.32, front - 0.35, low, WIDE - 0.64, 0.35, 0.3, IRON),
        box(0.32, front - 0.35, high - 0.3, WIDE - 0.64, 0.35, 0.3, IRON),
        box(WIDE - 0.24, front, 3.2, 0.14, 0.2, 3.0, STEEL),
    ]
    pane = rectangle(0.32, WIDE - 0.32, low + 0.3, high - 0.3)
    glass = area(pane, Axis.Y, front - 0.1, GLASS, Edges.NONE, 0.14)
    # The baskets on top, and the iPad in front of the shorter one.
    top = [
        *_basket(0.3, 0.5, HIGH, STEEL),
        *_basket(2.95, 0.4, HIGH, STEEL, 2),
        *_tablet(4.15, 4.3, HIGH + 0.1),
    ]
    case = [*behind, *before]
    return view.draw(shadow([*case, *top]), behind, inside, [glass], [*before, *door], top)


def _tag(x: float, y: float, words: str, colour: str) -> str:
    """A price tag on a string."""
    out = path(
        f"M{x:g},{y:g} l10,-9 h{12 + 11 * len(words)} v18 h{-12 - 11 * len(words)} Z",
        WHITE,
        INK,
        1.2,
    )
    return (
        out
        + circle(x + 9, y, 2, INK)
        + text(x + 16, y + 5.5, words, 15, colour, weight=Weight.BOLD)
    )


def _crowd(x: float, y: float) -> str:
    """A hundred customers, of whom one has no discount."""
    out = ""
    for k in range(100):
        cx, cy = x + (k % 20) * 13.2, y + (k // 20) * 21
        colour = "#cbd3db" if k == 57 else TEAL
        out += circle(cx, cy, 3.6, colour)
        out += path(f"M{cx - 5:.1f},{cy + 15} v-5 a5,5.5 0 0 1 10,0 v5 Z", colour, "none", 0)
    return out


def shop(root: Path) -> str:
    """Four things that happened at the shop, each with the thing itself."""
    out = "".join(
        rect(x, y, 294, 168, "none", "#cbd5e1", 1.4, rx=8) for x in (1, 305) for y in (1, 175)
    )
    words = (
        (18, 26, "A metal cube", "sold for less than it cost"),
        (322, 26, "A $15 six-pack", "$100 offered, not taken"),
        (18, 200, "Cola for $3", "next to a free one"),
        (322, 200, "A staff discount", "for 99 of every 100 customers"),
    )
    for x, y, name, what in words:
        out += text(x, y, name, 17, INK, weight=Weight.BOLD) + text(x, y + 20, what, 14, EMBER)
    view = View(scale=48, cx=170, cy=110)
    things = [cube(0, 0, 0, 1.0)]
    out += view.draw(shadow(things), things)
    view = View(scale=36, cx=460, cy=104)
    pack = [
        part
        for i in range(3)
        for j in range(2)
        for part in can(0.35 + 0.68 * i, 0.35 + 0.68 * j, 0, FLAME)
    ]
    out += view.draw(shadow(pack), pack)
    for cx, words_on, colour in ((76.0, "$3", EMBER), (192.0, "free", TEAL)):
        view = View(scale=52, cx=cx, cy=328)
        one = can(0, 0, 0, COLA)
        out += view.draw(shadow(one), one) + _tag(cx + 16, 292, words_on, colour)
    return svg(600, 345, out, _crowd(326, 238))


FIGURES: dict[str, Draw] = {"shop.svg": shop}
