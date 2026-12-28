"""Figure: the relief valve of Three Mile Island in section, and the lamp that spoke for it.

It follows the working of the plant's valve, an electromatic relief valve: a coil on top lifts
the valve when it gets power, and a disc shuts the way out when the power has gone. This one is
stuck open. The shape is simplified, and the real valve moved its main disc by a small pilot valve.
"""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    AMBER,
    BODY,
    INK,
    RED,
    TEAL,
    WHITE,
    Anchor,
    Draw,
    Weight,
    arrow,
    circle,
    line,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.solid import STEEL, Axis, Finish, Shade, Solid, box, lathe
from ecmedia.bookfigs.view import Side, View

LIT = Shade(top="#ffd977", left="#f2b134", right="#d08f14")
DARK = Shade(top="#aeb9b1", left="#8f9b93", right="#6d7972")
PANEL = Shade(top="#eef2ec", left="#dfe6dc", right="#bfc9bd")
METAL, WATER, COIL = "#b7c1cb", "#cfe6ed", "#c98a4b"


def panel_lamp(lit: bool) -> list[Solid]:
    """A piece of the control panel with the valve's lamp on it, in a chrome ring."""
    out = [box(-3.4, 0, 0, 6.8, 0.6, 3.0, PANEL)]
    ring = [(0.95, 0.6), (0.95, 0.85), (0.72, 0.9), (0.72, 0.8)]
    glass = [(0.7, 0.8), (0.6, 1.05), (0.35, 1.2), (0.0, 1.25)]
    for profile, shade in ((ring, STEEL), (glass, LIT if lit else DARK)):
        made = lathe(profile, shade, count=26, finish=Finish.GLOSS)
        out.append(made.turned(Axis.X, -90).moved(-2.0, 0, 1.5))
    return out


def _name(view: View) -> str:
    """The plate beside the lamp."""
    words = "".join(
        text(0, 0.85 * i, word, 0.72, INK, weight=Weight.BOLD)
        for i, word in enumerate(("RELIEF", "VALVE"))
    )
    return view.lettering(Side.LEFT, (-0.6, 0.6, 1.65), words)


def dark_lamp(view: View) -> str:
    """The lamp that had gone out."""
    return view.draw(panel_lamp(False)) + _name(view)


def valve() -> str:
    """The valve with its disc up off the seat, 190 wide and 270 high, cut through the middle."""
    # The water first, and the metal on both sides of it.
    out = path("M50,270 V178 H26 V112 H94 V126 H190 V166 H94 V178 H70 V270 Z", WATER, "none", 0)
    out += path("M50,270 H38 V190 H14 V100 H54 V112 H26 V178 H50 Z", METAL, INK, 1.6)
    out += path("M66,100 H106 V114 H190 V126 H94 V112 H66 Z", METAL, INK, 1.6)
    out += path("M190,166 H94 V178 H70 V270 H82 V190 H106 V178 H190 Z", METAL, INK, 1.6)
    # The disc, which ought to lie on the seat under it, and its stem.
    out += rect(56, 42, 8, 98, "#dfe5ea", INK, 1.4, rx=1)
    out += path("M34,152 V142 L50,134 H70 L86,142 V152 Z", "#4d5864", INK, 1.6)
    # The coil in its housing, on two pillars.
    out += rect(28, 66, 6, 34, METAL, INK, 1.2, rx=0) + rect(86, 66, 6, 34, METAL, INK, 1.2, rx=0)
    out += rect(16, 8, 88, 58, "#e7ebef", INK, 1.6, rx=4)
    for side in (24, 70):
        out += rect(side, 16, 26, 42, WHITE, INK, 1, rx=2)
        for row in range(5):
            out += "".join(circle(side + 5.5 + 7.5 * k, 21.5 + 7.8 * row, 3, COIL, INK, 0.6)
                           for k in range(3))  # fmt: skip
    # The way of the water: up, past the disc, and out.
    out += arrow(60, 262, 60, 204, TEAL, 3.4) + arrow(112, 146, 178, 146, TEAL, 3.4)
    return out


def _panel(lit: bool) -> str:
    """A piece of the control panel from the front, with the lamp and its plate."""
    out = rect(0, 0, 118, 56, "#e4e9e1", INK, 1.6, rx=4)
    out += circle(29, 28, 18, "#8f9ba7", INK, 1.4)
    out += circle(29, 28, 13, "#ffc93c" if lit else "#5f6b64", INK, 1.2)
    if lit:
        for dx, dy in (
            (0, -1),
            (0.7, -0.7),
            (-0.7, -0.7),
            (1, 0),
            (-1, 0),
            (0.7, 0.7),
            (-0.7, 0.7),
        ):
            out += line(29 + 21 * dx, 28 + 21 * dy, 29 + 26 * dx, 28 + 26 * dy, AMBER, 2.4)
    for i, word in enumerate(("RELIEF", "VALVE")):
        out += text(84, 25 + 16 * i, word, 13, INK, Anchor.MIDDLE, Weight.BOLD)
    return out


def valve_light(root: Path) -> str:
    """The same open valve twice: how the lamp was wired, and how the men needed it wired."""
    out = ""
    for x, title, told, good in (
        (0.0, "As it was", "The lamp shows the power.", False),
        (312.0, "What they needed", "The lamp shows the valve.", True),
    ):
        colour = TEAL if good else RED
        out += text(x + 4, 20, title, 18, colour, weight=Weight.BOLD)
        out += f'<g transform="translate({x + 6} 88)">{valve()}</g>'
        out += f'<g transform="translate({x + 150} 40)">{_panel(good)}</g>'
        # From the lamp to the coil, or to a switch at the stem that moves with the disc.
        if good:
            out += rect(x + 72, 174, 14, 11, "#ffc93c", INK, 1.2, rx=1)
            out += path(f"M{x + 86},179.5 H{x + 179} V96", "none", colour, 3.6)
        else:
            out += path(f"M{x + 110},130 H{x + 179} V96", "none", colour, 3.6)
        out += text(x + 124, 280, "open", 16, RED, weight=Weight.BOLD)
        out += text(x + 4, 384, told, 15.5, BODY)
    return svg(600, 394, out)


FIGURES: dict[str, Draw] = {"valve-light.svg": valve_light}
