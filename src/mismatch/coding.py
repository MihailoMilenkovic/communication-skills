"""Codes between two minds: an exact arithmetic coder, and the robust code with its variants.

The arithmetic coder needs the same probabilities at both ends. The robust code (Braverman and
Juba, 2019, Theorem 7) does not: both ends share a dictionary that gives each message a random
string of bits, the sender says the first b bits, and the receiver takes the message that is
most probable to them among those that start so. It goes wrong only when a message that the
receiver finds at least as probable starts with the same b bits. For example, when 1,000
messages are more probable to the receiver, 17 bits leave a chance of 1,000 / 2**17 = 0.8%.
"""

import math
import random
from collections.abc import Sequence
from typing import Protocol

from pydantic import BaseModel, ConfigDict

# Each step of the arithmetic coder splits its interval into 2**PRECISION parts.
PRECISION = 32


class Mind(Protocol):
    """A stream of next-token frequencies, given what was read so far."""

    def span(self, token: int) -> tuple[int, int]:
        """The token's part of [0, 2**PRECISION)."""
        ...

    def find(self, point: int) -> int:
        """The token whose part holds the point."""
        ...

    def read(self, token: int) -> None: ...

    def ends(self, token: int) -> bool: ...


class Decoded(BaseModel):
    model_config = ConfigDict(frozen=True)

    tokens: tuple[int, ...]
    # False when the receiver gave up before an end of message.
    complete: bool
    log2_probability: float
    # The bits that the receiver would send for this message. A twin gets back what it was sent.
    own_code: str


def _shortest(low: int, width: int, depth: int) -> str:
    """The shortest bits whose whole dyadic interval lies in [low, low + width) / 2**depth."""
    for length in range(1, depth + 1):
        shift = depth - length
        k = -(-low >> shift)
        if (k + 1) << shift <= low + width:
            return format(k, f"0{length}b")
    raise ValueError("the message's interval is empty")


def encode(mind: Mind, tokens: Sequence[int]) -> str:
    """The shortest bits that point into the message's interval."""
    low, width, depth = 0, 1, 0
    for token in tokens:
        start, stop = mind.span(token)
        low, width = (low << PRECISION) + width * start, width * (stop - start)
        depth += PRECISION
        mind.read(token)
    return _shortest(low, width, depth)


def decode(mind: Mind, bits: str, limit: int) -> Decoded:
    """Read the message whose interval holds the bits; after the last bit, toss coins.

    A twin reads the same message from any continuation. Zeros would push a receiver who is
    not a twin to the first tokens of the vocabulary. The coins are seeded with the bits.
    """
    coins = random.Random(bits)
    tail = PRECISION * limit
    value = (int(bits, 2) << tail) | coins.getrandbits(tail)
    known = len(bits) + tail
    low, width, depth = 0, 1, 0
    tokens: list[int] = []
    while len(tokens) < limit:
        low, depth = low << PRECISION, depth + PRECISION
        point = value << (depth - known) if depth >= known else value >> (known - depth)
        token = mind.find((point - low) // width)
        start, stop = mind.span(token)
        low, width = low + width * start, width * (stop - start)
        tokens.append(token)
        if mind.ends(token):
            break
        mind.read(token)
    return Decoded(
        tokens=tuple(tokens),
        complete=mind.ends(tokens[-1]),
        log2_probability=math.log2(width) - depth,
        own_code=_shortest(low, width, depth),
    )


def rivals(message: float, samples: Sequence[float]) -> float:
    """Estimate how many messages the receiver finds at least as probable as this one.

    `message` and `samples` are log2 probabilities under the receiver, and the samples were
    drawn from the receiver. A sample of probability q stands for 1/q messages, so the mean
    of 1/q over the samples above the message is an unbiased count (Dell'Amico and Filippone,
    2015, who count the guesses before a password). The count is at most 1 / 2**message.
    """
    if not samples:
        raise ValueError("no samples")
    count = sum(2.0**-s for s in samples if s >= message) / len(samples)
    return min(count, 2.0**-message)


def wrong(rival_count: float, bits: int) -> float:
    """The chance that at least one rival starts with the same bits."""
    if bits <= 0:
        return 0.0 if rival_count == 0 else 1.0
    return -math.expm1(rival_count * math.log1p(-(2.0**-bits)))


class Exchange(BaseModel):
    """The expected cost and the chance of an unnoticed error of one protocol on one message."""

    model_config = ConfigDict(frozen=True)

    bits: float
    failure: float


def one_way(rival_count: float, bits: int) -> Exchange:
    return Exchange(bits=bits, failure=wrong(rival_count, bits))


def with_check(rival_count: float, first: int, step: int, check: int) -> Exchange:
    """The receiver says back `check` bits about what they decoded, and the sender adds more.

    After `first` bits the receiver answers. If the answer does not match, the sender says
    `step` more bits, and so on. A wrong message passes one check with a chance of 2**-check.
    The bits of both directions count.
    """
    bits, failure, reached, sent = float(first + check), 0.0, 1.0, first
    slip = 2.0**-check
    while True:
        still_wrong = wrong(rival_count, sent)
        failure += still_wrong * reached * slip
        reached *= 1 - slip
        # `reached * still_wrong` is the chance that the sender must say more.
        if reached * still_wrong < 1e-9:
            return Exchange(bits=bits, failure=failure)
        bits += reached * still_wrong * (step + check)
        sent += step
