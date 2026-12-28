"""A small language model as a mind: it reads a context and gives a probability to a message.

A message is one line. Every token that holds a line end closes it, so tokens such as ".\\n"
and ".\\n\\n" count as one token here. Without that, one message would have several codes.
"""

import copy
import functools

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache

from mismatch.coding import PRECISION

# Both people share this frame. Without it, a small model writes fragments and web text.
FRAME = """People write each other short messages.

Dan and Uma are neighbours. Dan is away for the week.
Message: Can you feed the fish on Friday?

Two cousins play in a band. The drummer has moved abroad.
Message: I know somebody who could play with us.

Ella rents a room from Mr Boyd. The heating makes a loud noise.
Message: It woke me up again at five this morning.

"""
CUE = "\nMessage:"


class LanguageModel:
    def __init__(self, name: str, revision: str, threads: int) -> None:
        torch.set_num_threads(threads)
        torch.use_deterministic_algorithms(True)
        self.tokenizer = AutoTokenizer.from_pretrained(name, revision=revision)
        self.model = AutoModelForCausalLM.from_pretrained(
            name, revision=revision, dtype=torch.float32
        ).eval()
        size = int(self.model.config.vocab_size)
        texts = [self.tokenizer.decode([i]) for i in range(size)]
        first_end: dict[str, int] = {}
        self.canonical = torch.arange(size)
        ends = torch.zeros(size, dtype=torch.bool)
        for i, text in enumerate(texts):
            if "\n" in text or i == self.tokenizer.eos_token_id:
                stem = "" if i == self.tokenizer.eos_token_id else text.split("\n")[0].rstrip()
                self.canonical[i] = first_end.setdefault(stem, i)
                ends[i] = True
        self.is_end = ends
        self._read_context = functools.lru_cache(maxsize=16)(self._read)
        self._merged_away = torch.nonzero(self.canonical != torch.arange(size))[:, 0]

    def tokens(self, message: str) -> list[int]:
        ids = self.tokenizer(f" {message}\n").input_ids
        return [int(self.canonical[i]) for i in ids]

    def piece(self, token: int) -> str:
        return self.text((token,))

    def text(self, tokens: tuple[int, ...]) -> str:
        """What a reader sees: one line, without the model's own end mark."""
        shown = [t for t in tokens if t != self.tokenizer.eos_token_id]
        return str(self.tokenizer.decode(shown)).split("\n")[0].strip()

    def _merged(self, logits: torch.Tensor) -> torch.Tensor:
        """Next-token probabilities, with every way to end the line after a stem as one token."""
        p = torch.softmax(logits, -1)
        away = self._merged_away
        p.index_add_(-1, self.canonical[away], p[..., away])
        p[..., away] = 0
        return p

    def _read(self, context: str) -> tuple[torch.Tensor, DynamicCache]:
        ids = self.tokenizer(FRAME + context + CUE, return_tensors="pt").input_ids
        out = self.model(ids, use_cache=True)
        return out.logits[:, -1].clone(), out.past_key_values

    def _prefill(self, context: str, copies: int) -> tuple[torch.Tensor, DynamicCache]:
        logits, kept = self._read_context(context)
        cache = copy.deepcopy(kept)
        if copies > 1:
            cache.batch_repeat_interleave(copies)
        return logits.repeat(copies, 1), cache

    def score(self, context: str, messages: list[list[int]]) -> list[float]:
        """The log2 probability of each message, its end included."""
        with torch.inference_mode():
            first, cache = self._prefill(context, len(messages))
            longest = max(len(m) for m in messages)
            padded = torch.tensor([m + [0] * (longest - len(m)) for m in messages])
            out = self.model(padded, past_key_values=cache, use_cache=True)
            logits = torch.cat([first[:, None], out.logits[:, :-1]], 1)
            totals = []
            for row, message in enumerate(messages):
                p = self._merged(logits[row, : len(message)]).double()
                picked = p[torch.arange(len(message)), torch.tensor(message)]
                totals.append(float(picked.log2().sum()))
            return totals

    def guesses(self, context: str, message: list[int]) -> list[float]:
        """How sure this mind is of each token that is also its first guess; 0 if it is not."""
        with torch.inference_mode():
            first, cache = self._prefill(context, 1)
            out = self.model(torch.tensor([message]), past_key_values=cache, use_cache=True)
            top = self._merged(torch.cat([first, out.logits[0, :-1]])).max(-1)
        return [
            value if guess == token else 0.0
            for value, guess, token in zip(
                top.values.tolist(), top.indices.tolist(), message, strict=True
            )
        ]

    def fill(self, context: str, message: list[int], sent: list[list[bool]]) -> list[list[int]]:
        """Read a message with gaps: each gap becomes this mind's first guess.

        `sent` has one row for each version of the message: True where the token was sent.
        """
        rows: list[list[int]] = [[] for _ in sent]
        with torch.inference_mode():
            logits, cache = self._prefill(context, len(sent))
            for position, token in enumerate(message):
                guess = self._merged(logits).argmax(-1).tolist()
                step = [token if s[position] else g for s, g in zip(sent, guess, strict=True)]
                for row, value in zip(rows, step, strict=True):
                    row.append(value)
                logits = self.model(
                    torch.tensor(step)[:, None], past_key_values=cache, use_cache=True
                ).logits[:, -1]
        return rows

    def sample(
        self, context: str, count: int, limit: int, seed: int
    ) -> list[tuple[list[int], float]]:
        """Draw messages, each with its log2 probability; drop those that reach the limit."""
        generator = torch.Generator().manual_seed(seed)
        done: list[tuple[list[int], float]] = []
        with torch.inference_mode():
            logits, cache = self._prefill(context, count)
            drawn: list[list[int]] = [[] for _ in range(count)]
            totals = torch.zeros(count, dtype=torch.double)
            for _ in range(limit):
                p = self._merged(logits)
                sums = p.cumsum(1)
                point = torch.rand(len(p), 1, generator=generator) * sums[:, -1:]
                token = torch.searchsorted(sums, point, right=True).clamp(max=p.shape[1] - 1)
                totals += p.gather(1, token)[:, 0].double().log2()
                for tokens, t in zip(drawn, token[:, 0].tolist(), strict=True):
                    tokens.append(t)
                ended = self.is_end[token[:, 0]]
                done += [(drawn[i], float(totals[i])) for i in torch.nonzero(ended)[:, 0].tolist()]
                alive = torch.nonzero(~ended)[:, 0]
                if len(alive) == 0:
                    break
                drawn = [drawn[i] for i in alive.tolist()]
                totals, token = totals[alive], token[alive]
                cache.batch_select_indices(alive)
                logits = self.model(token, past_key_values=cache, use_cache=True).logits[:, -1]
        return done

    def mind(self, context: str) -> "LanguageMind":
        return LanguageMind(self, context)


class LanguageMind:
    """The model after it read one context. Two minds with one context give equal numbers."""

    def __init__(self, model: LanguageModel, context: str) -> None:
        self._model = model
        with torch.inference_mode():
            logits, self._cache = model._prefill(context, 1)
        self._set(logits[0])

    def _set(self, logits: torch.Tensor) -> None:
        p = self._model._merged(logits).double()
        used = self._model.canonical == torch.arange(len(p))
        # Every token keeps at least one part, so no message is impossible.
        room = 2**PRECISION - len(p)
        frequency = torch.where(used, torch.floor(p * room).long() + 1, 0)
        frequency[int(frequency.argmax())] += 2**PRECISION - int(frequency.sum())
        self._starts = torch.cat([torch.zeros(1, dtype=torch.long), frequency.cumsum(0)])

    def span(self, token: int) -> tuple[int, int]:
        return int(self._starts[token]), int(self._starts[token + 1])

    def find(self, point: int) -> int:
        return int(torch.searchsorted(self._starts, point, right=True)) - 1

    def read(self, token: int) -> None:
        with torch.inference_mode():
            out = self._model.model(
                torch.tensor([[token]]), past_key_values=self._cache, use_cache=True
            )
        self._set(out.logits[0, -1])

    def ends(self, token: int) -> bool:
        return bool(self._model.is_end[token])
