"""Render the minimal form of each intent card, for a person, from the card itself.

A card's frontmatter is its full form, for an agent. The minimal form sits in
the card's body between two markers, and `task check` fails when it no
longer matches the frontmatter, so both forms come from one source.
For example, a card whose priorities are `[Truth, Speed]`
renders the line `> **First** truth, **then** speed.`
"""

import sys
from pathlib import Path

from kbcheck.check import Problem, load
from kbcheck.models import IntentCard

BEGIN = "<!-- minimal:begin -->"
END = "<!-- minimal:end -->"


def minimal(card: IntentCard) -> str:
    """Return the minimal form: the purpose, the end state, and the first two priorities."""
    first, then = card.priorities[0], card.priorities[1]
    return (
        f"> {card.purpose}\n>\n"
        f"> **Done when:** {card.end_state}\n>\n"
        f"> **First** {first[0].lower()}{first[1:]}, **then** {then[0].lower()}{then[1:]}.\n"
    )


def render(text: str, card: IntentCard) -> str:
    """Return `text` with the block between the markers replaced by the card's minimal form."""
    before, begin, rest = text.partition(BEGIN)
    _, end, after = rest.partition(END)
    if not begin or not end:
        raise ValueError(f"the card needs the markers {BEGIN} and {END}, in that order")
    return f"{before}{BEGIN}\n{minimal(card)}{END}{after}"


def stale(root: Path) -> list[Problem]:
    """Return a problem for each intent card whose minimal form is missing or out of date."""
    problems = []
    for item in load(root).entries:
        if not isinstance(item.entry, IntentCard):
            continue
        text = (root / item.path).read_text(encoding="utf-8")
        try:
            fresh = render(text, item.entry)
        except ValueError as error:
            problems.append(Problem(path=item.path, message=str(error)))
            continue
        if fresh != text:
            message = "the minimal form is stale: run `task intent`"
            problems.append(Problem(path=item.path, message=message))
    return problems


def main() -> int:
    """Rewrite the minimal form of every intent card under the current directory."""
    root = Path(".").resolve()
    for item in load(root).entries:
        if isinstance(item.entry, IntentCard):
            path = root / item.path
            path.write_text(render(path.read_text(encoding="utf-8"), item.entry), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
