"""Figure: Avianca 52, inside the cockpit and on the radio."""

import textwrap
from pathlib import Path

from ecmedia.bookfigs.draw import (
    EMBER,
    INK,
    MUTED,
    ORANGE,
    PANEL,
    SLATE,
    TEAL,
    Draw,
    Weight,
    line,
    lines,
    rect,
    svg,
    text,
)

# Each moment: the time, what was said in the cockpit, and what went out on the radio.
# From appendix B of the report of the National Transportation Safety Board.
MOMENTS: list[tuple[str, str, str]] = [
    ("9:24:06", "Tell them we are in emergency.",
     "\u2026 and, ah, we'll try once again. We're running out of fuel."),
    ("9:24:22", "Advise him we are emergency. Did you tell him? "
     "\u2014 Yes, sir. I already advised him.",
     ""),
    ("9:25:08", "Advise him we don't have fuel.",
     "Climb and maintain three thousand and, ah, we're running out of fuel, sir."),
    ("9:25:28", "Did you already advise that we don't have fuel? "
     "\u2014 Yes, sir. I already advise him.",
     ""),
    ("9:26:43", "",
     "Is that fine with you and your fuel? \u2014 I guess so. Thank you very much."),
    ("9:29:11", "", "Ah, can you give us a final now?"),
]  # fmt: skip


def two_channels(root: Path) -> str:
    """The captain's words and the radio's, side by side, with the word that never crossed."""
    out = text(0, 28, "What crossed over", 28, INK, weight=Weight.BOLD)
    out += text(78, 66, "In the cockpit, in Spanish", 15, TEAL, weight=Weight.BOLD)
    out += text(346, 66, "On the radio, in English", 15, TEAL, weight=Weight.BOLD)
    y = 82.0
    for time, inside, outside in MOMENTS:
        rows = [textwrap.wrap(words, 28) for words in (inside, outside)]
        height = max(len(r) for r in rows) * 21 + 20
        out += text(0, y + 25, time, 13.5, MUTED)
        for x, own in zip((78, 346), rows, strict=True):
            if own:
                loud = "emergency" in " ".join(own)
                out += rect(x, y, 254, len(own) * 21 + 16, PANEL, ORANGE if loud else SLATE,
                            2.4 if loud else 1.2, rx=6)  # fmt: skip
                out += lines(x + 12, y + 24, own, 15, INK, gap=1.4)
            elif x == 346:
                out += line(x + 6, y + 20, x + 40, y + 20, SLATE, 2, "2 6")
        y += height + 8
    out += text(
        0,
        y + 22,
        "The captain asked for \u201cemergency\u201d twice. It never went out.",
        15,
        EMBER,
    )
    return svg(600, y + 34, out)


FIGURES: dict[str, Draw] = {"two-channels.svg": two_channels}
