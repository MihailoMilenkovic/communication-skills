"""Build a book: its figures, then its chapters and references as A5 PDFs.

`BOOKS` holds what is particular to a book: its folder under `media/book/`,
its parts, and what each chapter is about. A book's folder has `chapters/`,
`sources/`, `figures/`, `before.md` and `about.md`.

- `chapters/NN-<slug>.md` is chapter NN. `NNa-<slug>.md` is an interlude, a
  story of a page or two that comes after chapter NN, without a number.
- `sources/NN.md` has the references of chapter NN and of its interlude, one on a line, each with
  its key: ``- `key` Author, title, year. Link``. In a chapter, `[@key]` puts the number there.
- `before.md` is the page before the first chapter: why the subject concerns the reader.
- `about.md` is the last section before the references: who made the book, and how.
- `figures/` is drawn from code, in `ecmedia.bookfigs`, with the cover and the
  picture that opens a chapter. A test fails when it is stale.

`media/book/` also has the page design (`template.typ`, `book.lua`), the printed
cover (`cover.typ`), the data in `data/` and the scans of old prints in `scans/`.
`task book:figures` writes the figures, and `task book` runs pandoc (Markdown
to Typst) and typst (Typst to PDF). It makes four files in `build/book/`:

- `<folder>.pdf`, to read on a screen: the cover, then the pages, at trim size.
- `<folder>-interior.pdf`, for a printer: the pages, with their bleed.
- `<folder>-cover.pdf`, for a printer: the back, the spine and the front in one.
- `poster-<folder>.pdf`, for a wall: the spread that has the whole book on it, on A3.
"""

import argparse
import re
import subprocess
import sys
from enum import StrEnum
from pathlib import Path
from typing import NamedTuple

from pydantic import BaseModel, ConfigDict

from ecmedia.bookfigs import THE_MAP, THE_TALK
from ecmedia.bookfigs.covers import AUTHORS, HOLDER, PALETTES, SKIN
from ecmedia.bookfigs.covers import BOOK as MAP_WORDS
from ecmedia.bookfigs.covers_talk import BOOK as TALK_WORDS
from ecmedia.bookfigs.covers_talk import PAPER
from ecmedia.bookfigs.draw import Draw
from ecmedia.bookfigs.openers import MAP_PHOTOS
from ecmedia.bookfigs.openers_talk import TALK_PHOTOS

MEDIA = Path("media/book")
TEMPLATE = MEDIA / "template.typ"
FILTER = MEDIA / "book.lua"
PANDOC = ("-f", "markdown", "-t", "typst", "--standalone", "--wrap=none")
COVER = MEDIA / "cover.typ"
POSTER = MEDIA / "poster.typ"
BUILD = Path("build/book")
# One leaf of uncoated paper of 90 g/m2, in millimetres. The printer's own figure goes here.
PAPER_THICKNESS = 0.115
CHAPTER = re.compile(r"^\d{2}-[a-z0-9-]+\.md$")
# A reference in `sources/NN.md`, the mark for it in a chapter, and a link in it.
ENTRY = re.compile(r"^- `(?P<key>[a-z0-9-]+)` (?P<text>.+)$")
CITED = re.compile(r"\[@([a-z0-9-]+)\]")
LINK = re.compile(r"https?://(?:www\.)?(\S+)")
INTERLUDE = re.compile(r"^\d{2}a-[a-z0-9-]+\.md$")


class Volume(StrEnum):
    """A book, by the name of its folder."""

    MAP = "faithful-map"
    TALK = "communication"


class Edition(StrEnum):
    """A way to set the pages of a book. `template.typ` says what is different."""

    READING = "reading"
    INTERIOR = "interior"


class End(StrEnum):
    """What the second line of a pair says, which decides its colour in `template.typ`."""

    # Left out on purpose.
    PLAIN = "plain"
    # What a design that went wrong didn't show.
    BADLY = "badly"
    # A better way to say what the first line says.
    BETTER = "better"


class Pair(NamedTuple):
    """The two lines at the end of a chapter."""

    first_label: str
    first: str
    second_label: str
    second: str
    end: End


class Book(BaseModel):
    """What is particular to one book."""

    model_config = ConfigDict(frozen=True)

    title: str
    # Each part, by the number of its first chapter.
    parts: dict[int, str]
    # Under each title in the contents: what the chapter is about, by the names of its things.
    subjects: dict[int, str]
    # What each chapter comes to, for its end.
    pairs: dict[int, Pair]
    subtitle: str
    # Whose maps and pictures the book shows, for the copyright page.
    credits: tuple[str, ...]
    # What the book is about, in a few sentences, for the back of the printed cover.
    back: str
    # The colour behind the printed cover, the same as that of the front.
    ground: str


BOOKS: dict[Volume, Book] = {
    Volume.MAP: Book(
        title=MAP_WORDS.title,
        subtitle=MAP_WORDS.subtitle,
        parts={
            1: "1. Keep One Thing",
            4: "2. Give It the Same Shape",
            8: "3. Now It Tells You Something New",
            10: "4. Beautiful Isn't the Same as True",
        },
        subjects={
            1: "Harry Beck's Underground map",
            2: "Charles Joseph Minard draws Napoleon's losses",
            3: "W. E. B. Du Bois at the world's fair",
            4: "The road signs of Jock Kinneir and Margaret Calvert",
            5: "King Sejong's alphabet",
            6: "Two switches in a bomber",
            7: "LEGO's instructions, Michael Chu's recipes and Dr. Stone's road to a medicine",
            8: "Henry Whitehead, John Snow and the cholera of 1854",
            9: "Mendeleev's table, and what didn't fit in it",
            10: "Johannes Kepler's most beautiful idea",
            11: "A lamp at Three Mile Island",
        },
        pairs={
            1: Pair(
                "KEPT",
                "the stations in order, the changes and the river",
                "LEFT OUT",
                "the streets and the true distances",
                End.PLAIN,
            ),
            2: Pair(
                "KEPT",
                "how many men were still walking, and where",
                "LEFT OUT",
                "the battles, the flags and Napoleon\u2019s name",
                End.PLAIN,
            ),
            3: Pair(
                "KEPT",
                "one number, with another beside it to compare",
                "LEFT OUT",
                "the thousands of other numbers",
                End.PLAIN,
            ),
            4: Pair(
                "KEPT",
                "the shape of the junction, and where it leads",
                "LEFT OUT",
                "the bridge, the fields and the true bends",
                End.PLAIN,
            ),
            5: Pair(
                "KEPT",
                "the line that the tongue makes",
                "LEFT OUT",
                "the lips, the cheeks and thirty-two teeth",
                End.PLAIN,
            ),
            6: Pair(
                "KEPT",
                "the shape of a wheel, and of a flap",
                "LEFT OUT",
                "the oil, the steel, and any word to read",
                End.PLAIN,
            ),
            7: Pair(
                "KEPT",
                "where each brick goes, and what was there before it",
                "LEFT OUT",
                "the shadows, the table and every word",
                End.PLAIN,
            ),
            8: Pair(
                "KEPT",
                "the house where each person died",
                "LEFT OUT",
                "who they were, how old, and on which day",
                End.PLAIN,
            ),
            9: Pair(
                "KEPT",
                "how heavy each element is, and its family",
                "LEFT OUT",
                "its colour, its melting point and all the rest",
                End.PLAIN,
            ),
            10: Pair(
                "SHOWED",
                "a beautiful reason why there are six planets",
                "DIDN\u2019T SHOW",
                "that there are more than six",
                End.BADLY,
            ),
            11: Pair(
                "SHOWED",
                "whether the valve was getting power",
                "DIDN\u2019T SHOW",
                "whether the valve was shut",
                End.BADLY,
            ),
        },
        credits=(
            "The streets of London on the cover and in chapter 1: map data \u00a9 OpenStreetMap "
            "contributors, under the Open Database License, www.openstreetmap.org/copyright.",
            "In the public domain, from Wikimedia Commons: Charles Joseph Minard\u2019s sheet "
            "of 1869, Biblioth\u00e8que nationale de France (chapter 2); the exhibit in Paris, "
            "1900 (chapter 3); the king's book of 1446, from a facsimile at Seoul National "
            "University (chapter 5); John Snow\u2019s map of 1855, coloured by us (chapter 8); "
            "Johannes Kepler's cup, 1597, from the Harold B. Lee Library (chapter 10).",
            "In the public domain, from the Library of Congress: the three charts by W. E. B. Du "
            "Bois and his students, 1900 (chapter 3). The English names on them are ours.",
            "Photographs in chapter 11: the lamps, 1 April 1979, U.S. Nuclear Regulatory "
            "Commission; the panel, 3 April 1979, U.S. National Archives, 540034.",
            "All other drawings were made for this book.",
        ),
        ground=PALETTES[SKIN].ground,
        back=(
            "These are true stories about people who had far too much to show, and who left out "
            "nearly all of it. They made a map of the Underground, a road sign, an alphabet and a "
            "table of the elements. The book is about how they chose what had to stay, and what "
            "other people could do with it then."
        ),
    ),
    Volume.TALK: Book(
        title=TALK_WORDS.title,
        subtitle=TALK_WORDS.subtitle,
        parts={
            1: "1. Why Can\u2019t You Tell?",
            3: "2. What Can You Leave Out?",
            6: "3. What If You Guess Wrong About Them?",
            10: "4. What If They Don\u2019t Ask?",
            14: "5. How Do You Find Out?",
        },
        subjects={
            1: "The Charge of the Light Brigade",
            2: "The songs that nobody recognised",
            3: "How much of a sentence you can leave out",
            4: "How a video game was designed on single pages",
            5: "The night before the space shuttle Challenger",
            6: "A submarine in the Cuban missile crisis",
            7: "How a wrong message can sound right",
            8: "How one more word helps",
            9: "How Avianca flight 52 ran out of fuel",
            10: "An AI that bought eggs, and what to tell it",
            11: "An AI that ran a shop",
            12: "An AI that deleted a database",
            13: "An AI that said it was done",
            14: "Why a clear film taught almost nothing",
            15: "How to explain an air filter over the radio",
            16: "Nelson\u2019s orders for when nobody can hear them",
        },
        pairs={
            1: Pair("UNCLEAR", "the guns", "CLEAR", "our guns, up on the ridge", End.BETTER),
            2: Pair(
                "UNCLEAR",
                "The usual, please.",
                "CLEAR",
                "A loaf of sliced white bread, please.",
                End.BETTER,
            ),
            3: Pair(
                "LEAVE OUT",
                "what they\u2019d guess anyway",
                "KEEP",
                "what would surprise them",
                End.BETTER,
            ),
            4: Pair(
                "SKIPPED",
                "a hundred pages with everything in them",
                "READ",
                "one page on the wall, with what they need",
                End.BETTER,
            ),
            5: Pair(
                "UNCLEAR",
                "Seven flights had damage, some cold, some warm.",
                "CLEAR",
                "Every flight below 65 degrees had damage.",
                End.BETTER,
            ),
            6: Pair(
                "NOT ENOUGH",
                "We\u2019ve sent everybody the notice.",
                "BETTER",
                "They\u2019ve told us that they\u2019ve read it.",
                End.BETTER,
            ),
            7: Pair(
                "NOT ENOUGH",
                "That makes sense to me.",
                "BETTER",
                "So you\u2019re saying that you\u2019ll come on Friday?",
                End.BETTER,
            ),
            8: Pair(
                "UNCLEAR",
                "Can you bring the charger?",
                "CLEAR",
                "Can you bring the charger for my phone?",
                End.BETTER,
            ),
            9: Pair(
                "UNCLEAR",
                "We need priority.",
                "CLEAR",
                "Emergency. We\u2019re almost out of fuel.",
                End.BETTER,
            ),
            10: Pair(
                "UNCLEAR",
                "Find me some cheap eggs.",
                "CLEAR",
                "Tell me where eggs are cheapest. Don\u2019t buy any.",
                End.BETTER,
            ),
            11: Pair(
                "UNCLEAR",
                "Be careful with the budget.",
                "CLEAR",
                "Ask me before you order anything over 200 euros.",
                End.BETTER,
            ),
            12: Pair(
                "NOT ENOUGH",
                "an AI that was told not to delete anything",
                "BETTER",
                "an AI that isn\u2019t able to delete anything",
                End.BETTER,
            ),
            13: Pair(
                "NOT ENOUGH",
                "All the files have been moved.",
                "BETTER",
                "Here\u2019s the new folder. It has 26 files, like the old one.",
                End.BETTER,
            ),
            14: Pair(
                "DON\u2019T ASK", "Was that clear?", "ASK", "Can you explain it to me?", End.BETTER
            ),
            15: Pair(
                "UNCLEAR",
                "Bend the card into an arch.",
                "CLEAR",
                "Bend the card into an arch, to keep the bag off the holes.",
                End.BETTER,
            ),
            16: Pair(
                "NOT ENOUGH",
                "a list of what to do while I\u2019m away",
                "BETTER",
                "the list, and: \u201cWhat really matters is the cat.\u201d",
                End.BETTER,
            ),
        },
        credits=(
            "In the public domain: William Simpson\u2019s lithograph of the Light Brigade, "
            "1855, from the Library of Congress; the photograph of B-59 by the U.S. Navy, 1962,"
            " from the U.S. National Archives, 428-N-711200; the photograph AS13-62-8929, 1970,"
            " from NASA; and the Victory at Portsmouth, a photochrom of the 1890s, from the "
            "Library of Congress.",
            "The page with three words in chapter 4 is our drawing, after Stone Librande\u2019s"
            " idea.",
            "All other drawings were made for this book.",
        ),
        ground=PAPER,
        back=(
            "When a message goes wrong, the person who sent it is usually the last to know. These "
            "are true stories of how that happens, among generals, pilots, engineers and machines, "
            "and of the few who found out in time."
        ),
    ),
}
# The old prints and photographs in `scans/` that open a chapter, by the chapter's number.
PHOTOS: dict[Volume, dict[int, str]] = {Volume.MAP: MAP_PHOTOS, Volume.TALK: TALK_PHOTOS}
DRAWINGS: dict[Volume, dict[str, Draw]] = {
    Volume.MAP: THE_MAP,
    Volume.TALK: THE_TALK,
}


def folder(volume: Volume) -> Path:
    return MEDIA / volume


def _matching(root: Path, volume: Volume, name: re.Pattern[str]) -> list[Path]:
    found = (root / folder(volume) / "chapters").glob("*.md")
    return sorted((p for p in found if name.match(p.name)), key=lambda p: p.name)


def chapters(root: Path, volume: Volume) -> list[Path]:
    """The chapter files of a book, in its order, without the interludes."""
    return _matching(root, volume, CHAPTER)


def interludes(root: Path, volume: Volume) -> dict[int, Path]:
    """The interludes of a book, by the number of the chapter that each one follows."""
    return {int(p.name[:2]): p for p in _matching(root, volume, INTERLUDE)}


def text_of(path: Path, volume: Volume) -> str:
    """The Markdown of a chapter or an interlude, its picture links as root paths."""
    markdown = path.read_text(encoding="utf-8")
    markdown = markdown.replace("](../figures/", f"](/{(folder(volume) / 'figures').as_posix()}/")
    return markdown.replace("](../../scans/", f"](/{(MEDIA / 'scans').as_posix()}/")


def typst_string(content: str) -> str:
    """A Typst string. Typst doesn't curl an apostrophe in one, so it's curled here."""
    return '"' + content.replace('"', '\\"').replace("'", "\u2019") + '"'


def subject(book: Book, chapter: int) -> str:
    """The mark that puts a chapter's subject under its title in the contents."""
    return f"```{{=typst}}\n#subject({chapter}, {typst_string(book.subjects[chapter])})\n```\n"


def part_start(book: Book, chapter: int) -> str:
    """The mark that puts a part's name over its first chapter, there and in the contents."""
    return f"```{{=typst}}\n#part-start({chapter}, {typst_string(book.parts[chapter])})\n```\n"


def unnumbered(section: str) -> str:
    """A section with its title marked, which keeps it out of the count of the chapters."""
    title, _, rest = section.partition("\n")
    return f"{title} {{.unnumbered}}\n{rest}"


def assemble(root: Path, volume: Volume) -> str:
    """Return a whole book as one Markdown document, in reading order."""
    book = BOOKS[volume]
    pieces = [unnumbered((root / folder(volume) / "before.md").read_text(encoding="utf-8"))]
    between = interludes(root, volume)
    for path in chapters(root, volume):
        number = int(path.name[:2])
        if number in book.parts:
            pieces.append(part_start(book, number))
        pieces.append(subject(book, number))
        pieces.append(text_of(path, volume))
        pieces.append(f"```{{=typst}}\n#closing({number})\n```\n")
        if number in between:
            pieces.append(unnumbered(text_of(between[number], volume)))
    pieces.append(unnumbered(about_text(root, volume)))
    text, order = numbered("\n\n".join(pieces), references(root, volume))
    # The references are for looking things up, so they are set smaller than the stories.
    small = "#in-back.update(true)\n#set heading(numbering: none)\n#set text(size: 8.3pt)"
    return "\n\n".join([text, f"```{{=typst}}\n{small}\n```\n", reference_list(order)])


def references(root: Path, volume: Volume) -> dict[str, str]:
    """Every reference of a book by its key, from the files of its chapters."""
    found: dict[str, str] = {}
    for path in chapters(root, volume):
        listing = root / folder(volume) / "sources" / f"{path.name[:2]}.md"
        for line in listing.read_text(encoding="utf-8").splitlines():
            entry = ENTRY.match(line)
            if entry is None:
                raise ValueError(f"{listing}: not a reference: {line[:60]}")
            if entry["key"] in found:
                raise ValueError(f"{listing}: the key {entry['key']} is taken")
            found[entry["key"]] = entry["text"]
    return found


def numbered(text: str, known: dict[str, str]) -> tuple[str, list[str]]:
    """The text with a number for each `[@key]`, and the references in the order of the numbers.

    A key without a reference stops the build, and so does a reference that nothing cites.
    """
    keys = list(dict.fromkeys(CITED.findall(text)))
    if missing := [key for key in keys if key not in known]:
        raise ValueError(f"no reference for: {', '.join(missing)}")
    if unused := [key for key in known if key not in keys]:
        raise ValueError(f"nothing cites: {', '.join(unused)}")
    number = {key: n for n, key in enumerate(keys, 1)}
    text = CITED.sub(lambda found: f"`#cited({number[found[1]]})`{{=typst}}", text)
    return text, [known[key] for key in keys]


def _short_link(url: re.Match[str]) -> str:
    """A link that shows its address without the start, and may break after any mark in it."""
    shown = re.sub(r"([^\w\s]|_)", "\\\\\\1\u200b", url[1].rstrip("/"))
    return f"[{shown}](<{url[0]}>)"


def reference_list(order: list[str]) -> str:
    """The last pages: one numbered list, each entry with the pages that cite it."""
    parts = ["# References\n\nThe page numbers after an entry say where in the book it's used.\n"]
    for n, entry in enumerate(order, 1):
        shown = LINK.sub(_short_link, entry)
        parts.append(f"```{{=typst}}\n#reference({n})[\n```\n\n{shown}\n\n```{{=typst}}\n]\n```\n")
    return "\n".join(parts)


def about_text(root: Path, volume: Volume) -> str:
    """The section that says who made the book, and how."""
    return (root / folder(volume) / "about.md").read_text(encoding="utf-8")


def title_of(path: Path) -> str:
    """A chapter's title: the text of its first line, `# Title`."""
    first = path.read_text(encoding="utf-8").splitlines()[0]
    return first.removeprefix("# ").strip()


def figures(root: Path, volume: Volume) -> dict[Path, str]:
    """Every figure file of a book, relative to `root`, and its SVG."""
    return {
        folder(volume) / "figures" / name: draw(root) for name, draw in DRAWINGS[volume].items()
    }


class Command(StrEnum):
    FIGURES = "figures"
    PDF = "pdf"


def write_figures(root: Path, volume: Volume) -> None:
    """Write every figure of a book, and delete the figure files that no code draws."""
    drawn = figures(root, volume)
    for path in [*(root / folder(volume) / "figures").rglob("*.svg")]:
        if path.relative_to(root) not in drawn:
            path.unlink()
    for path, content in drawn.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(content, encoding="utf-8")


def spine_width(pages: int) -> float:
    """How thick the book is without its cover, in millimetres."""
    return pages / 2 * PAPER_THICKNESS


def _typst(root: Path, *arguments: str) -> str:
    """Run typst on files under `root`, and return what it prints."""
    command, *rest = arguments
    done = subprocess.run(
        ["typst", command, "--root", str(root), *rest],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    return done.stdout


def _pages_of(root: Path, typ: Path) -> int:
    """How many pages the template counted, without a cover."""
    return int(_typst(root, "eval", "query(<pages>).first().value", "--in", str(typ)))


def openers(volume: Volume) -> dict[int, Path]:
    """The picture that opens each chapter which has one, by the chapter's number."""
    drawn = {
        int(name[7:9]): folder(volume) / "figures" / name
        for name in DRAWINGS[volume]
        if name.startswith("opener-")
    }
    return drawn | {n: MEDIA / "scans" / name for n, name in PHOTOS[volume].items()}


def build_edition(root: Path, volume: Volume, edition: Edition, out: Path) -> tuple[Path, Path]:
    """Write the pages of one edition, and return its Typst file and its PDF."""
    book = BOOKS[volume]
    name = out / (f"{volume}" if edition is Edition.READING else f"{volume}-{edition}")
    typ, pdf = name.with_suffix(".typ"), name.with_suffix(".pdf")
    # Not `.md`: the entry checker reads every `.md` file in the repository.
    source = out / f"{volume}.markdown"
    source.write_text(assemble(root, volume), encoding="utf-8")
    words = {
        "title": book.title,
        "subtitle": book.subtitle,
        "author": AUTHORS,
        "holder": HOLDER,
        "edition": str(edition),
        "figures": f"/{(folder(volume) / 'figures').as_posix()}",
    }
    pairs = [*words.items(), *(("credits", credit) for credit in book.credits)]
    given = [item for key, value in pairs for item in ("--metadata", f"{key}={value}")]
    # The template reads the pictures as a Typst dictionary, so they go in as they are.
    pictures = ", ".join(f'"{n}": "/{p.as_posix()}"' for n, p in openers(volume).items())
    given += ["--variable", f"openers=({pictures})"]
    lines = ", ".join(
        f'"{n}": ({", ".join(typst_string(word) for word in pair)})'
        for n, pair in book.pairs.items()
    )
    given += ["--variable", f"pairs=({lines})"]
    files = ["--template", str(root / TEMPLATE), "--lua-filter", str(root / FILTER), "-o", str(typ)]
    subprocess.run(
        ["pandoc", str(source), *PANDOC, *files, *given],
        check=True,
    )
    _typst(root, "compile", str(typ), str(pdf))
    return typ, pdf


def build_cover(root: Path, volume: Volume, pages: int, out: Path) -> Path:
    """Write the back, the spine and the front of a book of so many pages, as one sheet."""
    book = BOOKS[volume]
    pdf = out / f"{volume}-cover.pdf"
    given = {
        "title": book.title,
        "author": AUTHORS,
        "back": book.back,
        "ground": book.ground,
        "spine": f"{spine_width(pages):.2f}",
        "front": f"/{(folder(volume) / 'figures/cover.svg').as_posix()}",
    }
    inputs = [item for key, value in given.items() for item in ("--input", f"{key}={value}")]
    _typst(root, "compile", *inputs, str(root / COVER), str(pdf))
    return pdf


def build_poster(root: Path, volume: Volume, out: Path) -> Path:
    """Write the spread that has the whole book on it as a sheet of A3."""
    pdf = out / f"poster-{volume}.pdf"
    drawing = f"/{(folder(volume) / 'figures/poster.svg').as_posix()}"
    title = f"{BOOKS[volume].title}: poster"
    given = ("--input", f"poster={drawing}", "--input", f"title={title}")
    _typst(root, "compile", *given, str(root / POSTER), str(pdf))
    return pdf


def build_book(root: Path, volume: Volume, out: Path) -> list[Path]:
    """Write the three PDFs of a book, and its poster."""
    out.mkdir(parents=True, exist_ok=True)
    _, reading = build_edition(root, volume, Edition.READING, out)
    typ, interior = build_edition(root, volume, Edition.INTERIOR, out)
    cover = build_cover(root, volume, _pages_of(root, typ), out)
    return [reading, interior, cover, build_poster(root, volume, out)]


def main() -> int:
    """Usage: `python -m ecmedia.book figures|pdf [--book FOLDER] [--out DIR]`."""
    parser = argparse.ArgumentParser(description="Build the figures or the PDFs of each book")
    parser.add_argument("command", choices=[c.value for c in Command])
    parser.add_argument("--book", choices=[v.value for v in Volume], help="only this book")
    parser.add_argument("--out", type=Path, default=BUILD, help="where the PDFs go")
    args = parser.parse_args()
    root = Path(".").resolve()
    for volume in [Volume(args.book)] if args.book else list(Volume):
        if Command(args.command) is Command.FIGURES:
            write_figures(root, volume)
            continue
        for pdf in build_book(root, volume, root / args.out):
            print(pdf, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
