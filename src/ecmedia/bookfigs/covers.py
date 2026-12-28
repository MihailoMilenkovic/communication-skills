"""The book's cover: a clean line map, laid over the real streets of central London.

The streets, the river and the parks come from OpenStreetMap (see `london`).
The lines and the stations are our own drawing, in our own colours, and are
not the lines of the Underground. The page is 1000 x 1414 units, the shape of
A5. `Skin` holds the two ways to colour it, and `SKIN` is the one in use.
"""

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.draw import Anchor, Draw, Weight, circle, path, rect, text
from ecmedia.london import HEIGHT, TOP, WIDTH, Road, load


class Titles(BaseModel):
    """The words on the cover; `lines` is the title as it breaks there."""

    model_config = ConfigDict(frozen=True)

    lines: tuple[str, ...]
    subtitle: str

    @property
    def title(self) -> str:
        return " ".join(self.lines)


BOOK = Titles(
    lines=("The Faithful", "Map"),
    subtitle="How good visualizations show only what matters",
)


# The book is by both of them. An AI can't hold a copyright, so that is his alone.
HOLDER = "Mihailo Milenkovi\u0107"
AUTHORS = f"{HOLDER} & Claude"
# Three millimetres round the page, which the printer cuts away: 1000 units are 148 mm.
BLEED = 21


def front(ground: str, *parts: str) -> str:
    """A front cover, with its ground and its art out to the edge of the bleed."""
    wide, high = WIDTH + 2 * BLEED, HEIGHT + 2 * BLEED
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-BLEED} {-BLEED} {wide} {high}" '
        f'width="{wide}" height="{high}" font-family="Noto Sans, sans-serif">'
        + rect(-BLEED, -BLEED, wide, high, ground, rx=0)
        + "".join(parts)
        + "</svg>\n"
    )


class Skin(StrEnum):
    """The cover by day and by night."""

    LIGHT = "light"
    DARK = "dark"


class Palette(BaseModel):
    """The colours of one skin."""

    model_config = ConfigDict(frozen=True)

    ground: str
    roads: dict[Road, str]
    water: str
    park: str
    title: str
    subtitle: str
    station: str


PALETTES: dict[Skin, Palette] = {
    Skin.LIGHT: Palette(
        ground="#f3ead7",
        roads={Road.SMALL: "#cdbfa4", Road.MIDDLE: "#b9a888", Road.MAIN: "#a08d69"},
        water="#b9d3d8",
        park="#dbe0bd",
        title="#0b1a2c",
        subtitle="#4a5563",
        station="#ffffff",
    ),
    Skin.DARK: Palette(
        ground="#0b1a2c",
        roads={Road.SMALL: "#24405a", Road.MIDDLE: "#31526f", Road.MAIN: "#416585"},
        water="#123a55",
        park="#10293a",
        title="#fbf6ea",
        subtitle="#a9bccb",
        station="#fbf6ea",
    ),
}

ROAD_WIDTH: dict[Road, float] = {Road.SMALL: 1.3, Road.MIDDLE: 2.4, Road.MAIN: 3.6}


class Line(BaseModel):
    """One line of the map: its corners, its small stations, and its colour in each skin."""

    model_config = ConfigDict(frozen=True)

    corners: tuple[tuple[int, int], ...]
    stops: tuple[tuple[int, int], ...]
    colour: dict[Skin, str]


# In drawing order: a later line passes over an earlier one.
LINES: tuple[Line, ...] = (
    Line(
        corners=((100, 1450), (100, 504), (274, 330)),
        stops=((100, 1110), (215, 389)),
        colour={Skin.LIGHT: "#17757a", Skin.DARK: "#6fd6cf"},
    ),
    Line(
        corners=(
            (140, 330), (140, 464), (255, 579), (255, 770), (480, 995), (600, 1115), (600, 1450),
        ),
        stops=((200, 524), (330, 845), (600, 1290)),
        colour={Skin.LIGHT: "#0b1a2c", Skin.DARK: "#fbf6ea"},
    ),
    Line(
        corners=((780, 330), (842, 392), (842, 900), (600, 1142), (600, 1450)),
        stops=((842, 450), (842, 565), (770, 972), (690, 1052)),
        colour={Skin.LIGHT: "#e9a400", Skin.DARK: "#ffd166"},
    ),
    Line(
        corners=((-30, 748), (100, 878), (217, 995), (600, 995), (695, 900), (1040, 900)),
        stops=((300, 995), (600, 995), (940, 900)),
        colour={Skin.LIGHT: "#6a4fb3", Skin.DARK: "#9b8cff"},
    ),
    Line(
        corners=((-30, 1008), (208, 770), (320, 770), (410, 680), (410, 390), (350, 330)),
        stops=((208, 770), (320, 770), (410, 520)),
        colour={Skin.LIGHT: "#d1495b", Skin.DARK: "#ff8fa3"},
    ),
    Line(
        corners=((-30, 680), (842, 680), (930, 592), (1040, 592)),
        stops=((520, 680), (700, 680)),
        colour={Skin.LIGHT: "#ff5a1f", Skin.DARK: "#ff6b35"},
    ),
)  # fmt: skip

# Where lines meet, and you can change.
CHANGES = ((100, 680), (255, 680), (410, 680), (842, 680), (100, 878), (140, 464), (255, 770),
           (372, 887), (480, 995), (842, 900), (600, 1142), (930, 592))  # fmt: skip


def _shape(points: list[int], end: str = "") -> str:
    pairs = zip(points[::2], points[1::2], strict=True)
    return "M" + "L".join(f"{x} {y}" for x, y in pairs) + end


def _streets(root: Path, look: Palette) -> str:
    london = load(root)
    out = path("".join(_shape(p, "Z") for p in london.parks), look.park, "none", 0)
    out += path("".join(_shape(w, "Z") for w in london.water), look.water, "none", 0)
    for size in (Road.SMALL, Road.MIDDLE, Road.MAIN):
        d = "".join(_shape(line) for line in london.roads[size])
        out += path(d, "none", look.roads[size], ROAD_WIDTH[size])
    return out


def _lines(skin: Skin, look: Palette) -> str:
    """The lines, each with a gap of ground on both sides that keeps it clear of the streets."""
    drawn = [(_shape([v for corner in k.corners for v in corner]), k.colour[skin]) for k in LINES]
    out = "".join(path(d, "none", look.ground, 27) for d, _ in drawn)
    out += "".join(path(d, "none", colour, 17) for d, colour in drawn)
    for k in LINES:
        out += "".join(circle(x, y, 7.5, look.station, look.ground, 4) for x, y in k.stops)
    return out + "".join(circle(x, y, 15, look.station, look.ground, 7) for x, y in CHANGES)


def draw_cover(root: Path, words: Titles, skin: Skin) -> str:
    """The whole cover, with the title on a plain field above the map."""
    look = PALETTES[skin]
    # The data stops just past the page, so the streets are a little larger, to fill the bleed.
    grow = 1 + 2 * BLEED / WIDTH
    out = f'<g transform="translate({-BLEED} {-BLEED}) scale({grow:g})">{_streets(root, look)}</g>'
    out += _lines(skin, look)
    out += rect(-BLEED, -BLEED, WIDTH + 2 * BLEED, TOP + BLEED, look.ground, rx=0)
    for i, row in enumerate(words.lines):
        out += text(62, 120 + i * 108, row, 106, look.title, weight=Weight.BOLD)
    below = 120 + (len(words.lines) - 1) * 108 + 74
    out += text(66, below, words.subtitle, 27, look.subtitle)
    out += text(938, below - 74, AUTHORS, 27, look.title, Anchor.END, Weight.BOLD)
    return front(look.ground, out)


# The skin that the book uses.
SKIN = Skin.LIGHT


def cover(root: Path) -> str:
    return draw_cover(root, BOOK, SKIN)


FIGURES: dict[str, Draw] = {"cover.svg": cover}
