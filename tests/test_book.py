"""The book: chapter order, figures that match their code, and complete references."""

import functools
import re
from pathlib import Path

import pytest

from ecmedia.book import (
    BOOKS,
    PAPER_THICKNESS,
    Volume,
    assemble,
    chapters,
    figures,
    folder,
    interludes,
    numbered,
    openers,
    references,
    spine_width,
    title_of,
)
from ecmedia.bookfigs.covers import BOOK as WORDS
from ecmedia.bookfigs.covers import Skin, draw_cover
from ecmedia.bookfigs.covers_talk import BOOK as TALK_WORDS
from ecmedia.bookfigs.tapping import CODE
from ecmedia.london import DATA, TOP, WIDTH, Answer, Element, Place, Road, load, reduce

ROOT = Path(__file__).resolve().parents[1]
FIGURE = re.compile(r"\.\./figures/(?P<name>[^)]+)\)")
OVER = re.compile(r'over="(?P<name>[^"]+)"')
SCAN = re.compile(r"\.\./\.\./scans/(?P<name>[^)]+)\)")
MAP = Volume.MAP
TALK = Volume.TALK
# The chapters whose story has nothing to look at open without a picture.
PLAIN: dict[Volume, set[int]] = {MAP: set(), TALK: {2, 13}}


@functools.cache
def drawn_figures(volume: Volume) -> dict[Path, str]:
    """The figures of a book, drawn once for all the tests: it takes half a minute."""
    return figures(ROOT, volume)


def written(volume: Volume) -> list[str]:
    paths = [*chapters(ROOT, volume), *interludes(ROOT, volume).values()]
    return [p.read_text(encoding="utf-8") for p in paths]


def found(pattern: re.Pattern[str], texts: list[str]) -> set[str]:
    return {match.group("name") for text in texts for match in pattern.finditer(text)}


def test_chapters_are_in_number_order(tmp_path: Path) -> None:
    place = tmp_path / folder(MAP) / "chapters"
    place.mkdir(parents=True)
    for name in ("03-soho.md", "01-light.md", "01a-aside.md", "README.md"):
        (place / name).write_text("# x\n", encoding="utf-8")
    assert [p.name for p in chapters(tmp_path, MAP)] == ["01-light.md", "03-soho.md"]


@pytest.mark.parametrize("volume", list(Volume))
def test_committed_figures_match_their_code(volume: Volume) -> None:
    for path, content in drawn_figures(volume).items():
        assert (ROOT / path).read_text(encoding="utf-8") == content, path


@pytest.mark.parametrize("volume", list(Volume))
def test_the_figures_that_are_drawn_are_the_ones_that_the_book_shows(volume: Volume) -> None:
    texts = written(volume)
    shown = found(FIGURE, texts) | found(OVER, texts)
    bands = {p.name for p in openers(volume).values() if p.suffix == ".svg"}
    drawn = {path.name for path in drawn_figures(volume)}
    assert drawn == shown | bands | {"cover.svg", "poster.svg"}


def test_the_scans_are_the_ones_that_the_books_show_and_the_readme_credits() -> None:
    scans = ROOT / "media/book/scans"
    kept = {p.name for p in scans.iterdir() if p.suffix in {".png", ".jpg"}}
    credited = set(re.findall(r"`([a-z0-9-]+\.(?:png|jpg))`", (scans / "README.md").read_text()))
    shown = found(SCAN, [text for volume in Volume for text in written(volume)])
    shown |= {p.name for volume in Volume for p in openers(volume).values() if p.suffix == ".jpg"}
    assert (kept, credited) == (shown, kept)


@pytest.mark.parametrize(("volume", "count"), [(MAP, 11), (TALK, 16)])
def test_each_chapter_has_a_subject_and_sources_and_a_picture_or_none_on_purpose(
    volume: Volume, count: int
) -> None:
    numbers = [int(p.name[:2]) for p in chapters(ROOT, volume)]
    listed = [int(p.stem) for p in sorted((ROOT / folder(volume) / "sources").glob("*.md"))]
    assert numbers == list(range(1, count + 1))
    assert [list(BOOKS[volume].subjects), listed] == [numbers] * 2
    assert set(openers(volume)) == set(numbers) - PLAIN[volume]


@pytest.mark.parametrize("volume", list(Volume))
def test_each_chapter_ends_with_its_two_lines_and_the_book_with_one_spread(volume: Volume) -> None:
    numbers = [int(p.name[:2]) for p in chapters(ROOT, volume)]
    book = assemble(ROOT, volume)
    assert [int(n) for n in re.findall(r"#closing\((\d+)\)", book)] == numbers
    assert list(BOOKS[volume].pairs) == numbers
    assert book.count("#spread(") == 1


@pytest.mark.parametrize("volume", list(Volume))
def test_the_book_opens_with_a_page_and_a_story_and_names_each_part_once(volume: Volume) -> None:
    book = assemble(ROOT, volume)
    titles = [line for line in book.splitlines() if line.startswith("# ")]
    first = title_of(chapters(ROOT, volume)[0])
    assert titles[:2] == ["# Before you start {.unnumbered}", f"# {first}"]
    parts = BOOKS[volume].parts
    assert [book.count(f"#part-start({n}, ") for n in parts] == [1] * len(parts)


@pytest.mark.parametrize("volume", list(Volume))
def test_the_book_says_who_made_it_after_its_last_page_and_before_the_references(
    volume: Volume,
) -> None:
    titles = [line for line in assemble(ROOT, volume).splitlines() if line.startswith("# ")]
    assert titles[-2:] == ["# About this book {.unnumbered}", "# References"]


@pytest.mark.parametrize("volume", list(Volume))
def test_the_references_are_numbered_in_the_order_of_the_text(volume: Volume) -> None:
    known = references(ROOT, volume)
    book = assemble(ROOT, volume)
    marks = [int(n) for n in re.findall(r"#cited\((\d+)\)", book)]
    entries = [int(n) for n in re.findall(r"#reference\((\d+)\)", book)]
    assert list(dict.fromkeys(marks)) == entries == list(range(1, len(known) + 1))


def test_a_number_without_an_entry_and_an_entry_without_a_number_stop_the_build() -> None:
    known = {"beck": "Harry Beck", "guo": "Zhan Guo"}
    assert numbered("a[@guo] b[@beck] c[@guo]", known) == (
        "a`#cited(1)`{=typst} b`#cited(2)`{=typst} c`#cited(1)`{=typst}",
        ["Zhan Guo", "Harry Beck"],
    )
    with pytest.raises(ValueError, match="no reference for: minard"):
        numbered("a[@guo] b[@beck] c[@minard]", known)
    with pytest.raises(ValueError, match="nothing cites: guo"):
        numbered("b[@beck]", known)


@pytest.mark.parametrize("volume", list(Volume))
def test_each_front_cover_carries_the_names_of_the_authors(volume: Volume) -> None:
    cover = drawn_figures(volume)[folder(volume) / "figures/cover.svg"]
    assert ">Mihailo Milenkovi\u0107 &amp; Claude</text>" in cover


def test_the_spine_is_as_thick_as_the_leaves_of_the_book() -> None:
    assert spine_width(100) == pytest.approx(50 * PAPER_THICKNESS)


def test_the_message_that_two_copies_read_is_56_bits_long() -> None:
    assert (len(CODE), set(CODE)) == (56, {"0", "1"})


def test_the_second_cover_carries_its_title() -> None:
    drawn = drawn_figures(TALK)[folder(TALK) / "figures/cover.svg"]
    assert TALK_WORDS.title == "Do You Copy?"
    assert all(f">{row}</text>" in drawn for row in TALK_WORDS.lines)


@pytest.mark.parametrize("skin", list(Skin))
def test_the_cover_carries_the_title_in_each_skin(skin: Skin) -> None:
    drawn = draw_cover(ROOT, WORDS, skin)
    assert WORDS.title == "The Faithful Map"
    assert all(f">{row}</text>" in drawn for row in WORDS.lines)


def test_the_street_data_is_small_and_holds_only_what_the_cover_shows() -> None:
    london = load(ROOT)
    assert (ROOT / DATA).stat().st_size < 400_000
    for line in [line for lines in london.roads.values() for line in lines]:
        xs, ys = line[::2], line[1::2]
        assert max(xs) > -20 and min(xs) < WIDTH + 20 and max(ys) > TOP - 20


def test_a_street_in_two_pieces_becomes_one_line_without_its_needless_point() -> None:
    def way(*places: tuple[float, float]) -> Element:
        geometry = [Place(lon=lon, lat=lat) for lon, lat in places]
        return Element(type="way", tags={"highway": "primary"}, geometry=geometry)

    first, middle, last = (-0.14, 51.50), (-0.13, 51.50), (-0.12, 51.50)
    far_away = way((-0.5, 51.5), (-0.4, 51.5))
    roads = Answer(elements=[way(first, middle), way(last, middle), far_away])
    assert reduce(roads, Answer(elements=[])).roads[Road.MAIN] == [[121, 1030, 406, 1030]]
