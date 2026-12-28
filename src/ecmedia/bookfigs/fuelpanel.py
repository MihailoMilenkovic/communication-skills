"""One of the fuel gauges of a Boeing 707, from the front, with next to nothing on it.

The five gauges of the real panel are round black dials with white marks, in a photograph on the
FAA's page about Avianca 52. The figures on this scale are ours.
"""

import math

from ecmedia.bookfigs.draw import INK, ORANGE, WHITE, Anchor, Weight, circle, line, path, text

START, SWEEP, MOST = 135.0, 270.0, 16


def _spot(r: float, value: float) -> tuple[float, float]:
    a = math.radians(START + SWEEP * value / MOST)
    return r * math.cos(a), r * math.sin(a)


def fuel_gauge(x: float, y: float, r: float) -> str:
    """The dial, `r` in radius with its rim, and its pointer just over nothing."""
    out = circle(0, 0, r, "#4d5864", INK, 1.6) + circle(0, 0, r * 0.93, "#8f9ba7", INK, 0.8)
    out += circle(0, 0, r * 0.87, "#1a222b", INK, 1.6)
    # What is left, in orange.
    (x0, y0), (x1, y1) = _spot(r * 0.8, 0), _spot(r * 0.8, 1.5)
    out += path(f"M{x0:.1f},{y0:.1f} A{r * 0.8:.1f},{r * 0.8:.1f} 0 0 1 {x1:.1f},{y1:.1f}", "none",
                ORANGE, r * 0.05)  # fmt: skip
    for k in range(2 * MOST + 1):
        value = k / 2
        long = value % 2 == 0
        out += line(*_spot(r * (0.69 if long else 0.75), value), *_spot(r * 0.82, value), WHITE,
                    2.2 if long else 1.1)  # fmt: skip
        if value % 4 == 0:
            a, b = _spot(r * 0.56, value)
            out += text(a, b + r * 0.055, f"{value:g}", r * 0.16, WHITE, Anchor.MIDDLE, Weight.BOLD)
    out += text(0, -r * 0.24, "FUEL", r * 0.15, WHITE, Anchor.MIDDLE, Weight.BOLD)
    out += text(0, r * 0.62, "LBS \u00d7 1000", r * 0.095, WHITE, Anchor.MIDDLE)
    tip, tail = _spot(r * 0.79, 0.5), _spot(-r * 0.22, 0.5)
    side = (-tip[1] * 0.07, tip[0] * 0.07)
    points = " L".join(f"{a:.1f},{b:.1f}" for a, b in (tip, side, tail, (-side[0], -side[1])))
    out += path(f"M{points} Z", WHITE, INK, 0.8)
    out += circle(0, 0, r * 0.085, "#4d5864", INK, 1)
    return f'<g transform="translate({x:g} {y:g})">{out}</g>'
