"""Draw the communication poster: gaps that a reader can fill, and gaps that they cannot.

The headline has eight letters missing and still reads. A phone number has three
digits missing, and nobody can fill them. Then one note goes to two readers: a
friend who knows the place and the usual, and somebody who does not. So the
same words can be enough for one person and useless to another, and the last two
lines say what to do about it.

`_count` counts the gaps for the captions, so a caption cannot disagree with the
line above it. For example, "th_s." has one gap, and the headline has eight.
"""

import sys
from pathlib import Path

from ecmedia.poster_kit import (
    INK,
    KNOWN,
    MARGIN,
    MONO_ADVANCE,
    ROOM,
    UNKNOWN,
    WIDTH,
    Anchor,
    Face,
    bold,
    page,
    rect,
    text,
)

POSTER = Path("media/poster/communication.svg")
GAP = "_"
HEADLINE = ("M_st p__pl_", "c_n r__d", "th_s.")
# An invented number, not a real person's.
PHONE = "49_ 7_8 3_05"
NUMBER_WORDS = {3: "three", 8: "eight"}

# The scene is drawn like the reference cards: pale panels and dark outlines.
LINE, SKIN, NOTE, PALE_KNOWN, PALE_UNKNOWN = "#0f172a", "#fde7c7", "#fff3c4", "#dff3ef", "#fde6dc"
DARK_KNOWN, DARK_UNKNOWN = "#0f766e", "#c2410c"
SCENE_Y, SCENE_HEIGHT = 822.0, 308.0
STROKE = f'stroke="{LINE}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"'
SMILE, FROWN = "M-19 17 Q0 36 19 17", "M-19 26 Q-10 14 0 24 T19 22"
# Long hair hangs behind the head; the fringe or the short cut lies over it.
LONG_HAIR = "M-66 48 Q-84 -82 0 -82 Q84 -82 66 48 Z"
FRINGE = "M-52 -2 Q-54 -58 0 -58 Q54 -58 52 -2 Q22 -12 8 -38 Q-10 -10 -52 -2 Z"
SHORT_HAIR = "M-51 -4 Q-58 -58 0 -60 Q58 -58 51 -4 Q40 -30 8 -32 Q-30 -30 -51 -4 Z"


def _count(*lines: str) -> str:
    return NUMBER_WORDS[sum(line.count(GAP) for line in lines)]


def _with_gaps(line: str, y: float, size: float, gap: str) -> str:
    """The line in equal steps, with a bar in the place of each missing character."""
    step = size * MONO_ADVANCE
    parts = []
    for i, character in enumerate(line):
        x = MARGIN - size * 0.05 + i * step
        if character == GAP:
            parts.append(rect(x + step * 0.08, y - size * 0.02, step * 0.84, size * 0.085, gap, 3))
        elif character != " ":
            parts.append(bold(x + step / 2, y, character, size, INK, Anchor.MIDDLE, Face.MONO))
    return "".join(parts)


def _person(x: float, shirt: str, back: str, front: str, color: str, mouth: str) -> str:
    """Head and shoulders that stand on the lower edge of the scene."""
    y = SCENE_Y + SCENE_HEIGHT - 116
    return (
        f'<g transform="translate({x:g} {y:g})">'
        f'<path d="{back}" fill="{color}" {STROKE}/>'
        f'<path d="M-92 116 Q-92 58 0 58 Q92 58 92 116 Z" fill="{shirt}" {STROKE}/>'
        f'<circle r="52" fill="{SKIN}" {STROKE}/>'
        f'<path d="{front}" fill="{color}" {STROKE}/>'
        f'<circle cx="-18" cy="2" r="6" fill="{LINE}"/><circle cx="18" cy="2" r="6" fill="{LINE}"/>'
        f'<path d="{mouth}" fill="none" {STROKE}/></g>'
    )


def _bubble(x: float, width: float, lines: tuple[str, ...], fill: str) -> str:
    """What a reader says, in a bubble that points down at them."""
    height, middle = 22 + 30 * len(lines), x + width / 2
    y = SCENE_Y + 104 - height
    tail = f"M{middle - 14:g} {y + height - 3:g} l12 24 l16 -24"
    return "".join(
        [
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" rx="18" '
            f'fill="#ffffff" {STROKE}/><path d="{tail}" fill="#ffffff" {STROKE}/>',
            *(
                bold(middle, y + 36 + i * 30, line, 25, fill, Anchor.MIDDLE)
                for i, line in enumerate(lines)
            ),
        ]
    )


def _scene() -> str:
    """One note between two readers: the friend on the left, and somebody new on the right."""
    half, foot = (ROOM - 16) / 2, SCENE_Y + SCENE_HEIGHT
    left, right = MARGIN + 122, WIDTH - MARGIN - 122
    note_y = SCENE_Y + 74
    return "".join(
        [
            rect(MARGIN, SCENE_Y, half, SCENE_HEIGHT, PALE_KNOWN, 18),
            rect(MARGIN + half + 16, SCENE_Y, half, SCENE_HEIGHT, PALE_UNKNOWN, 18),
            _person(left, KNOWN, "", SHORT_HAIR, "#7c4a21", SMILE),
            _person(right, UNKNOWN, LONG_HAIR, FRINGE, "#5b3a29", FROWN),
            _bubble(left - 98, 196, ("See you there!",), DARK_KNOWN),
            _bubble(right - 98, 196, ("What place?", "What usual?"), DARK_UNKNOWN),
            f'<g transform="rotate(-2 500 {note_y + 65:g})">'
            f'<rect x="352" y="{note_y:g}" width="296" height="130" rx="6" fill="{NOTE}" '
            f"{STROKE}/>",
            bold(500, note_y + 57, "Same place, 7:00.", 30, LINE, Anchor.MIDDLE),
            bold(500, note_y + 98, "Bring the usual.", 30, LINE, Anchor.MIDDLE),
            "</g>",
            bold(386, foot - 24, "Your friend", 23, DARK_KNOWN, Anchor.MIDDLE),
            bold(613, foot - 24, "Somebody new", 23, DARK_UNKNOWN, Anchor.MIDDLE),
        ]
    )


def draw() -> str:
    letters, digits = _count(*HEADLINE), _count(PHONE)
    return page(
        *(_with_gaps(line, 176 + i * 138, 131, KNOWN) for i, line in enumerate(HEADLINE)),
        text(500, 416, f"{letters.capitalize()} letters are missing,", 27),
        text(500, 452, "and you can still read it.", 27),
        _with_gaps(PHONE, 618, 120, UNKNOWN),
        text(MARGIN, 672, f"My phone number, with only {digits} digits missing. Good luck.", 27),
        bold(MARGIN, 746, "You know English. You don't know my number.", 37),
        text(MARGIN, 792, "This note went to two people.", 27),
        _scene(),
        text(MARGIN, 1186, "Before you send something, think about who's going to read it.", 27),
        bold(MARGIN, 1260, "Leave out what they can fill in.", 55, KNOWN),
        bold(MARGIN, 1330, "Write down what they can't.", 55, UNKNOWN),
    )


def main() -> int:
    (Path.cwd() / POSTER).write_text(draw(), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
