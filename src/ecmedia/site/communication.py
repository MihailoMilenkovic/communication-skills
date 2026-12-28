"""The website on communication: how to get something across to somebody.

It opens on an email that a visitor shortens. Then come a row of pictures to fix, what changes with
what the reader already knows, and the same for an AI. What was made with the skill follows, and the
skill itself. The cards give the pictures, so the site cannot drift from the deck: a new problem in
`media/cards/faces.yaml` reaches the printed card and the page at the next build. A test stops a
skill that lacks one of the cards.
"""

from pathlib import Path

from ecmedia.cards import cards
from ecmedia.site import email, people, tapping
from ecmedia.site.build import Site
from ecmedia.site.cards import described, example_html, examples, of_card
from ecmedia.site.robot import Held
from ecmedia.site.skill_page import Skill
from ecmedia.site.skill_texts import EXAMPLES


def _values(root: Path) -> dict[str, str]:
    deck = cards(root)
    glyphs = described(root, deck)
    shown, rest = examples(root, deck, glyphs)
    return {
        "examples": "".join(
            example_html(e) for e in (*shown, *(of_card(c, glyphs[c.pattern]) for c in rest))
        ),
        **email.words(root),
        **tapping.words(),
        **people.words(),
    }


COMMUNICATION = Site(
    name="communication",
    title="How to communicate clearly",
    about="Examples from emails, notes, diagrams and briefs for an AI.",
    menu={
        "examples": "Pictures",
        "readers": "Readers",
        "sources": "References",
        "take": "Get the skill",
    },
    scripts=("email.js", "fix.js"),
    values=_values,
    skill=Skill(
        held=Held.LETTER,
        lead="Teach your AI to write so that it's easily understood.",
        back="Clear explanations",
        examples=EXAMPLES,
        media={},
    ),
)
