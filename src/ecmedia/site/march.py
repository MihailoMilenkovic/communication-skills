"""Minard's chart of Napoleon's march on Moscow, redrawn from its own outline.

`march.json` holds the outline of the two bands and three of the rivers, traced from the chart of
1869 in its own units, so the steps and the corners are Minard's. A band is as wide as the army is
large: 164 units where 422,000 men cross the Niemen, and 39 units for the 100,000 in Moscow. The
towns stand where he wrote them, with their English names. His chart of the cold on the way back
is left out, and the page says so.
"""

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.site.data_files import csv_text

DATA = Path("media/site/elegance/data/march.json")
# The part of the chart that shows: under Minard's title, and above his chart of the cold.
LEFT, TOP, WIDTH, HEIGHT = 0, 96, 2003, 600

type Point = tuple[float, float]
type Shape = tuple[Point, ...]


class March(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    advance: tuple[Shape, ...]
    retreat: tuple[Shape, ...]
    rivers: tuple[Shape, ...]


class Way(StrEnum):
    THERE = "there"
    BACK = "back"


class Note(BaseModel):
    """A few words on the chart."""

    model_config = ConfigDict(frozen=True)

    at: Point
    text: str
    # `men` is a number of men.
    kind: str
    anchor: str = "start"
    # Whether the army passes it on the way to Moscow or on the way back.
    way: Way = Way.THERE

    @property
    def when(self) -> str:
        """When the army gets there: 0 to 1 on the way to Moscow, and 1 to 2 on the way back."""
        along = (self.at[0] - LEFT) / WIDTH
        return f"--when:{along if self.way is Way.THERE else 2 - along:.2f}"


NOTES = (
    Note(at=(166, 482), text="422,000 men", kind="men"),
    Note(at=(1905, 118), text="100,000 in Moscow", kind="men", anchor="end"),
    Note(at=(150, 612), text="10,000 come back", kind="men", way=Way.BACK),
    Note(at=(1010, 384), text="175,000", kind="men", anchor="middle"),
    Note(
        at=(860, 668),
        text="50,000 reach the Berezina, 28,000 get away",
        kind="men",
        anchor="start",
        way=Way.BACK,
    ),
    Note(at=(330, 520), text="Vilnius", kind="town", anchor="middle"),
    Note(at=(20, 366), text="Niemen", kind="river"),
    Note(at=(664, 520), text="Berezina", kind="river", way=Way.BACK),
    Note(at=(800, 296), text="Polotsk", kind="town"),
    Note(at=(980, 324), text="Vitebsk", kind="town"),
    Note(at=(1200, 466), text="Smolensk", kind="town", anchor="middle"),
    Note(at=(1660, 262), text="Mozhaisk", kind="town", anchor="middle"),
    Note(at=(1880, 398), text="Maloyaroslavets", kind="town", anchor="middle", way=Way.BACK),
    Note(at=(566, 622), text="Maladzyechna", kind="town", anchor="middle", way=Way.BACK),
)

# A phone turns the chart by a quarter, so that the way to Moscow goes down, and has its own notes.
# `at` is the upper left corner of the text, on the chart as it stands.
TURNED = (
    Note(at=(24, 366), text="Niemen", kind="river"),
    Note(at=(290, 552), text="422,000 men", kind="men"),
    Note(at=(364, 540), text="Vilnius", kind="town"),
    Note(at=(280, 687), text="10,000<br>come back", kind="men", way=Way.BACK),
    Note(at=(700, 690), text="Berezina", kind="river", way=Way.BACK),
    Note(
        at=(896, 690),
        text="50,000<br>reach the<br>river, and<br>28,000<br>get away",
        kind="men",
        way=Way.BACK,
    ),
    Note(at=(780, 312), text="Polotsk", kind="town"),
    Note(at=(944, 330), text="Vitebsk", kind="town"),
    Note(at=(988, 330), text="175,000 men", kind="men"),
    Note(at=(1180, 408), text="Smolensk", kind="town"),
    Note(at=(1735, 210), text="Mozhaisk", kind="town"),
    Note(at=(1860, 560), text="Maloyaroslavets", kind="town", way=Way.BACK),
    Note(at=(1948, 406), text="100,000 in Moscow", kind="men"),
)


# Where each number stands on Minard's chart: the place, the way, and the men.
MEN = (
    ("At the Niemen", "to Moscow", 422_000),
    ("Near Vitebsk", "to Moscow", 175_000),
    ("In Moscow", "to Moscow", 100_000),
    ("Before the Berezina", "back", 50_000),
    ("After the Berezina", "back", 28_000),
    ("At the Niemen", "back", 10_000),
)


def men_csv() -> str:
    source = "C. J. Minard, 1869, read from his chart. These are the numbers that the website shows"
    return csv_text(("place", "way", "men"), MEN, source)


def load_march(root: Path) -> March:
    return March.model_validate_json((root / DATA).read_text(encoding="utf-8"))


def _path(shape: Shape, end: str) -> str:
    return "M" + "L".join(f"{x:g} {y:g}" for x, y in shape) + end


def march_svg(march: March) -> str:
    def band(name: str, shapes: tuple[Shape, ...]) -> str:
        return f'<path class="{name}" d="{"".join(_path(s, "Z") for s in shapes)}"/>'

    rivers = "".join(f'<path class="water" d="{_path(s, "")}"/>' for s in march.rivers)
    notes = "".join(
        f'<text class="{n.kind}" style="{n.when}" x="{n.at[0]:g}" y="{n.at[1]:g}" '
        f'text-anchor="{n.anchor}">'
        f"{n.text}</text>"
        for n in NOTES
    )
    return (
        f'<svg class="march" viewBox="{LEFT} {TOP} {WIDTH} {HEIGHT}" role="img" aria-label="'
        "A tan band runs from the river Niemen in the west to Moscow in the east. It is widest at "
        "the start, for 422,000 men, and a quarter as wide in Moscow. A black band runs back, "
        'gets thinner, and is a thin line at the river, for 10,000 men.">'
        f"{band('advance', march.advance)}{band('retreat', march.retreat)}{rivers}{notes}</svg>"
    )


def turned_html() -> str:
    """The notes of the turned chart, each at its share of the picture's width and height."""
    return "".join(
        f'<p class="turned {n.kind}" style="left:{100 * (1 - (n.at[1] - TOP) / HEIGHT):.1f}%;'
        f'top:{100 * (n.at[0] - LEFT) / WIDTH:.1f}%;{n.when}">{n.text}</p>'
        for n in TURNED
    )


def words(root: Path) -> dict[str, str]:
    return {"march": march_svg(load_march(root)), "march_turned": turned_html()}
