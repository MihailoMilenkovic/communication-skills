"""The spoken words of the video, when each of them is said, and the captions.

The script is a YAML file of sentences. `Timetable` is the one timing table: the
drawings ask it when a sentence or a word starts, and the captions use the same
times. A sentence without a measured length lasts as long as its words at
`WORDS_PER_SECOND`, so a recorded voice replaces the times through the `seconds`
of each sentence. For example, "Pizza is zero." has three words and lasts 1.15 s,
and `at("name-pizza", "zero")` is two thirds of the way through it.
"""

from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field

WORDS_PER_SECOND = 2.6
# Silences in seconds: before the first word, and after a sentence, a paragraph and a section.
LEAD_IN, BREATH, PARAGRAPH_BREATH, SECTION_BREATH = 1.0, 0.3, 0.75, 1.2
# Two lines of a caption hold about this many characters at a size that a phone can show.
CAPTION_ROOM = 92
PUNCTUATION = ".,:;?!"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Sentence(Strict):
    id: str
    say: str
    seconds: float | None = Field(default=None, gt=0)
    rest: float = Field(default=0.0, ge=0)

    @property
    def words(self) -> list[str]:
        return self.say.split()

    @property
    def length(self) -> float:
        return len(self.words) / WORDS_PER_SECOND if self.seconds is None else self.seconds


class Section(Strict):
    name: str
    paragraphs: list[list[Sentence]]


class Script(Strict):
    title: str
    sections: list[Section]


@dataclass(frozen=True)
class Spoken:
    """A sentence with the time in seconds at which it starts and ends."""

    sentence: Sentence
    start: float
    end: float

    def word_start(self, index: int) -> float:
        return self.start + (self.end - self.start) * index / len(self.sentence.words)


@dataclass(frozen=True)
class Caption:
    words: str
    start: float
    end: float


class Timetable:
    """When each sentence of the script is said."""

    def __init__(self, script: Script) -> None:
        self.spoken: dict[str, Spoken] = {}
        clock = LEAD_IN
        for section in script.sections:
            for paragraph in section.paragraphs:
                for sentence in paragraph:
                    if sentence.id in self.spoken:
                        raise ValueError(f"two sentences have the id {sentence.id!r}")
                    end = clock + sentence.length
                    self.spoken[sentence.id] = Spoken(sentence, clock, end)
                    clock = end + sentence.rest + BREATH
                clock += PARAGRAPH_BREATH - BREATH
            clock += SECTION_BREATH - PARAGRAPH_BREATH
        self.length = clock
        said = [spoken.sentence for spoken in self.spoken.values()]
        # How long the voice needs, for each second at `WORDS_PER_SECOND`; never more than one.
        self.pace = min(
            1.0,
            sum(s.length for s in said) / sum(len(s.words) / WORDS_PER_SECOND for s in said),
        )

    def at(self, id_: str, word: str | None = None) -> float:
        """When the sentence starts, or when the first use of `word` in it starts."""
        spoken = self.spoken[id_]
        if word is None:
            return spoken.start
        plain = [w.strip(PUNCTUATION) for w in spoken.sentence.words]
        if word not in plain:
            raise ValueError(f"the sentence {id_!r} does not have the word {word!r}")
        return spoken.word_start(plain.index(word))

    def end(self, id_: str) -> float:
        return self.spoken[id_].end

    def captions(self) -> list[Caption]:
        return [caption for spoken in self.spoken.values() for caption in _split(spoken)]


def _split(spoken: Spoken) -> list[Caption]:
    """The sentence in captions of about equal length, cut at a comma where there is one."""
    words = spoken.sentence.words
    count = -(-len(spoken.sentence.say) // CAPTION_ROOM)
    cuts = [0]
    for i in range(1, count):
        ideal = len(words) * i / count
        cuts.append(
            min(
                range(cuts[-1] + 1, len(words)),
                key=lambda c: abs(c - ideal) - (3 if words[c - 1][-1] in PUNCTUATION else 0),
            )
        )
    cuts.append(len(words))
    return [
        Caption(" ".join(words[a:b]), spoken.word_start(a), spoken.word_start(b))
        for a, b in pairwise(cuts)
    ]


def _stamp(seconds: float) -> str:
    total = round(seconds * 1000)
    hours, rest = divmod(total, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    return f"{hours:02}:{minutes:02}:{rest // 1000:02},{rest % 1000:03}"


def srt(captions: list[Caption]) -> str:
    return "\n".join(
        f"{i}\n{_stamp(c.start)} --> {_stamp(c.end)}\n{c.words}\n"
        for i, c in enumerate(captions, 1)
    )


def load_script(path: Path) -> Script:
    return Script.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
