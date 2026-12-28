"""Figure: two physics films, and what their viewers knew afterwards."""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    FAINT,
    INK,
    MUTED,
    RED,
    TEAL,
    Anchor,
    Draw,
    Weight,
    circle,
    rect,
    svg,
    text,
)

QUESTIONS = 26
# Derek Muller's figures: the mean number right, before the films and after each of them.
SCORES = [
    ("Before", 6.0, MUTED),
    ("After the clear film", 6.3, RED),
    ("After the confusing one", 11.0, TEAL),
]


def muller_scores(root: Path) -> str:
    """The twenty-six questions of the test as circles, filled as far as the mean."""
    out = ""
    for row, (name, score, colour) in enumerate(SCORES):
        y = 30 + row * 52
        out += text(4, y - 8, name, 14, INK, weight=Weight.BOLD)
        for i in range(QUESTIONS):
            x = 12 + i * 20.2
            part = min(1.0, max(0.0, score - i))
            out += circle(x, y + 10, 8, FAINT)
            if part:
                out += rect(x - 8, y + 2, 16 * part, 16, colour, rx=8 if part == 1 else 1)
        out += text(596, y + 16, f"{score:g}", 18, colour, Anchor.END, Weight.BOLD)
    return svg(600, 156, out)


FIGURES: dict[str, Draw] = {"muller-scores.svg": muller_scores}
