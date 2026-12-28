"""The picture that opens each chapter of the book on communication, and its last page."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.canister import mailbox
from ecmedia.bookfigs.chessboard import lost_queen
from ecmedia.bookfigs.doorkey import door_key
from ecmedia.bookfigs.draw import EMBER, INK, SLATE, TEAL, Draw, Weight, line, lines, svg, text
from ecmedia.bookfigs.eggbox import egg_box
from ecmedia.bookfigs.fieldgun import gun
from ecmedia.bookfigs.foxtrot import hunted
from ecmedia.bookfigs.fridge import shop_fridge
from ecmedia.bookfigs.fuelpanel import fuel_gauge
from ecmedia.bookfigs.icewater import ice_water
from ecmedia.bookfigs.inflight import thrown
from ecmedia.bookfigs.novel import novel
from ecmedia.bookfigs.openers import band
from ecmedia.bookfigs.pagewall import three_words
from ecmedia.bookfigs.phone import phone
from ecmedia.bookfigs.view import (
    View,
)


def cold_glass(root: Path) -> str:
    """Feynman's glass."""
    return band(ice_water(View(scale=12.86, cx=116, cy=270)))


def charges(root: Path) -> str:
    """The submarine under the water, and the charges going off round it."""
    depth = (
        '<linearGradient id="depth" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#e3f0f3"/><stop offset="1" stop-color="#8fbccb"/>'
        '</linearGradient><clipPath id="water">'
        '<rect x="47" y="34" width="253" height="284"/></clipPath>'
    )
    boat = hunted(View(scale=2.75, cx=60, cy=262))
    sea = '<rect x="47" y="34" width="253" height="284" fill="url(#depth)"/>'
    return band(f'{depth}{sea}<g clip-path="url(#water)">{boat}</g>')


def filter_box(root: Path) -> str:
    """The filter that the crew of Apollo 13 made."""
    return band(mailbox(View(scale=4.9, cx=119, cy=225)))


def cannon(root: Path) -> str:
    """One of the guns."""
    return band(gun(View(scale=68.22, cx=152, cy=242)))


def open_novel(root: Path) -> str:
    """The detective story, open."""
    return band(novel(View(scale=7.23, cx=205, cy=164)))


def chess(root: Path) -> str:
    """The queen that he lost."""
    return band(lost_queen(View(scale=7.5, cx=132, cy=124)))


def key_on_tag(root: Path) -> str:
    """The spare key."""
    return band(door_key(View(scale=22.84, cx=186, cy=206)))


def fuel_gauges(root: Path) -> str:
    """A gauge, nearly at nothing."""
    return band(fuel_gauge(180, 206, 108))


def eggs(root: Path) -> str:
    """A dozen eggs, and what they cost."""
    return band(egg_box(View(scale=5.16, cx=98, cy=189)))


def fridge(root: Path) -> str:
    """The shop."""
    return band(shop_fridge(View(scale=14.82, cx=114, cy=230)))


def ball_in_the_air(root: Path) -> str:
    """The basketball in the question."""
    return band(thrown(158, 62))


def page_on_the_wall(root: Path) -> str:
    """The page with three words."""
    return band(three_words(47, 110))


def unheard(root: Path) -> str:
    """The phone with the messages that she sent."""
    return band(phone(View(scale=15.71, cx=197, cy=122)))


class Check(BaseModel):
    """A question to ask before you send something, with a bad and a good example."""

    model_config = ConfigDict(frozen=True)

    question: str
    unclear: str
    clear: tuple[str, ...]


CHECKS: tuple[Check, ...] = (
    Check(
        question="What can I see that they can\u2019t?",
        unclear="Press the red one.",
        clear=("Press the red button, at the top left.",),
    ),
    Check(
        question="What do they think already?",
        unclear="You don\u2019t need to close your apps.",
        clear=("Open apps don\u2019t drain the battery,", "so you don\u2019t need to close them."),
    ),
    Check(
        question="Which word did I leave out?",
        unclear="Do we still have her spare?",
        clear=("Do we still have her spare key?",),
    ),
    Check(
        question="Have I said what it\u2019s for?",
        unclear="Put the big plant outside.",
        clear=("Put the big plant outside,", "so that it gets some rain."),
    ),
)
# Where the first check starts, and how far down the next one is.
FIRST, DOWN = 368.0, 140.0


def questions(root: Path) -> str:
    """The page for the wall. Its question is as large as the page allows."""
    out = lines(-2, 94, ["What did", "they hear?"], 114, INK, weight=Weight.BOLD, gap=0.98)
    out += text(2, 262, "Ask them to tell you.", 38, EMBER, weight=Weight.BOLD)
    out += line(2, 290, 598, 290, SLATE, 2)
    out += text(2, 326, "And before you send it:", 24, TEAL, weight=Weight.BOLD)
    for i, check in enumerate(CHECKS):
        y = FIRST + i * DOWN
        out += text(2, y, check.question, 26, INK, weight=Weight.BOLD)
        out += text(2, y + 36, "UNCLEAR", 15, EMBER, weight=Weight.BOLD)
        out += text(112, y + 36, check.unclear, 22, INK)
        out += text(2, y + 68, "CLEAR", 15, TEAL, weight=Weight.BOLD)
        out += lines(112, y + 68, list(check.clear), 22, INK, gap=1.25)
    return svg(600, 912, out)


# The picture of each chapter, by the chapter's number. A tapped tune is nothing to look at, and
# neither is a file that has gone, so chapters 2 and 13 have none.
TALK_OPENERS: dict[int, Draw] = {
    1: cannon,
    3: open_novel,
    4: page_on_the_wall,
    5: cold_glass,
    6: charges,
    7: chess,
    8: key_on_tag,
    9: fuel_gauges,
    10: eggs,
    11: fridge,
    12: unheard,
    14: ball_in_the_air,
    15: filter_box,
}
TALK_PHOTOS: dict[int, str] = {16: "victory-1890s.jpg"}
