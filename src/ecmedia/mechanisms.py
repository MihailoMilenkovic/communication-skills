"""Read the six mechanisms, and which patterns use each, from the repository's own tables.

The website and the cards both label things by mechanism, so both read the
names from `theory/00-six-mechanisms.md` and each pattern's mechanisms from
the Mechanism column of `patterns/README.md`. A renamed mechanism or a
re-tagged pattern then changes every work at its next build.
Example: the row `| 04 | [Show only what changed](...) | M3 | ... |` gives
pattern "04" the mechanisms (M3,), and M3's plain name is "Send only what they lack".
"""

import re
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict

THEORY = Path("theory/00-six-mechanisms.md")
PATTERNS = Path("patterns/README.md")

# `| M3 | **Rate at the reader's knee** | Send only what they lack | Send only ... | Rate-... |`
MECHANISM_ROW = re.compile(
    r"^\| (?P<id>M\d) \| \*\*(?P<name>[^*]+)\*\* \| (?P<plain>[^|]+) \| (?P<line>[^|]+) \| "
    r"(?P<result>[^|]+) \|$",
    re.MULTILINE,
)
# `| 04 | [Show only what changed](04-show-only-what-changed.md) | M3 | ... |`
PATTERN_ROW = re.compile(
    r"^\| (?P<number>\d\d) \| \[(?P<title>[^\]]+)\]\((?P<href>[^)]+)\) \| (?P<ids>[^|]+) \|",
    re.MULTILINE,
)


class MechanismId(StrEnum):
    M0 = "M0"
    M1 = "M1"
    M2 = "M2"
    M3 = "M3"
    M4 = "M4"
    M5 = "M5"


# One categorical hue per mechanism, checked for color-blind separation as a set of six. The
# site's style sheet uses the same values; a mechanism is never shown by its color alone.
COLORS = {
    MechanismId.M0: "#f47230",
    MechanismId.M1: "#257de0",
    MechanismId.M2: "#00b894",
    MechanismId.M3: "#6a4ce2",
    MechanismId.M4: "#ee7fac",
    MechanismId.M5: "#008a17",
}


class Mechanism(BaseModel):
    """One row of the theory's mechanism table."""

    model_config = ConfigDict(frozen=True)

    id: MechanismId
    # The formal name, for the repository's own theory pages.
    name: str
    # The name that a work for a general reader shows, with no code: "Send only what they lack".
    plain: str
    # What the mechanism does, in one line.
    line: str
    # The known result of mathematics or information theory behind it.
    result: str


class PatternRef(BaseModel):
    """One row of the pattern index: the pattern and the mechanisms that it uses."""

    model_config = ConfigDict(frozen=True)

    number: str
    title: str
    # The pattern's file, relative to `patterns/`.
    href: str
    mechanisms: tuple[MechanismId, ...]


def mechanisms(root: Path) -> list[Mechanism]:
    """Return the six mechanisms in order, from the table of the theory entry."""
    text = (root / THEORY).read_text(encoding="utf-8")
    found = [
        Mechanism(
            id=MechanismId(m["id"]),
            name=m["name"].strip(),
            plain=m["plain"].strip(),
            line=m["line"].strip(),
            result=m["result"].strip(),
        )
        for m in MECHANISM_ROW.finditer(text)
    ]
    if [m.id for m in found] != list(MechanismId):
        raise ValueError(f"{THEORY}: expected one table row for each of M0 to M5")
    return found


def pattern_refs(root: Path) -> list[PatternRef]:
    """Return each pattern of the index with its mechanisms, in index order."""
    text = (root / PATTERNS).read_text(encoding="utf-8")
    refs = [
        PatternRef(
            number=m["number"],
            title=m["title"],
            href=m["href"],
            mechanisms=tuple(MechanismId(part.strip()) for part in m["ids"].split(",")),
        )
        for m in PATTERN_ROW.finditer(text)
    ]
    if not refs:
        raise ValueError(f"{PATTERNS}: no pattern rows found")
    return refs
