"""Turn the reference cards into the website's examples, each with its own Fix it button.

The deck comes from `ecmedia.cards.cards`, so the site and the printed cards share one source: the
problem in `media/cards/faces.yaml`, the picture, and the advice of each pattern's Do line, unless
`pictures.yaml` says it in plainer words for the page. The six examples of `examples.yaml` ask a
plain question over a picture instead of the problem.
A picture holds a before and an after side by side, 610 x 500. `split` cuts it into two pictures of
301 x 500, and the page shows one of them at a time.
For example, "Which knob is it?" opens on a stove with its knobs in a row; Fix it swaps in the
stove whose knobs lie like its rings, and shows what to do.
"""

import html
import re
from pathlib import Path
from xml.etree import ElementTree

import yaml
from pydantic import BaseModel, ConfigDict, TypeAdapter

from ecmedia.cards import Card
from ecmedia.mechanisms import MechanismId

SITE = Path("media/site/communication")
PICTURES = SITE / "pictures.yaml"
SVG = "http://www.w3.org/2000/svg"
# Each half is 301 wide; the after half starts at 309, after a gap of 8.
HALF_WIDTH, HALF_HEIGHT, AFTER_X = 301, 500, 309
# The center and radius of the circle behind each half's cross or check mark.
MARK = ("28", "28", "20")
EXAMPLES = SITE / "examples.yaml"

ElementTree.register_namespace("", SVG)


class Picture(BaseModel):
    """What each half of a card's picture shows, in words, for a visitor who hears the page."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    before: str
    after: str


class Described(Picture):
    """The words for one card on the page."""

    # The advice in plainer words than the card's, where the page has them.
    do: str | None = None


def split(glyph: str) -> Picture:
    """Cut a card's picture into its two halves, each as SVG.

    A glyph is two background rectangles, then a group for each half, which ends with its cross
    or check mark. The style sheet draws the backgrounds and the marks, so that they fit a panel
    of any width. Any other shape stops the build, because a half would lose a part of its
    drawing.
    """
    parts = list(ElementTree.fromstring(glyph))
    tags = [part.tag for part in parts]
    if tags != [f"{{{SVG}}}rect"] * 2 + [f"{{{SVG}}}g"] * 2:
        raise ValueError(f"expected two backgrounds and two halves, found {tags}")
    before, after = parts[2:]
    if after.get("transform") != f"translate({AFTER_X},0)":
        raise ValueError(f"the after half does not start at {AFTER_X}: {after.get('transform')}")
    del after.attrib["transform"]
    return Picture(before=_half(before), after=_half(after))


def _half(group: ElementTree.Element) -> str:
    circle, mark = group[-2], group[-1]
    if (circle.get("cx"), circle.get("cy"), circle.get("r")) != MARK:
        raise ValueError("a half does not end with its mark: a circle, then a cross or a check")
    group.remove(circle)
    group.remove(mark)
    picture = ElementTree.Element(f"{{{SVG}}}svg", viewBox=f"0 0 {HALF_WIDTH} {HALF_HEIGHT}")
    picture.append(group)
    return ElementTree.tostring(picture, encoding="unicode")


def described(root: Path, deck: tuple[Card, ...]) -> dict[str, Described]:
    """Return the words for each card's picture, and refuse a file that misses a card."""
    found = TypeAdapter(dict[str, Described]).validate_python(
        yaml.safe_load((root / PICTURES).read_text(encoding="utf-8"))
    )
    if wrong := sorted(set(found) ^ {card.pattern for card in deck}):
        raise ValueError(f"{PICTURES}: expected one entry per card; check {', '.join(wrong)}")
    return found


def slug(text: str) -> str:
    """Return the page address of a card: "It keeps growing" is at #it-keeps-growing."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


class Example(BaseModel):
    """One of the six: a question over the picture of a card, and what to do."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    question: str
    do: str
    # The card's pattern number, "04".
    card: str


class Shown(BaseModel):
    """What an example puts on the page, wherever it comes from."""

    model_config = ConfigDict(frozen=True)

    anchor: str
    heading: str
    kind: MechanismId
    picture: Picture
    # The two halves of the picture, in words.
    words: Picture
    advice: str


def of_card(card: Card, words: Described) -> Shown:
    """A card of the deck: its problem, its picture, and its advice."""
    return Shown(
        anchor=slug(card.face.problem),
        heading=card.face.problem,
        kind=card.mechanism,
        picture=split(card.glyph),
        words=words,
        advice=card.action if words.do is None else words.do,
    )


def examples(
    root: Path, deck: tuple[Card, ...], pictures: dict[str, Described]
) -> tuple[tuple[Shown, ...], tuple[Card, ...]]:
    """Return the examples at the top, and the cards of the deck that none of them shows."""
    chosen = TypeAdapter(tuple[Example, ...]).validate_python(
        yaml.safe_load((root / EXAMPLES).read_text(encoding="utf-8"))
    )
    by_pattern = {card.pattern: card for card in deck}
    shown = tuple(
        of_card(by_pattern[e.card], pictures[e.card]).model_copy(
            update={"heading": e.question, "advice": e.do}
        )
        for e in chosen
    )
    if {entry.kind for entry in shown} != set(MechanismId):
        raise ValueError(f"{EXAMPLES}: expected an example for each of M0 to M5")
    used = {e.card for e in chosen}
    return shown, tuple(card for card in deck if card.pattern not in used)


def example_html(shown: Shown) -> str:
    """One example, at its own address: what is wrong, a picture, and its own button."""
    anchor = shown.anchor
    return (
        f'<article class="card" id="{anchor}" data-example>'
        f'<h3 id="{anchor}-title">{html.escape(shown.heading)}</h3>'
        f'<div class="scene" data-when="before" role="img" '
        f'aria-label="{html.escape(shown.words.before)}">{shown.picture.before}</div>'
        f'<div class="scene fixed" data-when="after" role="img" '
        f'aria-label="{html.escape(shown.words.after)}" hidden>{shown.picture.after}</div>'
        f'<div class="foot"><button type="button" class="main" data-fix id="{anchor}-fix" '
        f'aria-labelledby="{anchor}-fix {anchor}-title">Fix it</button>'
        f'<div class="advice" aria-live="polite"><div data-when="after" hidden>'
        f'<p class="do">{html.escape(shown.advice)}</p></div></div></div></article>'
    )
