"""A phone that lies on a table, with the messages that Summer Yue sent from it on the screen.

Lengths are in centimetres.
"""

from ecmedia.bookfigs.draw import TEAL, WHITE, Anchor, Weight, rect, text
from ecmedia.bookfigs.solid import CHALK, IRON, Axis, Edges, area, prism, rounded
from ecmedia.bookfigs.view import Side, View, shadow


def _screen() -> str:
    """Two messages, in tenths of a centimetre."""
    out = rect(4, 22, 62, 22, TEAL, rx=8) + text(
        35, 37, "Do not do that", 7.6, WHITE, Anchor.MIDDLE, Weight.BOLD
    )
    out += rect(4, 54, 62, 34, TEAL, rx=8) + text(
        35, 69, "STOP", 11.5, WHITE, Anchor.MIDDLE, Weight.BOLD
    )
    out += text(35, 82, "OPENCLAW", 9, WHITE, Anchor.MIDDLE, Weight.BOLD)
    return out + rect(4, 128, 62, 12, "#e2e8f0", rx=6)


def phone(view: View) -> str:
    """The phone, close up, with the two messages that nothing came of."""
    body = [
        prism(rounded(0, 0, 7.4, 15.0, 1.1, 8), Axis.Z, 0, 0.8, IRON),
        area(rounded(0.3, 0.3, 6.8, 14.4, 0.8, 8), Axis.Z, 0.8, CHALK, Edges.ALL),
    ]
    screen = f'<g transform="scale(.1)">{_screen()}</g>'
    return view.draw(shadow(body[:1]), body) + view.lettering(Side.TOP, (0.2, 0.2, 0.8), screen)
