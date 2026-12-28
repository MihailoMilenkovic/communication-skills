"""The picture that opens each chapter, and the page of questions at the end.

Each opener is 300 x 318 units, or 74 x 78 mm. `template.typ` sets it to the right of the chapter's
number and title, clear of the fold. Its upper left corner lies under the end of the title, so that
corner stays empty. It shows one true thing from the story. A chapter whose story has no such thing
has no picture, and `MAP_PHOTOS` and `TALK_PHOTOS` name the old prints and photographs in `scans/`.
"""

from collections.abc import Callable
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.cockpit import Knobs, controls
from ecmedia.bookfigs.draw import EMBER, INK, SLATE, TEAL, Draw, Weight, line, lines, svg, text
from ecmedia.bookfigs.junction import junction
from ecmedia.bookfigs.making import half_built_ducks
from ecmedia.bookfigs.pocketmap import pocket_map
from ecmedia.bookfigs.signs import BLUE, board, lettered, map_board
from ecmedia.bookfigs.streetpump import pump
from ecmedia.bookfigs.teacup import teacup
from ecmedia.bookfigs.valve import dark_lamp
from ecmedia.bookfigs.view import View, shadow

# The box of an opener. A unit is 148/600 of a millimetre.
OPENER_WIDTH, OPENER_HEIGHT = 300, 318


def band(*parts: str) -> str:
    """The picture of an opener, on white, whole and inside its box."""
    return svg(OPENER_WIDTH, OPENER_HEIGHT, *parts)


def folded_map(root: Path) -> str:
    """A pocket map of an underground, half open."""
    return band(pocket_map(View(scale=8.77, cx=119, cy=126)))


def spoon(root: Path) -> str:
    """The spoon that melted in the tea."""
    return band(teacup(View(scale=12.3, cx=175, cy=255)))


def street_pump(root: Path) -> str:
    """The pump in Broad Street."""
    view = View(scale=41.64, cx=93, cy=281)
    things = pump(0, 0)
    return band(view.draw(shadow(things), things))


def road(root: Path) -> str:
    """The junction, with the sign that has its shape."""
    return band(junction(View(scale=6.76, cx=226, cy=158)))


def two_switches(root: Path) -> str:
    """Chapanis's knobs on their panel."""
    return band(controls(View(scale=17.25, cx=107, cy=143), Knobs.TOLD_APART))


def half_built(root: Path) -> str:
    """The first three steps of the duck, side by side."""
    return band(half_built_ducks(15.4, 50, 184))


# A picture on the page of questions, centred at (x, y) and about 120 units wide.
Emblem = Callable[[float, float], str]


class WallPage(BaseModel):
    """The last page of The Faithful Map: a question for afterwards, and four for before.

    Each of the four has a picture, the question, and one example that makes sense by itself.
    """

    model_config = ConfigDict(frozen=True)

    asked: tuple[str, ...]
    act: str
    heading: str
    before: tuple[tuple[Emblem, tuple[str, ...], tuple[str, ...]], ...]


def fine_view(scale: float, x: float, y: float) -> View:
    """A view for a small picture, with thinner lines."""
    return View(scale=scale, cx=x, cy=y, outer=1.1, inner=0.6)


def small_map(x: float, y: float) -> str:
    return pocket_map(fine_view(4.5, x - 24, y - 40))


def small_sign(x: float, y: float) -> str:
    view = fine_view(12.6, x - 38, y + 26)
    things = board(BLUE)
    return view.draw(shadow(things), things) + lettered(view, map_board())


def small_pump(x: float, y: float) -> str:
    view = fine_view(18.5, x, y + 56)
    things = pump(0, 0)
    return view.draw(shadow(things), things)


def small_lamp(x: float, y: float) -> str:
    return dark_lamp(fine_view(15.0, x - 6, y + 22))


MAP_WALL = WallPage(
    asked=("What do", "they see?"),
    act="Watch somebody use it.",
    heading="And before you hang it up:",
    before=(
        (
            small_map,
            ("What will they do with it,", "and what can I leave out?"),
            (
                "Passengers change trains, so the",
                "Tube map shows stations and",
                "leaves out the streets.",
            ),
        ),
        (
            small_sign,
            ("Could it have the shape", "of the thing itself?"),
            ("A motorway sign is a small", "map of the junction ahead."),
        ),
        (
            small_pump,
            ("What could I sort it by,", "so the answer shows?"),
            (
                "Deaths from cholera, put on a map",
                "in 1855, lay around one pump.",
                "A list by date hadn\u2019t shown that.",
            ),
        ),
        (
            small_lamp,
            ("How would I find out", "that it\u2019s wrong?"),
            (
                "A lamp in a nuclear plant went out",
                "while the valve was stuck open.",
                "It only showed the power.",
            ),
        ),
    ),
)


# How much larger the four pictures are than their emblems, and the room for each.
LARGER, ACROSS, DOWN = 1.12, 306.0, 284.0


def wall_page(page: WallPage) -> Draw:
    """The page for the wall. Its question is as large as the page allows."""

    def draw(root: Path) -> str:
        out = lines(-2, 94, list(page.asked), 114, INK, weight=Weight.BOLD, gap=0.98)
        out += text(2, 262, page.act, 38, EMBER, weight=Weight.BOLD)
        out += line(2, 290, 598, 290, SLATE, 2)
        out += text(2, 326, page.heading, 24, TEAL, weight=Weight.BOLD)
        for i, (emblem, rows, example) in enumerate(page.before):
            x, y = (i % 2) * ACROSS, 346 + (i // 2) * DOWN
            out += f'<g transform="translate({x + 110:g} {y + 84:g}) scale({LARGER})">'
            out += emblem(0, 0) + "</g>"
            out += lines(x + 2, y + 178, list(rows), 21.5, INK, weight=Weight.BOLD, gap=1.24)
            out += lines(x + 2, y + 230, list(example), 16.5, INK, gap=1.3)
        return svg(600, 912, out)

    return draw


# The picture of each chapter of The Faithful Map, by the chapter's number.
MAP_OPENERS: dict[int, Draw] = {
    1: folded_map,
    4: road,
    6: two_switches,
    7: half_built,
    8: street_pump,
    9: spoon,
}
MAP_PHOTOS: dict[int, str] = {
    2: "minard-moscow.jpg",
    3: "paris-1900.jpg",
    5: "hunminjeongeum-1446.jpg",
    10: "kepler-1597.jpg",
    11: "three-mile-island-lamps.jpg",
}


def opener_figures(openers: dict[int, Draw]) -> dict[str, Draw]:
    return {f"opener-{n:02d}.svg": draw for n, draw in openers.items()}
