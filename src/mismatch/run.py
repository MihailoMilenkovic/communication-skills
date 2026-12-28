"""Run experiment 11 with one model, and write every raw number to a JSON file.

`task mismatch:run` runs it for both models. It takes one model from the pinned revision,
one process and fixed seeds, so the same machine gives the same file.
"""

import argparse
import logging
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from mismatch.coding import decode, encode, rivals
from mismatch.items import ITEMS, Receiver, Scene, context, load
from mismatch.lm import LanguageModel
from mismatch.records import (
    Gapped,
    MessageRecord,
    ModelName,
    Reading,
    RunRecord,
    SceneRecord,
    SentRecord,
    View,
)

log = logging.getLogger(__name__)

SAMPLES = 100
# How many of the sender's own samples show the gap between two whole distributions.
GAP_SAMPLES = 50
LIMIT = 40
# How sure the sender must be of a word to leave it out.
SURE = (0.1, 0.3, 0.5, 0.7, 0.9)
NEUTRAL = "Two people know each other."
DECODERS = (
    Receiver.SAME,
    Receiver.REWORDED,
    Receiver.LACKS,
    Receiver.STALE,
    Receiver.OTHER,
)


REVISIONS = {
    ModelName.QWEN: "060db6499f32faf8b98477b0a26969ef7d8b9987",
    ModelName.SMOLLM: "f8027fd0eaeea54caa13c31d31b9fdc459c38b49",
}


class Prior(BaseModel):
    """A receiver's context, with messages drawn from it to count rivals."""

    model_config = ConfigDict(frozen=True)

    text: str
    samples: tuple[tuple[tuple[int, ...], float], ...]


def _prior(lm: LanguageModel, text: str, seed: int) -> Prior:
    drawn = lm.sample(text, SAMPLES, LIMIT, seed)
    # Those that reached the limit count as draws that are no rival.
    missing = SAMPLES - len(drawn)
    kept = [(tuple(tokens), value) for tokens, value in drawn]
    return Prior(text=text, samples=tuple(kept + [((), float("-inf"))] * missing))


def _message(
    lm: LanguageModel, priors: dict[Receiver, Prior], texts: list[str]
) -> list[MessageRecord]:
    tokens = [lm.tokens(t) for t in texts]
    neutral = lm.score(NEUTRAL, tokens)
    scores = {r: lm.score(p.text, tokens) for r, p in priors.items()}
    records = []
    for i, text in enumerate(texts):
        views: dict[Receiver, View] = {}
        for receiver, prior in priors.items():
            value = scores[receiver][i]
            others = [s for t, s in prior.samples if t != tuple(tokens[i])]
            views[receiver] = View(log2_probability=value, rivals=rivals(value, others))
        records.append(
            MessageRecord(text=text, tokens=len(tokens[i]), log2_neutral=neutral[i], views=views)
        )
    return records


def _readings(
    lm: LanguageModel, bits: str, priors: dict[Receiver, Prior], tokens: list[int]
) -> dict[Receiver, Reading]:
    decoded = {r: decode(lm.mind(priors[r].text), bits, LIMIT) for r in DECODERS}
    neutral = lm.score(NEUTRAL, [list(d.tokens) for d in decoded.values()])
    return {
        r: Reading(
            text=lm.text(d.tokens),
            complete=d.complete,
            exact=list(d.tokens) == tokens,
            tokens=len(d.tokens),
            log2_receiver=d.log2_probability,
            log2_neutral=value,
            same_code=d.complete and d.own_code == bits,
        )
        for (r, d), value in zip(decoded.items(), neutral, strict=True)
    }


def _gapped(
    lm: LanguageModel, priors: dict[Receiver, Prior], tokens: list[int]
) -> tuple[Gapped, ...]:
    guesses = lm.guesses(priors[Receiver.SAME].text, tokens)
    last = len(tokens) - 1
    # The end of the message is always sent.
    sent = [[i == last or g < sure for i, g in enumerate(guesses)] for sure in SURE]
    filled = {r: lm.fill(priors[r].text, tokens, sent) for r in DECODERS}
    return tuple(
        Gapped(
            sure=sure,
            letters_sent=sum(
                len(lm.piece(t)) for t, kept in zip(tokens, sent[k], strict=True) if kept
            ),
            texts={r: lm.text(tuple(rows[k])) for r, rows in filled.items()},
            right={
                r: sum(a == b for a, b in zip(rows[k], tokens, strict=True)) / len(tokens)
                for r, rows in filled.items()
            },
        )
        for k, sure in enumerate(SURE)
    )


def run(lm: LanguageModel, scenes: list[Scene]) -> list[SceneRecord]:
    priors: list[dict[Receiver, Prior]] = [
        {
            r: _prior(lm, context(scenes, i, r), seed=1000 * i + k)
            for k, r in enumerate(Receiver)
            if r is not Receiver.OTHER
        }
        for i in range(len(scenes))
    ]
    by_text = {p.text: p for scene in priors for p in scene.values()}
    records = []
    for i, scene in enumerate(scenes):
        own = {**priors[i], Receiver.OTHER: by_text[context(scenes, i, Receiver.OTHER)]}
        fact, *messages = _message(lm, own, [scene.fact, *scene.messages])
        sent = []
        for record in messages:
            tokens = lm.tokens(record.text)
            bits = encode(lm.mind(own[Receiver.SAME].text), tokens)
            readings = _readings(lm, bits, own, tokens)
            gapped = _gapped(lm, own, tokens)
            sent.append(
                SentRecord(message=record, code_bits=len(bits), readings=readings, gapped=gapped)
            )
        drawn = [(list(t), s) for t, s in own[Receiver.SAME].samples if t][:GAP_SAMPLES]
        gaps = {
            r: tuple(
                s - q
                for (_, s), q in zip(
                    drawn, lm.score(own[r].text, [t for t, _ in drawn]), strict=True
                )
            )
            for r in DECODERS[1:]
        }
        records.append(
            SceneRecord(
                domain=scene.domain,
                number=scene.number,
                fact=fact,
                sent=tuple(sent),
                gaps=gaps,
            )
        )
        log.info("scene %d of %d", i + 1, len(scenes))
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=ModelName, choices=list(ModelName))
    parser.add_argument("output", type=Path)
    parser.add_argument("--items", type=Path, default=ITEMS)
    parser.add_argument("--threads", type=int, default=8)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    name = ModelName(args.model)
    lm = LanguageModel(name, REVISIONS[name], args.threads)
    scenes = run(lm, load(args.items))
    record = RunRecord(model=name, revision=REVISIONS[name], samples=SAMPLES, scenes=tuple(scenes))
    args.output.write_text(record.model_dump_json(indent=1) + "\n")


if __name__ == "__main__":
    main()
