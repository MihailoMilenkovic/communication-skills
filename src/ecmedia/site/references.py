"""The numbered references of a website: `[@snow]` in a text becomes [2], and links to its entry.

`references.yaml` in the site's folder holds the entries, by name. The build numbers them in the
order in which the page first cites them, puts them in one list at its end, and gives each entry a
way back to every place that cites it. A citation without an entry stops the build, and so does an
entry that nothing cites.
For example, "It's called minimum description length [@rissanen]." may end in [5].
"""

import html
import re
from collections.abc import Mapping
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, TypeAdapter

REFERENCES = "references.yaml"
# Where the page wants the list, and how many entries it has.
LIST, COUNT = "[@@list]", "[@@count]"
CITATION = re.compile(r"\s*\[@([a-z0-9-]+)\]")


class More(BaseModel):
    """What else there is to open: a file with data, or a page of the site."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    label: str
    href: str


class Reference(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    author: str
    year: int | None = None
    title: str
    # Without one, the source is our own, and `more` holds what there is to see.
    href: str = ""
    # At most one short sentence, where a reader needs it.
    note: str = ""
    more: tuple[More, ...] = ()


def load_references(assets: Path) -> dict[str, Reference]:
    return TypeAdapter(dict[str, Reference]).validate_python(
        yaml.safe_load((assets / REFERENCES).read_text(encoding="utf-8"))
    )


def _link(href: str, words: str) -> str:
    return f'<a href="{html.escape(href)}">{html.escape(words)}</a>'


def _entry(number: int, item: Reference, places: int) -> str:
    year = f" ({item.year})" if item.year else ""
    title = _link(item.href, item.title) if item.href else html.escape(item.title)
    note = f" {html.escape(item.note)}" if item.note else ""
    more = "".join(f" {_link(m.href, m.label)}." for m in item.more)
    back = "".join(
        f' <a class="up" href="#cite-{number}-{place}" '
        f'aria-label="Back to the text{f", place {place}" if places > 1 else ""}">↑</a>'
        for place in range(1, places + 1)
    )
    return (
        f'<li id="ref-{number}"><b>[{number}]</b><p>{html.escape(item.author)}{year}. '
        f"{title}.{note}{more}{back}</p></li>"
    )


def cited(page: str, references: Mapping[str, Reference]) -> str:
    """Return `page` with a number for each citation, and with the list where it asks for it."""
    places: dict[str, int] = {}

    def number(found: re.Match[str]) -> str:
        name = found[1]
        if name not in references:
            raise ValueError(f"{REFERENCES} has no entry for [@{name}]")
        places[name] = places.get(name, 0) + 1
        at = list(places).index(name) + 1
        # The number stays on the line of the word before it.
        return (
            f'&nbsp;<a class="cite" id="cite-{at}-{places[name]}" href="#ref-{at}" '
            f'aria-label="Reference {at}">[{at}]</a>'
        )

    text = CITATION.sub(number, page)
    if unused := set(references) - set(places):
        raise ValueError(f"{REFERENCES}: nothing cites {sorted(unused)}")
    entries = "".join(
        _entry(at, references[name], count) for at, (name, count) in enumerate(places.items(), 1)
    )
    return text.replace(LIST, f'<ol class="references">{entries}</ol>').replace(
        COUNT, str(len(places))
    )
