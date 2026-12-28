"""Figure: the British in two columns, breaking the French and Spanish line off Trafalgar.

Only the ships at the head of each column are here, and the middle of the line; the rest are off
the edges. The leading ship of each column is in orange: Nelson's to the north, with Collingwood's
to the south. The ships are drawn many times too large for the distances between them. The British
sail east, and east is to the lower right.
"""

import math
from pathlib import Path

from ecmedia.bookfigs.draw import EMBER, INK, TEAL, Anchor, Draw, Weight, svg, text
from ecmedia.bookfigs.solid import (
    CHALK,
    FLAME,
    IRON,
    LAGOON,
    SEA,
    Axis,
    Edges,
    Seen,
    Shade,
    Solid,
    area,
    cylinder,
    prism,
    ribbon,
    turned,
)
from ecmedia.bookfigs.view import View, shadow

LONG, DEEP = 17.0, 20.0
# Where each column meets the line, from north to south, and how many of its ships are here.
COLUMNS = ((6.6, 6), (14.2, 6))
LINE = 13.2


def small_ship(hull: Shade) -> list[Solid]:
    """A ship of the line about 1.5 units long, its bow towards x."""
    deck = [(-0.72, 0.0), (-0.66, -0.17), (0.4, -0.19), (0.8, 0.0), (0.4, 0.19), (-0.66, 0.17)]
    out = [prism(deck, Axis.Z, 0, 0.34, hull)]
    out.append(area([(-0.62, 0.13), (0.38, 0.13), (0.38, 0.21), (-0.62, 0.21)], Axis.Y, 0.2, CHALK))
    for x, top, wide in ((-0.42, 1.25, 0.72), (0.02, 1.55, 0.9), (0.44, 1.4, 0.82)):
        out.append(cylinder(x, 0, 0.3, 0.025, top - 0.25, IRON, count=5))
        for low, high, foot, head in ((0.5, 0.9, 1.0, 0.92), (0.94, top, 0.9, 0.58)):
            half, up = wide * foot / 2, wide * head / 2
            sail = [(-half, low), (half, low), (up, high), (-up, high)]
            made = area(sail, Axis.X, x + 0.05, CHALK, Edges.ALL)
            out.append(Solid(made.faces, CHALK, seen=Seen.BOTH))
    return out


def _wake(x: float, y: float) -> list[Solid]:
    """Two short lines of foam behind a ship that sails towards x."""
    return [
        ribbon([(x - 0.8, y + side * 0.2), (x - 1.7, y + side * 0.34)], 0.07, 0, CHALK)
        for side in (-1, 1)
    ]


def _afloat(view: View, ship: list[Solid]) -> str:
    return view.draw(shadow(ship), ship)


def trafalgar(root: Path) -> str:
    """The two columns and the line, seen from the south-east and from high up."""
    view = View(scale=18.5, cx=320, cy=40)
    small = View(scale=20.5, cx=0, cy=0, outer=1.0, inner=0.55)
    ships: list[tuple[float, float, str]] = []
    for y, count in COLUMNS:
        for k in range(count):
            # Nobody keeps an exact place in a column.
            off = 0.3 * ((k * 5) % 3 - 1) if k else 0.0
            # The two that lead have got through.
            ahead = 0.0 if k else 2.4
            ships.append((LINE + 0.3 + ahead - k * 2.35, y + off, "british" if k else "leader"))
    y = 1.1
    while y < DEEP - 0.6:
        # The line has a gap where a column goes through it.
        if all(abs(y - at) > 0.75 for at, _ in COLUMNS):
            ships.append((LINE + 0.5 * math.sin(y * 0.9), y, "enemy"))
        y += 1.55
    foam = [w for x, y, kind in ships if kind != "enemy" for w in _wake(x, y)]
    out = view.draw([area([(0, 0), (LONG, 0), (LONG, DEEP), (0, DEEP)], Axis.Z, 0, SEA), *foam])
    kinds = {
        "british": _afloat(small, small_ship(LAGOON)),
        "leader": _afloat(small, small_ship(FLAME)),
        "enemy": _afloat(small, turned(small_ship(IRON), Axis.Z, -90)),
    }
    out += "<defs>" + "".join(f'<g id="{k}">{v}</g>' for k, v in kinds.items()) + "</defs>"
    for x, y, kind in sorted(ships, key=lambda s: s[0] + s[1]):
        px, py = view.at((x, y, 0))
        out += f'<use href="#{kind}" x="{px:.1f}" y="{py:.1f}"/>'
    # The names stand on the sea and beside it, clear of the ships.
    x, y = view.at((LINE + 3.4, COLUMNS[0][0], 0))
    out += text(x + 14, y + 12, "Nelson", 17, EMBER, weight=Weight.BOLD)
    x, y = view.at((LINE + 3.4, COLUMNS[1][0], 0))
    out += text(x + 14, y + 12, "Collingwood", 17, EMBER, weight=Weight.BOLD)
    out += text(8, 60, "the British", 17, TEAL, weight=Weight.BOLD)
    out += text(600, 70, "the French", 17, INK, Anchor.END, Weight.BOLD)
    out += text(600, 91, "and the Spanish", 17, INK, Anchor.END, Weight.BOLD)
    return svg(600, 402, out)


FIGURES: dict[str, Draw] = {"trafalgar.svg": trafalgar}
