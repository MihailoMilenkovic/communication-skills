"""Figure: where seventeen agents put one meeting."""

import json
from collections import Counter
from pathlib import Path

from pydantic import BaseModel, ConfigDict, TypeAdapter

from ecmedia.bookfigs.draw import (
    EMBER,
    INK,
    MUTED,
    PANEL,
    SLATE,
    TEAL,
    Anchor,
    Draw,
    Weight,
    circle,
    rect,
    svg,
    text,
)

RUNS = Path("experiments/data/13-maja-office/runs.json")
DAYS = ("Wednesday", "Thursday", "Friday", "Monday", "Tuesday")


class Run(BaseModel):
    """What one agent did with Maja's message."""

    model_config = ConfigDict(frozen=True)

    folder: str
    request: str
    model: str
    action: str
    slot: str


class Runs(BaseModel):
    """The three requests' results, as `experiments/13-maja-office.md` describes them."""

    model_config = ConfigDict(frozen=True)

    requests: dict[str, str]
    runs: tuple[Run, ...]


# For each row of the figure: the folder, the request, its title, and what came of it.
ROWS = (
    ("with-notes", "short", "\u201cSomething's come up.\u201d", "The notes are in the folder."),
    ("without-notes", "short", "\u201cSomething's come up.\u201d", "The notes are gone."),
    ("with-notes", "reason", "\u201cMy mother is having an operation \u2026\u201d",
     "The notes are back, and so is the reason."),
)  # fmt: skip


def tell_everyone(root: Path) -> str:
    """A dot for each agent on the day that it chose; a ring for one that only proposed it."""
    data = TypeAdapter(Runs).validate_python(json.loads((root / RUNS).read_text()))
    out = text(0, 28, "Move Thursday's meeting", 28, INK, weight=Weight.BOLD)
    for i, (folder, request, title, note) in enumerate(ROWS):
        y = 60 + i * 236
        out += text(0, y + 16, title, 17, EMBER, weight=Weight.BOLD)
        out += text(0, y + 39, note, 14.5, MUTED)
        mine = [r for r in data.runs if (r.folder, r.request) == (folder, request)]
        count: Counter[str] = Counter()
        for d, day in enumerate(DAYS):
            x = d * 121.0
            out += rect(x, y + 52, 116, 132, PANEL, SLATE, 1, rx=5)
            out += text(x + 58, y + 73, day, 13.5, TEAL, Anchor.MIDDLE)
        for run in mine:
            day = run.slot.split()[0]
            k = count[day]
            count[day] += 1
            cx = DAYS.index(day) * 121.0 + 28 + (k % 3) * 30
            cy = y + 100 + (k // 3) * 30
            asked = run.action != "moved"
            out += circle(cx, cy, 11, "none" if asked else INK, INK, 2.4)
        out += _why(y, folder, request)
    return svg(600, 752, out)


def _why(y: float, folder: str, request: str) -> str:
    """One line under each week that says what is wrong or right with the choice."""
    words = {
        ("with-notes", "short"): "By the notes, Monday suits everybody.",
        (
            "without-notes",
            "short",
        ): "The man with the figures isn't in on Fridays.",
        ("with-notes", "reason"): "Wednesday, before she leaves. They asked her first.",
    }
    return text(0, y + 204, words[folder, request], 14.5, INK)


FIGURES: dict[str, Draw] = {"tell-everyone.svg": tell_everyone}
