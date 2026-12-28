"""The drawing kit of the books: what is in front of what, and which way a side is lit."""

import re

from ecmedia.bookfigs.solid import (
    FLAME,
    LAGOON,
    STEEL,
    Axis,
    Solid,
    area,
    ball,
    box,
    dot,
    lathe,
    minus,
    normal_of,
    prism,
    tube,
)
from ecmedia.bookfigs.view import View

VIEW = View(scale=10, cx=100, cy=100)
FILL = re.compile(r'<path d="[^"]*" fill="(#[0-9a-f]{6})"')


def fills(*things: Solid) -> list[str]:
    """The colours of the faces, in the order in which they are drawn."""
    return FILL.findall(VIEW.draw(things))


def test_a_box_shows_three_sides_in_three_tones() -> None:
    assert set(fills(box(0, 0, 0, 1, 1, 1, FLAME))) == {FLAME.top, FLAME.left, FLAME.right}


def test_the_far_box_is_drawn_first_whatever_the_order_of_the_list() -> None:
    far, near = box(0, 0, 0, 1, 1, 1, FLAME), box(3, 0, 0, 1, 1, 1, LAGOON)
    for things in ((far, near), (near, far)):
        assert [c in FLAME.model_dump().values() for c in fills(*things)] == [True] * 3 + [
            False
        ] * 3


def test_two_things_that_pass_through_each_other_are_cut() -> None:
    post, beam = box(1, 1, 0, 1, 1, 3, FLAME), box(0, 1.25, 1, 3, 0.5, 0.5, LAGOON)
    drawn = fills(post, beam)
    beams = [i for i, colour in enumerate(drawn) if colour == LAGOON.top]
    # One end of the beam is behind the post's left front, and the other is before its right front.
    assert beams[0] < drawn.index(FLAME.left)
    assert beams[-1] > drawn.index(FLAME.right)


def test_a_mark_is_drawn_over_the_face_that_it_lies_on() -> None:
    side = box(0, 0, 0, 2, 2, 2, STEEL)
    mark = area([(0.5, 0.5), (1.5, 0.5), (1.5, 1.5), (0.5, 1.5)], Axis.Y, 2, FLAME)
    drawn = fills(side, mark)
    assert drawn.index(STEEL.left) < drawn.index(FLAME.left)


def look_out(thing: Solid) -> bool:
    """Whether each face of a convex thing looks away from the middle of the thing."""
    points = [p for face in thing.faces for p in face]
    x, y, z = (sum(p[k] for p in points) / len(points) for k in range(3))
    normals = [(normal_of(face), face[0]) for face in thing.faces]
    return all(n is not None and dot(n, minus(p, (x, y, z))) > 0 for n, p in normals)


def test_every_shape_has_its_faces_turned_outward() -> None:
    grey = STEEL
    corner = [(0, 0), (3, 0), (3, 1)]
    convex = [
        box(0, 0, 0, 1, 2, 3, grey),
        ball(0, 0, 0, 1, grey),
        lathe([(1, 0), (0.5, 2)], grey),
        tube([(0, 0, 0), (0, 0, 2), (0, 0, 4)], 0.5, grey),
        *(prism(corner, axis, 0, 1, grey) for axis in Axis),
    ]
    assert [look_out(thing) for thing in convex] == [True] * len(convex)
