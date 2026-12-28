"""The raw numbers of one run of experiment 11, as its JSON file holds them."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from mismatch.items import Receiver


class ModelName(StrEnum):
    QWEN = "Qwen/Qwen2.5-0.5B"
    SMOLLM = "HuggingFaceTB/SmolLM2-360M"


class View(BaseModel):
    """How one message looks to one receiver."""

    model_config = ConfigDict(frozen=True)

    log2_probability: float
    # The estimated number of messages that the receiver finds at least as probable.
    rivals: float


class Reading(BaseModel):
    """What one receiver reads from the arithmetic code that the sender made for themselves."""

    model_config = ConfigDict(frozen=True)

    text: str
    complete: bool
    exact: bool
    tokens: int
    # log2 probability of the decoded text under the receiver, and with no context.
    log2_receiver: float
    log2_neutral: float
    # True when the receiver's own code for the decoded text is the bits that arrived.
    same_code: bool


class Gapped(BaseModel):
    """A message whose sender left out the words that they were sure of, and who restored it."""

    model_config = ConfigDict(frozen=True)

    # The sender leaves out a word that is their own first guess, if they are at least this sure.
    sure: float
    letters_sent: int
    # What each receiver makes of it, and the share of all its tokens that is right.
    texts: dict[Receiver, str]
    right: dict[Receiver, float]


class MessageRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    text: str
    tokens: int
    log2_neutral: float
    views: dict[Receiver, View]


class SentRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    message: MessageRecord
    code_bits: int
    readings: dict[Receiver, Reading]
    gapped: tuple[Gapped, ...]


class SceneRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    domain: str
    number: int
    fact: MessageRecord
    sent: tuple[SentRecord, ...]
    # log2 (sender / receiver) for messages drawn from the sender.
    gaps: dict[Receiver, tuple[float, ...]]


class RunRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    model: ModelName
    revision: str
    samples: int
    scenes: tuple[SceneRecord, ...]
