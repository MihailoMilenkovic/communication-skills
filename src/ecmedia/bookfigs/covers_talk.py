"""The cover of the book on communication: one word, and what each of two people makes of it.

A page is 1000 x 1414 units, the shape of A5, and `front` adds the bleed.
"""

from pathlib import Path

from ecmedia.bookfigs.covers import AUTHORS, Titles, front
from ecmedia.bookfigs.draw import Anchor, Draw, Weight, circle, lines, path, rect, text

WIDTH, HEIGHT = 1000, 1414
PAPER = "#f3ead7"
NIGHT = "#0b1a2c"
ORANGE = "#ff5a1f"
TEAL = "#1a7476"
WHITE = "#ffffff"
SOFT = "#4a5563"
STROKE = 9

BOOK = Titles(
    lines=("Do You", "Copy?"),
    subtitle="Why people misunderstand each other, and what to do about it",
)
# The subtitle as it breaks on the cover.
SUBTITLE = ("Why people misunderstand each other,", "and what to do about it")


def device(cx: float, cy: float, s: float, ink: str = NIGHT, fill: str = ORANGE) -> str:
    """A computer mouse from above, `s` units long without its cable, centred at (cx, cy)."""
    w, h, stroke = s * 0.62, s, s * 0.05
    top, seam = cy - h / 2, cy - h * 0.1
    cable = path(
        f"M{cx:.1f},{top:.1f} C{cx:.1f},{top - s * 0.22:.1f} {cx + s * 0.3:.1f},"
        f"{top - s * 0.06:.1f} {cx + s * 0.34:.1f},{top - s * 0.3:.1f}",
        "none", ink, stroke)  # fmt: skip
    shell = rect(cx - w / 2, top, w, h, fill, ink, stroke, rx=w * 0.5)
    buttons = path(f"M{cx - w / 2:.1f},{seam:.1f} H{cx + w / 2:.1f} M{cx:.1f},{top:.1f} "
                   f"V{seam:.1f}", "none", ink, stroke)  # fmt: skip
    wheel = rect(cx - s * 0.055, top + s * 0.12, s * 0.11, s * 0.19, ink, rx=s * 0.055)
    return cable + shell + buttons + wheel


def animal(cx: float, cy: float, s: float, ink: str = NIGHT, fill: str = TEAL) -> str:
    """A mouse with a tail, `s` units long without it, looking to the left."""

    def at(x: float, y: float) -> str:
        return f"{cx + x * s:.1f},{cy + y * s:.1f}"

    stroke = s * 0.042
    tail = path(f"M{at(0.36, 0.2)} C{at(0.66, 0.26)} {at(0.7, -0.04)} {at(0.54, -0.06)} "
                f"C{at(0.42, -0.07)} {at(0.44, 0.08)} {at(0.54, 0.06)}",
                "none", ink, stroke)  # fmt: skip
    far_ear = circle(cx - s * 0.03, cy - s * 0.2, s * 0.11, fill, ink, stroke)
    body = path(
        f"M{at(-0.5, 0.17)} C{at(-0.4, -0.02)} {at(-0.26, -0.13)} {at(-0.1, -0.15)} "
        f"C{at(0.2, -0.26)} {at(0.42, -0.06)} {at(0.4, 0.25)} L{at(-0.42, 0.25)} "
        f"C{at(-0.48, 0.25)} {at(-0.53, 0.22)} {at(-0.5, 0.17)} Z",
        fill, ink, stroke)  # fmt: skip
    ear = circle(cx - s * 0.15, cy - s * 0.13, s * 0.12, fill, ink, stroke)
    inner = circle(cx - s * 0.15, cy - s * 0.13, s * 0.05, ink, opacity=0.35)
    face = circle(cx - s * 0.32, cy + s * 0.05, s * 0.028, ink)
    face += circle(cx - s * 0.505, cy + s * 0.17, s * 0.036, ink)
    whiskers = path(f"M{at(-0.4, 0.15)} L{at(-0.24, 0.12)} M{at(-0.4, 0.18)} L{at(-0.24, 0.19)}",
                    "none", ink, stroke * 0.55)  # fmt: skip
    return tail + far_ear + body + ear + inner + face + whiskers


def _thought(x: float, y: float, w: float, h: float, head_x: float) -> str:
    """A bubble for a thought, with the small ones that lead down to the head at `head_x`."""
    out = rect(x, y, w, h, WHITE, NIGHT, STROKE, rx=h * 0.42)
    foot = y + h
    out += circle(head_x + (x + w / 2 - head_x) * 0.35, foot + 36, 19, WHITE, NIGHT, STROKE)
    return out + circle(head_x, foot + 80, 10, WHITE, NIGHT, STROKE * 0.9)


def _person(cx: float, colour: str) -> str:
    """Somebody as a shape in one colour, a head and shoulders that run off the foot of the page."""
    shoulders = f"M{cx - 150},{HEIGHT + 40} V1318 a150,132 0 0 1 300,0 V{HEIGHT + 40} Z"
    return circle(cx, 1082, 80, colour) + path(shoulders, colour, "none", 0)


def cover(root: Path) -> str:
    """One says a word. Over his head is a computer mouse, and over hers an animal."""
    out = text(74, 92, AUTHORS, 36, NIGHT, weight=Weight.BOLD)
    out += "".join(
        text(70, 256 + i * 164, row, 172, NIGHT, weight=Weight.BOLD)
        for i, row in enumerate(BOOK.lines)
    )
    out += lines(76, 506, list(SUBTITLE), 36, SOFT, gap=1.4)
    left, right = 232.0, 768.0
    out += _thought(62, 610, 394, 264, left) + device(255, 764, 156)
    out += _thought(544, 610, 394, 264, right) + animal(732, 746, 262)
    out += _person(left, ORANGE) + _person(right, TEAL)
    out += rect(386, 1036, 236, 104, NIGHT, rx=34)
    out += path("M392,1070 L338,1100 L396,1110 Z", NIGHT, NIGHT, 2)
    out += text(504, 1106, "mouse", 56, WHITE, Anchor.MIDDLE, Weight.BOLD)
    return front(PAPER, out)


FIGURES: dict[str, Draw] = {"cover.svg": cover}
