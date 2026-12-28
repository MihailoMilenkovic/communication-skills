"""What the language model did, as the video needs it.

`minds.json` holds one run: how the line from 0 to 1 is cut at each word, on the
sender's side and on the listener's, where the message's bits point, and what
happened to each of the thirteen messages.
"""

from math import log2
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Step(Strict):
    """One cut of the line. All places are shares of the slice before it."""

    token: str
    low: float
    high: float
    # Where the needle stands in the line that this step cuts.
    needle: float
    # The wide slices, and the one that the needle is in: word, left end, right end.
    slices: list[tuple[str, float, float]]

    @property
    def bits(self) -> float:
        return log2(1 / (self.high - self.low))


class Factor(Strict):
    """How far apart the two sides are about the next word, as a factor."""

    token: str
    largest: float
    true_word: float


class Coins(Strict):
    tosses: str
    read: str


class Rival(Strict):
    """The likeliest other word after some bits, and how many words are left."""

    left: int
    word: str
    chance: float


class RuleStep(Strict):
    token: str
    bits: str
    rivals: list[Rival]
    chance: float


class RuleResult(Strict):
    bits: int
    read: str


class Message(Strict):
    sent: str
    sender_story: str
    listener_story: str
    read: str
    bits: int
    bits_no_story: int
    # How many bits the listener's own model needs for what it read.
    read_again_bits: int
    rule: dict[int, RuleResult]


class Minds(Strict):
    source: str
    sender: list[Step]
    listener: list[Step]
    coin_path: list[Step]
    factors: list[Factor]
    coins: list[Coins]
    new_york_again: str
    volvo: str
    piano: list[RuleStep]
    piano_listener: dict[str, float]
    # The chess message by the rule of 2011 with alpha = 4.
    chess: list[RuleStep]
    # The likeliest next words after "The meeting is on".
    meeting: list[tuple[str, float]]
    messages: list[Message]

    def arrives(self, alpha: int) -> list[bool]:
        return [m.rule[alpha].read == m.sent for m in self.messages]

    def mean_bits(self, alpha: int) -> float:
        """The mean cost of the first ten messages, whose two stories are quite different."""
        return sum(m.rule[alpha].bits for m in self.messages[:10]) / 10


def load_minds(path: Path) -> Minds:
    return Minds.model_validate_json(path.read_text(encoding="utf-8"))


class Word(Strict):
    word: str
    # The sender's chance for this word where it is the sender's first guess, and otherwise 0.
    sure: float


class GappedText(Strict):
    """A message in which the sender leaves words out, and what the listener makes of it."""

    sent: str
    read: str
    scene: str
    news: str
    words: list[Word]


class News(Strict):
    """The larger test: 126 messages to somebody who has not heard the news."""

    source: str
    own: list[list[float]]
    lacks: list[list[float]]
    # The mean bits before any safety: for a twin, and for somebody who lacks the news.
    needs: tuple[float, float]
    whole: list[bool]
    texts: list[GappedText]


def load_news(path: Path) -> News:
    return News.model_validate_json(path.read_text(encoding="utf-8"))


class Chess(Strict):
    """The message of the first scene, its bits, and what the other side read."""

    sender_story: str
    listener_story: str
    message: str
    bits: str
    read: str


def load_chess(path: Path) -> Chess:
    return Chess.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def plain_bits(message: str) -> str:
    """The message as plain text, eight bits for each character."""
    return "".join(f"{byte:08b}" for byte in message.encode("ascii"))


def excerpt(reading: str, room: int = 10) -> str:
    """The start of a long reading, to its first stop or for eight words, with an ellipsis.

    For example, "Stay and read it." stays, and "One two three four, and" with many more words
    becomes "One two three four...".
    """
    parts = reading.split()
    if len(parts) <= room:
        return " ".join(parts)
    stops = [i for i, part in enumerate(parts, 1) if part[-1] in ".,!?;:" and 4 <= i <= room]
    return " ".join(parts[: stops[0] if stops else 8]).rstrip(".,!?;:") + "..."


def story_lines(story: str) -> tuple[str, str, str]:
    """The story in the three lines that a box has room for."""
    first, second = story.split(". ")
    cut = first.index(" of a ")
    return first[:cut], first[cut + 1 :] + ".", second
