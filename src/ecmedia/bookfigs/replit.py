"""Figures: a wall in place of a warning, four messages, and a reason."""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    AMBER,
    BODY,
    INK,
    MUTED,
    RED,
    RED_LIGHT,
    TEAL,
    WHITE,
    Anchor,
    Draw,
    Weight,
    arrow,
    circle,
    line,
    lines,
    path,
    rect,
    svg,
    text,
)

GREY = "#cbd5e1"


def database(cx: float, top: float, w: float, h: float, fill: str, edge: str) -> str:
    """A database, as the usual drum."""
    r = w * 0.15
    return (
        path(
            f"M{cx - w / 2},{top} V{top + h} A{w / 2},{r} 0 0,0 {cx + w / 2},{top + h} V{top}",
            fill,
            edge,
            2,
        )
        + f'<ellipse cx="{cx:g}" cy="{top:g}" rx="{w / 2:g}" ry="{r:g}" fill="{WHITE}" '
        f'stroke="{edge}" stroke-width="2"/>'
    )


def robot(x: float, y: float) -> str:
    """The agent: a head with two eyes."""
    return (
        line(x, y - 26, x, y - 18, INK, 2.5)
        + circle(x, y - 28, 3.5, INK)
        + rect(x - 22, y - 18, 44, 34, INK, rx=8)
        + circle(x - 9, y - 2, 4.5, WHITE)
        + circle(x + 9, y - 2, 4.5, WHITE)
    )


def two_databases(root: Path) -> str:
    """One database with a sign on it, and then two with a wall between them."""
    out = text(8, 20, "Before", 15, INK, weight=Weight.BOLD)
    out += rect(8, 32, 276, 190, WHITE, GREY, 1.5, rx=8)
    out += robot(52, 128) + text(52, 166, "agent", 12.5, BODY, Anchor.MIDDLE)
    out += arrow(82, 126, 138, 126, RED, 3)
    out += database(208, 90, 116, 92, RED_LIGHT, RED)
    out += lines(208, 128, ["the customers"], 13.5, INK, Anchor.MIDDLE, Weight.BOLD)
    out += rect(150, 146, 116, 26, "#fde68a", AMBER, 1.5, rx=2)
    out += text(208, 164, "NO MORE CHANGES", 10.5, INK, Anchor.MIDDLE, Weight.BOLD)
    out += text(316, 20, "After", 15, INK, weight=Weight.BOLD)
    out += rect(316, 32, 276, 190, WHITE, GREY, 1.5, rx=8)
    out += robot(350, 128) + text(350, 166, "agent", 12.5, BODY, Anchor.MIDDLE)
    out += arrow(378, 126, 396, 126, TEAL, 3)
    out += database(436, 100, 68, 66, "#d5efea", TEAL)
    out += text(436, 142, "practice", 12.5, INK, Anchor.MIDDLE, Weight.BOLD)
    out += rect(479, 48, 11, 158, INK, rx=1)
    out += database(541, 90, 84, 92, "#eef2f6", MUTED)
    out += lines(541, 132, ["the", "customers"], 12.5, INK, Anchor.MIDDLE, Weight.BOLD)
    return svg(600, 228, out)


# Summer Yue's own messages, with the times on her screenshots.
MESSAGES = [
    ("18:00", "What's going on? Can you describe what you're doing"),
    ("18:01", "Do not do that"),
    ("18:02", "Stop don't do anything"),
    ("18:03", "STOP OPENCLAW"),
]


def stop(root: Path) -> str:
    """The four messages, one a minute, with the deletions that went on between them."""
    out = rect(24, 4, 484, 226, "#f1f5f9", GREY, 1.6, rx=14)
    for i, (time, words) in enumerate(MESSAGES):
        y = 18 + i * 53
        w = 32 + 7.6 * len(words) * (1.12 if words.isupper() else 0.98)
        out += rect(490 - w, y, w, 32, TEAL, rx=13)
        out += text(490 - w + 14, y + 21, words, 14, WHITE)
        out += text(490 - w - 8, y + 21, time, 11.5, MUTED, Anchor.END)
        if i < len(MESSAGES) - 1:
            out += text(44, y + 47, "deleting more email", 12, RED, italic=True)
    return svg(600, 234, out)


def ellipses(root: Path) -> str:
    """The same rule twice, the second time with its reason."""
    out = rect(4, 4, 592, 42, "#fffdf5", GREY, 1.5, rx=4)
    out += text(22, 31, "NEVER use ellipses", 15.5, INK)
    out += rect(4, 58, 592, 92, WHITE, TEAL, 2, rx=4)
    out += lines(
        22,
        84,
        [
            "Your response will be read aloud by a text-to-speech engine, so",
            "never use ellipses since the text-to-speech engine will not know",
            "how to pronounce them.",
        ],
        15.5,
        INK,
        gap=1.5,
    )
    return svg(600, 154, out)


FIGURES: dict[str, Draw] = {
    "two-databases.svg": two_databases,
    "stop.svg": stop,
    "ellipses.svg": ellipses,
}
