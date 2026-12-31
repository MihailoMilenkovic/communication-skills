"""The two websites: each is one page that says what it is, and holds none of our documents."""

import csv
import re
from collections import Counter
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Page, expect

from conftest import show_all
from ecmedia.site.__main__ import SITES
from ecmedia.site.build import BASE_SCRIPTS, Site
from ecmedia.site.references import cited, load_references
from ecmedia.site.skill_page import SKILL_PAGE
from ecmedia.site.takeaways import Image, Kind, Link, Takeaway, resolve

LINK = re.compile(r'(?:href|src)="(?P<file>[^"#]*)(?:#(?P<anchor>[^"]*))?"')
DESK, PHONE = (1280, 800), (390, 844)
FONTS = {"fonts/bricolage-grotesque.woff2", "fonts/OFL.txt"}
every_site = pytest.mark.parametrize("site", SITES.values(), ids=list(SITES))
with_maths = pytest.mark.parametrize("site", [SITES["elegance"]], ids=["elegance"])


def _open(tab: Page, folder: Path) -> None:
    """Open the site with all of its examples showing, as it looks without its scripts."""
    tab.goto((folder / "index.html").as_uri())
    show_all(tab)


def _open_maths(tab: Page) -> None:
    """Open the maths of a site that has some."""
    for way in tab.locator(".maths-fold:not(.glass *) > summary").all():
        way.click()


@every_site
def test_every_internal_link_reaches_a_file_and_its_anchor(site: Site, built: Path) -> None:
    folder = built / site.folder
    text = (folder / "index.html").read_text(encoding="utf-8")
    links = [m for m in LINK.finditer(text) if "://" not in m["file"]]
    broken = [
        m[0]
        for m in links
        if not (folder / (m["file"] or "index.html")).is_file()
        or (m["anchor"] and f'id="{m["anchor"]}"' not in text)
    ]
    assert broken == []
    assert {m["anchor"] for m in links} >= set(site.menu)


@every_site
@pytest.mark.parametrize("name", ["index.html", str(SKILL_PAGE)])
def test_the_tab_shows_the_robot(site: Site, name: str, built: Path) -> None:
    page = built / site.folder / name
    icons = re.findall(r'<link rel="icon" href="([^"]+)"', page.read_text(encoding="utf-8"))
    drawings = [(page.parent / icon).read_bytes() for icon in icons]
    assert drawings == [(ROOT / "media/plugin-icon.svg").read_bytes()]


@every_site
def test_the_page_publishes_no_document(site: Site, built: Path) -> None:
    folder = built / site.folder
    files = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    assert files >= {"index.html", "base.css", "style.css", *BASE_SCRIPTS, *site.scripts, *FONTS}
    assert {f for f in files if f.endswith(".md")} == {"skill/SKILL.md"}


@every_site
def test_a_visitor_can_only_drag_and_press(site: Site, built: Path, browser: Browser) -> None:
    tab = browser.new_page()
    _open(tab, built / site.folder)
    kinds = tab.locator("input, textarea, [contenteditable]").evaluate_all(
        "nodes => nodes.map(n => n.type)"
    )
    assert set(kinds) == {"range"}
    tab.close()


@every_site
def test_the_heading_is_the_name_of_the_page(site: Site, built: Path, browser: Browser) -> None:
    for width, height in (DESK, PHONE):
        tab = browser.new_page(viewport={"width": width, "height": height})
        _open(tab, built / site.folder)
        expect(tab).to_have_title(site.title)
        expect(tab.get_by_role("heading", level=1)).to_have_text(site.title)
        expect(tab.get_by_role("heading", level=1)).to_be_in_viewport(ratio=1)
        tab.close()


@every_site
@pytest.mark.parametrize("width", [320, 390, 768, 1024, 1280])
def test_the_page_never_scrolls_sideways(
    site: Site, built: Path, browser: Browser, width: int
) -> None:
    tab = browser.new_page(viewport={"width": width, "height": 844})
    _open(tab, built / site.folder)
    _open_maths(tab)
    assert tab.evaluate("document.documentElement.scrollWidth") == width
    tab.close()


@every_site
@pytest.mark.parametrize("width", [390, 1280])
def test_every_slider_has_its_handle_under_the_pointer(
    site: Site, built: Path, browser: Browser, width: int
) -> None:
    tab = browser.new_page(viewport={"width": width, "height": 844}, reduced_motion="reduce")
    _open(tab, built / site.folder)
    _open_maths(tab)
    sliders = tab.locator("input[type=range]")
    assert sliders.count() == tab.locator("[data-slider] .knob").count() > 0
    for slider in tab.locator("[data-slider]").all():
        slider.scroll_into_view_if_needed()
        track = slider.locator(".track").bounding_box()
        assert track is not None
        for part in (0.3, 0.7):
            at = track["x"] + track["width"] * part
            tab.mouse.click(at, track["y"] + track["height"] / 2)
            knob = slider.locator(".knob").bounding_box()
            assert knob is not None
            assert knob["x"] - 60 <= at <= knob["x"] + knob["width"] + 60
    tab.close()


@every_site
def test_a_picture_that_builds_up_is_complete_without_motion(
    site: Site, built: Path, browser: Browser
) -> None:
    tab = browser.new_page(reduced_motion="reduce")
    _open(tab, built / site.folder)
    assert tab.locator("[data-once]").count() > 0
    expect(tab.locator(".waits")).to_have_count(0)
    tab.close()


@every_site
def test_a_picture_builds_up_once_when_it_comes_into_view(
    site: Site, built: Path, browser: Browser
) -> None:
    tab = browser.new_page()
    _open(tab, built / site.folder)
    _open_maths(tab)
    for picture in tab.locator("[data-once]").all():
        picture.scroll_into_view_if_needed()
        picture.evaluate("p => p.scrollIntoView({block: 'center', behavior: 'instant'})")
        expect(picture).to_have_class(re.compile("seen"))
    tab.close()


@with_maths
def test_the_way_into_the_maths_says_what_is_there_and_opens_anywhere(
    site: Site, built: Path, browser: Browser
) -> None:
    context = browser.new_context(
        viewport={"width": PHONE[0], "height": PHONE[1]}, has_touch=True, reduced_motion="reduce"
    )
    tab = context.new_page()
    _open(tab, built / site.folder)
    way = tab.locator(".maths-fold:not(.glass *) > summary")
    expect(way).to_have_accessible_name(re.compile(r"\. See the maths$"))
    way.locator(".picture").tap()
    expect(tab.locator(".maths-fold:not(.glass *) > .inside")).to_be_visible()
    way.locator(".go").tap()
    expect(tab.locator(".maths-fold:not(.glass *) > .inside")).to_be_hidden()
    context.close()


@with_maths
def test_the_maths_is_closed_until_the_button_or_an_address_in_it(
    site: Site, built: Path, browser: Browser
) -> None:
    page = (built / site.folder / "index.html").as_uri()
    tab = browser.new_page()
    _open(tab, built / site.folder)
    expect(tab.locator(".maths-fold:not(.glass *) > .inside")).to_be_hidden()
    tab.locator(".maths-fold:not(.glass *) > summary").press("Enter")
    expect(tab.locator(".maths-fold:not(.glass *) > .inside")).to_be_visible()
    expect(tab.locator(".maths-fold:not(.glass *) > summary")).to_contain_text("Close the maths")
    tab.locator("[data-close-maths]").press("Enter")
    expect(tab.locator(".maths-fold:not(.glass *) > .inside")).to_be_hidden()
    expect(tab.locator(".maths-fold:not(.glass *) > summary")).to_be_focused()
    expect(tab.locator(".maths-fold:not(.glass *) > summary")).to_be_in_viewport()
    first = tab.locator(".idea").first.get_attribute("id")
    tab.goto("about:blank")
    tab.goto(f"{page}#{first}")
    expect(tab.locator(f"#{first} h3")).to_be_in_viewport()
    tab.close()


@every_site
@pytest.mark.parametrize("width", [390, 1280, 1440, 1920])
def test_every_section_is_balanced_around_the_middle(
    site: Site, built: Path, browser: Browser, width: int
) -> None:
    tab = browser.new_page(viewport={"width": width, "height": 900})
    _open(tab, built / site.folder)
    # At Kepler the words stand beside the picture. The rest is one column of centred parts.
    parts = tab.locator(".room:not(#kepler) > *, .part > *:not(.unseen)")
    aside = parts.evaluate_all(
        "nodes => nodes.map(n => [n, n.getBoundingClientRect()]).filter(([n, b]) => b.width)"
        ".filter(([n, b]) => Math.abs((b.left + b.right) / 2 - innerWidth / 2) > 1)"
        ".map(([n]) => n.outerHTML.slice(0, 80))"
    )
    assert aside == []
    words = tab.locator(".label:not(#kepler *), .under, h2:not(#kepler *), .part > .lede")
    assert set(words.evaluate_all("all => all.map(n => getComputedStyle(n).textAlign)")) == {
        "center"
    }
    tab.close()


ROOT = Path(__file__).resolve().parents[1]
CITE = re.compile(r'class="cite" id="cite-(\d+)-(\d+)" href="#ref-(\d+)"[^>]*>\[(\d+)\]')


@every_site
def test_each_number_in_brackets_has_its_entry_in_the_order_of_the_page(
    site: Site, built: Path
) -> None:
    text = (built / site.folder / "index.html").read_text(encoding="utf-8")
    found = CITE.findall(text)
    assert all(at == ref == shown for at, _, ref, shown in found)
    order = list(dict.fromkeys(int(at) for at, *_ in found))
    assert order == list(range(1, len(load_references(ROOT / site.assets)) + 1))
    assert [int(n) for n in re.findall(r'<li id="ref-(\d+)"', text)] == order
    back = set(re.findall(r'class="up" href="#cite-(\d+)-(\d+)"', text))
    assert back == {(at, place) for at, place, *_ in found}
    assert "[@" not in text


@every_site
def test_a_number_is_easy_to_see_and_to_tap(site: Site, built: Path, browser: Browser) -> None:
    tab = browser.new_page()
    _open(tab, built / site.folder)
    looks = tab.locator(".cite").evaluate_all(
        "all => all.map(a => [getComputedStyle(a).fontWeight, getComputedStyle(a).opacity,"
        " parseFloat(getComputedStyle(a, '::after').height)])"
    )
    assert looks
    assert all(weight == "800" and opacity == "1" for weight, opacity, _ in looks)
    _open_maths(tab)
    room = "all => all.map(a => parseFloat(getComputedStyle(a, '::after').height))"
    assert min(tab.locator(".cite").evaluate_all(room)) >= 24
    tab.close()


def test_a_citation_and_an_entry_need_each_other() -> None:
    references = load_references(ROOT / SITES["elegance"].assets)
    with pytest.raises(ValueError, match=r"no entry for \[@nobody\]"):
        cited("A claim [@nobody].", references)
    with pytest.raises(ValueError, match="nothing cites"):
        cited(f"A claim [@{next(iter(references))}].", references)


@every_site
@pytest.mark.parametrize("width", [390, 1280])
def test_a_number_opens_the_references_and_the_entry_leads_back(
    site: Site, built: Path, browser: Browser, width: int
) -> None:
    tab = browser.new_page(viewport={"width": width, "height": 800}, reduced_motion="reduce")
    _open(tab, built / site.folder)
    references, maths = tab.locator("details.refs"), tab.locator(".maths-fold:not(.glass *)")
    count = len(load_references(ROOT / site.assets))
    expect(references.locator("summary")).to_contain_text(f"({count})")
    expect(references.locator("ol")).to_be_hidden()
    in_text = tab.locator(".cite:visible").first
    in_text.click()
    expect(tab.locator(f"{in_text.get_attribute('href')}")).to_be_in_viewport()
    if maths.count() == 0:
        return
    # An entry that only the closed maths cites opens the maths.
    inside = maths.locator(".cite").first.get_attribute("id")
    expect(tab.locator(f"#{inside}")).to_be_hidden()
    tab.locator(f"a.up[href='#{inside}']").click()
    expect(tab.locator(f"#{inside}")).to_be_in_viewport()
    tab.close()


@every_site
def test_each_file_of_data_opens_and_says_where_it_comes_from(site: Site, built: Path) -> None:
    offered = [m.href for r in load_references(ROOT / site.assets).values() for m in r.more]
    tables = [href for href in offered if href.endswith(".csv")]
    published = {p.name for p in (built / site.folder).glob("data/*")}
    assert published == {Path(href).name for href in tables}
    for href in tables:
        with (built / site.folder / href).open(encoding="utf-8", newline="") as handle:
            header, *rows = csv.reader(handle)
        assert header[-1] == "source" and all(header)
        assert len(rows) >= 6 and all(len(row) == len(header) and row[-1] for row in rows)


@every_site
def test_no_file_is_offered_twice(site: Site, built: Path) -> None:
    text = (built / site.folder / "index.html").read_text(encoding="utf-8")
    links = Counter(re.findall(r'<a [^>]*href="([^"#][^"]*)"', text))
    assert links["skill/index.html"] == 1
    assert [href for href, n in links.items() if n > 1 and "://" not in href] == []


@every_site
def test_the_plan_of_the_site_has_a_screen_in_it_before_the_page_runs(
    site: Site, built: Path, browser: Browser
) -> None:
    context = browser.new_context(java_script_enabled=False)
    tab = context.new_page()
    tab.goto((built / site.folder / "index.html").as_uri())
    screen = tab.locator("[data-mirror] img")
    source = screen.get_attribute("src")
    assert source is not None
    assert (built / site.folder / source).is_file()
    expect(screen).to_be_visible()
    context.close()


@every_site
@pytest.mark.parametrize("width", [390, 1280])
def test_the_name_in_the_menu_leads_back_to_the_top(
    site: Site, built: Path, browser: Browser, width: int
) -> None:
    tab = browser.new_page(viewport={"width": width, "height": 844}, reduced_motion="reduce")
    _open(tab, built / site.folder)
    tab.evaluate("scrollTo(0, 2500)")
    name = tab.locator("nav.menu:not(.copied)").get_by_role("link", name=site.skill.back)
    expect(name).to_be_in_viewport(ratio=1)
    name.click()
    tab.wait_for_function("scrollY === 0")
    expect(tab.get_by_role("heading", level=1)).to_be_in_viewport(ratio=1)
    tab.close()


@every_site
def test_the_menu_leads_to_the_skill_and_the_skill_to_its_page(
    site: Site, built: Path, browser: Browser
) -> None:
    tab = browser.new_page()
    _open(tab, built / site.folder)
    tab.locator("nav.menu:not(.copied)").get_by_role("link", name="Get the skill").click()
    name = site.skill.back.lower()
    expect(tab.locator("#take").get_by_role("heading")).to_have_text(f"Get the {name} skill")
    way = tab.locator("#take").get_by_role("link", name="See and download the skill")
    expect(way).to_be_in_viewport()
    way.click()
    expect(tab.locator(".hero .opening")).to_be_visible()
    tab.close()


@every_site
def test_what_an_ai_made_can_be_printed_and_read(site: Site, built: Path) -> None:
    text = (built / site.folder / "index.html").read_text(encoding="utf-8")
    row = text[text.index('id="ai"') : text.index('id="sources"')]
    offered = set(re.findall(r'href="(print/[^"]+)"', row))
    assert offered == {f"print/{p.name}" for p in (built / site.folder / "print").iterdir()}
    # The book is the last one.
    assert row.rindex("A book:") > max(row.rindex(what) for what in ("A poster", "ards."))


def test_a_video_needs_one_entry(tmp_path: Path) -> None:
    video = Takeaway(
        kind=Kind.BOOK,
        title="The video",
        text="A video.",
        picture=Image(image=Path("video.webp"), alt="A picture of it."),
        links=(Link(label="Watch it", href="https://example.org/video"),),
    )
    assert resolve((video,), tmp_path) == ((video,), ())
