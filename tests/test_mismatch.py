import itertools
import math
import random

import pytest

from mismatch.coding import PRECISION, decode, encode, rivals, with_check, wrong
from mismatch.items import Domain, Receiver, context, load

END = 0


class Toy:
    """A mind with fixed token frequencies; token 0 ends the message."""

    def __init__(self, weights: list[int]) -> None:
        total = sum(weights)
        spans = [w * 2**PRECISION // total for w in weights]
        spans[-1] += 2**PRECISION - sum(spans)
        self.starts = [0, *itertools.accumulate(spans)]

    def span(self, token: int) -> tuple[int, int]:
        return self.starts[token], self.starts[token + 1]

    def find(self, point: int) -> int:
        return next(t for t in range(len(self.starts) - 1) if point < self.starts[t + 1])

    def read(self, token: int) -> None: ...

    def ends(self, token: int) -> bool:
        return token == END


SENDER = [1, 6, 2, 1]


def test_the_same_mind_reads_every_message_exactly() -> None:
    rng = random.Random(0)
    for _ in range(50):
        message = (*(rng.randint(1, 3) for _ in range(rng.randint(0, 12))), END)
        bits = encode(Toy(SENDER), message)
        decoded = decode(Toy(SENDER), bits, limit=20)
        assert decoded.tokens == message
        assert decoded.own_code == bits


def test_the_code_is_at_most_two_bits_longer_than_the_surprise() -> None:
    message = (1, 1, 2, 1, 3, END)
    surprise = -sum(math.log2(SENDER[t] / 10) for t in message)
    assert surprise <= len(encode(Toy(SENDER), message)) <= surprise + 2


def test_a_different_mind_reads_a_different_message() -> None:
    bits = encode(Toy(SENDER), (1, 1, 2, 1, 3, END))
    decoded = decode(Toy([1, 2, 6, 1]), bits, limit=40)
    assert decoded.complete
    assert decoded.tokens != (1, 1, 2, 1, 3, END)


def test_rivals_estimates_the_rank_of_a_message() -> None:
    # 1,000 messages with Zipf's law; the message at rank 100 has 99 rivals and itself.
    weights = [1 / k for k in range(1, 1001)]
    total = sum(weights)
    logs = [math.log2(w / total) for w in weights]
    drawn = random.Random(0).choices(logs, weights, k=20_000)
    assert rivals(logs[99], drawn) == pytest.approx(100, rel=0.05)


def test_wrong_is_the_chance_that_a_rival_shares_the_bits() -> None:
    assert wrong(1000, 17) == pytest.approx(1000 / 2**17, rel=0.01)
    assert wrong(1, 0) == 1.0


def test_with_check_matches_a_simulation() -> None:
    first, step, check, count = 3, 2, 3, 20
    rng = random.Random(1)
    cost = failed = 0
    trials = 40_000
    for _ in range(trials):
        # How many leading bits the closest rival shares with the message.
        shared = max(next(i for i in itertools.count() if rng.random() < 0.5) for _ in range(count))
        sent = first
        cost += first + check
        while shared >= sent:
            if rng.random() < 2**-check:
                failed += 1
                break
            sent += step
            cost += step + check
    exchange = with_check(count, first, step, check)
    assert exchange.bits == pytest.approx(cost / trials, rel=0.02)
    assert exchange.failure == pytest.approx(failed / trials, rel=0.05)


def test_the_scenes_are_balanced_and_each_receiver_has_another_context() -> None:
    scenes = load()
    assert [sum(s.domain is d for s in scenes) for d in Domain] == [14, 14, 14]
    for i in range(len(scenes)):
        assert len({context(scenes, i, r) for r in Receiver}) == len(Receiver)
