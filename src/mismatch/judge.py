"""Build the blind judge's input for experiment 11, and count the judge's answers.

The first message of each scene appears once as it was sent, with the sender's context, and
once for each mismatched receiver as they read it, with the receiver's context. The order is
random with a fixed seed, so the judge cannot see which texts were really sent.
"""

import argparse
import json
import random
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, TypeAdapter

from mismatch.items import Receiver, context, load
from mismatch.records import RunRecord

READERS = (Receiver.REWORDED, Receiver.LACKS, Receiver.STALE, Receiver.OTHER)


class Action(StrEnum):
    WRITE = "write"
    SCORE = "score"


class Case(BaseModel):
    model_config = ConfigDict(frozen=True)

    receiver: Receiver
    situation: str
    text: str


def cases(run: RunRecord) -> list[Case]:
    """The judge's cases in the order of their numbers; SAME marks a message as it was sent."""
    scenes = load()
    listed = []
    for i, record in enumerate(run.scenes):
        first = record.sent[0]
        texts = {Receiver.SAME: first.message.text}
        texts |= {r: first.readings[r].text for r in READERS}
        listed += [
            Case(receiver=r, situation=context(scenes, i, r), text=text)
            for r, text in texts.items()
        ]
    random.Random(0).shuffle(listed)
    return listed


def score(run: RunRecord, answers: dict[int, bool]) -> dict[Receiver, float]:
    """The share of texts that the judge accepts, for each receiver."""
    listed = cases(run)
    if answers.keys() != set(range(1, len(listed) + 1)):
        raise ValueError(f"the judge must answer each of the {len(listed)} cases once")
    shares = {}
    for r in (Receiver.SAME, *READERS):
        own = [answers[n] for n, case in enumerate(listed, 1) if case.receiver is r]
        shares[r] = sum(own) / len(own)
    return shares


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", type=Action, choices=list(Action))
    parser.add_argument("run", type=Path)
    parser.add_argument("file", type=Path, help="the input to write, or the answers to score")
    args = parser.parse_args()
    run = RunRecord.model_validate_json(args.run.read_text())
    if args.action is Action.WRITE:
        lines = [
            f"{n}. Situation: {case.situation}\n   Text: {case.text or '(empty)'}"
            for n, case in enumerate(cases(run), 1)
        ]
        args.file.write_text("\n".join(lines) + "\n")
        return
    answers = TypeAdapter(dict[int, bool]).validate_python(json.loads(args.file.read_text()))
    for receiver, share in score(run, answers).items():
        print(f"{receiver:9} {share:.0%}")


if __name__ == "__main__":
    main()
