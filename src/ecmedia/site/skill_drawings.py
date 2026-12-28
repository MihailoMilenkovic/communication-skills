"""The drawn pairs on the page of the skill for pictures: a bad and a good one for each principle.

Each drawing shows the example that the text of the skill gives in words: "Two bars, 50 and 52, on
an axis that starts at 49" is a drawing of those two bars. `PAIRS` finds them by the heading in the
text, so a principle with a new name stops the build until its drawings follow.
"""

import html
import math
from collections.abc import Callable, Sequence
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

INK, GREY, HOT, TEAL, BLUE = "#0f172a", "#c3cbd4", "#ff6b35", "#17757a", "#4363d8"
SLATE, MARKED, RULE = "#7b93ab", "#ffe3d6", "#dfe4ea"
WIDTH, HEIGHT = 340, 190

Rows = Sequence[tuple[str, float]]
WASTE: Rows = (("Fish", 32), ("Pasta", 18), ("Salad", 14), ("Curry", 8))


class Drawing(BaseModel):
    """One picture, and how much of its side of the text it already shows."""

    model_config = ConfigDict(frozen=True)

    svg: str
    # So many paragraphs and code blocks of the text are in the picture, and don't repeat under it.
    shows: int = 0


class Form(StrEnum):
    """What the words of an example are, so that they look like it."""

    MESSAGE = "message"
    EMAIL = "email"
    PAGE = "page"
    NOTE = "note"


class Pair(BaseModel):
    """How the two sides of an example look, beside their words."""

    model_config = ConfigDict(frozen=True)

    bad: Drawing | None = None
    good: Drawing | None = None
    # For a side without a drawing.
    form: Form | None = None


class Anchor(StrEnum):
    START = "start"
    MIDDLE = "middle"
    END = "end"


def _svg(body: str, label: str = "") -> str:
    """Wrap `body`. Without a label, the text beside the picture says the same."""
    role = f'role="img" aria-label="{html.escape(label)}"' if label else 'aria-hidden="true"'
    return f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" {role}>{body}</svg>'


def _text(
    x: float,
    y: float,
    words: str,
    size: int = 14,
    anchor: Anchor = Anchor.START,
    fill: str = INK,
    weight: int = 500,
) -> str:
    return (
        f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
        f'font-weight="{weight}">{html.escape(words)}</text>'
    )


def _rect(
    x: float, y: float, wide: float, high: float, fill: str, round_: int = 2, edge: int = 0
) -> str:
    stroke = f' stroke="{INK}" stroke-width="{edge}"' if edge else ""
    return (
        f'<rect x="{x:g}" y="{y:g}" width="{wide:g}" height="{high:g}" rx="{round_}" '
        f'fill="{fill}"{stroke}/>'
    )


def _line(d: str, stroke: str, width: float) -> str:
    return (
        f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width:g}" '
        'stroke-linejoin="round" stroke-linecap="round"/>'
    )


def _through(points: Sequence[tuple[float, float]]) -> str:
    return "M" + " L".join(f"{x:g},{y:g}" for x, y in points)


def _plain(value: float) -> str:
    return f"{value:g}"


def _bars(
    rows: Rows,
    *,
    left: float,
    top: float,
    scale: float,
    high: float = 20,
    gap: float = 12,
    fill: str = GREY,
    hot: str = "",
    value: Callable[[float], str] = _plain,
) -> str:
    """Bars that lie, each with its name before it and its value after it."""
    parts = []
    for i, (name, amount) in enumerate(rows):
        y, long = top + i * (high + gap), amount * scale
        base = y + high * 0.72
        parts += [
            _text(left - 10, base, name, anchor=Anchor.END),
            _rect(left, y, long, high, HOT if name == hot else fill),
            _text(left + long + 8, base, value(amount), weight=700),
        ]
    return "".join(parts)


def _forty_charts() -> str:
    parts = []
    for i in range(40):
        x, y = 16 + i % 8 * 39, 12 + i // 8 * 34
        parts.append(_rect(x, y, 34, 28, "#e4e8ed", 3))
        for dx, high in ((6, 4 + i * 7 % 15), (14, 4 + i * 5 % 16), (22, 4 + i * 11 % 17)):
            parts.append(_rect(x + dx, y + 25 - high, 6, high, "#8a9aab", 0))
    return "".join(parts)


def _five_complaints() -> str:
    rows = (("Too slow", 120), ("Crashes", 88), ("Price", 60), ("Login", 42), ("Search", 30))
    return _bars(rows, left=90, top=12, scale=1.6, high=22, hot="Too slow")


def _pie() -> str:
    parts, start = [], -90.0
    slices = (("A", 23, SLATE), ("B", 26, "#6c839b"), ("C", 25, "#a9bacb"), ("D", 26, "#8fa3b8"))
    for name, share, fill in slices:
        end = start + share * 3.6
        (x1, y1), (x2, y2) = (
            (170 + 74 * math.cos(math.radians(a)), 95 + 74 * math.sin(math.radians(a)))
            for a in (start, end)
        )
        middle = math.radians((start + end) / 2)
        parts += [
            f'<path d="M170,95 L{x1:.1f},{y1:.1f} A74,74 0 0 1 {x2:.1f},{y2:.1f} Z" '
            f'fill="{fill}" stroke="#fff" stroke-width="2"/>',
            _text(
                round(170 + 89 * math.cos(middle)),
                round(100 + 89 * math.sin(middle)),
                name,
                anchor=Anchor.MIDDLE,
            ),
        ]
        start = end
    return "".join(parts)


def _four_bars() -> str:
    rows = (("B", 26), ("D", 26), ("C", 25), ("A", 23))
    return _bars(
        rows, left=44, top=16, scale=9, high=28, gap=14, fill=TEAL, value=lambda v: f"{v:g}%"
    )


def _pages(rows: Sequence[tuple[str, str]], marked: str = "") -> str:
    parts = []
    for i, (name, time) in enumerate(rows):
        y, weight = 14 + i * 34, 700 if name == marked else 500
        ground = (
            _rect(12, y - 2, 316, 30, MARKED, 6)
            if name == marked
            else _line(f"M20,{y + 29} H320", RULE, 1)
        )
        parts += [
            ground,
            _text(24, y + 18, name, 15, weight=weight),
            _text(314, y + 18, time, 15, Anchor.END, weight=weight),
        ]
    return "".join(parts)


def _two_columns(start: int, unit: float, hot: str = "") -> str:
    """The values 50 and 52, on an axis that begins at `start`."""
    parts = [_line("M60,170 H290", INK, 2), _text(50, 175, str(start), anchor=Anchor.END)]
    for x, value in ((90, 50), (200, 52)):
        high = (value - start) * unit
        parts += [
            _rect(x, 169 - high, 60, high, HOT if str(value) == hot else GREY, 0),
            _text(x + 30, 160 - high, str(value), 15, Anchor.MIDDLE, weight=700),
        ]
    return "".join(parts)


def _two_months(change: str = "") -> str:
    """Sales in two months, with the `change` between them if somebody has worked it out."""
    body = ""
    for x, name, sales in ((86, "May", 480), (194, "June", 552)):
        high = sales / 4.6
        body += _rect(x, 164 - high, 60, high, HOT if change and name == "June" else GREY)
        body += _text(x + 30, 182, name, 14, Anchor.MIDDLE)
        body += _text(x + 30, 156 - high, str(sales), 15, Anchor.MIDDLE, weight=700)
    if change:
        body += _line("M126,30 H172 M164,24 L172,30 L164,36", INK, 2.5)
        body += _text(149, 20, change, 16, Anchor.MIDDLE, weight=800)
    return body


def _sourced(source: str, more: Sequence[str] = ()) -> str:
    """The same small chart, with what stands under it. What can be clicked is underlined."""
    values = (30, 42, 38, 55, 61, 74)
    body = "".join(_rect(60 + i * 38, 104 - v, 26, v, GREY) for i, v in enumerate(values))
    body += _line("M52,105 H286", INK, 1.5) + _text(52, 128, source, 13)
    for i, words in enumerate(more):
        y = 154 + 22 * i
        body += _text(52, y, words, 13, fill=TEAL, weight=700)
        body += _line(f"M52,{y + 4} H{52 + 6.6 * len(words):g}", TEAL, 1)
    return body


def _waste(title: Sequence[str], hot: str = "") -> str:
    head = "".join(_text(16, 24 + 21 * i, line, 18, weight=800) for i, line in enumerate(title))
    return head + _bars(WASTE, left=66, top=62, scale=7, gap=11, hot=hot)


def _cluttered() -> str:
    parts = [_rect(8, 8, 324, 174, "#dfe3e8", 0, 3)]
    parts += [_line(f"M20,{y} H320", "#8f9baa", 1.5) for y in range(24, 176, 15)]
    parts += [_line(f"M{x},22 V170", "#8f9baa", 1.5) for x in range(20, 330, 30)]
    for i, (_, value) in enumerate(WASTE):
        x, high = 46 + i * 68, value * 3.8
        y = 168 - high
        parts += [
            _rect(x, y, 34, high, SLATE, 0),
            f'<path d="M{x},{y:g} l12,-10 h34 l-12,10 Z" fill="#9fb0c2"/>',
            f'<path d="M{x + 34},{y:g} l12,-10 v{high:g} l-12,10 Z" fill="#5f768d"/>',
        ]
    return "".join(parts)


def _clean() -> str:
    parts = []
    for i, (name, value) in enumerate(WASTE):
        x, high = 40 + i * 68, value * 4
        parts += [
            _rect(x, 160 - high, 44, high, TEAL),
            _text(x + 22, 152 - high, f"{value:g}", 15, Anchor.MIDDLE, weight=700),
            _text(x + 22, 180, name, anchor=Anchor.MIDDLE),
        ]
    return "".join(parts)


CITIES = (
    ("Oslo", (40, 52, 60, 78), "#d9480f"),
    ("Rome", (60, 66, 58, 60), TEAL),
    ("Bern", (30, 28, 38, 40), BLUE),
    ("Kyiv", (20, 16, 18, 22), "#8a5a00"),
)


def _city_lines(step: int) -> str:
    return _line(f"M20,176 H{40 + 3 * step}", INK, 1.5) + "".join(
        _line(_through([(30 + i * step, 170 - v * 1.7) for i, v in enumerate(values)]), fill, 4)
        for _, values, fill in CITIES
    )


def _with_legend() -> str:
    return _city_lines(66) + "".join(
        _rect(264, 34 + i * 28, 16, 10, fill) + _text(288, 44 + i * 28, name)
        for i, (name, _, fill) in enumerate(CITIES)
    )


def _with_names() -> str:
    return _city_lines(78) + "".join(
        _text(274, 175 - values[-1] * 1.7, name, 15, fill=fill, weight=700)
        for name, values, fill in CITIES
    )


OTHERS = (
    ((20, 24, 30, 28, 33), "#e6194b"),
    ((44, 40, 46, 43, 48), "#3cb44b"),
    ((60, 64, 58, 66, 63), BLUE),
    ((30, 36, 34, 41, 38), "#c9a800"),
    ((74, 70, 77, 72, 80), "#911eb4"),
    ((12, 16, 13, 19, 15), "#46b8c8"),
    ((52, 56, 50, 53, 57), "#f032e6"),
    ((84, 88, 83, 90, 86), "#808000"),
    ((38, 30, 41, 35, 44), "#9a6324"),
)
YOURS = (26, 38, 52, 69, 96)


def _country(values: Sequence[int], stroke: str, width: float) -> str:
    return _line(
        _through([(20 + i * 66, 182 - v * 1.75) for i, v in enumerate(values)]), stroke, width
    )


def _ten_colours() -> str:
    lines = "".join(_country(values, colour, 3) for values, colour in OTHERS)
    return lines + _country(YOURS, "#f58231", 3)


def _one_colour() -> str:
    lines = "".join(_country(values, "#cfd5dc", 3) for values, _ in OTHERS)
    return lines + _country(YOURS, HOT, 6) + _text(294, 22, "You", 16, fill=HOT, weight=800)


def _seats_as_list() -> str:
    seats = ["Ana, Ben, Cem", "Dina, Eva, Finn", "Gus, Hana, Ida"]
    seats += ["Jan, Kim, Leo", "Mia, Noah, Omar", "Pia, Quinn, Rosa"]
    return "".join(
        _rect(24, 17 + i * 28, 8, 8, INK, 4) + _text(44, 27 + i * 28, f"Table {i + 1}: {who}", 16)
        for i, who in enumerate(seats)
    )


def _seats_as_room() -> str:
    room = _rect(50, 10, 240, 168, "#fff", 4, 3) + _rect(110, 12, 120, 26, MARKED, 0)
    door = _rect(150, 174, 40, 8, "#fff", 0) + _text(170, 169, "Door", anchor=Anchor.MIDDLE)
    tables = "".join(
        f'<circle cx="{x}" cy="{y}" r="19" fill="#fff" stroke="{INK}" stroke-width="2"/>'
        + _text(x, y + 5, str(i + 1), 15, Anchor.MIDDLE, weight=700)
        for i, (x, y) in enumerate((x, y) for y in (70, 126) for x in (95, 170, 245))
    )
    return room + _text(170, 30, "Stage", anchor=Anchor.MIDDLE) + door + tables


def _orders(first: str = "", value: Callable[[float], str] = _plain) -> str:
    rows = (("North", 27), ("South", 25))
    return _bars(rows, left=70, top=52, scale=7.5, high=36, gap=22, hot=first, value=value)


def _overlapping() -> str:
    labels = _text(190, 75, "North: 27 orders", 16, weight=700)
    return _orders(value=lambda _: "") + labels + _text(200, 84, "Record month", 16, weight=700)


def _apart() -> str:
    return _orders("North") + _text(70, 40, "Record month", 16, weight=700)


def _pair(bad: str, good: str) -> Pair:
    return Pair(bad=Drawing(svg=_svg(bad)), good=Drawing(svg=_svg(good)))


VAGUE = "Food waste by dish"
CLEAR = ("Fish is wasted most:", "32 of 70 portions")
_FISH = _svg(_waste(CLEAR, "Fish"), " ".join(CLEAR))
_SLOW = (("/search", "9.0 s"), ("/reports", "3.2 s"), ("/basket", "2.6 s"), ("/account", "2.4 s"))
_BY_ADDRESS = (("/about", "2.1 s"), ("/account", "2.4 s"), ("/basket", "2.6 s"))

# By the heading of the principle, or of the part, that they belong to.
PAIRS = {
    "Do the work for the reader": _pair(_two_months(), _two_months("+15%")),
    "Let curious people go deeper": _pair(
        _sourced("Source: internal data"),
        _sourced("Orders from January to June 2026 [3]", ("[3] All the numbers (CSV)",)),
    ),
    "Start with the question": _pair(_forty_charts(), _five_complaints()),
    "Pick a chart that people can already read": _pair(_pie(), _four_bars()),
    "Put the important things first": _pair(
        _pages((*_BY_ADDRESS, ("/blog", "2.2 s"), ("/careers", "2.0 s"))),
        _pages((*_SLOW, ("/blog", "2.2 s")), "/search"),
    ),
    "Don't mislead anyone": _pair(_two_columns(49, 43, "52"), _two_columns(0, 2.5)),
    "Say the main point in the title": Pair(
        bad=Drawing(svg=_svg(_waste((VAGUE,)), VAGUE), shows=1), good=Drawing(svg=_FISH, shows=1)
    ),
    "Get rid of the clutter": _pair(_cluttered(), _clean()),
    "Label things directly": _pair(_with_legend(), _with_names()),
    "Use colour for a reason": _pair(_ten_colours(), _one_colour()),
    "Make it look like the real thing": _pair(_seats_as_list(), _seats_as_room()),
    "Look at the finished picture": _pair(_overlapping(), _apart()),
    # The title and the chart in plain text.
    "A full example": Pair(good=Drawing(svg=_FISH, shows=2)),
}
