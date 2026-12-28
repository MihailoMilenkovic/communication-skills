"""Figures: what a reader can guess, what that saves a message, and who fills its gaps.

The game is Shannon's, from 1951. The other numbers and the wrong readings are the
outputs of two tests of December 2026: SmolLM2-360M at both ends for the chess
message and the coin tosses, and Qwen2.5-0.5B for the messages with a word left out.
"""

from itertools import pairwise
from pathlib import Path

from ecmedia.bookfigs.draw import (
    BODY,
    EMBER,
    FAINT,
    INK,
    MUTED,
    ORANGE,
    PAPER,
    SLATE,
    TEAL,
    TEAL_LIGHT,
    WHITE,
    Anchor,
    Draw,
    Weight,
    arrow,
    box,
    circle,
    line,
    lines,
    rect,
    svg,
    text,
)

# Shannon 1951, page 54: his text, and a dash for each letter that was guessed right.
PASSAGE: list[tuple[str, str]] = [
    ("THE ROOM WAS NOT VERY LIGHT A SMALL OBLONG ", "----ROO------NOT-V-----I------SM----OBL----"),
    ("READING LAMP ON THE DESK SHED GLOW ON ", "REA----------O------D----SHED-GLO--O--"),
    ("POLISHED WOOD BUT LESS ON THE SHABBY RED CARPET ",
     "P-L-S-----O---BU--L-S--O------SH-----RE--C------"),
]  # fmt: skip


def shannon(root: Path) -> str:
    """The passage letter by letter, and under it only the letters that had to be told."""
    out, step = "", 600 / 48
    for row, (printed, told_row) in enumerate(PASSAGE):
        y = row * 62.0
        for i, (letter, told) in enumerate(zip(printed, told_row, strict=True)):
            x = i * step
            missed = told != "-"
            out += text(x + 5.8, y + 16, letter, 14, INK, Anchor.MIDDLE, Weight.BOLD)
            out += rect(x, y + 23, step - 1.4, 21, ORANGE if missed else FAINT, rx=2)
            if missed:
                out += text(x + 5.7, y + 38.8, told, 13, WHITE, Anchor.MIDDLE, Weight.BOLD)
    return svg(600, 170, out)


# The same paper, page 56: how many guesses each letter took, right to the last one.
SENTENCE = "THERE IS NO REVERSE ON A MOTORCYCLE"
TRIES = (1, 1, 1, 5, 1, 1, 2, 1, 1, 2, 1, 1, 15, 1, 17, 1, 1, 1, 2, 1, 3, 2, 1, 2, 2, 7, 1, 1, 1,
         1, 4, 1, 1, 1, 1)  # fmt: skip


def motorcycle(root: Path) -> str:
    """A bar over each letter, as high as the number of guesses that it took."""
    base, step = 158.0, 600 / len(SENTENCE)
    out = line(0, base, 600, base, SLATE, 1.5)
    for i, (letter, tries) in enumerate(zip(SENTENCE, TRIES, strict=True)):
        x, high = i * step, tries * 7.6
        dear = tries >= 4
        out += rect(x + 1.5, base - high, step - 3, high, ORANGE if dear else TEAL, rx=1.5)
        out += text(x + step / 2, base + 22, letter, 16, INK, Anchor.MIDDLE, Weight.BOLD)
        if dear:
            out += text(
                x + step / 2, base - high - 6, str(tries), 13, EMBER, Anchor.MIDDLE, Weight.BOLD
            )
    return svg(600, 188, out)


def _map(x: float, day: str, lunches: tuple[str, str, str, str], sent: str) -> str:
    """A road with three forks: each left turn leads to a lunch, and so does the last right one."""
    out = text(x + 120, 14, day, 17, INK, Anchor.MIDDLE, Weight.BOLD)
    forks = [(x + 74, 178.0), (x + 124, 134.0), (x + 174, 90.0)]
    doors = [(x + 34, 106.0), (x + 84, 62.0), (x + 134, 28.0), (x + 208, 28.0)]
    out += line(x + 74, 212, *forks[0], SLATE, 7)
    for (ax, ay), (bx, by) in pairwise(forks):
        out += line(ax, ay, bx, by, SLATE, 7)
    for (fx, fy), (dx, dy) in zip([*forks, forks[2]], doors, strict=True):
        out += line(fx, fy, dx, dy + 24, SLATE, 7)
    out += line(x + 74, 212, *forks[0], ORANGE, 7)
    out += line(*forks[0], doors[0][0], doors[0][1] + 24, ORANGE, 7)
    out += circle(x + 74, 214, 7, INK) + text(x + 88, 219, "start", 12.5, MUTED)
    for (dx, dy), lunch in zip(doors, lunches, strict=True):
        there = lunch == sent
        out += box(dx - 31, dy, 62, 26, lunch, ORANGE if there else TEAL_LIGHT,
                   WHITE if there else TEAL, 14)  # fmt: skip
    return out


def canteen(root: Path) -> str:
    """One turn to the left, on the map of a Monday and on the map of a Friday."""
    out = _map(0, "Your map: Monday", ("pizza", "soup", "salad", "fish"), "pizza")
    out += _map(
        340, "Your colleague\u2019s map: Friday", ("fish", "salad", "soup", "pizza"), "fish"
    )
    message = text(
        300, 219, "The message: \u201cleft\u201d", 14.5, BODY, Anchor.MIDDLE, Weight.BOLD
    )
    return svg(600, 226, out, message)


# Two of the eight tries, by their seeds 3 and 4: the tosses, and what was unpacked from them.
TOSSES: list[tuple[str, list[str]]] = [
    (
        "100001110000100011000011001101111001111010011000011100010001",
        ["\u201cAna, it\u2019s so late and everyone is waiting...\u201d"],
    ),
    (
        "111111100100111011010100100111101111100101010100100011011000",
        ["\u201cHello my co-worker, I\u2019m late, should we meet",
         "and ask the manager where is he?\u201d"],
    ),
]  # fmt: skip


def coin_tosses(root: Path) -> str:
    """Two rows of coins, heads filled, with the sentence that came out of each."""
    told = "The program had been told: Ana, a savings bank, a long queue, a late manager"
    out = text(0, 14, told, 13, MUTED)
    y = 28.0
    for tosses, read in TOSSES:
        for i, toss in enumerate(tosses):
            heads = toss == "1"
            out += circle(10 + (i % 30) * 20, y + 10 + (i // 30) * 20, 7.6,
                          ORANGE if heads else WHITE, ORANGE, 1.8)  # fmt: skip
        out += arrow(300, y + 46, 300, y + 64, SLATE, 3)
        height = 20 + 24 * len(read)
        out += rect(60, y + 70, 480, height, PAPER, SLATE, 1.2)
        out += lines(300, y + 96, read, 17, INK, Anchor.MIDDLE, Weight.BOLD, gap=1.4)
        y += 70 + height + 26
    return svg(600, y - 24, out)


# The start of a message, the word that was left out, the reader's own word, the end, and the news.
GAPS: list[tuple[str, str, str, str, str]] = [
    ("Do we still have her spare", "key", "room", "?", "Their aunt is locked out of her flat."),
    ("The doctor wants an X-ray of", "his", "your", "hip.", "A patient fell in the night."),
    ("Let\u2019s call the second person on the", "list", "phone", ".",
     "Their favourite took another job."),
]  # fmt: skip


def spare_key(root: Path) -> str:
    """Each message with its hole: the word that the writer had in mind, and the reader's."""
    out = text(396, 14, "meant", 13, TEAL, Anchor.MIDDLE, Weight.BOLD)
    out += text(488, 14, "read", 13, EMBER, Anchor.MIDDLE, Weight.BOLD)
    for i, (start, meant, read, end, news) in enumerate(GAPS):
        y = 26 + i * 72
        out += text(346, y + 23, start, 16, INK, Anchor.END, Weight.BOLD)
        out += box(356, y, 80, 34, meant, TEAL_LIGHT, TEAL, 16, TEAL, dash="4 4")
        out += box(448, y, 80, 34, read, ORANGE, WHITE, 16)
        out += text(536, y + 23, end, 16, INK, weight=Weight.BOLD)
        heard = f"What the reader hadn\u2019t heard: {news}"
        out += text(528, y + 53, heard, 13.5, MUTED, Anchor.END)
    return svg(600, 226, out)


FIGURES: dict[str, Draw] = {
    "shannon.svg": shannon,
    "motorcycle.svg": motorcycle,
    "canteen.svg": canteen,
    "coin-tosses.svg": coin_tosses,
    "spare-key.svg": spare_key,
}
