"""Data that a website offers to its visitors, as CSV files.

Each has clear column names with their units, and a last column that says where a row comes from, so
that a file still says it when somebody has moved it.
"""

import csv
import io
from collections.abc import Iterable, Sequence

type Cell = str | int | float


def csv_text(columns: Sequence[str], rows: Iterable[Sequence[Cell]], source: str) -> str:
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow([*columns, "source"])
    table.writerows([*row, source] for row in rows)
    return out.getvalue()
