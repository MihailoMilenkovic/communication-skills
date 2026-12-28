"""Figures: colour for Snow's own map, who drank from the pump, and the days of the outbreak."""

import csv
import math
from pathlib import Path

from ecmedia.bookfigs.draw import (
    AMBER,
    INK,
    MUTED,
    RED,
    TEAL,
    WHITE,
    Anchor,
    Draw,
    Weight,
    circle,
    head,
    line,
    lines,
    path,
    rect,
    svg,
    text,
)

DATA = Path("media/book/data")


# `scans/snow-1855.png` is the middle of Snow's printed map. These are places on it, in thousandths
# of its width: the two buildings that he named, and the pump.
WORKHOUSE = "M118,242 L373,135 L445,320 L197,425 Z"
BREWERY = "M725,550 L818,505 L893,662 L803,710 Z"
PUMP = (530, 620)


def rows(root: Path, name: str) -> list[dict[str, str]]:
    with (root / DATA / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _tag(x: float, y: float, w: float, words: list[str], colour: str) -> str:
    """A white label with a coloured edge, its top left corner at (x, y)."""
    return rect(x, y, w, 16 + 29 * len(words), WHITE, colour, 3.5, rx=6) + lines(
        x + w / 2, y + 31, words, 23, INK, Anchor.MIDDLE, Weight.BOLD, 1.24
    )


def soho_marks(root: Path) -> str:
    """Our colour, to lie over the scan: the pump, and what became of the brewery and workhouse."""
    out = "".join(
        path(d, colour, colour, 5).replace("<path", '<path fill-opacity="0.22"', 1)
        for d, colour in ((WORKHOUSE, TEAL), (BREWERY, TEAL))
    )
    out += circle(*PUMP, 34, "none", "#e8590c", 9)
    out += _tag(228, 334, 190, ["535 people,", "5 deaths"], TEAL)
    out += _tag(790, 740, 168, ["70 men,", "no deaths"], TEAL)
    out += line(868, 740, 850, 676, TEAL, 4)
    out += _tag(560, 60, 250, ["The widow lived", "three miles this way"], "#e8590c")
    out += line(842, 132, 842, 70, "#e8590c", 8)
    out += head(842, 42, -math.pi / 2, "#e8590c", 40)
    return svg(1000, 1202, out)


def people(x: float, y: float, ill: int, well: int, columns: int, step: float) -> str:
    """One dot for each person, in rows of `columns`: a full one for the ill, and then a ring."""
    r = step * 0.36
    return "".join(
        circle(x + (i % columns) * step, y + (i // columns) * step, *look)
        for i, look in enumerate([(r, RED)] * ill + [(r - 0.8, WHITE, TEAL, 1.6)] * well)
    )


def attacks(root: Path) -> str:
    """The attacks of each day, with the day that the pump handle came off."""
    days = rows(root, "snow-dates.csv")
    # From 28 August to 16 September: the outbreak and its end.
    shown = [d for d in days if "1854-08-28" <= d["date"] <= "1854-09-16"]
    left, base, w, top = 40, 200, 26, 40
    out = line(left, base, left + w * len(shown), base, MUTED, 1.2)
    peak = max(int(d["attacks"]) for d in shown)
    for i, day in enumerate(shown):
        n = int(day["attacks"])
        x = left + i * w
        handle = day["date"] == "1854-09-08"
        h = n / peak * (base - top)
        out += rect(x + 3, base - h, w - 6, h, RED if handle else AMBER, rx=2)
        if n >= 20 or handle:
            out += text(x + w / 2, base - h - 6, str(n), 13.5, INK, Anchor.MIDDLE, Weight.BOLD)
        month, date = day["date"][5:7], int(day["date"][8:])
        out += text(x + w / 2, base + 17, str(date), 13.4, MUTED, Anchor.MIDDLE)
        if date == 1 or i == 0:
            out += text(x + 4, base + 35, "Sept." if month == "09" else "Aug.", 13.4, MUTED)
    hx = left + next(i for i, d in enumerate(shown) if d["date"] == "1854-09-08") * w + w / 2
    out += line(hx, 116, hx, 160, RED, 1.6)
    out += lines(hx + 8, 96, ["8 September: the", "handle comes off"], 14, RED, weight=Weight.BOLD)
    out += text(300, 20, "New cholera attacks each day", 14, INK, weight=Weight.BOLD)
    return svg(600, 245, out)


# Whitehead's own count of 1855, as (fell ill, did not): the drinkers of the pump, and the rest.
DRANK, DID_NOT = (80, 57), (20, 279)


def whitehead(root: Path) -> str:
    """One dot for each person whom Whitehead was sure about; the full ones fell ill."""
    out = ""
    groups = (("Drank from the pump", DRANK, 8, 18), ("Did not", DID_NOT, 292, 20))
    for name, (ill, well), x, columns in groups:
        out += text(x, 20, name, 16, INK, weight=Weight.BOLD)
        step = 13.6
        out += people(x + 7, 42, ill, well, columns, step)
        y = 42 + math.ceil((ill + well) / columns) * step + 14
        out += text(x, y, f"{ill} of {ill + well} fell ill.", 15, INK, weight=Weight.BOLD)
    return svg(600, 280, out)


FIGURES: dict[str, Draw] = {
    "soho-marks.svg": soho_marks,
    "attacks.svg": attacks,
    "whitehead.svg": whitehead,
}
