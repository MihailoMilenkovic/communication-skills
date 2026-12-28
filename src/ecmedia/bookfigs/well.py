"""Figure: what lay under the pavement in Broad Street, as a flat section.

The lengths are in feet. The gap between the cesspool and the well is less than 3 feet, as the
committee found it. The well went down 28 feet or more (John Snow), and the drawing stops before
10. The width of the well and the size of the cesspool are our own guess. We look from the street at
the front of the house, with the ground in front of it cut away.
"""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    INK,
    WHITE,
    Anchor,
    Draw,
    Weight,
    arrow,
    line,
    lines,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.streetpump import POST

FOOT, LEFT, GROUND = 27.0, 0.0, 268.0
BRICK, MORTAR = "#c98a6e", "#a96a50"
STONE, EARTH, DEEP_EARTH = "#dfe4e9", "#e6d8b9", "#d8c69f"
IRON, WATER, SLUDGE, WET = "#4d5864", "#a9d3de", "#6b5030", "#b08d57"
# (left, right, top, bottom) in feet, down from the pavement.
HOUSE = (0.8, 11.2)
POOL = (4.6, 9.4, 1.4, 7.0)
SHAFT = (12.4, 18.0)
LINING, FLOOR, LEVEL = 0.75, 10.2, 6.2
CENTRE = (SHAFT[0] + SHAFT[1]) / 2


def _box(x0: float, x1: float, top: float, bottom: float, fill: str, width: float = 1.3) -> str:
    """A rectangle in feet; what is over the pavement has a negative `top`."""
    return rect(
        LEFT + x0 * FOOT, GROUND + top * FOOT, (x1 - x0) * FOOT, (bottom - top) * FOOT, fill,
        INK if width else "none", width, rx=0,
    )  # fmt: skip


def _bricks(x0: float, x1: float, top: float, bottom: float, fill: str = BRICK) -> str:
    """Brickwork in courses, with every other one shifted by half a brick."""
    out = _box(x0, x1, top, bottom, fill)
    course, long = 0.28, 0.76
    rows = round((bottom - top) / course)
    for k in range(rows):
        y = GROUND + (top + (bottom - top) * k / rows) * FOOT
        if k:
            out += line(LEFT + x0 * FOOT, y, LEFT + x1 * FOOT, y, MORTAR, 0.7)
        x = x0 + long * (0.5 if k % 2 else 1.0)
        while x < x1 - 0.05:
            out += line(LEFT + x * FOOT, y, LEFT + x * FOOT,
                        y + (bottom - top) / rows * FOOT, MORTAR, 0.7)  # fmt: skip
            x += long
    return out


def _house() -> str:
    """The ground floor of number 40: a door with its number, and two windows."""
    x0, x1 = HOUSE
    out = _bricks(x0, x1, -10.2, 0) + _box(x0, x1, -0.7, 0, STONE)
    # The door, under a light, with a step.
    a, b = 1.7, 4.3
    out += _box(a - 0.25, b + 0.25, -8.1, 0, STONE) + _box(a, b, -7.8, -6.7, "#8fa3b5")
    out += _box(a, b, -6.6, -0.35, "#2f4a41") + _box(a - 0.4, b + 0.4, -0.35, 0, STONE)
    for k in range(2):
        for top, bottom in ((-6.2, -4.0), (-3.0, -0.9)):
            left = a + 0.3 + k * 1.1
            out += _box(left, left + 0.9, top, bottom, "#3b5a50", 0.9)
    out += text(LEFT + (a + b) / 2 * FOOT, GROUND - 3.25 * FOOT, "40", 15, "#e9c56b",
                Anchor.MIDDLE, Weight.BOLD)  # fmt: skip
    for left in (5.4, 8.4):
        out += _box(left - 0.2, left + 2.2, -7.9, -2.5, STONE) + _box(
            left, left + 2, -7.7, -2.8, "#8fa3b5"
        )
        out += _box(left, left + 2, -5.35, -5.15, WHITE, 0.9)
        x = LEFT + (left + 1) * FOOT
        out += line(x, GROUND - 7.7 * FOOT, x, GROUND - 2.8 * FOOT, INK, 1.6)
    return out


def _pump() -> str:
    """The pump from the front, and its pipe down into the water."""
    cx = LEFT + CENTRE * FOOT
    out = _box(CENTRE - 0.1, CENTRE + 0.1, 0, FLOOR - 2.1, "#8f9ba7")

    def at(r: float, z: float) -> str:
        return f"{cx + r * FOOT:.1f},{GROUND - z * FOOT:.1f}"

    handle = f"M{at(0.4, 4.72)} C{at(1.2, 4.7)} {at(1.2, 3.4)} {at(1.55, 2.1)}"
    spout = f"M{at(-0.38, 3.72)} L{at(-0.8, 3.72)} Q{at(-1.05, 3.72)} {at(-1.05, 3.35)}"
    for d, wide in ((handle, 4.6), (spout, 6)):
        out += path(d, "none", INK, wide + 2.4) + path(d, "none", IRON, wide)
    right = [at(r, z) for r, z in POST]
    left = [at(-r, z) for r, z in reversed(POST)]
    out += path("M" + " L".join([*right, *left]) + " Z", IRON, INK, 1.3)
    # A light stripe, because the post is round.
    stripe = [at(-r * 0.35, z) for r, z in POST[2:-6]]
    return out + path("M" + " L".join(stripe), "none", "#8b97a4", 2.4)


def _leak() -> str:
    """The soaked earth, from the bad bricks of the cesspool to those of the well."""
    x0, x1 = LEFT + (POOL[1] + 0.3) * FOOT, LEFT + (SHAFT[0] + 0.3) * FOOT
    y = GROUND + 5.6 * FOOT
    # Wettest in the middle, and drier outwards with no edge.
    out = ""
    for k in range(6):
        up, down = 44 - 7 * k, 74 - 9 * k
        top = f"C{x0 + 22},{y - up - 6} {x1 - 22},{y - up + 34} {x1},{y - up + 34}"
        foot = f"C{x1 - 26},{y + down + 14} {x0 + 30},{y + down + 8} {x0},{y + down - 30}"
        shape = f"M{x0},{y - up} {top} V{y + down + 14} {foot} Z"
        out += path(shape, WET, "none", 0, opacity=0.24)
    return out


def well(root: Path) -> str:
    """The house, the pavement and the pump over the ground, and under it the two brick shafts."""
    wide = 600.0
    end = wide / FOOT
    out = _box(0, end, 0, FLOOR, EARTH, 0)
    for k in range(46):
        x, y = (k * 0.618) % 1 * wide, GROUND + 18 + (k * 0.7549) % 1 * (FLOOR * FOOT - 30)
        out += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{3 + k % 3}" ry="2" fill="{DEEP_EARTH}"/>'
    out += _leak()
    a, b, top, bottom = POOL
    out += _bricks(a - 0.5, b + 0.5, top - 0.5, bottom + 0.5) + _box(a, b, top, bottom, "#f4efe4")
    out += _box(a, b, 3.4, bottom, SLUDGE)
    a, b = SHAFT
    out += _bricks(a, a + LINING, 0, FLOOR) + _bricks(b - LINING, b, 0, FLOOR)
    out += _box(a + LINING, b - LINING, 0, FLOOR, "#f4efe4")
    out += _box(a + LINING, b - LINING, LEVEL, FLOOR, WATER)
    # Where the bricks have rotted, and the way it goes.
    for x, y, down in ((POOL[1] + 0.03, 4.5, 2.2), (SHAFT[0] + 0.03, 6.0, 2.4)):
        thick = 0.46 if x < SHAFT[0] else LINING - 0.06
        out += _box(x, x + thick, y, y + down, WET, 0)
    out += _house() + _box(0, end, 0, 0.42, STONE)
    out += "".join(line(k * 2.7 * FOOT, GROUND, k * 2.7 * FOOT, GROUND + 0.42 * FOOT, INK, 1.1)
                   for k in range(1, 9))  # fmt: skip
    out += _pump()
    # The names, on the drawing where there is room for them.
    middle = LEFT + (POOL[0] + POOL[1]) / 2 * FOOT
    out += text(middle, GROUND + 5.4 * FOOT, "the cesspool", 17, WHITE, Anchor.MIDDLE, Weight.BOLD)
    out += text(
        LEFT + CENTRE * FOOT, GROUND + 9.3 * FOOT, "the well", 17, INK, Anchor.MIDDLE, Weight.BOLD
    )
    x, y = LEFT + (CENTRE + 2.0) * FOOT, GROUND - 4.0 * FOOT
    out += text(x, y, "the pump", 17, INK, weight=Weight.BOLD)
    x0, x1, y = LEFT + (POOL[1] + 0.5) * FOOT, LEFT + SHAFT[0] * FOOT, GROUND + 8.1 * FOOT
    out += line(x0, y - 22, x0, y + 6, INK, 1.2) + line(x1, y - 22, x1, y + 6, INK, 1.2)
    out += arrow((x0 + x1) / 2, y, x0, y, INK, 1.6) + arrow((x0 + x1) / 2, y, x1, y, INK, 1.6)
    out += lines((x0 + x1) / 2, y + 22, ["under", "3 feet"], 15, INK, Anchor.MIDDLE, Weight.BOLD)
    return svg(600, GROUND + FLOOR * FOOT, out)


FIGURES: dict[str, Draw] = {"well.svg": well}
