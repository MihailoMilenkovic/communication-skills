"""Check the count of rivals of experiment 11 with ten times as many drawn messages.

The count from 100 draws is noisy, because one rare draw can stand for most of the rivals.
This takes the first scene of each domain and two receivers, and prints the log2 count for
each message from the run and from 1,000 fresh draws, next to the largest possible count.
"""

import argparse
import math
from pathlib import Path

from mismatch.coding import rivals
from mismatch.items import Receiver, context, load
from mismatch.lm import LanguageModel
from mismatch.records import RunRecord
from mismatch.run import LIMIT, SAMPLES

DRAWS = 1000


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("--threads", type=int, default=8)
    args = parser.parse_args()
    run = RunRecord.model_validate_json(args.run.read_text())
    lm = LanguageModel(run.model, run.revision, args.threads)
    scenes = load()
    print("domain, receiver: log2 rivals from the run, from 1,000 draws, and at most")
    for i in (0, 14, 28):
        for receiver in (Receiver.LACKS, Receiver.OTHER):
            text = context(scenes, i, receiver)
            drawn = [
                value
                for seed in range(DRAWS // SAMPLES)
                for _, value in lm.sample(text, SAMPLES, LIMIT, 10**6 + seed)
            ]
            # Draws that reached the limit still count as draws.
            drawn += [float("-inf")] * (DRAWS - len(drawn))
            for sent in run.scenes[i].sent:
                view = sent.message.views[receiver]
                fresh = rivals(view.log2_probability, drawn)
                print(
                    f"{scenes[i].domain:12} {receiver:6} {_log2(view.rivals):5.1f}"
                    f" {_log2(fresh):5.1f} {-view.log2_probability:5.1f}",
                    flush=True,
                )


def _log2(count: float) -> float:
    return float("-inf") if count == 0 else math.log2(count)


if __name__ == "__main__":
    main()
