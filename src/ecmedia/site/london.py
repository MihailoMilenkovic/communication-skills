"""The picture that opens the website: our own train lines over the real streets of London.

The streets are those of the book's cover (`ecmedia.london`), and so are the lines and the
colors. The streets and the lines are two files of the same size, one over the other, so the style
sheet can fade the streets and leave the lines. That way one picture shows both what a train map
draws and what it leaves out. The lines are our own, not those of the Underground.
"""

from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.london import TOP, WIDTH, Road, load

# The part of the cover's page that shows. It starts where the street data starts.
HEIGHT = 780
# The page's own cream, for the gaps around the lines.
GROUND, WATER, PARK = "#fbf6ea", "#b9d3d8", "#dbe0bd"
ROADS: dict[Road, tuple[str, float]] = {
    Road.SMALL: ("#bfae8e", 1.4),
    Road.MIDDLE: ("#a8956f", 2.6),
    Road.MAIN: ("#8f7a52", 4.0),
}

type Point = tuple[int, int]


class Line(BaseModel):
    """One train line: its corners, its small stops, and its color."""

    model_config = ConfigDict(frozen=True)

    corners: tuple[Point, ...]
    stops: tuple[Point, ...]
    color: str


# In drawing order: a later line passes over an earlier one. The numbers are places on the cover.
LINES = (
    Line(
        corners=((100, 1200), (100, 504), (274, 330)),
        stops=((100, 1090), (215, 389)),
        color="#17757a",
    ),
    Line(
        corners=((140, 330), (140, 464), (255, 579), (255, 770), (600, 1115), (600, 1200)),
        stops=((200, 524), (330, 845)),
        color="#0b1a2c",
    ),
    Line(
        corners=((780, 330), (842, 392), (842, 900), (542, 1200)),
        stops=((842, 450), (842, 565), (770, 972), (690, 1052)),
        color="#e9a400",
    ),
    Line(
        corners=((-30, 748), (217, 995), (600, 995), (695, 900), (1040, 900)),
        stops=((300, 995), (600, 995), (940, 900)),
        color="#6a4fb3",
    ),
    Line(
        corners=((-30, 1008), (208, 770), (320, 770), (410, 680), (410, 390), (350, 330)),
        stops=((208, 770), (320, 770), (410, 520)),
        color="#d1495b",
    ),
    Line(
        corners=((-30, 680), (842, 680), (930, 592), (1040, 592)),
        stops=((520, 680), (700, 680)),
        color="#ff5a1f",
    ),
)
# Where lines meet.
CHANGES = ((100, 680), (255, 680), (410, 680), (842, 680), (100, 878), (140, 464), (255, 770),
           (372, 887), (480, 995), (842, 900), (930, 592))  # fmt: skip


def _shape(points: list[int], end: str = "") -> str:
    pairs = zip(points[::2], points[1::2], strict=True)
    return "M" + "L".join(f"{x} {y}" for x, y in pairs) + end


def _streets(root: Path) -> str:
    london = load(root)
    areas = "".join(
        f'<path d="{"".join(_shape(s, "Z") for s in shapes)}" fill="{color}"/>'
        for shapes, color in ((london.parks, PARK), (london.water, WATER))
    )
    return areas + "".join(
        f'<path d="{"".join(_shape(s) for s in london.roads[size])}" fill="none" '
        f'stroke="{color}" stroke-width="{width}" stroke-linejoin="round"/>'
        for size, (color, width) in ROADS.items()
    )


def _lines() -> str:
    """The lines, each with a gap of paper on both sides that keeps it clear of the streets."""

    def drawn(line: Line, color: str, width: int) -> str:
        corners = " ".join(f"{x},{y}" for x, y in line.corners)
        return (
            f'<polyline points="{corners}" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linejoin="round"/>'
        )

    def stop(place: Point, radius: float, gap: int) -> str:
        x, y = place
        return (
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="#fff" stroke="{GROUND}" '
            f'stroke-width="{gap}"/>'
        )

    return "".join(
        [
            *(drawn(line, GROUND, 28) for line in LINES),
            *(drawn(line, line.color, 18) for line in LINES),
            *(stop(place, 7.5, 4) for line in LINES for place in line.stops),
            *(stop(place, 15, 7) for place in CHANGES),
        ]
    )


def _picture(drawing: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {TOP} {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}">{drawing}</svg>'
    )


def streets_svg(root: Path) -> str:
    """The streets, the river and the parks, with the credit that their license asks for."""
    return _picture(
        "<!-- (c) OpenStreetMap contributors, under the Open Database License: "
        f"https://www.openstreetmap.org/copyright -->{_streets(root)}"
    )


def lines_svg() -> str:
    """The train lines, on nothing."""
    return _picture(_lines())
