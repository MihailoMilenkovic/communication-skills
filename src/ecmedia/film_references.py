"""The numbered references of the video: when a small [3] stands in the corner, and the list.

`references.yaml` holds the entries in the order in which the video cites them, and the words
at which it does. The number stays until its sentence is over, and at least `SHORTEST` seconds.
For example, an entry with `at: [[newton], [three-of]]` shows its number twice.
"""

from collections.abc import Sequence
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, TypeAdapter

from ecmedia.film_script import Timetable

REPOSITORY = "https://github.com/MihailoMilenkovic/communication-skills/tree/main/"
SHORTEST = 5.0


class More(BaseModel):
    """What else there is to open: a file with data, or the code."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    label: str
    href: str


class Reference(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str
    author: str
    year: int | None = None
    title: str
    # Without one, the source is our own, and `more` holds what there is to see.
    href: str = ""
    note: str = ""
    more: tuple[More, ...] = ()
    # The sentences, or the words in them, at which the number appears.
    at: tuple[tuple[str] | tuple[str, str], ...]


def load_references(path: Path) -> tuple[Reference, ...]:
    found = yaml.safe_load(path.read_text(encoding="utf-8"))
    return TypeAdapter(tuple[Reference, ...]).validate_python(found)


def shown_at(references: Sequence[Reference], table: Timetable) -> list[tuple[float, float, int]]:
    """When each number appears and goes, in seconds of the film."""
    shown = []
    for number, reference in enumerate(references, 1):
        for cue in reference.at:
            start = table.at(*cue)
            shown.append((start, max(start + SHORTEST, table.spoken[cue[0]].end), number))
    firsts = [min(start for start, _, n in shown if n == number + 1)
              for number in range(len(references))]  # fmt: skip
    if firsts != sorted(firsts):
        raise ValueError("the references are not in the order in which the video cites them")
    return sorted(shown)


def mark_at(shown: Sequence[tuple[float, float, int]], moment: float) -> str:
    """The numbers that stand in the corner at a moment, such as "[4, 5]", or nothing."""
    numbers = sorted({number for start, stop, number in shown if start <= moment < stop})
    return f"[{', '.join(map(str, numbers))}]" if numbers else ""


def _clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{int(seconds % 60):02}"


def _link(href: str) -> str:
    return href if href.startswith("https://") else REPOSITORY + href


def description(references: Sequence[Reference], table: Timetable) -> str:
    """The list for the text under the video, with the times at which each number appears."""
    lines = ["References", ""]
    for number, item in enumerate(references, 1):
        year = f" ({item.year})" if item.year else ""
        times = ", ".join(_clock(table.at(*cue)) for cue in item.at)
        lines.append(f"[{number}] {item.author}{year}. {item.title}. At {times}.")
        if item.href:
            lines.append(f"    {item.href}")
        if item.note:
            lines.append(f"    {item.note}")
        lines += [f"    {more.label}: {_link(more.href)}" for more in item.more]
        lines.append("")
    return "\n".join(lines)
