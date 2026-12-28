"""Write, or check, the table of tactics that no principle explains.

The table lives between two markers in `tactics/README.md`. `task gaps`
rewrites it, and `task check` fails when it is stale, so the gaps in the
theory stay visible. Example row:
`| [Hand out pencils](hand-out-pencils.md) | E1 | 22 |`.
"""

import argparse
import sys
from enum import StrEnum
from pathlib import Path, PurePosixPath

from kbcheck.check import load
from kbcheck.models import Tactic

BEGIN = "<!-- gaps:begin -->"
END = "<!-- gaps:end -->"
INDEX = Path("tactics/README.md")
TACTICS = PurePosixPath("tactics")


class Mode(StrEnum):
    CHECK = "check"
    WRITE = "write"


def table(root: Path) -> str:
    """Return the Markdown table of the tactics under `root` that name no principle."""
    rows = []
    for item in load(root).entries:
        entry = item.entry
        if isinstance(entry, Tactic) and not entry.principles:
            numbers = ", ".join(
                p.removeprefix("patterns/").split("-", 1)[0] for p in entry.patterns
            )
            link = item.path.relative_to(TACTICS)
            rows.append(f"| [{entry.title}]({link}) | {entry.evidence} | {numbers} |")
    header = "| Tactic | Evidence | Patterns |\n|---|---|---|\n"
    return header + "\n".join(sorted(rows)) + "\n"


def render(root: Path) -> str:
    """Return `tactics/README.md` with its gap table replaced by the current one."""
    before, begin, rest = (root / INDEX).read_text(encoding="utf-8").partition(BEGIN)
    _, end, after = rest.partition(END)
    if not begin or not end:
        raise SystemExit(f"{INDEX}: needs {BEGIN}, then {END}")
    return f"{before}{BEGIN}\n{table(root)}{END}{after}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", default=".", type=Path)
    parser.add_argument("--mode", choices=[m.value for m in Mode], default=Mode.CHECK.value)
    args = parser.parse_args()
    root = args.root.resolve()
    fresh = render(root)
    if Mode(args.mode) is Mode.WRITE:
        (root / INDEX).write_text(fresh, encoding="utf-8")
        return 0
    if (root / INDEX).read_text(encoding="utf-8") != fresh:
        print(f"{INDEX}: the gap table is stale: run `task gaps`", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
