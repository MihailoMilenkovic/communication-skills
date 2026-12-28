"""Figures: a receipt for eggs."""

from pathlib import Path

from ecmedia.bookfigs.draw import (
    BODY,
    INK,
    RED,
    WHITE,
    Anchor,
    Draw,
    Weight,
    line,
    path,
    svg,
    text,
)

GREY = "#cbd5e1"

# What Operator paid, in cents, line by line, from Geoffrey Fowler's article.
RECEIPT = [
    ("A dozen eggs", 1319),
    ("Delivery", 799),
    ("Service fee", 400),
    ("Priority fee", 300),
    ("Tip", 300),
    ("Bag", 25),
]


def dollars(cents: int) -> str:
    return f"${cents // 100}.{cents % 100:02d}"


def receipt(root: Path) -> str:
    """The receipt, with the total as its biggest number."""
    left, right, step = 172.0, 428.0, 23.0
    bottom = 62 + step * len(RECEIPT) + 62
    teeth = "".join(
        f"L{right - i * 16 - 8:g},{bottom - 9:g} L{right - i * 16 - 16:g},{bottom:g} "
        for i in range(16)
    )
    out = path(f"M{left},6 H{right} V{bottom} {teeth}Z", WHITE, GREY, 1.6)
    out += text(300, 36, "Groceries", 16, INK, Anchor.MIDDLE, Weight.BOLD)
    for i, (name, cents) in enumerate(RECEIPT):
        y = 66 + i * step
        out += text(left + 20, y, name, 13.5, BODY)
        out += text(right - 20, y, dollars(cents), 13.5, BODY, Anchor.END)
    y = 66 + step * len(RECEIPT)
    out += line(left + 20, y - 10, right - 20, y - 10, GREY, 1.5)
    out += text(left + 20, y + 20, "Total", 20, INK, weight=Weight.BOLD)
    total = dollars(sum(cents for _, cents in RECEIPT))
    out += text(right - 20, y + 20, total, 24, RED, Anchor.END, Weight.BOLD)
    return svg(600, bottom + 6, out)


# What the person asks for, and what comes back. The words are ours.
FIGURES: dict[str, Draw] = {
    "receipt.svg": receipt,
}
