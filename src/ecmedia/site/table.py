"""The periodic table as Mendeleev left it: the elements of 1869, and three of his empty squares.

The shape is today's, because his own table stood on its side. A square is full when its element
was in his table (https://web.lemoyne.edu/GIUNTA/EA/MENDELEEVann.HTML). That table has 63
elements, and 62 are here: didymium turned out to be praseodymium and neodymium.

An orange square is an element that he described before anybody had seen it, with the year when it
turned up. The outlines are the rest. For example, gallium's square is orange: he described it in
1871, and it was found in 1875.
"""

import csv
import html
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.poster import DATA, group_of, period_of

TABLE_YEAR = 1869
DESCRIBED = ("Sc", "Ga", "Ge")
# Reported before 1869, but not in his table. Helium had only been seen in the light of the sun, and
# nobody had it on Earth until 1895. Terbium had been claimed in 1843.
NOT_IN_HIS_TABLE = ("He", "Tb")
# The two long rows under the table: the elements after lanthanum and after actinium.
LANTHANIDES, ACTINIDES = range(57, 72), range(89, 104)


class Square(BaseModel):
    model_config = ConfigDict(frozen=True)

    symbol: str
    name: str
    row: int
    column: int
    weight: float
    # None for an element that has been known since ancient times.
    found: int | None

    @property
    def kind(self) -> str:
        if self.symbol in DESCRIBED:
            return "described"
        if self.symbol in NOT_IN_HIS_TABLE:
            return "absent"
        return "known" if self.found is None or self.found <= TABLE_YEAR else "absent"

    @property
    def shows(self) -> str:
        """The symbol. On one of his empty squares it falls into place, over a question mark."""
        return f"<em>{self.symbol}</em>" if self.kind == "described" else self.symbol


def load_squares(root: Path) -> list[Square]:
    """Every element at its place; the two long rows are rows 9 and 10, with a gap above."""
    with (root / DATA).open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    squares = []
    for row in rows:
        number, year = int(row["AtomicNumber"]), row["YearDiscovered"]
        period, group = period_of(number), group_of(number)
        for line, numbers in ((9, LANTHANIDES), (10, ACTINIDES)):
            if number in numbers:
                period, group = line, number - numbers.start + 3
        if group is None:
            raise ValueError(f"no column for {row['Symbol']}")
        squares.append(
            Square(
                symbol=row["Symbol"],
                name=row["Name"],
                row=period,
                column=group,
                weight=float(row["AtomicWeight"]),
                found=None if year == "Ancient" else int(year),
            )
        )
    return squares


def table_html(squares: list[Square]) -> str:
    # The squares fill as Mendeleev went, from light to heavy. Then his gaps, as they were found.
    known = sorted((s for s in squares if s.kind == "known"), key=lambda s: s.weight)
    later = sorted((s for s in squares if s.kind == "described"), key=lambda s: s.found or 0)
    turns = {s.symbol: turn for group in (known, later) for turn, s in enumerate(group)}
    cells = "".join(
        f'<i class="{s.kind}" style="grid-area:{s.row}/{s.column}'
        f'{f";--turn:{turns[s.symbol]}" if s.symbol in turns else ""}">{s.shows}</i>'
        for s in squares
    )
    scandium, gallium, germanium = (
        f"{html.escape(s.name)}, found {s.found}" for s in squares if s.kind == "described"
    )
    says = (
        f"The periodic table. {len(known)} squares are filled, for the elements in his table of "
        "1869. Three are orange: scandium, gallium and germanium, which he left empty. The rest "
        "are outlines."
    )
    return (
        f'<div class="mendeleev" role="img" aria-label="{says}">{cells}'
        f'<b class="one">{scandium}</b><b class="two">{gallium}<br>{germanium}</b></div>'
    )


def words(root: Path) -> dict[str, str]:
    squares = load_squares(root)
    return {
        "mendeleev": table_html(squares),
        "known": str(sum(s.kind == "known" for s in squares)),
        "last_found": str(max(s.found or 0 for s in squares if s.kind == "described")),
    }
