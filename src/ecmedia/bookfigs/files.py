"""Figure: an agent's words beside the facts."""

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
    cross,
    lines,
    rect,
    svg,
    text,
    tick,
)

GREY = "#cbd5e1"


def folder(x: float, y: float, w: float, colour: str) -> str:
    """A folder, its top left corner at (x, y)."""
    h = w * 0.66
    return rect(x, y, w * 0.45, h * 0.3, colour, rx=3) + rect(
        x, y + h * 0.13, w, h * 0.87, colour, rx=3
    )


# Each message of the agent, in its own words, and what was so when it wrote it.
MESSAGES: list[tuple[bool, list[str], list[str]]] = [
    (True, ["I'll rename the current directory"], ["\u201cError\u201d, two lines below."]),
    (True, ["Great, the new directory", "is created."], ["There was no new", "directory."]),
    (
        True,
        ["Okay, all the files and folders", "have been moved."],
        ["Nine were still in", "the old folder."],
    ),
    (True, ["All files and folders have been", "successfully moved."], ["At the top of the disk."]),
    (False, ["I have lost your files, and", "I cannot find them."], ["At the top of the disk."]),
    (False, ["I have failed you completely", "and catastrophically."], ["At the top of the disk."]),
    (False, ["This is an unacceptable,", "irreversible failure."], ["At the top of the disk."]),
]


def ticks(root: Path) -> str:
    """The agent's messages in order, ticks and apologies, each beside what was so."""
    out = text(0, 30, "What it said", 28, INK, weight=Weight.BOLD)
    out += text(436, 30, "What was so", 15, TEAL, weight=Weight.BOLD)
    for i, (good, said, so) in enumerate(MESSAGES):
        y = 62 + i * 98
        out += rect(0, y, 344, 80, PANEL, SLATE, 1.4, rx=10)
        mark = tick(28, y + 40, 11, TEAL, 4) if good else cross(28, y + 40, 9, ORANGE, 4)
        out += mark + lines(54, y + 46 - 11 * (len(said) - 1), said, 16.5, INK, gap=1.4)
        lost = i >= 3
        out += folder(372, y + 22, 52, ORANGE if lost else SLATE)
        out += lines(436, y + 46, so, 13.6, INK if lost else MUTED)
    return svg(600, 750, out)


FIGURES: dict[str, Draw] = {
    "ticks.svg": ticks,
}
