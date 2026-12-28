"""Figures: tapped songs, and one message that two copies of a model read differently."""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    AMBER_LIGHT,
    FAINT,
    INK,
    ORANGE,
    PANEL,
    SLATE,
    TEAL,
    Anchor,
    Draw,
    Weight,
    arrow,
    lines,
    rect,
    svg,
    text,
)

SONGS = 120
EXPECTED = 60
NAMED = 3


def _grid(x: float, y: float, lit: int, colour: str) -> str:
    return "".join(
        rect(x + (i % 15) * 18, y + (i // 15) * 18, 14, 14, colour if i < lit else FAINT, rx=2)
        for i in range(SONGS)
    )


def tapping(root: Path) -> str:
    """A hundred and twenty songs twice: half of them expected, and three named."""
    out = text(4, 18, "What the tappers expected", 15, INK, weight=Weight.BOLD)
    out += _grid(4, 34, EXPECTED, TEAL)
    out += text(4, 200, "half of them", 14, TEAL, weight=Weight.BOLD)
    out += text(326, 18, "What the listeners named", 15, INK, weight=Weight.BOLD)
    out += _grid(326, 34, NAMED, "#dc2626")
    out += text(326, 200, "three", 14, "#dc2626", weight=Weight.BOLD)
    return svg(600, 208, out)


# The packed message, as the experiment sent it (SmolLM2-360M, 26 December 2026).
CODE = "00011101100111101010110010000011010011100001100001001101"


def _strip(y: float) -> str:
    """The 56 noughts and ones, a filled square for each one."""
    return "".join(
        rect((i % 28) * 21.5, y + (i // 28) * 21.5, 18, 18, ORANGE if bit == "1" else PANEL,
             SLATE, 1, rx=2)
        for i, bit in enumerate(CODE)
    )  # fmt: skip


def _case(top: float, heading: str, stage: str, colour: str, read: list[str]) -> str:
    out = text(0, top, heading, 20, INK, weight=Weight.BOLD)
    out += text(0, top + 34, "What her copy had been told", 13, TEAL)
    out += rect(0, top + 44, 600, 66, PANEL, SLATE, 1.2, rx=6)
    out += text(16, top + 70, "He is playing in the", 15.5, INK)
    out += text(158, top + 70, stage, 15.5, colour, weight=Weight.BOLD)
    out += text(16, top + 94, "of a chess tournament. She is waiting at home for news.", 15.5, INK)
    out += text(0, top + 140, "What was sent", 13, TEAL) + _strip(top + 150)
    out += arrow(290, top + 202, 290, top + 226, SLATE, 3)
    out += text(0, top + 222, "What she read", 13, TEAL)
    out += rect(0, top + 234, 600, 56, AMBER_LIGHT, rx=6)
    return out + lines(300, top + 268, read, 18, INK, Anchor.MIDDLE, Weight.BOLD)


def one_word(root: Path) -> str:
    """The same bits, unpacked with the same story and with one word of it changed."""
    queen = ["I lost my queen, but I think I can still win."]
    york = ["I\u2019m leaving for New York City tomorrow."]
    out = _case(28, "The same story on both sides", "final", INK, queen)
    out += _case(404, "One word different, on her side", "semifinal", ORANGE, york)
    return svg(600, 706, out)


FIGURES: dict[str, Draw] = {
    "tapping.svg": tapping,
    "one-word.svg": one_word,
}
