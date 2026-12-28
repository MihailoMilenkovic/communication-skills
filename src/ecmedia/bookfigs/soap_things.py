"""The twelve things on the road to a bar of soap, each drawn around (0, 0) in a circle of 44.

A roadmap in *Dr. Stone* shows each thing as a picture, so that nobody has to know its name.
For example, `THINGS["wood"]` is three logs, seen from their ends.
"""

import math
from collections.abc import Callable

from ecmedia.bookfigs.draw import INK, circle, path

THIN, LINE = 1.1, 1.7


def _ellipse(x: float, y: float, rx: float, ry: float, fill: str, wide: float = LINE) -> str:
    line = f' stroke="{INK}" stroke-width="{wide:g}"' if wide else ""
    return f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" fill="{fill}"{line}/>'


def _logs() -> str:
    out = ""
    for x, y in ((-15, 11), (13, 11), (-1, -12)):
        out += path(
            f"M{x - 9},{y - 9} L{x + 3},{y - 17} A13,13 0 0 1 {x + 21},{y + 1} L{x + 9},{y + 9} Z",
            "#8a5a33", INK, LINE,
        )  # fmt: skip
        out += circle(x, y, 13, "#e9c48f", INK, LINE)
        out += circle(x, y, 8, "none", "#a8743f", THIN) + circle(x, y, 3.5, "none", "#a8743f", THIN)
    return out


def _scallop(x: float, y: float, size: float, turn: float, fill: str) -> str:
    fan = (
        "M-5,16 Q-26,4 -22,-8 Q-17,-18 -11,-14 Q-6,-24 0,-18 Q6,-24 11,-14 Q17,-18 22,-8 Q26,4 5,16"
    )
    ribs = "M-2,14 L-15,-11 M-1,14 L-6,-17 M1,14 L6,-17 M2,14 L15,-11"
    return (
        f'<g transform="translate({x:g},{y:g}) rotate({turn:g}) scale({size:g})">'
        + path("M-8,14 L-10,21 H10 L8,14 Z", fill, INK, LINE)
        + path(fan + " Z", fill, INK, LINE)
        + path(ribs, "none", INK, THIN)
        + "</g>"
    )


def _shells() -> str:
    return _scallop(-9, 3, 1.05, -14, "#ffc9a8") + _scallop(19, 13, 0.62, 18, "#fff1dc")


def _block(fills: tuple[str, str, str], wide: float, deep: float, high: float) -> str:
    """A block seen from above and to the side: its top, its left face and its right face."""
    c, s = math.cos(math.radians(30)), math.sin(math.radians(30))

    def at(x: float, y: float, z: float) -> str:
        return f"{(x - y) * c:.1f},{(x + y) * s - z:.1f}"

    w, d, h = wide / 2, deep / 2, high
    top = f"M{at(-w, -d, h)} L{at(w, -d, h)} L{at(w, d, h)} L{at(-w, d, h)} Z"
    left = f"M{at(-w, d, h)} L{at(w, d, h)} L{at(w, d, 0)} L{at(-w, d, 0)} Z"
    right = f"M{at(w, -d, h)} L{at(w, d, h)} L{at(w, d, 0)} L{at(w, -d, 0)} Z"
    return "".join(
        path(d_, fill, INK, LINE) for d_, fill in zip((top, left, right), fills, strict=True)
    )


def _fat() -> str:
    veins = "M-24,-9 Q-15,-9 -10,-1 M-16,3 Q-8,3 -3,11 M12,3 Q17,3 23,-6"
    return (
        '<g transform="translate(0,6)">'
        + _block(("#fffaf0", "#f6e3c8", "#ead0ad"), 40, 28, 18)
        + path(veins, "none", "#e79a86", 2.2)
        + "</g>"
    )


def _sea() -> str:
    wave = (
        "M-30,6 Q-24,-22 0,-20 Q18,-18 17,-5 Q8,-12 2,-4 Q-2,6 10,8 Q22,9 30,4 "
        "V12 Q24,30 0,31 Q-24,30 -30,12 Z"
    )
    foam = "M-19,-2 Q-13,-13 -1,-13 M-22,17 Q-14,12 -6,17 T10,17 T24,15"
    return path(wave, "#4aa3cf", INK, LINE) + path(foam, "none", "#fff", 2.4)


def _heap(fill: str, shade: str) -> str:
    whole = "M-31,19 Q-20,10 -12,-3 Q-4,-15 3,-14 Q11,-12 17,1 Q23,12 31,19 Q0,28 -31,19 Z"
    dark = "M3,-14 Q11,-12 17,1 Q23,12 31,19 Q16,23.5 4,23.5 Q14,8 3,-14 Z"
    return path(whole, fill, INK, LINE) + path(dark, shade, "none", 0)


def _ash() -> str:
    specks = "".join(
        circle(x, y, 1.5, INK, "none", 0)
        for x, y in ((-14, 11), (-4, 2), (6, 14), (13, 9), (-3, 17))
    )
    stick = path("M-25,11 L-6,-1 L-3,4 L-21,17 Z", "#3b3a3a", INK, LINE)
    return _heap("#c3c6ca", "#a4a9af") + specks + stick


def _lumps() -> str:
    lumps = (
        "M-28,14 L-24,-3 L-9,-8 L1,4 L-3,18 L-19,22 Z",
        "M-1,19 L3,3 L15,-3 L28,6 L25,19 L11,23 Z",
        "M-12,-6 L-6,-20 L9,-22 L17,-8 L8,3 L-5,2 Z",
    )
    edges = (
        "M-24,-3 L-13,6 L1,4 M-13,6 L-19,22 M3,3 L15,9 L28,6 M15,9 L11,23 "
        "M-6,-20 L4,-11 L17,-8 M4,-11 L-5,2"
    )
    return "".join(path(d, "#fff", INK, LINE) for d in lumps) + path(edges, "none", INK, THIN)


def _bowl(inside: str, heap: str = "") -> str:
    side = path("M-28,2 Q-25,26 -9,27 H9 Q25,26 28,2 Z", "#c97b4a", INK, LINE)
    return side + _ellipse(0, 2, 28, 9, "#a85f34") + _ellipse(0, 3, 23, 6.5, inside, THIN) + heap


def _potash() -> str:
    return _bowl(
        "#fff", path("M-22,3 Q-10,-16 1,-15 Q12,-14 22,3 Q0,12 -22,3 Z", "#fff", INK, LINE)
    )


def _paste() -> str:
    """Slaked lime: a white paste in a bucket."""
    handle = path("M-23,-9 Q0,-40 23,-9", "none", INK, 2.2)
    side = path("M-24,-9 L-18,24 Q0,31 18,24 L24,-9 Z", "#9fb0bd", INK, LINE)
    hoop = path("M-21.5,5 Q0,13 21.5,5", "none", INK, THIN)
    swirl = path("M-12,-10 Q-2,-15 8,-11 Q3,-6 -5,-8", "none", "#94a3b8", 1.6)
    return handle + side + hoop + _ellipse(0, -9, 24, 7.5, "#fff") + swirl


def _bottle() -> str:
    """Lye: a clear liquid, with the mark that says it burns."""
    glass = "M-8,-31 H8 V-18 Q24,-12 24,4 V22 Q24,29 17,29 H-17 Q-24,29 -24,22 V4 Q-24,-12 -8,-18 Z"
    liquid = "M-23.2,3 Q-12,-1 0,3 T23.2,3 V22 Q23.2,28 17,28 H-17 Q-23.2,28 -23.2,22 Z"
    cork = path("M-7,-38 H7 V-29 H-7 Z", "#b98350", INK, LINE)
    mark = path("M0,5 L10.5,23 H-10.5 Z", "#ffd95a", INK, LINE) + path(
        "M0,11 V17 M0,19.6 V20.4", "none", INK, 2.2
    )
    return (
        cork
        + path(glass, "#f3fbfa", INK, LINE)
        + path(liquid, "#8fd6cc", "none", 0)
        + path(glass, "none", INK, LINE)
        + mark
    )


def _jar() -> str:
    """Soft soap: a brown paste in a jar, and a spoon."""
    side = path("M-22,-8 V20 Q-22,28 -13,28 H13 Q22,28 22,20 V-8 Z", "#d9964f", INK, LINE)
    rim = path("M-25,-14 H25 V-7 H-25 Z", "#eef4f6", INK, LINE)
    top = path("M-20,-14 Q-13,-26 -3,-21 Q6,-30 20,-14 Z", "#e8ad68", INK, LINE)
    spoon = path("M8,-20 L22,-38", "none", INK, 4.6) + path(
        "M8,-20 L22,-38", "none", "#cfd8df", 2.2
    )
    shine = path("M-15,0 V16", "none", "#f6d3a5", 3)
    return spoon + side + shine + top + rim


def _crystals() -> str:
    cubes = ""
    for x, y, size in ((-13, 13, 17), (13, 14, 15), (0, 1, 19), (-1, -17, 12)):
        cubes += f'<g transform="translate({x},{y})">'
        cubes += _block(("#fff", "#e3edf3", "#c8d8e2"), size, size, size * 0.9) + "</g>"
    return cubes


def _bar() -> str:
    """The goal, twice as large as the rest."""
    word = (
        '<g transform="matrix(0.866,0.5,-0.866,0.5,0,-20)"><text x="0" y="9" font-size="27" '
        f'font-weight="800" fill="{INK}" text-anchor="middle" letter-spacing="2">SOAP</text></g>'
    )
    bubbles = "".join(
        circle(x, y, r, "#fff", INK, LINE)
        + circle(x - r * 0.3, y - r * 0.3, r * 0.22, "#8fd6cc", "none", 0)
        for x, y, r in ((-50, -34, 8), (-38, -48, 5), (54, 24, 9), (43, 38, 5), (56, -30, 5))
    )
    return _block(("#fff3dc", "#f3d9ab", "#e2bf86"), 88, 58, 20) + word + bubbles


THINGS: dict[str, Callable[[], str]] = {
    "wood": _logs,
    "shells": _shells,
    "fat": _fat,
    "sea": _sea,
    "ash": _ash,
    "quicklime": _lumps,
    "potash": _potash,
    "slaked": _paste,
    "lye": _bottle,
    "soft": _jar,
    "salt": _crystals,
    "soap": _bar,
}
