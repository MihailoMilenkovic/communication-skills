"""Figures: one junction signed as a list, and signed as a map, on two boards beside the road."""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    INK,
    WHITE,
    Anchor,
    Draw,
    Weight,
    blend,
    line,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.solid import CHALK, STEEL, Shade, Solid, box
from ecmedia.bookfigs.view import Side, View, shadow

# The blue of the British motorway signs, and the yellow of their road numbers.
MOTORWAY, ROAD_NUMBER = "#1d6fb8", "#ffd23f"
BLUE = Shade(
    top=blend(MOTORWAY, WHITE, 0.45), left=MOTORWAY, right=blend(MOTORWAY, "#000000", 0.35)
)
# Our own invented towns, with their distances in miles.
OLD: list[tuple[str, str]] = [
    ("ELMWICK", "31"), ("OAKSTEAD", "14"), ("HARFORD", "9"), ("STONEBY", "6\u00bd"),
    ("LOWER STONEBY", "4"), ("MILLHAM", "3\u00be"),
]  # fmt: skip


def _butt(drawing: str) -> str:
    """A painted line stops square."""
    return drawing.replace('linecap="round"', 'linecap="butt"')


def map_board(wide: float = 70, high: float = 50) -> str:
    """The new sign, `wide` by `high` units: the road ahead, and the way off it to the left."""
    out = rect(1.6, 1.6, wide - 3.2, high - 3.2, "none", WHITE, 0.9, rx=3)
    out += _butt(line(46, high - 5, 46, 16, WHITE, 4.4))
    out += _butt(path(f"M46,{high - 9} C46,33 41,30 33,25", "none", WHITE, 3))
    out += path("M46,11.5 l-4.6,6.4 h9.2 Z", WHITE, "none", 0)
    out += text(46, 9.6, "Elmwick", 6.6, WHITE, Anchor.MIDDLE, Weight.BOLD)
    out += text(31, 23, "Harford", 6.6, WHITE, Anchor.END, Weight.BOLD)
    return out + text(31, 31, "A 52", 6, ROAD_NUMBER, Anchor.END, Weight.BOLD)


def list_board() -> str:
    """The old sign: everything that you can reach from here, in capitals, with the miles."""
    out = rect(1.2, 1.2, 67.6, 47.6, "none", INK, 0.8, rx=1.5)
    for i, (town, miles) in enumerate(OLD):
        y = 9 + i * 7.3
        out += text(4.5, y, town, 5.4, INK, weight=Weight.BOLD)
        out += text(65.5, y, miles, 5.4, INK, Anchor.END, Weight.BOLD)
        # A rule under each row keeps the name and its miles together on the sloping board.
        if i < len(OLD) - 1:
            out += line(2.5, y + 1.85, 67.5, y + 1.85, INK, 0.45)
    return out


def board(shade: Shade, wide: float = 7.0, high: float = 5.0, foot: float = 1.8) -> list[Solid]:
    """A board on two posts of rolled steel, in metres, its left corner over the origin."""
    posts = [box(x, -0.42, 0, 0.26, 0.26, foot + high - 0.4, STEEL) for x in (1.2, wide - 1.46)]
    return [*posts, box(0, -0.16, foot, wide, 0.16, high, shade)]


def lettered(view: View, content: str, high: float = 5.0, foot: float = 1.8) -> str:
    """What a board says, drawn in tenths of a metre, set on its face."""
    return view.lettering(Side.LEFT, (0, 0, foot + high), f'<g transform="scale(.1)">{content}</g>')


def signs(root: Path) -> str:
    """The old board above and the new one below, each on its posts."""
    out = ""
    for y, shade, content, title in (
        (0.0, CHALK, list_board(), "Everything that you can reach from here"),
        (424.0, BLUE, map_board(), "What a driver needs at seventy"),
    ):
        view = View(scale=34, cx=140, cy=y + 268)
        things = board(shade, foot=1.7)
        out += view.draw(shadow(things), things) + lettered(view, content, foot=1.7)
        out += text(0, y + 18, title, 17, INK, weight=Weight.BOLD)
    return svg(600, 846, out)


FIGURES: dict[str, Draw] = {"signs.svg": signs}
