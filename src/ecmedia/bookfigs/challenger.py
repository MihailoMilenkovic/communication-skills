"""Figures: the ice water test."""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    INK,
    MUTED,
    ORANGE,
    RED,
    SLATE,
    TEAL,
    WHITE,
    Anchor,
    Draw,
    Weight,
    arrow,
    circle,
    line,
    lines,
    rect,
    svg,
    text,
)
from ecmedia.bookfigs.icewater import clamp, glass_of_water, rubber
from ecmedia.bookfigs.view import View, shadow


def ice_test(root: Path) -> str:
    """The rubber in the clamp and out of it again, in the air and in ice water."""
    out = ""
    held = [*clamp(0.42), rubber(2.6, 1.15, 0.37).moved(-0.45, 0, 1.33)]
    for x, name, said, pressed, colour in (
        (0.0, "Warm, in the air", ["It springs back."], 1.0, TEAL),
        (306.0, "Cold, in ice water", ["It stays flat,", "for seconds."], 0.42, RED),
    ):
        out += text(x, 18, name, 17, INK, weight=Weight.BOLD)
        if pressed == 1.0:
            view = View(scale=14, cx=x + 74, cy=184, outer=1.2, inner=0.7)
            out += view.draw(shadow([held[0], held[-1]]), held)
        else:
            out += glass_of_water(View(scale=11.4, cx=x + 72, cy=190, outer=1.1, inner=0.6))
        out += arrow(x + 142, 140, x + 168, 140, MUTED, 2.4)
        # Out of the clamp, and larger, so that its shape shows.
        view = View(scale=25, cx=x + 228, cy=128)
        piece = rubber(3.2, 1.3, pressed).moved(0, 0, 0.65 * pressed)
        out += view.draw(shadow([piece]), [piece])
        out += lines(x + 228, 206, said, 15.5, colour, Anchor.MIDDLE, Weight.BOLD, 1.2)
    return svg(600, 236, out)


# The temperature of the booster joints in Fahrenheit, for each flight before Challenger whose
# boosters were recovered: figures 6 and 7 of volume 1, chapter 6 of the commission's report, and
# its table of flights. On the first ones hot gas had got at a seal; on the others it had not.
DAMAGED = (53, 57, 58, 63, 70, 70, 75)
UNHARMED = (66, 67, 67, 67, 68, 69, 70, 70, 72, 73, 75, 76, 76, 78, 79, 81)
# The engineers' own estimate for the joints on the morning of the launch.
FORECAST = 29


def _at(fahrenheit: float) -> float:
    return 20 + (fahrenheit - 25) * 9.6


def _strip(base: float, title: str, dots: list[tuple[int, str]]) -> str:
    """One row of flights on the scale of temperature, with the launch marked in the cold."""
    out = text(0, base - 224, title, 19, INK, weight=Weight.BOLD)
    out += rect(_at(FORECAST) - 15, base - 196, 30, 196, "#d7e3ec", rx=4)
    out += lines(_at(FORECAST) + 22, base - 176, ["28 January 1986"], 14, TEAL)
    out += line(0, base, 600, base, SLATE, 2)
    for f in range(30, 81, 10):
        out += line(_at(f), base, _at(f), base + 7, SLATE, 2)
        out += text(_at(f), base + 26, f"{f} \u00b0F", 14, INK, Anchor.MIDDLE)
        out += text(_at(f), base + 44, f"{round((f - 32) / 1.8)} \u00b0C", 12, MUTED,
                    Anchor.MIDDLE)  # fmt: skip
    # Each dot goes as low as it can without touching one that is there already.
    r = 8.6
    placed: list[tuple[float, int]] = []
    for f, colour in dots:
        level = 0
        while any(level == other and abs(_at(f) - x) < 2 * r + 0.8 for x, other in placed):
            level += 1
        placed.append((_at(f), level))
        out += circle(_at(f), base - 14 - level * (2 * r + 1.4), r, colour, WHITE, 1)
    return out


def flights(root: Path) -> str:
    """The damaged flights alone, and then every flight, on one scale of temperature."""
    damaged = [(f, ORANGE) for f in DAMAGED]
    out = text(0, 28, "Cold, and trouble with the seals", 28, INK, weight=Weight.BOLD)
    out += _strip(330, "The flights with damage", damaged)
    out += _strip(676, "All the flights", damaged + [(f, TEAL) for f in UNHARMED])
    out += line(_at(65), 520, _at(65), 676, INK, 1.4, "3 6")
    out += lines(_at(65) - 10, 536, ["Colder than this,", "every flight had damage."], 14, INK,
                 Anchor.END)  # fmt: skip
    out += circle(9, 756, 8, ORANGE) + text(26, 761, "hot gas had got at a seal", 15, INK)
    out += circle(269, 756, 8, TEAL) + text(286, 761, "nothing wrong", 15, INK)
    return svg(600, 776, out)


FIGURES: dict[str, Draw] = {
    "ice-test.svg": ice_test,
    "flights.svg": flights,
}
