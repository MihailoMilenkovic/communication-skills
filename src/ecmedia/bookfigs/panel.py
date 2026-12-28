"""Figure: the hours of the accident at Three Mile Island, and what the control room was told."""

from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs.draw import (
    EMBER,
    INK,
    ORANGE,
    SLATE,
    TEAL,
    Draw,
    Weight,
    line,
    lines,
    path,
    rect,
    svg,
    text,
)


class Sign(BaseModel):
    """Something that the control room was told, and when, in minutes after four o'clock."""

    model_config = ConfigDict(frozen=True)

    minute: float
    clock: str
    words: tuple[str, ...]
    helped: bool = False


# From the narratives of the Kemeny and the Rogovin reports.
SIGNS: tuple[Sign, ...] = (
    Sign(minute=0.2, clock="4:00", words=("The valve sticks open. Its light goes out.",)),
    Sign(minute=2, clock="4:02", words=("Low pressure. The emergency pumps come on.",)),
    Sign(minute=4.6, clock="4:04", words=("The tank looks full. They turn the pumps down.",)),
    Sign(minute=11, clock="4:11", words=("Alarm: water on the floor of the reactor building.",)),
    Sign(minute=15, clock="4:15", words=("The drain tank bursts.",)),
    Sign(minute=20, clock="4:20", words=("Six feet of water down there, says the computer.",)),
    Sign(minute=45, clock="4:45", words=("The tank still looks full. The pressure is still low.",)),
    Sign(minute=74, clock="5:14", words=("The big pumps shake. They turn two of them off.",)),
    Sign(minute=101, clock="5:41", words=("They turn off the other two.",)),
    Sign(minute=135, clock="6:15", words=("By now the top of the fuel is out of the water.",)),
    Sign(minute=142, clock="6:22", words=("Brian Mehler has the second valve shut.",), helped=True),
)


def hours(root: Path) -> str:
    """The time that the valve stood open, to scale, with a line from each sign to its moment."""
    top, tall, x = 84.0, 660.0, 40.0
    scale = tall / 142
    out = text(0, 28, "Open for 2 hours and 22 minutes", 28, INK, weight=Weight.BOLD)
    below = "The orange bar is to scale. All that time the water was running out."
    out += text(0, 56, below, 15.5, INK)
    out += rect(x - 11, top, 22, tall, ORANGE, rx=3)
    for half in range(5):
        y = top + half * 30 * scale
        out += line(x - 20, y, x - 11, y, SLATE, 2)
    step = tall / (len(SIGNS) - 1)
    for i, sign in enumerate(SIGNS):
        at, y = top + sign.minute * scale, top + i * step
        colour = TEAL if sign.helped else INK
        near, mid, far = x + 12, x + 40, x + 70
        out += path(f"M{near:g},{at:.1f} C{mid:g},{at:.1f} {mid:g},{y:.1f} {far:g},{y:.1f}",
                    "none", TEAL if sign.helped else SLATE, 1.8)  # fmt: skip
        out += text(x + 78, y + 6, sign.clock, 17, TEAL if sign.helped else EMBER,
                    weight=Weight.BOLD)  # fmt: skip
        out += lines(x + 126, y + 6, list(sign.words), 16.5, colour)
    return svg(600, 770, out)


FIGURES: dict[str, Draw] = {
    "hours.svg": hours,
}
