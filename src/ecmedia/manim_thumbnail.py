"""The picture that stands for the video in a list: one message, and two different thoughts.

It is the picture that opens the film. At 160 pixels wide the three words are still readable.
"""

from manim import BLACK, Scene, VGroup, config

from ecmedia.manim_kit import TEMPLATE, words
from ecmedia.manim_picture import lost_queen

SIZE = (1280, 720)


class Thumbnail(Scene):
    def construct(self) -> None:
        config.tex_template = TEMPLATE
        config.background_color = BLACK
        picture = VGroup(*lost_queen())
        for person in picture[0]:
            person.set_stroke(width=11)
        picture.scale(1.12).move_to([0, -1.55, 0])
        self.add(picture, words("Every bit arrived.", 158).move_to([0, 2.95, 0]))
