"""Figure: the signals of the ships over B-59, and the same charges heard from inside."""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    INK,
    MUTED,
    ORANGE,
    PANEL,
    SLATE,
    TEAL,
    Draw,
    Weight,
    circle,
    line,
    lines,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.foxtrot import boat
from ecmedia.bookfigs.view import View

GROUP = 5
# Who dropped them, and when each signal began, on our own scale of 0 to 1 for the afternoon.
SENDERS: list[tuple[str, tuple[float, ...]]] = [
    ("aeroplanes", (0.02, 0.17, 0.31, 0.52)),
    ("helicopters", (0.25, 0.39, 0.47, 0.6)),
    ("destroyer", (0.55, 0.68, 0.77, 0.87)),
    ("destroyer", (0.63, 0.73, 0.83, 0.92)),
    ("destroyer", (0.66, 0.77, 0.865, 0.96)),
]
LEFT, SPAN = 118.0, 448.0


def _charges() -> list[tuple[int, float]]:
    """Every charge: the row of its sender, and its place across the figure."""
    return [
        (row, LEFT + (start + i * 0.0105) * SPAN)
        for row, (_, starts) in enumerate(SENDERS)
        for start in starts
        for i in range(GROUP)
    ]


def above_below(root: Path) -> str:
    """Neat groups of five above the water, and one long noise below it."""
    out = text(0, 28, "On the ships: a signal, repeated", 25, INK, weight=Weight.BOLD)
    for row, (name, starts) in enumerate(SENDERS):
        y = 74 + row * 46
        out += text(0, y + 5, name, 14, TEAL)
        for start in starts:
            x = LEFT + start * SPAN
            out += rect(x - 6, y - 12, GROUP * 0.0105 * SPAN + 7, 24, PANEL, SLATE, 1, rx=5)
    out += "".join(circle(x, 74 + row * 46, 2.3, INK) for row, x in _charges())
    out += lines(0, 318, ["Four or five in a row mean: come up. Each crew knows that it",
                          "has asked politely, and that there was no answer."], 15,
                 MUTED)  # fmt: skip
    wave = "M0,384 " + " ".join(f"q15,{-9 if i % 2 else 9} 30,0" for i in range(20))
    out += path(wave, "none", TEAL, 3)
    out += text(0, 430, "In the submarine: the same charges", 25, INK, weight=Weight.BOLD)
    for row, x in _charges():
        reach = 12 + 48 * (x - LEFT) / SPAN + (row * 11) % 17
        out += line(x, 520 - reach, x, 520 + reach, ORANGE, 1.7)
    out += View(scale=4.35, cx=136, cy=808, outer=1.1, inner=0.6).draw(boat())
    out += text(392, 770, "B-59", 20, INK, weight=Weight.BOLD)
    return svg(600, 838, out)


FIGURES: dict[str, Draw] = {"above-below.svg": above_below}
