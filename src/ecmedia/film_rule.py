"""The rule of 2011 on a small list: how many coin tosses say what I mean.

Every meaning has its own long string of coin tosses, and both people have the list.
The sender gives the beginning of the string until the meaning is more than alpha
squared times likelier, to the sender, than every other meaning that begins the
same way. The listener takes the likeliest that is left. If no belief of the two
is further apart than alpha, the listener is always right.
"""

import random
from collections.abc import Sequence
from dataclasses import dataclass

ALPHA = 2.0
TOSSES = 8


@dataclass(frozen=True)
class Meaning:
    words: str
    tosses: str
    # How likely the sender and the listener find it.
    sender: float
    listener: float


# The words are made up. The listener's chances are the sender's, moved by less than ALPHA.
_WORDS = (
    ("I'm on my way", 0.24, 0.80), ("Call me", 0.19, 1.15), ("We got the flat", 0.16, 0.62),
    ("Buy some milk", 0.13, 1.30), ("The train is late", 0.11, 1.55), ("I won", 0.08, 0.75),
    ("It's raining", 0.06, 1.40), ("Come home", 0.03, 1.10),
)  # fmt: skip
MINE = 2
# Tosses of a seeded coin. With this seed, stopping early goes wrong and the rule is right.
SEED = 5313


def _list(seed: int) -> tuple[Meaning, ...]:
    coin = random.Random(seed)
    moved = [p * factor for _, p, factor in _WORDS]
    total = sum(moved)
    return tuple(
        Meaning(words, "".join(coin.choice("01") for _ in range(TOSSES)), p, q / total)
        for (words, p, _), q in zip(_WORDS, moved, strict=True)
    )


def left_after(meanings: Sequence[Meaning], mine: int, bits: int) -> list[int]:
    """The meanings that begin with the first `bits` tosses of mine."""
    start = meanings[mine].tosses[:bits]
    return [i for i, m in enumerate(meanings) if m.tosses.startswith(start)]


def bits_needed(meanings: Sequence[Meaning], mine: int, margin: float) -> int:
    """How many tosses until mine is more than `margin` times likelier than every rival."""
    for bits in range(TOSSES + 1):
        rivals = [meanings[i].sender for i in left_after(meanings, mine, bits) if i != mine]
        if meanings[mine].sender > margin * max(rivals, default=0):
            return bits
    return TOSSES


def heard(meanings: Sequence[Meaning], mine: int, bits: int) -> int:
    """What the listener takes: the likeliest, to the listener, of what is left."""
    return max(left_after(meanings, mine, bits), key=lambda i: meanings[i].listener)


def shows_the_rule(meanings: Sequence[Meaning]) -> bool:
    """Whether stopping as a twin fails here, with several rivals, and the rule works."""
    twin, safe = bits_needed(meanings, MINE, 1), bits_needed(meanings, MINE, ALPHA**2)
    return (
        twin == 2 and safe == 4 and len(left_after(meanings, MINE, twin)) >= 4
        and heard(meanings, MINE, twin) != MINE
        and len(left_after(meanings, MINE, 3)) >= 2
    )  # fmt: skip


MEANINGS = _list(SEED)
