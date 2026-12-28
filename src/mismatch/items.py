"""The scenes of experiment 11, and the contexts that each receiver decodes with.

Each scene has a sentence that both people know, a fact that the sender knows, and three
messages that follow from the fact. A receiver is what the other person has in mind. For
example, the sender knows "The boiler broke this morning", and a stale receiver believes
"The boiler was serviced this morning".
"""

import json
from enum import StrEnum
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

ITEMS = Path("experiments/data/11-mismatched-models/items.json")


class Domain(StrEnum):
    WORK = "work"
    FAMILY = "family"
    INSTRUCTIONS = "instructions"


class Receiver(StrEnum):
    """What the receiver has in mind, from the sender's own context to another scene's."""

    SAME = "same"
    REWORDED = "reworded"
    LACKS = "lacks"
    STALE = "stale"
    OTHER = "other"
    # The stale receiver after the sender stated the fact.
    TOLD = "told"


class Scene(BaseModel):
    model_config = ConfigDict(frozen=True)

    domain: Domain
    number: int
    scene: str
    fact: str
    reworded: str
    stale: str
    messages: Annotated[tuple[str, ...], Field(min_length=3, max_length=3)]


def load(path: Path = ITEMS) -> list[Scene]:
    return TypeAdapter(list[Scene]).validate_python(json.loads(path.read_text()))


def context(scenes: list[Scene], index: int, receiver: Receiver) -> str:
    """The text that this receiver has in mind before the message arrives.

    OTHER is the sender's context in the next scene of the same domain, and the last scene
    of a domain takes the first.
    """
    own = scenes[index]
    match receiver:
        case Receiver.SAME:
            return f"{own.scene} {own.fact}"
        case Receiver.REWORDED:
            return f"{own.scene} {own.reworded}"
        case Receiver.LACKS:
            return own.scene
        case Receiver.STALE:
            return f"{own.scene} {own.stale}"
        case Receiver.TOLD:
            return f"{own.scene} {own.stale} {own.fact}"
        case Receiver.OTHER:
            domain = [s for s in scenes if s.domain is own.domain]
            other = domain[(domain.index(own) + 1) % len(domain)]
            return f"{other.scene} {other.fact}"
