"""A corner of a chess board with the lost queen on it, in centimetres.

The pieces follow the Staunton pattern of 1849, with which tournaments are played.
"""

import math

from ecmedia.bookfigs.solid import (
    CHALK,
    IRON,
    SLATE,
    Axis,
    Edges,
    Finish,
    Outline,
    Shade,
    Solid,
    area,
    ball,
    box,
    flat,
    lathe,
    moved,
    prism,
    rectangle,
    smooth,
    turned,
)
from ecmedia.bookfigs.view import View, shadow

DARK = flat("#a3b0bc")
IVORY = Shade(top="#fffdf6", left="#f0e6d0", right="#c9b993")
SQUARE, FILES, RANKS = 5.0, 5, 4
_FOOT = [(1.75, 0), (1.8, 0.35), (1.6, 0.6), (1.7, 0.95), (1.35, 1.5)]
PAWN = [*_FOOT, (0.8, 2.0), (0.6, 3.1), (0.95, 3.3), (0.95, 3.5), (0.5, 3.6)]
QUEEN = [
    *_FOOT,
    (0.95, 2.1),
    (0.7, 3.4),
    (0.62, 5.2),
    (1.15, 5.45),
    (1.15, 5.7),
    (0.75, 5.85),
    (0.8, 6.15),
    (0.62, 6.3),
    (0.8, 7.2),
    (1.15, 8.3),
    (0.8, 8.45),
    (0.45, 8.75),
]
KING = [
    *_FOOT,
    (1.0, 2.1),
    (0.75, 3.6),
    (0.68, 5.8),
    (1.2, 6.05),
    (1.2, 6.3),
    (0.8, 6.45),
    (0.85, 6.75),
    (0.66, 6.9),
    (1.05, 8.6),
    (0.95, 8.9),
    (0.35, 9.3),
]


def _turned(profile: Outline, shade: Shade) -> Solid:
    return lathe([profile[0], *smooth(profile[1:], 4)], shade, finish=Finish.GLOSS, count=26)


def queen(shade: Shade) -> list[Solid]:
    """The queen, with the points of her crown round a small ball."""
    turns = [math.tau * (k + 0.5) / 8 for k in range(8)]
    points = [
        ball(1.0 * math.cos(a), 1.0 * math.sin(a), 8.42, 0.27, shade, count=12) for a in turns
    ]
    return [_turned(QUEEN, shade), *points, ball(0, 0, 8.95, 0.36, shade, Finish.GLOSS, 14)]


def king(shade: Shade) -> list[Solid]:
    """The king, his cross turned to face the reader."""
    a, b = 0.17, 0.52
    cross = [(-a, 9.2), (a, 9.2), (a, 9.85), (b, 9.85), (b, 10.2), (a, 10.2), (a, 10.7),
             (-a, 10.7), (-a, 10.2), (-b, 10.2), (-b, 9.85), (-a, 9.85)]  # fmt: skip
    return [_turned(KING, shade), prism(cross, Axis.Y, -0.12, 0.12, shade).turned(Axis.Z, -45)]


def pawn(shade: Shade) -> list[Solid]:
    return [_turned(PAWN, shade), ball(0, 0, 4.2, 0.85, shade, Finish.GLOSS, 20)]


def lost_queen(view: View) -> str:
    """The board with a black king and two pawns still up, and the white queen on her side."""
    board = [box(0, 0, -0.9, FILES * SQUARE, RANKS * SQUARE, 0.9, SLATE)]
    for i in range(FILES):
        for j in range(RANKS):
            x, y = i * SQUARE, j * SQUARE
            corners = [(x, y), (x + SQUARE, y), (x + SQUARE, y + SQUARE), (x, y + SQUARE)]
            board.append(area(corners, Axis.Z, 0, DARK if (i + j) % 2 else CHALK, Edges.ALL))

    def stand(piece: list[Solid], file: int, rank: int) -> list[Solid]:
        return moved(piece, (file + 0.5) * SQUARE, (rank + 0.5) * SQUARE)

    things = [*stand(king(IRON), 1, 1), *stand(pawn(IRON), 3, 0), *stand(pawn(IRON), 0, 2)]
    things += stand(pawn(IVORY), 4, 2)
    fallen = turned(turned(queen(IVORY), Axis.Y, 93.5), Axis.Z, 8)
    things += moved(fallen, 1.7 * SQUARE, 3.2 * SQUARE, 1.8)
    edge = rectangle(0, FILES * SQUARE, 0, RANKS * SQUARE)
    return view.draw(shadow(board[:1], -0.9), board, shadow(things, 0, edge), things)
