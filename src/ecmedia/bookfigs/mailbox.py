"""Figure: the filter of Apollo 13, step by step, with what was said back."""

from pathlib import Path

from ecmedia.bookfigs.canister import stage
from ecmedia.bookfigs.draw import (
    EMBER,
    INK,
    MUTED,
    PANEL,
    TEAL,
    Anchor,
    Draw,
    Weight,
    line,
    lines,
    svg,
    text,
)
from ecmedia.bookfigs.view import View

STEPS: list[tuple[str, str, list[str]]] = [
    ("90:26", "Which end is which", ["\u201cThat end we call the top.\u201d",
                                        "\u201cRight.\u201d"]),
    ("90:27", "Two belts of tape", ["\u201cSticky side out.\u201d",
                                    "\u201cWe've got to make the belt real taut here.\u201d"]),
    ("90:37", "An arch of cardboard", ["\u201cYou see, Jack, what we're going to do \u2026\u201d",
                                       "\u201cOkay. I got the idea.\u201d"]),
    ("90:47", "The bag over it", ["\u201cDepends on what you mean by sides.\u201d",
                                  "\u201cRight. The open ends of the arch.\u201d"]),
    ("91:01", "The hose into a corner", ["\u201cThe opening should be down.\u201d",
                                         "\u201c\u2026 but I think it'll still work.\u201d"]),
]  # fmt: skip


def mailbox_steps(root: Path) -> str:
    """The five stages, each with Houston's words and then the ship's."""
    out = text(0, 26, "Told over the radio", 26, INK, weight=Weight.BOLD)
    out += text(230, 56, "Houston", 15, TEAL, weight=Weight.BOLD)
    out += text(306, 56, "Apollo 13", 15, EMBER, weight=Weight.BOLD)
    for i, (time, name, (down, up)) in enumerate(STEPS):
        y = 50 + i * 155
        # What comes on top of the box needs room over it.
        low = y + (84 if i < 3 else 100)
        out += stage(View(scale=3.8, cx=86, cy=low, outer=1.1, inner=0.6), i)
        out += line(0, y + 158, 600, y + 158, PANEL, 1.6) if i < 4 else ""
        out += text(230, y + 62, f"{i + 1}. {name}", 18, INK, weight=Weight.BOLD)
        out += text(598, y + 62, time, 14, MUTED, Anchor.END)
        out += lines(230, y + 92, [down], 15.5, TEAL) + lines(230, y + 118, [up], 15.5, EMBER)
    return svg(600, 846, out)


FIGURES: dict[str, Draw] = {"mailbox-steps.svg": mailbox_steps}
