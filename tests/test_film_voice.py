"""The voice of the film: each sentence is heard when the timetable says so."""

import wave
from pathlib import Path

import numpy as np
import pytest

from ecmedia.film_script import BREATH, Script, Section, Sentence, Timetable
from ecmedia.film_voice import take_name, track

RATE = 1000


def _table(*sentences: Sentence) -> Timetable:
    section = Section(name="One", paragraphs=[list(sentences)])
    return Timetable(Script(title="A film", sections=[section]))


def _take(folder: Path, sentence: Sentence, seconds: float, level: int) -> None:
    with wave.open(str(folder / take_name(sentence)), "wb") as take:
        take.setnchannels(1)
        take.setsampwidth(2)
        take.setframerate(RATE)
        take.writeframes(np.full(round(seconds * RATE), level, dtype=np.int16).tobytes())


def test_each_sentence_starts_on_time(tmp_path: Path) -> None:
    first = Sentence(id="first", say="Pizza is zero.", seconds=0.5)
    second = Sentence(id="second", say="Soup is one.", seconds=0.25)
    table = _table(first, second)
    _take(tmp_path, first, 0.5 + BREATH, 100)
    _take(tmp_path, second, 0.25 + BREATH, 200)
    with wave.open(str(track(table, tmp_path, tmp_path / "voice.wav"))) as voice:
        heard = np.frombuffer(voice.readframes(voice.getnframes()), dtype=np.int16)
    assert len(heard) == round(table.length * RATE)
    for id_, level in (("first", 100), ("second", 200)):
        spoken = table.spoken[id_]
        where = np.flatnonzero(heard == level)
        assert (where[0], where[-1] + 1) == (
            round(spoken.start * RATE),
            round((spoken.end + BREATH) * RATE),
        )


def test_a_take_of_another_length_is_refused(tmp_path: Path) -> None:
    sentence = Sentence(id="first", say="Pizza is zero.", seconds=0.5)
    _take(tmp_path, sentence, 0.9, 100)
    with pytest.raises(ValueError, match="not as long as `seconds` of 'first'"):
        track(_table(sentence), tmp_path, tmp_path / "voice.wav")


def test_a_take_of_other_words_is_not_found(tmp_path: Path) -> None:
    old = Sentence(id="first", say="Pizza is one.", seconds=0.5)
    _take(tmp_path, old, 0.5, 100)
    new = Sentence(id="first", say="Pizza is zero.", seconds=0.5)
    with pytest.raises(FileNotFoundError):
        track(_table(new), tmp_path, tmp_path / "voice.wav")
