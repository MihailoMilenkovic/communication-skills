"""Every figure of the books, drawn from code: one module for each subject.

A module maps the file names of its figures, such as `minard.svg`, to the
function that draws them. `openers` and `openers_talk` draw the picture of each
chapter and the page of questions, and `covers` and `covers_talk` the front.
`ecmedia.book` writes them into the `figures` folder of the book, and a test
fails when a committed figure differs from its code.
"""

from ecmedia.bookfigs import (
    balaklava,
    challenger,
    cities,
    cockpit,
    covers,
    covers_talk,
    dubois,
    eggs,
    elements,
    files,
    fridge,
    guesses,
    hangul,
    kepler,
    lessons,
    librande,
    mailbox,
    making,
    maps,
    mouth,
    office,
    openers,
    openers_talk,
    panel,
    pedestals,
    poster_map,
    poster_talk,
    radio,
    replit,
    signs,
    soho,
    submarine,
    tapping,
    trafalgar,
    valve,
    well,
)
from ecmedia.bookfigs.draw import Draw


def curled(draw: Draw) -> Draw:
    """The same drawing with a typographer's apostrophe in place of each straight one."""
    return lambda root: draw(root).replace("&#x27;", "\u2019")


_MAP: dict[str, Draw] = {
    **panel.FIGURES,
    **valve.FIGURES,
    **pedestals.FIGURES,
    **mouth.FIGURES,
    **maps.FIGURES,
    **soho.FIGURES,
    **well.FIGURES,
    **elements.FIGURES,
    **kepler.FIGURES,
    **dubois.FIGURES,
    **hangul.FIGURES,
    **signs.FIGURES,
    **cockpit.FIGURES,
    **making.FIGURES,
    **covers.FIGURES,
    **poster_map.FIGURES,
    **openers.opener_figures(openers.MAP_OPENERS),
    "questions.svg": openers.wall_page(openers.MAP_WALL),
}
_TALK: dict[str, Draw] = {
    **balaklava.FIGURES,
    **tapping.FIGURES,
    **guesses.FIGURES,
    **librande.FIGURES,
    **cities.FIGURES,
    **radio.FIGURES,
    **submarine.FIGURES,
    **challenger.FIGURES,
    **lessons.FIGURES,
    **mailbox.FIGURES,
    **eggs.FIGURES,
    **office.FIGURES,
    **fridge.FIGURES,
    **replit.FIGURES,
    **files.FIGURES,
    **trafalgar.FIGURES,
    **covers_talk.FIGURES,
    **poster_talk.FIGURES,
    **openers.opener_figures(openers_talk.TALK_OPENERS),
    "questions.svg": openers_talk.questions,
}

THE_MAP: dict[str, Draw] = {name: curled(draw) for name, draw in _MAP.items()}
THE_TALK: dict[str, Draw] = {name: curled(draw) for name, draw in _TALK.items()}
