"""A folding pocket map of an underground, in centimetres.

The first map of Harry Beck, of 1933, was a card of about 23 by 16 cm that folded twice, so that it
fitted a pocket. The lines here are our own, in the colours of our cover, and lead nowhere.
"""

import math
from dataclasses import replace

from ecmedia.bookfigs.solid import (
    CHALK,
    Axis,
    Edges,
    Point,
    Seen,
    Solid,
    area,
    box,
    cropped,
    flat,
    oval,
    ribbon,
)
from ecmedia.bookfigs.view import View, shadow

PANEL, HIGH, LIFT = 7.8, 15.4, 1.5
RIVER = [(-1, 9.2), (3.4, 9.2), (6.0, 11.8), (13.2, 11.8), (16.2, 8.8), (25, 8.8)]
LINES: tuple[tuple[str, list[tuple[float, float]]], ...] = (
    ("#17757a", [(3.0, -1), (3.0, 4.2), (8.6, 9.8), (8.6, 17)]),
    ("#0b1a2c", [(-1, 3.4), (8.2, 3.4), (12.0, 7.2), (19.4, 7.2), (25, 12.8)]),
    ("#e9a400", [(21.0, -1), (21.0, 3.4), (15.4, 9.0), (15.4, 17)]),
    ("#ff5a1f", [(-1, 13.6), (10.4, 13.6), (16.8, 7.2), (16.8, -1)]),
)
CHANGES = ((3.0, 3.4), (8.6, 9.8), (15.4, 9.0), (12.0, 7.2), (16.8, 7.2), (8.6, 13.6))
STOPS = (
    (5.6, 3.4),
    (3.0, 1.6),
    (8.6, 12.0),
    (15.4, 12.6),
    (21.0, 1.6),
    (4.4, 13.6),
    (12.6, 11.4),
    (22.0, 9.8),
)


def _lift(u: float) -> float:
    """The height of the card at a distance from its left edge: it stands up at the second fold."""
    if u <= PANEL:
        return LIFT * (1 - u / PANEL)
    if u <= 2 * PANEL:
        return LIFT * (u / PANEL - 1)
    return LIFT * (3 - u / PANEL)


def _run(u: float) -> float:
    """How far along the table a point of the card is; the folds take a little of its length."""
    return u * math.sqrt(1 - (LIFT / PANEL) ** 2)


def _card(thing: Solid) -> list[Solid]:
    """A flat drawing in centimetres of the card, laid on its three panels."""

    def place(p: Point) -> Point:
        return _run(p[0]), p[1], _lift(p[0]) + p[2]

    out = []
    for k in range(3):
        part = cropped(thing, (k * PANEL, (k + 1) * PANEL), (0, HIGH))
        if part.faces:
            out.append(replace(part.mapped(place), seen=Seen.BOTH))
    return out


def pocket_map(view: View) -> str:
    """The card, half open on a table."""
    sheet = area(
        [(0, 0), (3 * PANEL, 0), (3 * PANEL, HIGH), (0, HIGH)], Axis.Z, 0, CHALK, Edges.ALL
    )
    things = _card(sheet)
    marks = [ribbon(RIVER, 1.5, 0, flat("#a9d2dc"))]
    marks += [ribbon(line, 0.62, 0, flat(colour)) for colour, line in LINES]
    marks += [area(oval(x, y, 0.36, 0.36, 14), Axis.Z, 0, CHALK, Edges.ALL) for x, y in STOPS]
    marks += [area(oval(x, y, 0.6, 0.6, 18), Axis.Z, 0, CHALK, Edges.ALL) for x, y in CHANGES]
    for mark in marks:
        things += _card(mark)
    whole = box(0, 0, 0, _run(3 * PANEL), HIGH, LIFT * 0.6, CHALK)
    return view.draw(shadow([whole]), things)
