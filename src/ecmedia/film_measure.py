"""Measure what the video shows of the language model, and write `minds.json`.

One model plays both people, with a different story at each end. The sender turns a
message into bits by arithmetic coding with exact integers, and the listener decodes
the same bits with the chances that the other story gives. Nothing is sampled, so the
same command gives the same file. The video only reads the file, so this module needs
libraries that the project does not install: run it where torch and transformers are
installed, with the folder of SmolLM2-360M:

    PYTHONPATH=src python -m ecmedia.film_measure smol360 minds.json
"""

import argparse
import hashlib
import json
from collections.abc import Sequence
from math import log2
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

SOURCE = (
    "SmolLM2-360M at both ends, on one processor, with exact arithmetic coding. The stories and "
    "messages were written before the first run. `rule` is the rule of Juba, Kalai, Khanna and "
    "Sudan (2011), word by word, and its bits count where each word's bits stop."
)
# Each cut splits the slice into this many parts, and a reading stops after this many words.
PARTS, LONGEST = 2**40, 40
CUE = "\nHe sent her a text message:"
NO_STORY = "They know each other."
ALPHAS = (1, 2, 4, 8)
HOSPITAL, PIANO, CHESS = 2, 1, 12
MEETING_STORY = "They work together. She asked him when the meeting is."
MEETING_BEGINS = " The meeting is on"
# How many of the likeliest next words the video shows.
SHOWN_WORDS = 14


class Mind:
    """The model after it has read a story: how likely it finds each next word."""

    def __init__(self, model: Any, tokenizer: Any, story: str) -> None:
        self.model, self.past = model, None
        self._step(tokenizer(story + CUE, return_tensors="pt").input_ids)

    def _step(self, ids: Any) -> None:
        with torch.inference_mode():
            out = self.model(ids, past_key_values=self.past, use_cache=True)
        self.past = out.past_key_values
        self.p = torch.softmax(out.logits[0, -1].double(), -1)
        # No word is impossible, and the likeliest takes what rounding leaves over.
        parts = torch.floor(self.p * (PARTS - len(self.p))).long() + 1
        parts[int(parts.argmax())] += PARTS - int(parts.sum())
        self.ends = torch.cat([torch.zeros(1, dtype=torch.long), parts.cumsum(0)])

    def slice(self, token: int) -> tuple[int, int]:
        return int(self.ends[token]), int(self.ends[token + 1])

    def at(self, place: int) -> int:
        """The word whose slice holds this place."""
        return int(torch.searchsorted(self.ends, place, right=True)) - 1

    def read(self, token: int) -> None:
        self._step(torch.tensor([[token]]))


class Laboratory:
    def __init__(self, folder: Path) -> None:
        torch.set_num_threads(4)
        torch.use_deterministic_algorithms(True)
        self.tokenizer: Any = AutoTokenizer.from_pretrained(folder)
        self.model: Any = AutoModelForCausalLM.from_pretrained(folder, dtype=torch.float32).eval()

    def mind(self, story: str) -> Mind:
        return Mind(self.model, self.tokenizer, story)

    def tokens(self, message: str) -> list[int]:
        return list(self.tokenizer(f" {message}\n").input_ids)

    def word(self, token: int) -> str:
        return str(self.tokenizer.decode([token]))

    def encode(self, story: str, message: str) -> str:
        return self.encode_text(story, f" {message}\n")

    def encode_text(self, story: str, text: str) -> str:
        """The shortest bits that point into the slice of the text and nowhere else."""
        mind, low, width, whole = self.mind(story), 0, 1, 1
        for token in self.tokenizer(text).input_ids:
            a, b = mind.slice(token)
            low, width, whole = low * PARTS + width * a, width * (b - a), whole * PARTS
            mind.read(token)
        length = 1
        while True:
            step = whole >> length
            first = -(-low // step)
            if (first + 1) * step <= low + width:
                return format(first, f"0{length}b")
            length += 1

    def path(self, story: str, bits: str) -> list[dict[str, Any]]:
        """The cuts of the line on the way to the point that the bits name.

        Coin tosses follow after the last bit, with a seed from the bits: every point behind
        the bits is right for the twin, and none of them is special.
        """
        seed = int.from_bytes(hashlib.sha256(bits.encode()).digest()[:8], "big")
        tosses = np.random.default_rng(seed).integers(0, 2, 40 * LONGEST)
        point = bits + "".join(map(str, tosses))
        value, whole = int(point, 2), 2 ** len(point)
        mind, low, width, parts = self.mind(story), 0, 1, 1
        steps: list[dict[str, Any]] = []
        while len(steps) < LONGEST:
            low, parts = low * PARTS, parts * PARTS
            place = (value * parts // whole - low) // width
            token = mind.at(place)
            a, b = mind.slice(token)
            wide = set(torch.nonzero(mind.p > 0.004)[:, 0].tolist()) | {token}
            slices = []
            for i in sorted(wide):
                left, right = (end / PARTS for end in mind.slice(i))
                if right - left > 0.004 or i == token:
                    slices.append([self.word(i), round(left, 7), round(right, 7)])
            steps.append({"token": self.word(token), "low": a / PARTS, "high": b / PARTS,
                          "needle": place / PARTS, "slices": slices})  # fmt: skip
            low, width = low + width * a, width * (b - a)
            if "\n" in self.word(token):
                break
            mind.read(token)
        return steps

    def decode(self, story: str, bits: str) -> str:
        return "".join(step["token"] for step in self.path(story, bits)).strip()

    def next_words(self, story: str, begun: str) -> list[tuple[str, float]]:
        """The likeliest words after a message that somebody has begun to write."""
        mind = self.mind(story)
        for token in self.tokenizer(begun).input_ids:
            mind.read(token)
        best = torch.topk(mind.p, SHOWN_WORDS)
        chances, tokens = best.values.tolist(), best.indices.tolist()
        return [(self.word(k), round(p, 5)) for p, k in zip(chances, tokens, strict=True)]

    def factors(self, first: str, second: str, message: str) -> list[dict[str, Any]]:
        """For each word, how far apart the two stories put the chances of the next word."""
        a, b, rows = self.mind(first), self.mind(second), []
        for token in self.tokens(message):
            ratio = torch.log2(a.p / b.p).abs()
            rows.append({"token": self.word(token), "largest": round(2 ** float(ratio.max()), 4),
                         "true_word": round(2 ** float(ratio[token]), 4)})  # fmt: skip
            a.read(token)
            b.read(token)
        return rows

    def say(self, story: str, message: str, alpha: int) -> list[dict[str, Any]]:
        """The rule of 2011: tosses of each word until it beats each rival by alpha squared."""
        mind, steps = self.mind(story), []
        for i, token in enumerate(self.tokens(message)):
            p = mind.p.numpy()
            tosses = _tosses(i, len(p))
            alive, bits, rivals = np.ones(len(p), bool), "", []
            while True:
                others = alive.copy()
                others[token] = False
                best = int(np.where(others, p, 0).argmax())
                rivals.append({"left": int(alive.sum()), "word": self.word(best),
                               "chance": float(p[best])})  # fmt: skip
                if not others.any() or p[token] > alpha**2 * p[best]:
                    break
                own = (tosses[token] >> len(bits)) & 1
                alive &= ((tosses >> len(bits)) & 1) == own
                bits += str(int(own))
            steps.append({"token": self.word(token), "bits": bits, "rivals": rivals,
                          "chance": float(p[token])})  # fmt: skip
            mind.read(token)
        return steps

    def hear(self, story: str, said: Sequence[dict[str, Any]]) -> str:
        """The likeliest word, to this listener, among those that begin with the same tosses."""
        mind, tokens = self.mind(story), []
        for i, step in enumerate(said):
            p = mind.p.numpy()
            tosses = _tosses(i, len(p))
            fits = np.ones(len(p), bool)
            for k, bit in enumerate(step["bits"]):
                fits &= ((tosses >> k) & 1) == int(bit)
            tokens.append(int(np.where(fits, p, -1).argmax()))
            mind.read(tokens[-1])
        return str(self.tokenizer.decode(tokens)).strip()


def _tosses(step: int, words: int) -> Any:
    """The coin tosses that both ends share for every word, at one place in the message."""
    return np.random.default_rng(10_000 + step).integers(0, 2**40, words)


def _spent(said: Sequence[dict[str, Any]]) -> int:
    """The tosses, and an Elias gamma code for how many there are of each word."""
    counts = [len(step["bits"]) for step in said]
    return sum(count + 2 * int(log2(count + 1)) + 1 for count in counts)


def measure(folder: Path, before: dict[str, Any]) -> dict[str, Any]:
    """The whole file, from the stories and the messages of the file as it was."""
    lab = Laboratory(folder)
    messages = []
    for old in before["messages"]:
        sent, mine, yours = old["sent"], old["sender_story"], old["listener_story"]
        bits = lab.encode(mine, sent)
        raw = "".join(step["token"] for step in lab.path(yours, bits))
        read = raw.strip()
        rule = {}
        for alpha in ALPHAS:
            said = lab.say(mine, sent, alpha)
            rule[str(alpha)] = {"bits": _spent(said), "read": lab.hear(yours, said)}
        again = len(lab.encode_text(yours, raw))
        messages.append(
            {
                "sent": sent, "sender_story": mine, "listener_story": yours, "read": read,
                "bits": len(bits), "bits_no_story": len(lab.encode(NO_STORY, sent)),
                "read_again_bits": again, "rule": rule,
            }
        )  # fmt: skip
    chess, piano, hospital = (messages[i] for i in (CHESS, PIANO, HOSPITAL))
    bits = lab.encode(chess["sender_story"], chess["sent"])
    bank = messages[0]["listener_story"]
    coins = ["".join(map(str, np.random.default_rng(seed).integers(0, 2, 60))) for seed in (3, 4)]
    listener = lab.mind(piano["listener_story"])
    listener.read(lab.tokens(piano["sent"])[0])
    words = {w: float(listener.p[lab.tokenizer(w).input_ids[0]]) for w in (" piano", " plan")}
    return {
        "source": SOURCE,
        "sender": lab.path(chess["sender_story"], bits),
        "listener": lab.path(chess["listener_story"], bits),
        "coin_path": lab.path(bank, coins[1]),
        "factors": lab.factors(chess["sender_story"], chess["listener_story"], chess["sent"]),
        "coins": [{"tosses": c, "read": lab.decode(bank, c)} for c in coins],
        "new_york_again": lab.encode(chess["listener_story"], chess["read"]),
        "volvo": lab.encode(hospital["sender_story"], hospital["sent"]),
        "piano": lab.say(piano["sender_story"], piano["sent"], 4),
        "piano_listener": words,
        "chess": lab.say(chess["sender_story"], chess["sent"], 4),
        "meeting": lab.next_words(MEETING_STORY, MEETING_BEGINS),
        "messages": messages,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="the folder of the model")
    parser.add_argument("file", type=Path, help="minds.json, with the stories and the messages")
    options = parser.parse_args()
    before = json.loads(options.file.read_text(encoding="utf-8"))
    after = measure(options.model, before)
    text = json.dumps(after, indent=1, ensure_ascii=False) + "\n"
    options.file.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
