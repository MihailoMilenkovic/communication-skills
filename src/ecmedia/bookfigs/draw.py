"""Small SVG helpers that every book figure is drawn with, so the figures share one look.

A figure is 600 units wide, and the book prints it across the text width
(about 112 mm), so one unit is about 0.19 mm and a 14-unit label prints at
about 7.5 pt. Each helper returns an SVG fragment as a string; `svg` wraps
the fragments into a document. Example: `svg(600, 120, box(20, 20, 160, 50,
"source"))` is a figure with one teal box labelled "source".
"""

import html
import math
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path

WIDTH = 600

INK = "#0f172a"
BODY = "#334155"
MUTED = "#64748b"
FAINT = "#e2e8f0"
PAPER = "#f8fafc"
TEAL = "#0f766e"
TEAL_LIGHT = "#ccf0e8"
RED = "#dc2626"
RED_LIGHT = "#fde2e2"
AMBER = "#b45309"
AMBER_LIGHT = "#fdecc8"
WHITE = "#ffffff"

# The colours of the openers and the full-page pictures. Every page is white, because a light tint
# prints as a grey film, so the picture itself has to hold the page.
PANEL = "#f1f5f8"
SLATE = "#5b7690"
ORANGE = "#ff6b35"
# The orange of words: the brighter one is hard to read on white.
EMBER = "#c2410c"
LAGOON = "#1a7476"


def blend(a: str, b: str, t: float) -> str:
    """The colour a fraction `t` of the way from hex colour `a` to `b`."""
    ca = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb, strict=True))


class Anchor(StrEnum):
    START = "start"
    MIDDLE = "middle"
    END = "end"


class Weight(StrEnum):
    NORMAL = "400"
    BOLD = "700"


def svg(width: float, height: float, *parts: str) -> str:
    """Wrap `parts` into one SVG document, `width` x `height` units."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" '
        f'width="{width:g}" height="{height:g}" font-family="Noto Sans, sans-serif">'
        + "".join(parts)
        + "</svg>\n"
    )


def text(
    x: float,
    y: float,
    content: str,
    size: float = 14,
    fill: str = BODY,
    anchor: Anchor = Anchor.START,
    weight: Weight = Weight.NORMAL,
    italic: bool = False,
) -> str:
    style = ' font-style="italic"' if italic else ""
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}" '
        f'text-anchor="{anchor}" font-weight="{weight}"{style}>{html.escape(content)}</text>'
    )


def lines(
    x: float,
    y: float,
    rows: list[str],
    size: float = 14,
    fill: str = BODY,
    anchor: Anchor = Anchor.START,
    weight: Weight = Weight.NORMAL,
    gap: float = 1.3,
) -> str:
    """Several lines of text, the first baseline at `y`, each `gap` x `size` below the last."""
    return "".join(
        text(x, y + i * size * gap, row, size, fill, anchor, weight) for i, row in enumerate(rows)
    )


def rect(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str = FAINT,
    stroke: str = "none",
    width: float = 2,
    rx: float = 6,
    dash: str = "",
    opacity: float = 1.0,
) -> str:
    dashes = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{width:g}" opacity="{opacity:g}"{dashes}/>'
    )


def line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stroke: str = INK,
    width: float = 2,
    dash: str = "",
    opacity: float = 1.0,
) -> str:
    dashes = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" '
        f'stroke-width="{width:g}" stroke-linecap="round" opacity="{opacity:g}"{dashes}/>'
    )


def circle(
    cx: float,
    cy: float,
    r: float,
    fill: str = TEAL,
    stroke: str = "none",
    width: float = 2,
    opacity: float = 1.0,
) -> str:
    return (
        f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{width:g}" opacity="{opacity:g}"/>'
    )


def path(
    d: str,
    fill: str = "none",
    stroke: str = INK,
    width: float = 2,
    dash: str = "",
    opacity: float = 1.0,
) -> str:
    dashes = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width:g}" '
        f'stroke-linejoin="round" stroke-linecap="round" opacity="{opacity:g}"{dashes}/>'
    )


def head(x: float, y: float, angle: float, color: str = INK, size: float = 10) -> str:
    """An arrowhead with its tip at (x, y), pointing along `angle` (radians)."""
    left = (x - size * math.cos(angle - 0.45), y - size * math.sin(angle - 0.45))
    right = (x - size * math.cos(angle + 0.45), y - size * math.sin(angle + 0.45))
    return (
        f'<path d="M{x:.1f},{y:.1f} L{left[0]:.1f},{left[1]:.1f} '
        f'L{right[0]:.1f},{right[1]:.1f} Z" fill="{color}"/>'
    )


def arrow(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stroke: str = INK,
    width: float = 2,
    dash: str = "",
) -> str:
    """A straight arrow from (x1, y1) to its tip at (x2, y2)."""
    angle = math.atan2(y2 - y1, x2 - x1)
    # Stop the shaft short of the tip, so its round cap does not poke through the head.
    sx, sy = x2 - 6 * math.cos(angle), y2 - 6 * math.sin(angle)
    return line(x1, y1, sx, sy, stroke, width, dash) + head(x2, y2, angle, stroke)


def box(
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    fill: str = TEAL,
    ink: str = WHITE,
    size: float = 14,
    stroke: str = "none",
    dash: str = "",
) -> str:
    """A rounded box with a label centred in it; `label` may hold `\\n` for more lines."""
    rows = label.split("\n")
    first = y + h / 2 - (len(rows) - 1) * size * 0.65 + size * 0.35
    return rect(x, y, w, h, fill, stroke, dash=dash) + lines(
        x + w / 2, first, rows, size, ink, Anchor.MIDDLE, gap=1.3
    )


def brick(x: float, y: float, studs: int, color: str = TEAL, opacity: float = 1.0) -> str:
    """A toy brick seen from the side: `studs` studs on top, 24 units per stud."""
    w = 24 * studs
    body = rect(x, y, w, 22, color, rx=2, opacity=opacity)
    tops = "".join(
        rect(x + 5 + 24 * i, y - 6, 14, 7, color, rx=1, opacity=opacity) for i in range(studs)
    )
    return body + tops


def caption_note(x: float, y: float, content: str) -> str:
    """A small muted note inside a figure, such as "schematic, not data"."""
    return text(x, y, content, 11, MUTED, italic=True)


def cross(x: float, y: float, r: float = 8, color: str = RED, width: float = 3) -> str:
    return line(x - r, y - r, x + r, y + r, color, width) + line(
        x - r, y + r, x + r, y - r, color, width
    )


def tick(x: float, y: float, r: float = 8, color: str = TEAL, width: float = 3) -> str:
    return path(
        f"M{x - r},{y} L{x - r / 3},{y + r * 0.7} L{x + r},{y - r * 0.8}", "none", color, width
    )


# One figure: a function of the repository root (for data files) that returns its SVG.
Draw = Callable[[Path], str]
