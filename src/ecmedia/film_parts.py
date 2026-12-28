"""How the film is cut into scenes, and when a scene has to be drawn again.

A scene runs from one word of the script to another. Its times are whole frames, so the
scenes fit together without a gap. `fingerprint` changes with the code and the data that a
scene uses and with the times of its words, and with nothing else. This module does not
need Manim, so the checks can test it.
"""

import ast
import hashlib
import importlib.util
import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from ecmedia.film_script import Timetable

type Cue = tuple[str] | tuple[str, str]

RATE = 60
# How many seconds before its first word a scene takes over from the one before it.
LEAD = 0.5
PACKAGE = "ecmedia."


@dataclass(frozen=True)
class Span:
    """The frames of a scene in the film: the first one, and how many there are."""

    first: int
    count: int

    @property
    def start(self) -> float:
        return self.first / RATE

    @property
    def end(self) -> float:
        return (self.first + self.count) / RATE


def span(table: Timetable, begins: Cue | None, ends: Cue | None) -> Span:
    """From a moment before one word until the same moment before another one.

    None is the start or the end of the film.
    """
    start = 0.0 if begins is None else table.at(*begins) - LEAD
    stop = table.length if ends is None else table.at(*ends) - LEAD
    first = round(start * RATE)
    return Span(first, round(stop * RATE) - first)


def code_of(module: str, seen: dict[str, bytes] | None = None) -> dict[str, bytes]:
    """The source of a module of this package and of all that it imports from the package."""
    known = {} if seen is None else seen
    if module in known:
        return known
    found = importlib.util.find_spec(module)
    if found is None or found.origin is None:
        raise ModuleNotFoundError(module)
    known[module] = Path(found.origin).read_bytes()
    for node in ast.walk(ast.parse(known[module])):
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(PACKAGE):
            code_of(str(node.module), known)
    return known


def fingerprint(
    module: str, part: Span, table: Timetable, data: Sequence[Path], settings: Sequence[object]
) -> str:
    said = [
        (id_, round(s.start - part.start, 3), round(s.end - part.start, 3), s.sentence.say)
        for id_, s in table.spoken.items()
        if s.end > part.start and s.start < part.end
    ]
    digest = hashlib.sha256(json.dumps([*settings, part.count, said]).encode())
    for name, code in sorted(code_of(module).items()):
        digest.update(name.encode() + code)
    for path in sorted(data):
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]
