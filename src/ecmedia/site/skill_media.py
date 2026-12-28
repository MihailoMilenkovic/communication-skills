"""One small picture for each medium in the skill about pictures: where people will see the work.

They are drawn like the things on the cards, by the rules of `ecmedia.card_kit`. `MEDIA` finds each
by its heading in the text: "Slides" is a screen in a room, with two people in front of it.
"""

from collections.abc import Sequence

from ecmedia.card_kit import (
    AMBER,
    BLUE,
    CHALK,
    FLAME,
    HEAD,
    INNER,
    IRON,
    LAGOON,
    LEATHER,
    SAND,
    SKIN,
    STEEL,
    Shade,
    bust,
    ellipse,
    path,
    placed,
    rect,
    slab,
)
from ecmedia.site.robot import GREY, Held, robot_svg

BROWN, PALE = "#6b4a2f", "#e4e9ee"


def _svg(body: str) -> str:
    return f'<svg viewBox="0 0 260 160" aria-hidden="true">{body}</svg>'


def _bars(x: float, foot: float, wide: float, gap: float, highs: Sequence[float]) -> str:
    """Bars that stand on `foot`, with the tallest in orange."""
    parts = []
    for i, high in enumerate(highs):
        fill = FLAME.front if high == max(highs) else GREY
        parts.append(rect(x + i * (wide + gap), foot - high, wide, high, fill, 0, 0))
    return "".join(parts)


def _lines(x: float, y: float, step: float, longs: Sequence[float]) -> str:
    """Lines of text."""
    return "".join(rect(x, y + i * step, long, 6, GREY, 3, 0) for i, long in enumerate(longs))


def _from_behind(shade: Shade, hair: str) -> str:
    """Somebody at (0, 0) who looks at what is in front of them, away from us."""
    cap = "M-32,5 A32,32 0 1 1 32,5 Q0,24 -32,5 Z"
    return bust(0, 0, shade) + ellipse(0, 0, HEAD, HEAD, SKIN) + path(cap, hair)


def _phone() -> str:
    screen = rect(98, 24, 64, 106, CHALK.top, 4, INNER) + _lines(106, 34, 11, (44, 30))
    return slab(90, 8, 80, 144, IRON, 13) + screen + _bars(106, 122, 13, 4, (22, 34, 56))


def _gauge() -> str:
    whole, green = "M46,130 A84,84 0 0 1 214,130", "M46,130 A84,84 0 0 1 172,57.3"
    red = "M172,57.3 A84,84 0 0 1 214,130"
    return (
        path(whole, width=34)
        + path(green, width=28, stroke=LAGOON.front)
        + path(red, width=28, stroke=FLAME.front)
        + path("M130,130 L88,86", width=7)
        + ellipse(130, 130, 11, 11, CHALK.top)
    )


def _screen() -> str:
    people = placed(_from_behind(AMBER, BROWN), 92, 126, scale=0.6) + placed(
        _from_behind(LAGOON, IRON.front), 172, 126, scale=0.6
    )
    return slab(40, 6, 176, 104, CHALK, 3) + _bars(86, 88, 22, 12, (28, 42, 66)) + people


def _video() -> str:
    play = ellipse(128, 66, 27, 27, FLAME.front) + path("M120,53 L142,66 L120,79 Z", CHALK.top)
    whole = path("M44,132 H212", width=6, stroke=STEEL.front)
    seen = path("M44,132 H112", width=6, stroke=FLAME.front)
    return (
        slab(26, 8, 204, 142, IRON, 10)
        + rect(38, 20, 180, 94, "#dbe7ee", 4, INNER)
        + (play + whole + seen)
    )


def _page() -> str:
    paper = path("M78,8 H160 L182,30 V152 H78 Z", CHALK.top) + path("M160,8 V30 H182", CHALK.side)
    figure = rect(92, 62, 76, 48, "#eef1f5", 2, INNER) + _bars(104, 104, 14, 6, (12, 20, 34))
    return paper + _lines(92, 24, 12, (54, 74, 62)) + figure + _lines(92, 120, 12, (76, 52))


def _poster() -> str:
    band = path("M122,34 L222,52 V64 L122,92 Z", FLAME.front, INNER)
    poster = rect(108, 6, 128, 128, CHALK.top, 2) + band + _lines(122, 106, 11, (100, 84))
    return poster + placed(_from_behind(LAGOON, BROWN), 54, 84, scale=0.78)


def _one_page() -> str:
    """One sheet on a wall: a water tower, drops along an arrow, and a house."""
    sheet = rect(35, 13, 196, 140, CHALK.side, 2, 0) + rect(30, 8, 196, 140, CHALK.top, 2)
    pins = "".join(ellipse(x, 18, 5, 5, FLAME.front, INNER) for x in (42, 214))
    legs = path("M58,84 L52,118 M86,84 L92,118 M55,102 H89", width=INNER)
    tank = path("M50,54 H94 V78 Q72,92 50,78 Z", BLUE.front) + path(
        "M46,54 L72,38 L98,54 Z", STEEL.front
    )
    drop = "M0,-9 C5,-2 7,1 7,5 A7,7 0 0 1 -7,5 C-7,1 -5,-2 0,-9 Z"
    drops = "".join(placed(path(drop, BLUE.top, INNER), x, 66) for x in (112, 130, 148))
    way = path("M104,86 H156 M148,79 L157,86 L148,93", width=4, stroke=BLUE.front)
    house = rect(172, 80, 38, 38, SAND.top, 0) + path("M165,82 L191,56 L217,82 Z", FLAME.front)
    door = rect(185, 98, 12, 20, LEATHER.front, 0, INNER)
    notes = _lines(50, 128, 10, (44,)) + _lines(108, 128, 10, (46,)) + _lines(168, 128, 10, (44,))
    return sheet + pins + legs + tank + drops + way + house + door + notes


def _folder(x: float, y: float, fill: str) -> str:
    tab = path(f"M{x},{y + 20} V{y} H{x + 11} L{x + 15},{y + 5} H{x + 28} V{y + 20} Z", fill, INNER)
    return tab


def _code() -> str:
    """Two folder trees, and one file that moves from the first to the second."""
    window = slab(16, 10, 228, 138, CHALK, 8) + path("M130,10 V148", width=INNER, stroke=GREY)
    trees = "".join(
        path(
            f"M{x + 10},46 V116 M{x + 10},80 H{x + 24} M{x + 10},114 H{x + 24}",
            width=3,
            stroke=GREY,
        )
        + _folder(x, 26, SAND.top)
        for x in (32, 146)
    )
    stays = rect(58, 73, 48, 14, PALE, 3, INNER) + rect(172, 73, 48, 14, PALE, 3, INNER)
    moves = rect(58, 107, 48, 14, FLAME.front, 3, INNER) + rect(
        172, 107, 48, 14, FLAME.front, 3, INNER
    )
    way = path("M112,114 H162 M154,107 L163,114 L154,121", width=4, stroke=FLAME.front)
    return window + trees + stays + moves + way


def _pull_request() -> str:
    window = slab(24, 10, 206, 138, CHALK, 8) + path("M24,40 H230", width=INNER)
    dots = "".join(ellipse(40 + i * 15, 25, 4.5, 4.5, GREY, 0) for i in range(3))
    branch = path("M50,62 V126 M50,112 C50,96 78,100 78,80", width=5, stroke=LAGOON.front)
    ends = "".join(ellipse(x, y, 8, 8, CHALK.top) for x, y in ((50, 60), (50, 128), (78, 72)))
    # A row before the change, and the same row after it.
    rows = "".join(
        rect(104, y, 40, 16, PALE, 3, 0) + rect(150, y, before, 16, GREY, 3, 0)
        + rect(150, y + 19, after, 16, LAGOON.front, 3, 0)
        for y, before, after in ((52, 66, 30), (98, 58, 44))
    )  # fmt: skip
    return window + dots + branch + ends + rows


MEDIA = {
    "Websites": _svg(_phone()),
    "Dashboards": _svg(_gauge()),
    "Slides": _svg(_screen()),
    "Videos and animations": _svg(_video()),
    "Documents and papers": _svg(_page()),
    "Posters": _svg(_poster()),
    "One-page designs": _svg(_one_page()),
    "Diagrams of code": _svg(_code()),
    "READMEs, pull requests and chat": _svg(_pull_request()),
    "Things that AI agents read": robot_svg(Held.TABLE),
}
