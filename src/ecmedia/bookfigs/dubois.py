"""Figure: English names for the bars of a sheet by Du Bois and his students, to lie over its scan.

The scan is `scans/dubois-illiteracy.jpg`, and the places are in its own pixels.
"""

from pathlib import Path

from ecmedia.bookfigs.draw import INK, WHITE, Draw, Weight, svg, text

# The name of a bar, its middle from the top of the sheet, and where the bar ends.
BARS: tuple[tuple[str, float, float], ...] = (
    ("Romania", 281, 705), ("Serbia", 346, 697), ("Russia", 410, 695),
    ("Black Americans", 475, 571), ("Hungary", 540, 563), ("Italy", 605, 467),
    ("Austria", 685, 399), ("Ireland", 749, 320), ("France", 814, 224), ("Sweden", 880, 126),
)  # fmt: skip
BARS_START = 121
# A bar shorter than this has its name beside it.
ROOM = 140


def illiteracy_names(root: Path) -> str:
    """The country of each bar, inside it where it fits."""
    out = ""
    for name, y, end in BARS:
        fits = end - BARS_START > ROOM
        out += text(
            BARS_START + 14 if fits else end + 12,
            y + 8,
            name,
            23,
            WHITE if fits else INK,
            weight=Weight.BOLD,
        )
    return svg(790, 940, out)


FIGURES: dict[str, Draw] = {"illiteracy-names.svg": illiteracy_names}
