"""The canteen's menus, and what a lunch costs in bits.

Each dish has a probability and a name in 0 and 1. A name costs one bit for each
halving of the probability, so the names of a menu follow from its probabilities.
For example, on Monday pizza is half of the lunches and is called "0", and with
Friday's list the same pizza is called "111": that is 2.625 bits a lunch where
1.75 are enough.
"""

from collections.abc import Sequence
from enum import StrEnum
from math import log2


class Dish(StrEnum):
    PIZZA = "pizza"
    SOUP = "soup"
    SALAD = "salad"
    FISH = "fish"


DISHES = tuple(Dish)
type Menu = tuple[float, ...]
MONDAY: Menu = (1 / 2, 1 / 4, 1 / 8, 1 / 8)
FRIDAY: Menu = MONDAY[::-1]
MONDAY_NAMES = ("0", "10", "110", "111")
FRIDAY_NAMES = ("111", "110", "10", "0")
WEEK = (Dish.PIZZA, Dish.SOUP, Dish.PIZZA, Dish.SALAD, Dish.PIZZA)


def mix(first: Menu, second: Menu, share: float) -> Menu:
    """The menu that is `share` of the way from the first to the second."""
    return tuple(a + (b - a) * share for a, b in zip(first, second, strict=True))


EITHER_DAY = mix(MONDAY, FRIDAY, 0.5)


def surprises(menu: Menu) -> tuple[float, ...]:
    """log2(1/p) of each dish: the best length of its name in bits."""
    return tuple(log2(1 / p) for p in menu)


def average(menu: Menu, lengths: Sequence[float]) -> float:
    """The mean length of a name when the dishes come with the chances of `menu`."""
    return sum(p * length for p, length in zip(menu, lengths, strict=True))


def entropy(menu: Menu) -> float:
    return average(menu, surprises(menu))


def divergence(happens: Menu, believed: Menu) -> float:
    """The bits a lunch that a wrong belief costs."""
    return average(happens, surprises(believed)) - entropy(happens)


def lengths_of(names: Sequence[str]) -> tuple[int, ...]:
    return tuple(len(name) for name in names)


def can_be_cut(lengths: Sequence[int]) -> bool:
    """Whether some list with these lengths needs no commas (Kraft's inequality)."""
    return sum(2.0**-length for length in lengths) <= 1


def write(lunches: Sequence[Dish], names: Sequence[str]) -> str:
    return "".join(names[DISHES.index(dish)] for dish in lunches)


def read(bits: str, names: Sequence[str]) -> list[Dish]:
    """The lunches in a row of bits, cut wherever a name is complete."""
    lunches, name = [], ""
    for bit in bits:
        name += bit
        if name in names:
            lunches.append(DISHES[names.index(name)])
            name = ""
    if name:
        raise ValueError(f"{name!r} is left over at the end of {bits!r}")
    return lunches
