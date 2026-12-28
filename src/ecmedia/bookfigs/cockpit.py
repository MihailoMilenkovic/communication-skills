"""Figure: two switches of a bomber, alike and then told apart."""

import math
from enum import StrEnum
from pathlib import Path

from ecmedia.bookfigs.draw import (
    INK,
    WHITE,
    Anchor,
    Draw,
    Weight,
    svg,
    text,
)
from ecmedia.bookfigs.solid import (
    FLAME,
    IRON,
    LAGOON,
    STEEL,
    Axis,
    Edges,
    Finish,
    Shade,
    Solid,
    area,
    cylinder,
    lathe,
    moved,
    oval,
    prism,
    rounded,
    smooth,
    turned,
)
from ecmedia.bookfigs.view import (
    Side,
    View,
    shadow,
)


class Knobs(StrEnum):
    """What the two switches end in."""

    ALIKE = "alike"
    TOLD_APART = "told apart"


# The panel, in centimetres. It follows the top of the pedestal in a B-17F, in a photograph of the
# U.S. Air Force: sheet metal in black, with round corners, white lettering and a row of small
# switches at the back. Chapanis's knobs are not in it; they follow the descriptions of them.
WIDE, DEEP, HIGH = 12.0, 7.6, 1.5
WHEELS_AT, FLAPS_AT, ROW = 3.1, 8.6, 4.6
BARE = Shade(top="#f4f6f8", left="#c3ccd5", right="#8a96a3")
RUBBER = Shade(top="#5a636e", left="#3a434e", right="#252d37")


def _toggle(x: float, y: float, size: float, bat: float) -> list[Solid]:
    """A switch of the kind that is a short metal bat in a threaded collar with a nut."""
    count = 28 if size > 0.6 else 14
    nut = [(x + size * 0.95 * math.cos(math.radians(60 * i + 15)),
            y + size * 0.95 * math.sin(math.radians(60 * i + 15))) for i in range(6)]  # fmt: skip
    collar = [(0.62, 0.35), (0.62, 0.62), (0.5, 0.66), (0.5, 0.95), (0.3, 1.0)]
    stem = [(0.2, 0.9), (0.2, 1.1), (0.4, bat - 0.35), (0.38, bat - 0.12), (0.22, bat)]
    return [
        cylinder(x, y, HIGH, size * 1.2, size * 0.08, STEEL, count=count),
        prism(nut, Axis.Z, HIGH + size * 0.08, HIGH + size * 0.42, STEEL),
        lathe(
            [(r * size, HIGH + h * size) for r, h in collar], STEEL, x, y, Finish.GLOSS, count=count
        ),
        lathe(
            [(r * size, HIGH + h * size) for r, h in stem], BARE, x, y, Finish.GLOSS, count=count
        ),
    ]


def _wheel(x: float, y: float, z: float) -> list[Solid]:
    """The knob for the wheels: a rubber tyre on a metal hub, on its axle."""
    half, out = 0.62, []
    tyre = [(1.0, -half), (1.45, -half), (1.72, -half * 0.72), (1.84, -half * 0.3),
            (1.84, half * 0.3), (1.72, half * 0.72), (1.45, half)]  # fmt: skip
    out.append(lathe([*smooth(tyre), (1.0, half)], RUBBER, finish=Finish.GLOSS, count=40))
    out.append(area(oval(0, 0, 1.45, 1.45, 40), Axis.Z, half, RUBBER, Edges.ALL))
    hub = [(1.0, half), (0.96, half + 0.1), (0.62, half + 0.02), (0.55, half + 0.02),
           (0.42, half + 0.3), (0.0, half + 0.34)]  # fmt: skip
    out.append(lathe(hub, FLAME, count=32))
    for k in range(6):
        a = math.tau * k / 6
        out.append(cylinder(0.78 * math.cos(a), 0.78 * math.sin(a), half + 0.03, 0.09, 0.1, STEEL,
                            count=8))  # fmt: skip
    return moved(turned(out, Axis.X, -90), x, y, z)


def _wedge(x: float, y: float, z: float) -> list[Solid]:
    """The knob for the flaps: the back edge of a wing, thick in front and thin behind."""
    top = [(2.1, 0.16), (1.2, 0.5), (0.2, 0.74), (-0.8, 0.82), (-1.35, 0.68), (-1.6, 0.3)]
    shape = [*smooth(top, 6), (-1.6, 0.0), (-1.4, -0.22), (2.1, 0.02)]
    knob = prism(shape, Axis.Y, -1.05, 1.05, LAGOON).turned(Axis.Y, 14)
    return [
        cylinder(0, 0, -0.75, 0.42, 0.8, STEEL, Finish.GLOSS).moved(x, y, z),
        knob.moved(x, y, z),
    ]


def controls(view: View, knobs: Knobs) -> str:
    """The piece of the panel with the two switches, before Chapanis or after him."""
    plate = prism(rounded(0, 0, WIDE, DEEP, 0.9), Axis.Z, 0, HIGH, IRON)
    things: list[Solid] = []
    for x in (0.75, WIDE - 0.75):
        for y in (0.75, DEEP - 0.75):
            things.append(cylinder(x, y, HIGH, 0.3, 0.1, STEEL, count=16))
            slot = [
                (x - 0.22, y - 0.04),
                (x + 0.22, y - 0.04),
                (x + 0.22, y + 0.04),
                (x - 0.22, y + 0.04),
            ]
            things.append(area(slot, Axis.Z, HIGH + 0.1, IRON))
    for x in (2.6, 4.3, 6.0, 7.7, 9.4):
        things += _toggle(x, 1.5, 0.42, 3.2)
    if knobs is Knobs.ALIKE:
        things += _toggle(WHEELS_AT, ROW, 0.95, 4.0) + _toggle(FLAPS_AT, ROW, 0.95, 4.0)
    else:
        things += _toggle(WHEELS_AT, ROW, 0.95, 2.1) + _wheel(WHEELS_AT, ROW, HIGH + 3.5)
        things += _toggle(FLAPS_AT, ROW, 0.95, 2.1) + _wedge(FLAPS_AT, ROW, HIGH + 2.9)
    out = view.draw(
        shadow([plate]), [plate], shadow(things, HIGH, rounded(0, 0, WIDE, DEEP, 0.9)), things
    )
    for x, name in ((WHEELS_AT, "WHEELS"), (FLAPS_AT, "FLAPS")):
        words = text(0, 0, name, 0.95, WHITE, Anchor.MIDDLE, Weight.BOLD)
        out += view.lettering(Side.TOP, (x, ROW + 2.35, HIGH), words)
    return out


def switches(root: Path) -> str:
    """The same panel twice; what changes is what a hand feels."""
    out = text(4, 22, "Before", 17, INK, weight=Weight.BOLD)
    out += text(312, 22, "After", 17, INK, weight=Weight.BOLD)
    for x, knobs in ((116.0, Knobs.ALIKE), (428.0, Knobs.TOLD_APART)):
        out += controls(View(scale=16.6, cx=x, cy=74), knobs)
    return svg(600, 250, out)


FIGURES: dict[str, Draw] = {"switches.svg": switches}
