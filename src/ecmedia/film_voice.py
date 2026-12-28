"""The recorded voice of the film.

`python -m ecmedia.film_voice join TAKES` writes `voice.opus` beside the script from a folder with
one WAV file for each sentence. Each file is named by the sentence's id and the start of the
SHA-256 of its words, such as `no-error-1a2b3c4d.wav`. A sentence whose words changed has another
name, so an old recording can't be used for it by mistake. The takes of a paragraph are cut from
one recording, each up to the start of the next sentence. So each one is as long as the `seconds`
in the script and the breath after it, and a paragraph sounds as it was spoken.

`python -m ecmedia.film_voice add FILM...` puts `voice.opus` under each film.
"""

import hashlib
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

from ecmedia.film_script import BREATH, Sentence, Timetable, load_script

SCRIPT = Path("media/video/communication/script.yaml")
VOICE = SCRIPT.with_name("voice.opus")
# How far a take may differ from its length in the script, in seconds.
SLACK = 0.02
# The loudness that video sites aim for, in LUFS, and the highest peak, in dB.
LOUDNESS = "loudnorm=I=-16:TP=-1.5:LRA=11"


def take_name(sentence: Sentence) -> str:
    return f"{sentence.id}-{hashlib.sha256(sentence.say.encode()).hexdigest()[:8]}.wav"


def _samples(file: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(file)) as take:
        if (take.getnchannels(), take.getsampwidth()) != (1, 2):
            raise ValueError(f"{file} must be mono with 16 bits")
        return np.frombuffer(
            take.readframes(take.getnframes()), dtype=np.int16
        ), take.getframerate()


def track(table: Timetable, takes: Path, out: Path) -> Path:
    """Write the whole voice to `out`, with silence between the sentences."""
    first = next(iter(table.spoken.values())).sentence
    rate = _samples(takes / take_name(first))[1]
    voice = np.zeros(round(table.length * rate), dtype=np.int16)
    for spoken in table.spoken.values():
        file = takes / take_name(spoken.sentence)
        samples, own_rate = _samples(file)
        if own_rate != rate:
            raise ValueError(f"{file} has {own_rate} samples a second, and the first take {rate}")
        if abs(len(samples) / rate - spoken.sentence.length - BREATH) > SLACK:
            raise ValueError(
                f"{file} is not as long as `seconds` of {spoken.sentence.id!r} and a breath"
            )
        start = round(spoken.start * rate)
        voice[start : start + len(samples)] = samples
    with wave.open(str(out), "wb") as file_out:
        file_out.setnchannels(1)
        file_out.setsampwidth(2)
        file_out.setframerate(rate)
        file_out.writeframes(voice.tobytes())
    return out


def add_voice(film: Path, voice: Path) -> Path:
    done = film.with_name(f"{film.stem}-voice.mp4")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", film, "-i", voice, "-map", "0:v",
         "-map", "1:a", "-c:v", "copy", "-af", LOUDNESS, "-ar", "48000", "-c:a", "aac",
         "-b:a", "160k", "-movflags", "+faststart", done],
        check=True,
    )  # fmt: skip
    return done


def _compressed(voice: Path, out: Path) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-c:a", "libopus", "-b:a", "48k", out],
        check=True,
    )


def main() -> None:
    match sys.argv[1:]:
        case ["join", takes]:
            table = Timetable(load_script(SCRIPT))
            with tempfile.TemporaryDirectory() as folder:
                _compressed(track(table, Path(takes), Path(folder) / "voice.wav"), VOICE)
        case ["add", *films] if films:
            for film in films:
                print(add_voice(Path(film), VOICE))
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main()
