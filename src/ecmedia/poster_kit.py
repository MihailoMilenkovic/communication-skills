"""The page, the colors and the text helpers that the two posters share.

The posters hang as a pair, so they use one page and one palette. In the
communication poster, `KNOWN` marks what a reader can work out, and `UNKNOWN`
what they cannot. `text` refuses a line that is too long for the room it is given, so a
new wording cannot run over a margin or out of a panel. For example, a bold line
of 60 characters at size 33 needs about 1190 units, and the page has 864.
"""

import html
from enum import StrEnum

WIDTH, HEIGHT, MARGIN = 1000, 1414, 68.0
ROOM = WIDTH - 2 * MARGIN
# Printed pages travel: the date tells a reader which version they hold.
DATE = "2026-12-25"

GROUND, PANEL, SLOT, INK, MUTED = "#0b1a2c", "#10263d", "#1b3650", "#fbf6ea", "#a9bccb"
TILE, SOFT, KNOWN, UNKNOWN = "#17757a", "#d5efeb", "#6fd6cf", "#ff6b35"


class Weight(StrEnum):
    REGULAR = "400"
    BOLD = "700"


class Anchor(StrEnum):
    START = "start"
    MIDDLE = "middle"
    END = "end"


class Face(StrEnum):
    SANS = "Noto Sans, sans-serif"
    SERIF = "Nimbus Roman, serif"
    MONO = "Noto Sans Mono, monospace"


# The width of a character of Noto Sans as a share of the font size, in three classes. The
# sum is within about 5% of a rendered line: the 23 characters of "Everything in its place"
# come to 11.1, so 733 units at size 66 in bold, where the renderer draws 725.
NARROW, WIDE = frozenset(" .,:'!?ijlftrI"), frozenset("mwMW")
NARROW_ADVANCE, USUAL_ADVANCE, WIDE_ADVANCE = 0.32, 0.6, 0.93
LIGHTER = {Weight.REGULAR: 0.94, Weight.BOLD: 1.0}
# Every character of Noto Sans Mono has this width.
MONO_ADVANCE = 0.6


def width_of(words: str, size: float, weight: Weight) -> float:
    """About how wide a line of Noto Sans is when it is drawn."""
    shares = (
        NARROW_ADVANCE if c in NARROW else WIDE_ADVANCE if c in WIDE else USUAL_ADVANCE
        for c in words
    )
    return sum(shares) * size * LIGHTER[weight]


def text(
    x: float,
    y: float,
    words: str,
    size: float,
    fill: str = INK,
    weight: Weight = Weight.REGULAR,
    anchor: Anchor = Anchor.START,
    face: Face = Face.SANS,
    room: float = ROOM,
) -> str:
    """One line of text; `room` is the width that it must fit in."""
    width = width_of(words, size, weight)
    if width > room:
        raise ValueError(f"{words!r} needs about {width:.0f} of {room:.0f} units at size {size:g}")
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}" font-weight="{weight}" '
        f'text-anchor="{anchor}" font-family="{face}">{html.escape(words, quote=False)}</text>'
    )


def bold(
    x: float,
    y: float,
    words: str,
    size: float,
    fill: str = INK,
    anchor: Anchor = Anchor.START,
    face: Face = Face.SANS,
) -> str:
    return text(x, y, words, size, fill, Weight.BOLD, anchor, face)


def rect(x: float, y: float, width: float, height: float, fill: str, radius: float = 0) -> str:
    return (
        f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" '
        f'rx="{radius:g}" fill="{fill}"/>'
    )


def page(*parts: str) -> str:
    """The parts on the ground color, with the date at the foot."""
    date = text(WIDTH - MARGIN, HEIGHT - 28, f"version {DATE}", 13, MUTED, anchor=Anchor.END)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" '
        f'height="{HEIGHT}">{rect(0, 0, WIDTH, HEIGHT, GROUND)}{"".join(parts)}{date}</svg>\n'
    )
