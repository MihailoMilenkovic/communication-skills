"""Figures: the Korean letters of 1446, where they come from, and one word.

The letters are drawn from their strokes, as the king's book shows them, so
the book needs no Korean typeface. `letter` draws one: `letter("n", 0, 0,
50, 50)` is a line down and a line to the right, 50 units each.
"""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    INK,
    ORANGE,
    TEAL,
    Anchor,
    Draw,
    Weight,
    line,
    svg,
    text,
)

type Stroke = tuple[float, float, float, float]

_N: list[Stroke] = [(0, 0, 0, 1), (0, 1, 1, 1)]
_G: list[Stroke] = [(0, 0, 1, 0), (1, 0, 1, 1)]
_M: list[Stroke] = [(0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0)]
_S: list[Stroke] = [(0.5, 0.1, 0, 1), (0.5, 0.1, 1, 1)]
_TOP: Stroke = (0, 0, 1, 0)

# Each letter as strokes in a unit square, y down. A row of `ROWS` adds one stroke at each step.
LETTERS: dict[str, list[Stroke]] = {
    "n": _N,
    "d": [_TOP, *_N],
    "t": [_TOP, *_N, (0, 0.5, 1, 0.5)],
    "g": _G,
    "k": [*_G, (0, 0.5, 1, 0.5)],
    "m": _M,
    "s": _S,
    "j": [_TOP, *_S],
    "ch": [(0.3, -0.22, 0.7, -0.22), _TOP, *_S],
    "i": [(0, 0, 0, 1)],
    "o": [(0, 1, 1, 1), (0.5, 0.45, 0.5, 1)],
}
ROWS = (("n", "d", "t"), ("g", "k"), ("s", "j", "ch"))


def letter(
    name: str, x: float, y: float, w: float, h: float, colour: str = INK, width: float = 7
) -> str:
    """The letter `name` in a box `w` x `h` with its top left corner at (x, y)."""
    return "".join(
        line(x + a * w, y + b * h, x + c * w, y + d * h, colour, width)
        for a, b, c, d in LETTERS[name]
    )


def strokes(root: Path) -> str:
    """Three families of letters: each step is a harder sound and one more stroke."""
    out = ""
    for r, row in enumerate(ROWS):
        for i, name in enumerate(row):
            left = 8 + r * 194 + i * 60
            out += letter(name, left, 26, 40, 40, INK, 7)
            out += text(left + 20, 98, name, 17, TEAL, Anchor.MIDDLE, Weight.BOLD)
    return svg(600, 108, out)


def read_it(root: Path) -> str:
    """The word `miso`: two blocks, two letters in each."""
    out = letter("m", 40, 150, 120, 150, INK, 24) + letter("i", 226, 110, 1, 240, TEAL, 24)
    out += letter("s", 360, 112, 200, 118, ORANGE, 24) + letter("o", 350, 226, 220, 124, TEAL, 24)
    for x, name, colour in ((100, "m", INK), (226, "i", TEAL), (420, "s", ORANGE),
                            (500, "o", TEAL)):  # fmt: skip
        out += text(x, 410, name, 40, colour, Anchor.MIDDLE, Weight.BOLD)
    out += line(26, 440, 248, 440, INK, 2) + line(348, 440, 572, 440, INK, 2)
    out += text(137, 474, "mi", 24, INK, Anchor.MIDDLE)
    out += text(460, 474, "so", 24, INK, Anchor.MIDDLE)
    return svg(600, 200, f'<g transform="translate(150 -46) scale(0.5)">{out}</g>')


FIGURES: dict[str, Draw] = {
    "strokes.svg": strokes,
    "read-it.svg": read_it,
}
