"""The robot beside each skill to download, drawn like the people and the things of the cards.

It is round, has one colour, two dots for eyes, and holds what the skill is for: a bar chart on the
site about designs, and a letter on the site about writing. `opening_svg` also shows what it got: a
chart in too many colours, or a page without a gap. `ecmedia.card_kit` has the rules of the
style.
"""

from collections.abc import Iterable
from enum import StrEnum

from ecmedia.card_kit import (
    AMBER,
    BERRY,
    BLUE,
    CHALK,
    FLAME,
    INK,
    INNER,
    LAGOON,
    LEAF,
    MOUTHS,
    Mood,
    ellipse,
    path,
    placed,
    rect,
)

GREY, YELLOW = "#c3cbd4", "#ffdc5e"
# The board that it holds: its left edge, its top, its width and its height.
X, Y, WIDE, HIGH = 196, 96, 156, 172


class Held(StrEnum):
    CHART = "chart"
    LETTER = "letter"
    TABLE = "table"


def _arm(d: str, x: float, y: float) -> str:
    """An arm along `d`, with a round hand at (x, y)."""
    line = path(d, width=24) + path(d, width=18, stroke=LAGOON.front)
    return line + ellipse(x, y, 14, 14, LAGOON.top)


def _made(marks: Iterable[str]) -> str:
    """What the robot has drawn or written. The style sheet can let it appear, mark by mark."""
    return f'<g class="made">{"".join(marks)}</g>'


def _board(held: Held) -> str:
    paper = rect(X + 5, Y + 5, WIDE, HIGH, CHALK.side, 10) + rect(X, Y, WIDE, HIGH, CHALK.top, 10)
    if held is Held.CHART:
        bars = ((112, FLAME.front), (70, GREY), (52, GREY), (28, GREY))
        drawn = _made(
            rect(X + 26, Y + 28 + 32 * i, long, 20, fill, 0, 0)
            for i, (long, fill) in enumerate(bars)
        )
        return paper + drawn + path(f"M{X + 25},{Y + 18} V{Y + 154}")
    if held is Held.TABLE:
        rules = "".join(path(f"M{X + 20},{Y + 56 + 34 * i} H{X + 136}", width=2) for i in range(3))
        cells = _made(
            rect(X + 22 + 42 * (i % 3), Y + 28 + 34 * (i // 3), 30, 13, fill, 3, 0)
            for i, fill in enumerate([LAGOON.side] * 3 + [GREY] * 5 + [FLAME.front] + [GREY] * 3)
        )
        return paper + rules + cells
    lines = ((60, GREY), (108, GREY), (108, YELLOW), (84, YELLOW), (96, GREY))
    return paper + _made(
        rect(X + 26, Y + 24 + 27 * i, long, 13, fill, 3, 0) for i, (long, fill) in enumerate(lines)
    )


def _messy(held: Held) -> str:
    """The sheet that the robot starts from: hard to read, in the way that the skill is about."""
    sheet = rect(5, 5, 132, 160, CHALK.side, 8) + rect(0, 0, 132, 160, CHALK.top, 8)
    if held is Held.LETTER:
        longs = (108, 112, 104, 110, 106, 112, 108, 102, 111, 107, 84)
        return sheet + "".join(
            rect(11, 13 + 12.6 * i, long, 7, GREY, 2, 0) for i, long in enumerate(longs)
        )
    grid = "".join(path(f"M10,{y} H122", width=1.5, stroke="#aab4c0") for y in range(20, 150, 13))
    bars = ((54, LEAF), (86, BERRY), (40, AMBER), (72, BLUE), (60, FLAME))
    # Each bar has a side and a top, as in the charts that people like to call 3D.
    return (
        sheet
        + grid
        + "".join(
            rect(14 + 22 * i, 146 - high, 13, high, shade.front, 0, INNER)
            + path(f"M{27 + 22 * i},{146 - high} l5,-5 v{high} l-5,5 Z", shade.side, INNER)
            + path(f"M{14 + 22 * i},{146 - high} l5,-5 h13 l-5,5 Z", shade.top, INNER)
            for i, (high, shade) in enumerate(bars)
        )
    )


def opening_svg(held: Held) -> str:
    """The messy sheet, an arrow, and the robot with what it made of it."""
    arrow = path("M-34,170 H4 M-10,156 L4,170 L-10,184", width=6, stroke=FLAME.front)
    return (
        '<svg class="opening" viewBox="-196 4 560 276" aria-hidden="true">'
        f"{placed(_messy(held), -186, 96, -5)}{arrow}{_robot(held)}</svg>"
    )


def robot_svg(held: Held) -> str:
    return f'<svg class="robot" viewBox="8 4 354 276" aria-hidden="true">{_robot(held)}</svg>'


def head_svg() -> str:
    """Head and shoulders, beside what it says."""
    return f'<svg viewBox="20 4 172 196" aria-hidden="true">{_bust()}</svg>'


def _bust() -> str:
    """The antenna, the head with its face, and the body."""
    body = "M58,290 V206 C58,176 78,162 106,162 C134,162 154,176 154,206 V290 Z"
    shade = "M138,290 V206 C138,190 132,176 122,166 C144,170 154,186 154,206 V290 Z"
    eyes = ellipse(-17, -4, 5, 5, INK, 0) + ellipse(17, -4, 5, 5, INK, 0)
    parts = (
        path("M106,52 V28", width=5),
        ellipse(106, 20, 10, 10, LAGOON.top),
        rect(30, 82, 16, 34, LAGOON.side, 7),
        rect(166, 82, 16, 34, LAGOON.side, 7),
        rect(40, 48, 132, 102, LAGOON.front, 40),
        rect(56, 68, 100, 62, CHALK.top, 30),
        placed(eyes + placed(path(MOUTHS[Mood.HAPPY], width=3.4), 0, 2), 113, 97),
        path(body, LAGOON.front),
        path(shade, LAGOON.side, 0),
        path(body),
    )
    return "".join(parts)


def _robot(held: Held) -> str:
    """The robot, with what it holds between its hands."""
    arms = (
        _arm("M74,206 C62,240 120,258 198,238", 200, 237),
        _arm("M140,196 C158,190 172,176 194,166", 197, 165),
    )
    return _bust() + _board(held) + "".join(arms)
