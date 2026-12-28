"""Draw the reference cards: one playing-card-size SVG for each card, and print sheets.

A person who needs a card has a problem, not the name of a pattern. So each card has three
things: the problem in the reader's words, a before and an after of one familiar thing, and
one line that says what to do. The picker card sends a problem to its card.
For example, `patterns/13-complete-by-construction.md` becomes the card "Something is
missing. Nobody noticed": eleven eggs in a bowl beside the same eleven in a carton, and
"Use a form with a slot for every case, so a gap shows."

The deck is a selection of the patterns. `media/cards/faces.yaml` gives each pattern its
place, and `faces` refuses a file that misses a pattern or names a cover that is not in the
deck. The action and the color come from the pattern entry and the index, so a card cannot
drift from its pattern; the problem is the card's own. Cards are numbered in printed order, by
color. The picture is `media/cards/glyphs/NN.svg`, by pattern number, which
`ecmedia.card_scenes` draws.
`_lines` refuses a text that does not fit.
"""

import html
import re
import subprocess
import sys
import textwrap
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from ecmedia.mechanisms import COLORS, MechanismId, pattern_refs
from kbcheck.check import load
from kbcheck.models import Pattern

# A card is 63 x 88 mm; one unit is 0.1 mm.
WIDTH, HEIGHT = 630, 880
INK, FAINT = "#0f172a", "#cbd5e1"
GLYPHS = Path("media/cards/glyphs")
FACES = Path("media/cards/faces.yaml")
GROUPS = Path("media/cards/groups.yaml")
BUILD = Path("build/cards")
CARDS_PER_PAGE = 9
# `**Do.** When a case could be forgotten, use a form with a slot for every case.`
# A card prints the action alone, because its headline says when.
DO = re.compile(r"^\*\*Do\.\*\* When [^,]+, (?P<do>.+)$", re.MULTILINE)
# A picture fills this box of its card, and each glyph file has the same viewBox.
PICTURE_X, PICTURE_Y, PICTURE_WIDTH, PICTURE_HEIGHT = 10, 190, 610, 500
# White over the corners of the two halves, so that a scene which fills its half ends in the
# round corners of its ground.
CORNERS = "".join(
    f'<path d="M{x},{y - down} v{17 * down} q0,{-16 * down} {16 * side},{-16 * down} v{-down} Z" '
    f'fill="#ffffff"/>'
    for x, side in ((0, 1), (301, -1), (309, 1), (610, -1))
    for y, down in ((0, 1), (PICTURE_HEIGHT, -1))
)
# Line budgets, in characters and lines, measured on the rendered cards at these font sizes.
PROBLEM_WRAP, PROBLEM_LINES = 23, 2
DO_WRAP, DO_LINES = 30, 3
PICKER_WRAP = 38


def _lines(text: str, width: int, most: int, what: str) -> list[str]:
    """Wrap `text` into even lines, and refuse a text that needs more than `most` of them.

    The narrowest width that keeps the number of lines avoids a last line of one word:
    "They can't spot what I changed" breaks before "what", not before "changed".
    """
    count = len(textwrap.wrap(text, width))
    if count > most:
        raise ValueError(f"{what} needs {count} lines, the card has room for {most}: {text!r}")
    longest = max(len(word) for word in text.split())
    return next(
        lines
        for narrow in range(longest, width + 1)
        if len(lines := textwrap.wrap(text, narrow)) == count
    )


def _text(x: float, y: float, text: str, size: int, fill: str, extra: str = "") -> str:
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}"{extra}>'
        f"{html.escape(text)}</text>"
    )


# Mechanism colors dark enough for white text; the others take ink.
DARK_COLORS = frozenset({MechanismId.M1, MechanismId.M3, MechanismId.M5})


def _on_color(mechanism: MechanismId) -> str:
    """The text color that is legible on the color of a group."""
    return "#ffffff" if mechanism in DARK_COLORS else INK


def _frame() -> str:
    return (
        f'<rect x="4" y="4" width="{WIDTH - 8}" height="{HEIGHT - 8}" rx="30" '
        f'fill="#ffffff" stroke="{FAINT}" stroke-width="4"/>'
    )


class Place(StrEnum):
    """Where a pattern stands in relation to the deck."""

    DECK = "deck"
    COVERED = "covered"
    DROPPED = "dropped"


class Face(BaseModel):
    """What a card says that its pattern entry does not."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    place: Literal[Place.DECK]
    problem: str


class Covered(BaseModel):
    """A pattern without a card, whose problem another card answers."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    place: Literal[Place.COVERED]
    # The number of the covering pattern: "03" covers "15".
    by: str


class Dropped(BaseModel):
    """A pattern without a card, which no card covers."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    place: Literal[Place.DROPPED]


Selection = Annotated[Face | Covered | Dropped, Field(discriminator="place")]


class Card(BaseModel):
    """One pattern as a card: the reader's problem, a before and after, and what to do."""

    model_config = ConfigDict(frozen=True)

    # The card's own number, in printed order. `pattern` is the pattern's number, "13".
    number: int
    pattern: str
    # The pattern's first mechanism in the index. It gives the card its color and its band.
    mechanism: MechanismId
    # What is wrong with a draft that needs this card: "It misleads them".
    heading: str
    face: Face
    # What the pattern's **Do** line tells the reader to do: "Use a form with a slot for...".
    action: str
    glyph: str

    def body(self) -> str:
        """Return the card's SVG elements, in a 630 x 880 coordinate space."""
        ink = _on_color(self.mechanism)
        bold = ' font-weight="700"'
        parts = [
            _frame(),
            f'<path d="M4 54 V34 Q4 4 34 4 H{WIDTH - 34} Q{WIDTH - 4} 4 {WIDTH - 4} 34 V54 Z" '
            f'fill="{COLORS[self.mechanism]}"/>',
            _text(30, 39, self.heading, 26, ink, bold),
            _text(WIDTH - 30, 42, str(self.number), 34, ink, bold + ' text-anchor="end"'),
        ]
        problem = _lines(self.face.problem, PROBLEM_WRAP, PROBLEM_LINES, "problem")
        first = 114 if len(problem) == PROBLEM_LINES else 138
        parts += [_text(30, first + 52 * i, line, 46, INK, bold) for i, line in enumerate(problem)]
        parts.append(
            f'<svg x="{PICTURE_X}" y="{PICTURE_Y}" width="{PICTURE_WIDTH}" '
            f'height="{PICTURE_HEIGHT}">{self.glyph}{CORNERS}</svg>'
        )
        advice = _lines(self.action, DO_WRAP, DO_LINES, "action")
        # The middle of the room under the picture.
        first = 799 - 23 * (len(advice) - 1)
        parts += [_text(30, first + 46 * i, line, 36, INK, bold) for i, line in enumerate(advice)]
        return "".join(parts)


class Picker(BaseModel):
    """The card that sends the reader from their problem to the card that fixes it."""

    model_config = ConfigDict(frozen=True)

    cards: tuple[Card, ...]

    def body(self) -> str:
        bold = ' font-weight="700"'
        parts = [
            _frame(),
            _text(30, 62, "They didn't get it?", 46, INK, bold),
            _text(30, 98, "Find your problem's card. Not sure? Turn over.", 26, INK),
        ]
        y = 114.0
        for mechanism, group in by_color(self.cards):
            ink = _on_color(mechanism)
            parts.append(
                f'<rect x="20" y="{y:g}" width="{WIDTH - 40}" height="37" rx="8" '
                f'fill="{COLORS[mechanism]}"/>'
            )
            parts.append(_text(32, y + 27, group[0].heading, 25, ink, bold))
            y += 38
            for card in group:
                (line,) = _lines(card.face.problem, PICKER_WRAP, 1, "picker line")
                parts.append(_text(32, y + 23, line, 26, INK))
                end = bold + ' text-anchor="end"'
                parts.append(_text(WIDTH - 32, y + 23, str(card.number), 26, INK, end))
                y += 28.7
            y += 5
        return "".join(parts)


class Question(BaseModel):
    """One question of the 20-second test, and the group that each bad answer points to."""

    model_config = ConfigDict(frozen=True)

    # What to do before the question, one line each.
    steps: tuple[str, ...]
    text: str
    answers: tuple[tuple[str, MechanismId], ...]


QUESTIONS = (
    Question(steps=(), text="Did anyone read it?", answers=(("No", MechanismId.M0),)),
    Question(
        steps=("Give the draft to someone who has not", "seen it. Count to 20. Take it back. Ask:"),
        text="What was it about?",
        answers=(("Silence, or a side point", MechanismId.M3),),
    ),
    Question(
        steps=("Then ask about a case it does not mention:",),
        text="What would you do if...?",
        answers=(
            ("Sure, and wrong", MechanismId.M1),
            ('"I can\'t work it out"', MechanismId.M2),
            ('"I would have to ask you"', MechanismId.M4),
        ),
    ),
)
PASSED = ("Right", "It works for one reader. Try more.")


def _where(group: list[Card]) -> str:
    """Name the cards of a group: "card 1", or "cards 8-13"."""
    first, last = group[0].number, group[-1].number
    return f"card {first}" if first == last else f"cards {first}-{last}"


def _row(y: float, fill: str, ink: str, answer: str, meaning: str, where: str) -> str:
    return "".join(
        (
            f'<rect x="20" y="{y:g}" width="{WIDTH - 40}" height="70" rx="10" fill="{fill}"/>',
            _text(36, y + 31, answer, 27, ink, ' font-weight="700"'),
            _text(36, y + 59, meaning, 22, ink),
            _text(WIDTH - 36, y + 31, where, 25, ink, ' font-weight="700" text-anchor="end"'),
        )
    )


class DraftTest(BaseModel):
    """The back of the picker: a 20-second test that sends a reader's answer to a group."""

    model_config = ConfigDict(frozen=True)

    cards: tuple[Card, ...]

    def body(self) -> str:
        colors = dict(by_color(self.cards))
        parts = [
            _frame(),
            _text(30, 62, "The 20-second test", 46, INK, ' font-weight="700"'),
            _text(30, 100, "The first answer that fits is your problem.", 26, INK),
        ]
        y = 120.0
        for question in QUESTIONS:
            for step in question.steps:
                parts.append(_text(30, y + 24, step, 25, INK))
                y += 32
            parts.append(_text(30, y + 36, question.text, 33, INK, ' font-weight="700"'))
            y += 48
            for answer, mechanism in question.answers:
                group = colors[mechanism]
                fill, ink = COLORS[mechanism], _on_color(mechanism)
                parts.append(_row(y, fill, ink, answer, group[0].heading, _where(group)))
                y += 76
            y += 10
        checked = MechanismId.M5
        fill, ink = COLORS[checked], _on_color(checked)
        parts.append(_row(y - 10, fill, ink, *PASSED, _where(colors[checked])))
        return "".join(parts)


Printed = Card | Picker | DraftTest


def by_color(cards: tuple[Card, ...]) -> list[tuple[MechanismId, list[Card]]]:
    """Return the cards of each mechanism, in the order of the mechanisms."""
    groups = [(m, [c for c in cards if c.mechanism is m]) for m in MechanismId]
    if empty := [m.value for m, group in groups if not group]:
        raise ValueError(f"{FACES}: no card in the deck for {', '.join(empty)}")
    return groups


def action(path: Path) -> str:
    """Return the Y of a pattern's **Do** line, "When X, do Y"."""
    match = DO.search(path.read_text(encoding="utf-8"))
    if match is None:
        raise ValueError(f"{path}: no line of the form '**Do.** When X, do Y'")
    do = match["do"].strip()
    return do[0].upper() + do[1:]


def faces(root: Path, numbers: set[str]) -> dict[str, Selection]:
    """Return the place of each pattern, and refuse a file that does not cover `numbers`."""
    found: dict[str, Selection] = TypeAdapter(dict[str, Selection]).validate_python(
        yaml.safe_load((root / FACES).read_text(encoding="utf-8"))
    )
    if wrong := sorted(set(found) ^ numbers):
        raise ValueError(f"{FACES}: expected one entry per pattern; check {', '.join(wrong)}")
    for number, entry in found.items():
        if isinstance(entry, Covered) and not isinstance(found.get(entry.by), Face):
            raise ValueError(f"{FACES}: {number} is covered by {entry.by}, which has no card")
    return found


def headings(root: Path) -> dict[MechanismId, str]:
    found = TypeAdapter(dict[MechanismId, str]).validate_python(
        yaml.safe_load((root / GROUPS).read_text(encoding="utf-8"))
    )
    if list(found) != list(MechanismId):
        raise ValueError(f"{GROUPS}: expected one heading for each of M0 to M5, in order")
    return found


def cards(root: Path) -> tuple[Card, ...]:
    """Return the deck in printed order: by color, then by pattern number."""
    first = {ref.number: ref.mechanisms[0] for ref in pattern_refs(root)}
    bands = headings(root)
    paths = {
        item.path.name.split("-", 1)[0]: item.path
        for item in load(root).entries
        if isinstance(item.entry, Pattern)
    }
    chosen = [
        (first[number], number, face)
        for number, face in faces(root, set(paths)).items()
        if isinstance(face, Face)
    ]
    return tuple(
        Card(
            number=n,
            pattern=number,
            mechanism=mechanism,
            heading=bands[mechanism],
            face=face,
            action=action(root / paths[number]),
            glyph=(root / GLYPHS / f"{number}.svg").read_text(encoding="utf-8"),
        )
        for n, (mechanism, number, face) in enumerate(
            sorted(chosen, key=lambda c: (c[0], c[1])), start=1
        )
    )


def svg_of(card: Printed) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="63mm" height="88mm" font-family="Noto Sans, sans-serif">{card.body()}</svg>'
    )


def sheet(page: dict[int, Printed]) -> str:
    """Lay out cards on one US Letter page (215.9 x 279.4 mm), by position 0 to 8, 3 by 3.

    The columns are centered, so column 0 of a front page backs onto column 2 of the next.
    """
    cells = "".join(
        f'<g transform="translate({10.45 + 66 * (i % 3):g},{8 + 90 * (i // 3)})">'
        f'<svg width="63" height="88" viewBox="0 0 {WIDTH} {HEIGHT}">{card.body()}</svg></g>'
        for i, card in page.items()
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="215.9mm" height="279.4mm" '
        f'viewBox="0 0 215.9 279.4" font-family="Noto Sans, sans-serif">{cells}</svg>'
    )


def pages(root: Path) -> list[dict[int, Printed]]:
    """Return the pages of a two-sided print: the picker's back is page 2, behind page 1."""
    deck = cards(root)
    fronts: list[Printed] = [Picker(cards=deck), *deck]
    sheets = [
        dict(enumerate(fronts[start : start + CARDS_PER_PAGE]))
        for start in range(0, len(fronts), CARDS_PER_PAGE)
    ]
    return [sheets[0], {2: DraftTest(cards=deck)}, *sheets[1:]]


def main() -> int:
    """Usage: `python -m ecmedia.cards`. Writes each card and `cards.pdf` to build/cards/."""
    root = Path(".").resolve()
    out = root / BUILD
    out.mkdir(parents=True, exist_ok=True)
    deck = cards(root)
    singles: dict[str, Printed] = {"picker": Picker(cards=deck), "test": DraftTest(cards=deck)}
    singles |= {f"card-{card.number:02}": card for card in deck}
    for name, single in singles.items():
        (out / f"{name}.svg").write_text(svg_of(single), encoding="utf-8")
    paths = []
    for n, page in enumerate(pages(root), start=1):
        path = out / f"page-{n}.svg"
        path.write_text(sheet(page), encoding="utf-8")
        paths.append(str(path))
    pdf = out / "cards.pdf"
    subprocess.run(["rsvg-convert", "-f", "pdf", *paths, "-o", str(pdf)], check=True)
    print(f"{len(deck)} cards and a picker on {len(paths)} pages: {pdf}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
