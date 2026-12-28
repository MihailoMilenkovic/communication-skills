"""Figures: the Spore ring, Minard's march, a transit map, a pencil test."""

import itertools
from pathlib import Path

from ecmedia.bookfigs.draw import (
    BODY,
    FAINT,
    INK,
    MUTED,
    RED,
    TEAL,
    WHITE,
    Draw,
    Weight,
    circle,
    line,
    lines,
    path,
    rect,
    svg,
    text,
)
from ecmedia.london import Road, load

# A tan band for the advance, as Minard had it, and orange for the retreat (his was black).


# Minard's drawing, traced from a scan of his print (Wikimedia Commons, `Minard.png`), in the scan's
# own pixels. The tan band is his army on the way in, with its steps and its two branches; the black
# one is the way back.
WAY_IN = (
    (86, 408), (193, 376), (214, 369), (218, 245), (229, 245), (226, 386), (351, 402), (511, 276),
    (800, 310), (798, 322), (524, 296), (368, 420), (459, 396), (468, 398), (553, 374), (562, 376),
    (646, 352), (671, 356), (764, 346), (776, 350), (849, 342), (859, 348), (933, 338), (974, 338),
    (1179, 414), (1201, 420), (1398, 350), (1578, 182), (1697, 214), (1727, 232), (1915, 138),
    (1934, 169), (1731, 276), (1601, 240), (1408, 418), (1206, 492), (1199, 492), (963, 406),
    (950, 414), (862, 424), (860, 428), (782, 440), (780, 446), (675, 462), (672, 468), (595, 482),
    (584, 490), (498, 514), (493, 522), (358, 558), (220, 540), (142, 564),
)  # fmt: skip
WAY_BACK = (
    (763, 617), (787, 618), (869, 596), (885, 594), (1034, 528), (1043, 528), (1234, 490),
    (1407, 424), (1543, 344), (1681, 280), (1692, 282), (1876, 328), (1890, 320), (1899, 172),
    (1937, 172), (1926, 339), (1881, 364), (1680, 316),
    (1552, 376), (1545, 368), (1413, 440), (1237, 504), (1231, 500), (1044, 540), (1036, 540),
    (888, 602), (884, 610), (789, 638), (763, 634),
)  # fmt: skip
# The last stretch, too thin for an outline: a point of the way, and the men who left it westward.
LAST_STRETCH = ((763, 625, 28000), (639, 551, 12000), (565, 591, 14000), (496, 570, 8000),
                (350, 561, 4000), (254, 565, 4000), (186, 567, 10000), (139, 568, 0))  # fmt: skip
# The two columns that came back by themselves: (from, to, men).
REJOINED = (((210, 240), (185, 566), 6000), ((797, 323), (883, 600), 30000))
# The width of one man, in pixels of the scan.
MAN = 3.8 / 10000
RIVERS = (
    ((78, 394), (107, 378), (125, 381), (131, 398), (157, 400), (175, 420), (189, 463), (182, 499),
     (210, 520), (221, 566), (210, 620), (203, 649), (227, 677), (212, 700)),
    ((757, 521), (786, 534), (815, 549), (833, 577), (834, 620), (836, 656), (856, 685),
     (859, 700)),
)  # fmt: skip
# (x, y, words): Minard's own numbers of men for the main places, each beside its place on the band.
MEN_IN = (
    (30, 330, "422,000"), (268, 352, "400,000"), (372, 262, "60,000"), (872, 312, "175,000"),
    (1186, 362, "145,000"),
)  # fmt: skip
MEN_BACK = (
    (1950, 270, "100,000"), (1470, 474, "55,000"), (1306, 536, "37,000"), (1106, 592, "24,000"),
    (940, 648, "20,000"), (694, 712, "50,000"), (560, 668, "28,000"), (420, 640, "12,000"),
    (246, 628, "4,000"),
)  # fmt: skip
TOWNS = (
    (356, 484, "Vilnius"), (836, 400, "Vitebsk"), (1180, 316, "Smolensk"), (1640, 110, "MOSCOW"),
)  # fmt: skip


def _outline(points: tuple[tuple[int, int], ...]) -> str:
    return "M" + " L".join(f"{x},{y}" for x, y in points) + " Z"


def minard_band() -> str:
    """The band and the rivers, traced from his print, in the scan's own pixels moved to (0, 0)."""
    out = ""
    for river in RIVERS:
        d = "M" + " L".join(f"{x},{y}" for x, y in river)
        out += path(d, "none", "#6b93a5", 3)
    for (x1, y1), (x2, y2), men in REJOINED:
        out += line(x1, y1, x2, y2, INK, max(3.0, men * MAN))
    out += path(_outline(WAY_IN), "#cf9f8e", "none", 0) + path(_outline(WAY_BACK), INK, "none", 0)
    for (x1, y1, men), (x2, y2, _) in itertools.pairwise(LAST_STRETCH):
        out += line(x1, y1, x2, y2, INK, men * MAN)
    return f'<g transform="translate(4 -54)">{out}</g>'


def minard(root: Path) -> str:
    """Minard's band of men, traced from his print, with his numbers and without the cold.

    It is 2136 units wide and prints nearly across the paper, so 42 units are about 8 points.
    """
    out = ""
    for men_there, colour in ((MEN_IN, "#7a3d2e"), (MEN_BACK, INK)):
        out += "".join(text(x, y, words, 42, colour) for x, y, words in men_there)
    out += "".join(text(x, y, name, 42, INK, italic=True) for x, y, name in TOWNS)
    out += text(872, 716, "the Berezina", 42, INK, italic=True)
    out += text(0, 690, "10,000", 52, INK, weight=Weight.BOLD) + text(0, 736, "cross back", 42, INK)
    return svg(2136, 700, minard_band(), f'<g transform="translate(4 -54)">{out}</g>')


STATIONS_GEO: dict[str, tuple[float, float]] = {
    "Market": (40, 150), "Mill": (95, 122), "Bridge": (150, 108), "Harbour": (205, 128),
    "Wharf": (254, 158),
    "North": (165, 22), "College": (140, 62), "Castle": (62, 182), "Fields": (75, 240),
    "Park": (150, 205), "Docks": (238, 222),
}  # fmt: skip
STATIONS_MAP: dict[str, tuple[float, float]] = {
    "Market": (320, 110), "Mill": (376, 110), "Bridge": (432, 110), "Harbour": (488, 110),
    "Wharf": (538, 110),
    "North": (432, 20), "College": (432, 65), "Castle": (432, 155), "Fields": (432, 200),
    "Park": (492, 155), "Docks": (540, 155),
}  # fmt: skip
TRANSIT_LINES = [
    (RED, ["Market", "Mill", "Bridge", "Harbour", "Wharf"]),
    ("#2563eb", ["North", "College", "Bridge", "Castle", "Fields"]),
    (TEAL, ["Castle", "Park", "Docks"]),
]
INTERCHANGES = {"Bridge", "Castle"}


def transit(root: Path) -> str:
    """An invented city, drawn twice: by its geography, and as a schematic like Beck's."""
    straight_river = path("M318,72 H396 L412,88 H560", "none", "#bfdbfe", 10)
    river = path("M0,85 C60,70 90,100 150,88 S240,60 290,75", "none", "#bfdbfe", 10)

    def network(stations: dict[str, tuple[float, float]], smooth: bool) -> str:
        out = ""
        for colour, names in TRANSIT_LINES:
            pts = [stations[n] for n in names]
            out += path(
                "M" + " L".join(f"{px},{py}" for px, py in pts), "none", colour, 5 if smooth else 6
            )
        for name, (px, py) in stations.items():
            if name in INTERCHANGES:
                out += circle(px, py, 7, WHITE, INK, 2.5)
            else:
                out += circle(px, py, 3.5, WHITE, INK, 1.5)
            below = {"Castle": 22}.get(name, -8) if smooth else -8
            # Market's own line runs up to the right, so its label stands to the left.
            right = (
                {"Market": -36, "Mill": -14, "Castle": -42, "College": 14}.get(name, 8)
                if smooth
                # At the end of its line a name stands after the last station.
                else {"Wharf": 10, "Docks": 10}.get(name, 8)
            )
            if not smooth and name in ("Wharf", "Docks"):
                below = 5
            out += text(px + right, py + below, name, 13.5, BODY)
        return out

    walk = line(40, 150, 62, 182, RED, 2, "2 3") + lines(
        0, 170, ["3 min", "walk"], 13.5, RED, weight=Weight.BOLD
    )
    far = lines(
        330, 232, ["Market to Castle:", "3 stops and a change"], 13.5, RED, weight=Weight.BOLD
    )
    titles = (
        text(10, 290, "Where they are", 14, INK, weight=Weight.BOLD)
        + text(10, 306, "true distances, hard to follow", 13.5, MUTED)
        + text(330, 290, "In Beck's style", 14, INK, weight=Weight.BOLD)
        + text(330, 306, "lines and changes, no distances", 13.5, MUTED)
    )
    divider = line(305, 10, 305, 300, FAINT, 1.5)
    return svg(
        600,
        315,
        river,
        network(STATIONS_GEO, True),
        walk,
        divider,
        straight_river,
        network(STATIONS_MAP, False),
        far,
        titles,
    )


# The part of the cover's London that `two_rivers` shows, in the units of `ecmedia.london`.
VIEW_TOP, VIEW_TALL = 640, 764
WATER = "#8fbfca"
# The middle of the Thames, with its bends taken out as Beck took them out.
SQUARED = "M1040,836 H560 L384,1012 V1236 L244,1376 H-40"
# Somebody who has just come up the stairs, south of the river on both drawings.
STAIRS = (640, 1000)


def two_rivers(root: Path) -> str:
    """The Thames among the streets of London, and the same bend with its corners squared."""
    london = load(root)

    def shape(points: list[int]) -> str:
        return "M" + "L".join(f"{x} {y}" for x, y in zip(points[::2], points[1::2], strict=True))

    def view(x: float, inside: str) -> str:
        x1, y1 = STAIRS
        you = circle(x1, y1, 26, RED, WHITE, 8)
        return (
            f'<svg x="{x:g}" y="0" width="290" height="221.6" '
            f'viewBox="0 {VIEW_TOP} 1000 {VIEW_TALL}">'
            + rect(0, VIEW_TOP, 1000, VIEW_TALL, "#f3ead7", rx=0)
            + inside
            + you
            + "</svg>"
        )

    water = path("".join(shape(w) + "Z" for w in london.water), WATER, "none", 0)
    streets = "".join(
        path("".join(shape(way) for way in london.roads[size]), "none", colour, width)
        for size, colour, width in (
            (Road.SMALL, "#d6c9ae", 1.5),
            (Road.MIDDLE, "#b9a888", 3),
            (Road.MAIN, "#a08d69", 5),
        )
    )
    out = view(0, water + streets) + view(310, path(SQUARED, "none", WATER, 74))
    out += text(0, 244, "The Thames in the middle of London", 14, INK, weight=Weight.BOLD)
    return svg(600, 250, out, text(310, 244, "What the map needs of it", 14, INK,
                                  weight=Weight.BOLD))  # fmt: skip


FIGURES: dict[str, Draw] = {
    "two-rivers.svg": two_rivers,
    "minard.svg": minard,
    "transit.svg": transit,
}
