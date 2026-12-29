"""The page of each skill: all of the text of SKILL.md, laid out for a person."""

import re
from html.parser import HTMLParser
from pathlib import Path

import pytest
from markdown_it import MarkdownIt
from playwright.sync_api import Browser, expect

from ecmedia.site.__main__ import SITES
from ecmedia.site.build import Site
from ecmedia.site.skill_drawings import PAIRS
from ecmedia.site.skill_media import MEDIA
from ecmedia.site.skill_page import SKILL, SKILL_PAGE, front_matter, outline
from ecmedia.site.skill_texts import EXAMPLES

ROOT = Path(__file__).resolve().parents[1]
every_site = pytest.mark.parametrize("site", SITES.values(), ids=list(SITES))
# What the page says in its own way: its title for the uses, the two code words of a checkbox, and
# the brackets and the address of a link.
OWN = re.compile(r"^Use this whenever .*:$|\*\*|`|^\[ \] |\[(?=[^]]+\]\()|\]\([^)]+\)")


class _Words(HTMLParser):
    """The words of a page, with those of its drawings."""

    def __init__(self) -> None:
        super().__init__()
        self.words: list[str] = []

    def handle_data(self, data: str) -> None:
        self.words += data.split()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.words += (dict(attrs).get("aria-label") or "").split()


def _text(root: Path, site: Site) -> str:
    return (root / site.skill_file).read_text(encoding="utf-8")


def _squeezed(words: str) -> str:
    return re.sub(r"\s", "", words).casefold()


@every_site
def test_the_page_leaves_out_nothing_that_the_skill_says(site: Site, built: Path) -> None:
    parser = _Words()
    parser.feed((built / site.folder / SKILL_PAGE).read_text(encoding="utf-8"))
    page = _squeezed("".join(parser.words))
    _, body = front_matter(_text(ROOT, site))
    said = [t.content for t in MarkdownIt().enable("table").parse(body) if t.type == "inline"]
    assert len(said) > 50
    # The number of an item stands apart from its name, and a mark such as "Bad:" has no colon.
    parts = [
        OWN.sub("", re.sub(r"^\*\*(Bad|Good|Before|After):\*\*|^\d+\. ", "", s)).replace('"', "")
        for s in said
    ]
    assert [p for p in parts if _squeezed(p) not in page.replace('"', "")] == []


@every_site
def test_an_agent_can_load_the_skill(site: Site, built: Path) -> None:
    text = (built / site.folder / SKILL).read_text(encoding="utf-8")
    assert text == _text(ROOT, site)
    head, _ = front_matter(text)
    # The fields of the open format (agentskills.io) that every AI accepts.
    assert set(head) == {"name", "description", "license", "metadata"}
    assert set(head["metadata"]) == {"author", "version"}
    assert all(isinstance(value, str) for value in head["metadata"].values())
    assert re.fullmatch(r"[a-z0-9-]{1,64}", head["name"])
    # An installer and an AI expect a skill in a folder of its name.
    assert head["name"] == site.skill_file.parent.name
    assert re.search(r"\bUse (for|when)", head["description"])
    assert len(head["description"]) <= 1024


@every_site
def test_the_page_says_how_to_install_the_skill(site: Site, built: Path, browser: Browser) -> None:
    tab = browser.new_page()
    tab.goto((built / site.folder / SKILL_PAGE).as_uri())
    assert [c.replace("\\\n ", "") for c in tab.locator(".install code").all_inner_texts()] == [
        "npx skills add MihailoMilenkovic/communication-skills "
        f" --global --skill {site.skill_file.parent.name} --agent {agent}"
        for agent in ("claude-code", "codex")
    ]
    tab.close()


@every_site
def test_the_page_offers_the_file_and_the_way_back(
    site: Site, built: Path, browser: Browser
) -> None:
    tab = browser.new_page()
    tab.goto((built / site.folder / "index.html").as_uri())
    tab.get_by_role("link", name="See and download the skill").click()
    download = tab.get_by_role("link", name="Download SKILL.md")
    expect(download).to_have_count(2)
    expect(download.first).to_be_in_viewport()
    source = tab.get_by_role("link", name="See the source on GitHub")
    expect(source).to_have_count(2)
    expect(source.first).to_be_in_viewport()
    # The address ends with the path of the skill in this repository.
    address = source.first.get_attribute("href")
    assert address is not None
    assert (ROOT / address.partition("/tree/main/")[2] / "SKILL.md").is_file()
    with tab.expect_download() as saved:
        download.first.click()
    assert saved.value.path().read_text(encoding="utf-8") == _text(ROOT, site)
    tab.get_by_role("link", name=site.skill.back).click()
    expect(tab.locator("#take")).to_be_in_viewport()
    tab.close()


@every_site
@pytest.mark.parametrize("width", [320, 390, 768, 1024, 1280])
def test_the_page_of_the_skill_never_scrolls_sideways(
    site: Site, built: Path, browser: Browser, width: int
) -> None:
    tab = browser.new_page(viewport={"width": width, "height": 844})
    tab.goto((built / site.folder / SKILL_PAGE).as_uri())
    assert tab.evaluate("document.documentElement.scrollWidth") == width
    tab.close()


@every_site
def test_every_example_has_a_bad_and_a_good_side(site: Site, built: Path) -> None:
    page = (built / site.folder / SKILL_PAGE).read_text(encoding="utf-8")
    text = _text(ROOT, site)
    pairs = text.count("**Bad:**") + text.count("**Before:**")
    assert page.count('class="side bad"') == page.count('class="side good"') == pairs > 10


def _titles(site: str, part: str) -> list[str]:
    """The headings under one part of a skill, without their numbers."""
    _, body = front_matter(_text(ROOT, SITES[site]))
    (found,) = (p for p in outline(body) if p.title == part)
    return [re.sub(r"^\d+\. ", "", p.title) for p in found.parts]


def test_every_example_and_medium_has_its_look() -> None:
    first = "Do the work for the reader"
    deeper = "Let curious people go deeper"
    assert {first, deeper, *_titles("elegance", "The principles"), "A full example"} == set(PAIRS)
    assert set(_titles("elegance", "The medium")) == set(MEDIA)
    told = {
        first,
        "Let curious readers go deeper",
        *_titles("communication", "The principles"),
        "When an AI agent will read it",
        "When you review somebody else's text",
    }
    assert told == set(EXAMPLES)


@pytest.mark.parametrize("width", [390, 900, 1280])
def test_every_row_of_media_is_full(built: Path, browser: Browser, width: int) -> None:
    tab = browser.new_page(viewport={"width": width, "height": 800})
    tab.goto((built / SITES["elegance"].folder / SKILL_PAGE).as_uri())
    row = tab.locator(".media").bounding_box()
    last = tab.locator(".medium").last.bounding_box()
    assert row is not None and last is not None
    assert last["x"] + last["width"] == pytest.approx(row["x"] + row["width"], abs=1)
    tab.close()


@pytest.mark.parametrize(
    "skill", sorted(ROOT.glob("skills/*/SKILL.md")), ids=lambda p: p.parent.name
)
def test_a_skill_brings_every_file_that_it_tells_an_agent_to_read(skill: Path) -> None:
    text = skill.read_text(encoding="utf-8")
    assert [
        f for f in re.findall(r"`(references/[^`]+)`", text) if not (skill.parent / f).is_file()
    ] == []
    # Instructions on the web can change without a review here.
    assert re.findall(r"https?://[^\s)>\"`]+\.md\b", text) == []
