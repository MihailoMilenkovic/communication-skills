"""Figure: four Korean letters, each beside the part of the mouth that it pictures.

The two heads are cut through the middle, flat, as in a textbook of phonetics, and look to the left.
The positions follow such diagrams: for n the tip of the tongue is behind the upper teeth, and for g
the back of the tongue is against the soft palate, which shuts off the nose. The mouth, closed as it
is for m, is seen from the front, and the tooth is a whole one with its roots. The king's book of
1446 names the same parts. The colours are the natural ones, and the letter's
own strokes lie over the part in black.
"""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    INK,
    MUTED,
    TEAL,
    WHITE,
    Anchor,
    Draw,
    Weight,
    lines,
    path,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.hangul import letter
from ecmedia.bookfigs.solid import Outline, curve

SKIN, SHADED, AIR = "#f7dcc6", "#c99a80", "#e3edf2"
TONGUE, LIP_RED, GUM, ENAMEL, ROOT = "#ee8f95", "#d9606c", "#f2a5a3", "#fffef8", "#f6ead0"
LINE = 3.6

# What is above the mouth and behind it: the forehead, the nose, the roof of the nose, and the back
# wall of the throat. The points are in hundredths of a head, downwards from the top.
FACE = [(112, -70), (108, -20), (118, 38), (98, 92), (60, 150), (18, 198), (4, 224), (14, 246),
        (40, 246), (60, 234), (98, 192), (144, 144), (204, 114), (280, 116), (338, 152),
        (366, 214), (412, 262), (442, 326), (450, 410), (442, 500), (434, 620), (432, 760),
        (434, 920)]  # fmt: skip
# The roof of the mouth: the base of the nose, the upper lip, the gum, the palate, and its soft end.
LIP = [(46, 260), (72, 274), (74, 306), (60, 342), (52, 374), (64, 396), (86, 398), (102, 382),
       (108, 344)]  # fmt: skip
ROOF = [(140, 350), (152, 332), (182, 316), (250, 310), (324, 326)]
SOFT = {
    "hanging": [(366, 364), (392, 412), (408, 430), (420, 414), (410, 366), (370, 318), (318, 292)],
    "raised": [(366, 348), (398, 384), (424, 402), (446, 384), (438, 346), (384, 310), (318, 290)],
}
NASAL = [(220, 270), (120, 258)]
# From the gullet up to the tongue, and from its tip down and out to the lower lip, chin and neck.
THROAT = [(330, 920), (322, 850), (300, 790), (312, 736), (356, 690), (398, 628), (386, 622)]
JAW = [(148, 580), (138, 560), (136, 500)]
LOWER_LIP = [(110, 492), (98, 466), (86, 432), (66, 424), (46, 444), (48, 474), (66, 502)]
CHIN = [(68, 540), (56, 590), (62, 646), (100, 696), (170, 726), (230, 752), (252, 800),
        (254, 920)]  # fmt: skip
# The tongue, from its root over its back to the tip, and then down to the floor of the mouth.
TONGUES = {
    "n": [(352, 640), (388, 606), (402, 556), (396, 500), (370, 456), (326, 434), (270, 436),
          (222, 434), (192, 404), (172, 362), (152, 350), (140, 366), (144, 420), (146, 490),
          (150, 560)],
    "g": [(356, 640), (396, 604), (412, 540), (412, 470), (398, 400), (370, 356), (334, 340),
          (296, 362), (252, 398), (204, 426), (168, 450), (152, 476), (150, 520), (150, 560)],
}  # fmt: skip
FLOOR = [(190, 612), (260, 640)]
UPPER_TOOTH = [(112, 342), (138, 344), (136, 372), (124, 412), (116, 410), (110, 376)]
LOWER_TOOTH = [(112, 500), (136, 498), (134, 464), (126, 432), (118, 432), (112, 466)]
# The mouth from the front: the outline of the lips, and the line where they meet.
LIPS = [(60, 384), (118, 346), (172, 318), (206, 314), (236, 326), (266, 314), (300, 318),
        (354, 346), (412, 384), (372, 432), (308, 470), (236, 482), (164, 470),
        (100, 432)]  # fmt: skip
SEAM = [(60, 384), (120, 386), (184, 380), (236, 390), (288, 380), (352, 386), (412, 384)]
# A back tooth: its crown, and its two roots.
CROWN = [(130, 330), (120, 250), (134, 190), (176, 168), (212, 182), (236, 192), (260, 182),
         (296, 168), (338, 190), (352, 250), (342, 330), (332, 420), (322, 520), (306, 600),
         (288, 610), (274, 560), (262, 470), (236, 416), (210, 470), (198, 560), (184, 610),
         (166, 600), (150, 520), (140, 420)]  # fmt: skip
# The letter over the part that it pictures.
STROKES = {
    "n": [(158, 392), (166, 566), (366, 566)],
    "g": [(196, 452), (356, 388), (378, 570)],
    "m": [(40, 206), (432, 206), (432, 598), (40, 598)],
    "s": [(172, 572), (236, 262), (300, 572)],
}


def _smooth(points: Outline, closed: bool) -> str:
    """A soft line through the points."""
    ring = [(x, y, 0.0) for x, y in points]
    made = curve([*ring[-2:], *ring, *ring[:2]], 6)[12:-7] if closed else curve(ring, 6)
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in made)
    return f"M{d}Z" if closed else f"M{d}"


def _head(sound: str) -> str:
    """The cut head for n or for g."""
    tongue = TONGUES[sound]
    soft = SOFT["raised" if sound == "g" else "hanging"]

    def flesh(points: Outline, corners: str) -> str:
        """The skin under an open line, closed round `corners`, which are out of the picture."""
        d = _smooth(points, closed=False)
        return path(f"{d} {corners}Z", SKIN, "none", 0) + path(d, "none", INK, LINE)

    # The air in the nose, the mouth and the throat, up to the lips.
    out = path("M46,246 L82,268 L82,400 L80,430 L120,500 L330,920 H480 V300 L360,70 H120 Z", AIR,
               "none", 0)  # fmt: skip
    out += flesh(FACE, "L700,920 L700,-70")
    out += path(_smooth([*LIP, *ROOF, *soft, *NASAL], closed=True), SKIN, INK, LINE)
    out += flesh([*THROAT, *tongue, *JAW, *LOWER_LIP, *CHIN], "")
    out += path(_smooth([*tongue, *FLOOR], closed=True), TONGUE, INK, LINE)
    for tooth in (UPPER_TOOTH, LOWER_TOOTH):
        out += path(_smooth(tooth, closed=True), WHITE, INK, LINE)
    return out


def _lips() -> str:
    """The lower half of a face from the front, with the lips closed."""
    out = rect(0, -70, 700, 1000, SKIN, rx=0)
    # The wings of the nose and its holes, the groove under it, and the chin.
    for side in (-1, 1):
        wing = [(236 + side * x, y) for x, y in ((62, 60), (92, 104), (86, 146), (52, 152))]
        hole = [(236 + side * x, y) for x, y in ((20, 158), (38, 146), (56, 152))]
        out += path(_smooth(wing, closed=False), "none", INK, LINE)
        out += path(_smooth(hole, closed=False), "none", INK, LINE + 2)
        groove = [(236 + side * 16, 206), (236 + side * 18, 262)]
        out += path(_smooth(groove, closed=False), "none", SHADED, LINE + 2)
    out += path(
        _smooth([(176, 540), (236, 552), (296, 540)], closed=False), "none", SHADED, LINE + 2
    )
    out += path(_smooth(LIPS, closed=True), LIP_RED, INK, LINE)
    shine = [(150, 424), (190, 440), (236, 446)]
    out += path(_smooth(shine, closed=False), "none", "#f0a0a6", 9)
    return out + path(_smooth(SEAM, closed=False), "none", INK, LINE + 1.5)


def _tooth() -> str:
    """A back tooth in its gum, cut open so that the roots show."""
    out = rect(0, -70, 700, 1000, AIR, rx=0)
    gum = [(-60, 372), (40, 366), (110, 330), (160, 352), (236, 362), (312, 352), (362, 330),
           (430, 366), (540, 372)]  # fmt: skip
    out += path(f"{_smooth(gum, closed=False)} L700,960 L-70,960 Z", GUM, INK, LINE)
    whole = _smooth(CROWN, closed=True)
    out += path(whole, ROOT, INK, LINE)
    # The crown is what the gum leaves free.
    top = rect(0, 100, 470, 252, WHITE, rx=0)
    out += f'<clipPath id="crown">{top}</clipPath>'
    return out + f'<g clip-path="url(#crown)">{path(whole, ENAMEL, INK, LINE)}</g>'


def _picture(sound: str) -> str:
    if sound == "m":
        out = _lips()
    elif sound == "s":
        out = _tooth()
    else:
        out = _head(sound)
    if sound in STROKES:
        d = "M" + " L".join(f"{x},{y}" for x, y in STROKES[sound])
        d += "Z" if sound == "m" else ""
        out += path(d, "none", WHITE, 36, opacity=0.85) + path(d, "none", INK, 21)
    return out


# (the letter, what it pictures)
SOUNDS = (("n", ("the tip of", "the tongue")), ("g", ("the back of", "the tongue")),
          ("m", ("the mouth",)), ("s", ("a tooth",)))  # fmt: skip
SCALE = 0.345
# The part of a drawing that its frame shows, from the top.
TOP, HIGH = 96.0, 640.0


def cut_head(sound: str) -> str:
    """The cut head for a sound, 470 by 760 units, with the letter on the tongue."""
    frame = f'<clipPath id="cut-{sound}">{rect(0, 0, 470, 760, WHITE, rx=0)}</clipPath>'
    picture = f'<g transform="translate(0 -20)">{_picture(sound)}</g>'
    return f'{frame}<g clip-path="url(#cut-{sound})">{picture}</g>'


def mouths(root: Path) -> str:
    """The four parts, each beside its letter."""
    wide, high = 470 * SCALE, HIGH * SCALE
    frame = rect(0, 0, wide, high, WHITE, rx=12)
    out = f'<clipPath id="head">{frame}</clipPath>'
    for i, (sound, part) in enumerate(SOUNDS):
        x, y = (i % 2) * 306, (i // 2) * (high + 22)
        place = f'transform="translate(0 {-TOP * SCALE:.1f}) scale({SCALE})"'
        out += f'<g transform="translate({x} {y:.1f})"><g clip-path="url(#head)"><g {place}>'
        out += _picture(sound) + "</g></g>"
        out += rect(0.9, 0.9, wide - 1.8, high - 1.8, "none", INK, 1.8, rx=11) + "</g>"
        out += letter(sound, x + 204, y + 44, 54, 54, INK, 10)
        out += text(x + 231, y + 134, sound, 24, TEAL, Anchor.MIDDLE, Weight.BOLD)
        out += lines(x + 231, y + 160, list(part), 14.5, MUTED, Anchor.MIDDLE)
    return svg(600, 2 * high + 22, out)


FIGURES: dict[str, Draw] = {"mouths.svg": mouths}
