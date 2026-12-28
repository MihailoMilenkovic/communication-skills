"""Compute `news.json`, the larger test that the video shows, from experiment 11.

The run of Qwen2.5-0.5B in `experiments/data/11-mismatched-models/` has, for each of 126
messages, how surprising it is to the sender and to a listener who has not heard the
news, how many messages that listener finds at least as likely, and what the listener
made of the message with gaps. From these come the chances and the readings of the film.
Only the words of three messages, with how sure the sender was of each, need the model
itself. The code of the experiment is the package `mismatch`, so run this where that
package, torch and transformers are installed, with the folder of the experiment's data
and the folder of the model:

    PYTHONPATH=src python -m ecmedia.film_news experiments/data/11-mismatched-models \\
        qwen05 news.json
"""

import argparse
import json
from math import ceil
from pathlib import Path
from typing import Any

from mismatch.coding import wrong
from mismatch.items import Receiver, load
from mismatch.lm import LanguageModel
from mismatch.records import RunRecord

SOURCE = (
    "Experiment 11 of this repository, Qwen2.5-0.5B, a listener who has not heard the news. "
    "`own[k]` is the chance that a message arrives with k bits more than a twin needs, and "
    "`lacks[k]` with k bits more than that listener needs; both are computed from the estimated "
    "number of rivals. `whole` says whether the text with gaps was filled in right, when the "
    "sender drops each word that is the own first guess with a chance of at least 0.3. `sure` is "
    "that chance, or 0 where the first guess is another word."
)
RUN, ITEMS = "Qwen2.5-0.5B.json", "items.json"
THRESHOLD = 0.3
# How many bits of safety the film adds, at most, to the two kinds of message.
OWN_SPARE, LACKS_SPARE = 7, 3
SHOWN = (
    "Do we still have her spare key?",
    "Set it twenty degrees lower than the recipe.",
    "Let's call the second person on the list.",
)


def arrivals(run: RunRecord, imagined: Receiver, spare: int) -> list[float]:
    """The chance that each message arrives, with the bits that `imagined` needs, and `spare`."""
    chances = []
    for scene in run.scenes:
        for sent in scene.sent:
            views = sent.message.views
            bits = ceil(-views[imagined].log2_probability) + spare
            chances.append(round(1 - wrong(views[Receiver.LACKS].rivals, bits), 4))
    return chances


def need(run: RunRecord, imagined: Receiver) -> float:
    """The mean bits of a message for a listener like the one that the sender has in mind."""
    bits = [
        ceil(-sent.message.views[imagined].log2_probability)
        for scene in run.scenes
        for sent in scene.sent
    ]
    return round(sum(bits) / len(bits), 2)


def filled(run: RunRecord) -> dict[str, str]:
    """What the listener read for each message whose sure words were left out."""
    readings = {}
    for scene in run.scenes:
        for sent in scene.sent:
            gapped = next(g for g in sent.gapped if g.sure == THRESHOLD)
            readings[sent.message.text] = gapped.texts[Receiver.LACKS]
    return readings


def compute(data: Path, model: Path) -> dict[str, Any]:
    run = RunRecord.model_validate_json((data / RUN).read_text(encoding="utf-8"))
    read = filled(run)
    scenes = {m: scene for scene in load(data / ITEMS) for m in scene.messages}
    mind = LanguageModel(str(model), "main", 4)
    texts = []
    for sent in SHOWN:
        scene, tokens = scenes[sent], mind.tokens(sent)
        sure = mind.guesses(f"{scene.scene} {scene.fact}", tokens)
        words = [str(mind.tokenizer.decode([token])).split("\n")[0] for token in tokens]
        texts.append(
            {
                "sent": sent,
                "read": read[sent],
                "scene": scene.scene,
                "news": scene.fact,
                "words": [
                    {"word": word, "sure": round(chance, 4)}
                    for word, chance in zip(words, sure, strict=True)
                ],
            }
        )
    return {
        "source": SOURCE,
        "own": [arrivals(run, Receiver.SAME, k) for k in range(OWN_SPARE + 1)],
        "lacks": [arrivals(run, Receiver.LACKS, k) for k in range(LACKS_SPARE + 1)],
        "needs": [need(run, Receiver.SAME), need(run, Receiver.LACKS)],
        "whole": [reading == sent for sent, reading in read.items()],
        "texts": texts,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="the folder of experiment 11's data")
    parser.add_argument("model", type=Path, help="the folder of Qwen2.5-0.5B")
    parser.add_argument("file", type=Path, help="the file to write")
    options = parser.parse_args()
    news = compute(options.data, options.model)
    # One line for each list of numbers, so that a change stays readable.
    parts = [f"{json.dumps(key)}: {_lines(value)}" for key, value in news.items()]
    options.file.write_text("{" + ",\n ".join(parts) + "}\n", encoding="utf-8")


def _lines(value: Any) -> str:
    if isinstance(value, list) and isinstance(value[0], list | dict):
        return "[" + ",\n  ".join(json.dumps(row, ensure_ascii=False) for row in value) + "]"
    return json.dumps(value, ensure_ascii=False)


if __name__ == "__main__":
    main()
