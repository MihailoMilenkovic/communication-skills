"""The invented texts of the website: an email that gets shorter, and a task for an AI.

The email changes under one handle. The page claims that a cut costs nothing down to a point, and
then costs answers, so each sentence of `email.yaml` that the team needs names its
question, and the page counts. `cut_order` gives each sentence its turn: first the ones that nobody
needs, from the top, and then the needed ones, the most important last. A sentence never outlives
the one that it needs: "Please tell your customers" says nothing without the news about the launch.
For example, the email has 12 sentences. Eight turns leave the four yellow ones; the ninth takes
the way to the details, "For more details, check out the wiki.", and "Is there more on this?"
comes back.

The note shows twice, short and long, each with what the AI does with it.
"""

import html
from pathlib import Path
from typing import Self

import yaml
from pydantic import BaseModel, ConfigDict, model_validator

EMAIL = Path("media/site/communication/email.yaml")


class Filler(BaseModel):
    """A sentence that nobody needs."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    text: str


class Needed(BaseModel):
    """A sentence that the team needs, and what they write back when it is gone."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    # The sentence, broken where the page breaks it.
    lines: tuple[str, ...]
    ask: str
    reply: str
    # The place from the end: the sentence with 1 is never cut.
    last: int
    # The `last` of the sentence without which this one makes no sense.
    needs: int | None = None
    # The words in a line that look like a link. It leads nowhere, because the email is invented.
    link: str | None = None

    @model_validator(mode="after")
    def _the_link_is_in_a_line(self) -> Self:
        if self.link is not None and not any(self.link in line for line in self.lines):
            raise ValueError(f"{EMAIL}: no line has the link {self.link!r}")
        return self

    @property
    def text(self) -> str:
        return " ".join(self.lines)


class Note(BaseModel):
    """The same request twice: its first line alone, and all of its lines."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    lines: tuple[str, ...]
    reply_to_first: str
    reply_to_all: str


class Texts(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    subject: str
    sentences: tuple[Filler | Needed, ...]
    note: Note

    @model_validator(mode="after")
    def _the_needed_sentences_are_in_order(self) -> Self:
        needed = [s for s in self.sentences if isinstance(s, Needed)]
        ranks = sorted(s.last for s in needed)
        if not ranks or ranks != list(range(1, len(ranks) + 1)):
            raise ValueError(f"{EMAIL}: `last` must count 1, 2, 3 over the needed sentences")
        if any(s.needs is not None and s.needs >= s.last for s in needed):
            raise ValueError(f"{EMAIL}: a sentence must go before the one that it `needs`")
        return self


def load_texts(root: Path) -> Texts:
    return Texts.model_validate(yaml.safe_load((root / EMAIL).read_text(encoding="utf-8")))


def cut_order(texts: Texts) -> list[Filler | Needed]:
    """Return the sentences in the order in which the drag takes them; the last one stays."""
    filler = [s for s in texts.sentences if isinstance(s, Filler)]
    needed = [s for s in texts.sentences if isinstance(s, Needed)]
    return [*filler, *sorted(needed, key=lambda s: -s.last)]


def _sentence_html(sentence: Filler | Needed, turn: int) -> str:
    """One sentence as a row of its own, so that the rows below move up when it folds away."""
    words = f'data-turn="{turn}" data-words="{len(sentence.text.split())}"'
    if isinstance(sentence, Filler):
        return f"<p {words}><span>{html.escape(sentence.text)}</span></p>"
    lines = " ".join(f"<mark>{html.escape(line)}</mark>" for line in sentence.lines)
    if sentence.link is not None:
        link = html.escape(sentence.link)
        lines = lines.replace(link, f"<u>{link}</u>")
    return f'<p class="needed" {words} data-ask="{sentence.last}"><span>{lines}</span></p>'


def words(root: Path) -> dict[str, str]:
    """What the email and the note print in `media/site/communication/page.html`, by placeholder."""
    texts = load_texts(root)
    order = cut_order(texts)
    return {
        "subject": html.escape(texts.subject),
        "sentences": "".join(_sentence_html(s, order.index(s)) for s in texts.sentences),
        "asks": "".join(
            f'<li data-need="{s.last}"><span class="ask">{html.escape(s.ask)}</span>'
            f'<span class="reply">{html.escape(s.reply)}</span></li>'
            for s in texts.sentences
            if isinstance(s, Needed)
        ),
        "total_words": str(sum(len(s.text.split()) for s in texts.sentences)),
        # The handle has one place more than it has sentences to cut: the stop at just the yellow.
        "sentence_count": str(len(order)),
        "note_first": html.escape(texts.note.lines[0]),
        "note_lines": "".join(f"<p>{html.escape(line)}</p>" for line in texts.note.lines),
        "note_reply_first": html.escape(texts.note.reply_to_first),
        "note_reply_all": html.escape(texts.note.reply_to_all),
    }
