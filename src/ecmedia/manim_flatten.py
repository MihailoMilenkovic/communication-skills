"""The clip of the website: the cloud of the elements turns to the viewer and becomes the map.

The film cuts from the scene `Best`, where a grid tips in the cloud, to the scene `Map`. The clip
has no voice to explain that, so this scene goes between them. It starts on the last picture of
`Best` and ends on the first one of `Map`: every dot goes from its place in space to its place on
the map. `media/video/elements-clip.sh` puts the three together.
"""

from typing import Any

import numpy as np
from manim import (
    FadeIn,
    FadeOut,
    Line,
    UpdateFromAlphaFunc,
    VGroup,
    interpolate_color,
    linear,
    smooth,
)
from manim.utils.color import ManimColor

from ecmedia.film_elements import Facts, load_facts
from ecmedia.manim_cloud import PALE, SECOND, View
from ecmedia.manim_kit import QUIET, SENDER, words
from ecmedia.manim_map import ORIGIN, SCALE, full_page
from ecmedia.manim_sums import Best

ON_MAP = "#8c9dac"


class Flatten(Best):
    def construct(self) -> None:
        self.facts: Facts = load_facts()
        self._plane()
        self.second = 1.0
        self._draw(*self.place)
        space = VGroup(self.grid, self.misses, self.feet, self.level, self.frame, self.best,
                       self.number)  # fmt: skip
        self.add(space, self.dots, self.pair)
        self._play([FadeOut(space)], 0.9)

        flat = [full_page(*self.facts.place(s)) for s in self.facts.symbols]
        start = View(turn=0.2, tilt=0.3, middle=(-0.2, 0.0))
        middle = (float(ORIGIN[0]), float(ORIGIN[1]))
        end = View(turn=0.0, tilt=0.0, scale=SCALE, middle=middle)
        pale, dim = ManimColor(PALE), ManimColor(ON_MAP)
        # Each axis starts as the shaft of its arrow, and grows as the cloud turns.
        axes = VGroup(*(Line(stroke_width=9) for _ in range(2))).set_z_index(1)
        shafts = (((0, 0, 0), (2.6, 0, 0)), ((0, 0, 0), (0, 2.1, 0)))
        ends = ((full_page(-7.9, 0), full_page(2.2, 0)), (full_page(0, -2.4), full_page(0, 4.5)))
        colors = (ManimColor(SENDER), ManimColor(SECOND))

        def turn(_: Any, alpha: float) -> None:
            k = smooth(alpha)
            view = start.toward(end, k)
            for dot, point, there in zip(self.dots, self.points, flat, strict=True):
                # What is nearer looks larger in space, and on the map it doesn't.
                dot.move_to(view.place(point) * (1 - k) + np.asarray(there) * k)
                dot.set_color(interpolate_color(pale, dim, k))
                dot.set(width=0.17 + 0.01 * k)
            for axis, shaft, last, color in zip(axes, shafts, ends, colors, strict=True):
                axis.put_start_and_end_on(
                    *(view.place(a) * (1 - k) + b * k for a, b in zip(shaft, last, strict=True))
                )
                axis.set_stroke(
                    interpolate_color(color, ManimColor(QUIET), k), width=9 - 6 * k,
                    opacity=1 - 0.3 * k,
                )  # fmt: skip

        turn(None, 0.0)
        self.add(axes)
        self._play([FadeOut(self.pair)], 0.3)
        self._play([UpdateFromAlphaFunc(VGroup(self.dots, axes), turn, rate_func=linear)], 2.4)
        names = VGroup(
            words("first number", 44, QUIET).move_to(full_page(-4.3, 0.3)),
            words("second number", 44, QUIET).move_to(full_page(-1.75, 4.35)),
        )
        self._play([FadeIn(names)], 0.5)
        self._play([UpdateFromAlphaFunc(names, lambda *_: None)], 0.6)
