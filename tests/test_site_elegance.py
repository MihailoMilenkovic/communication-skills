"""The website on elegant design: the data behind each picture, and the maths of the elements."""

import math
import re
from collections.abc import Iterator
from itertools import combinations, pairwise
from pathlib import Path
from typing import Literal

import pytest
from playwright.sync_api import Browser, Page, expect

from conftest import show_all
from ecmedia.poster import load
from ecmedia.site.elegance import ELEGANCE
from ecmedia.site.elements import Drawn, Family, columns_found, load_families, map_svg, rebuild
from ecmedia.site.gallium import KELVIN, gallium
from ecmedia.site.march import load_march
from ecmedia.site.table import load_squares
from ecmedia.site.tube import cut, gaps, load_track

ROOT = Path(__file__).resolve().parents[1]
DESK = (1280, 800)


@pytest.fixture
def site(built: Path) -> Path:
    return built / ELEGANCE.folder


@pytest.fixture
def tab(site: Path, browser: Browser) -> Iterator[Page]:
    """The page at desktop size, which must run without a script error."""
    found = browser.new_page(viewport={"width": DESK[0], "height": DESK[1]})
    errors: list[str] = []
    found.on("pageerror", lambda error: errors.append(str(error)))
    found.goto((site / "index.html").as_uri())
    show_all(found)
    yield found
    found.close()
    assert errors == []


@pytest.fixture
def maths(tab: Page) -> Page:
    tab.locator(".maths-fold > summary").click()
    return tab


# The pictures.


def test_the_central_line_keeps_its_true_distances() -> None:
    line = load_track(ROOT)
    between = dict(zip(line.names, gaps(line), strict=False))
    assert (line.names[0], line.names[-1], len(line.names)) == ("West Ruislip", "Epping", 37)
    assert round(between["Holborn"], 1) == 0.5
    assert round(between["Debden"], 1) == 3.3
    # West Ruislip to Epping is 54.9 km by rail, the longest ride without a change.
    assert sum(gaps(line)) == pytest.approx(54.9, abs=0.6)


def test_a_track_with_a_hole_is_refused() -> None:
    way = '{{"type": "way", "role": "", "geometry": [{0}, {1}]}}'
    ways = ", ".join(
        way.format(*(f'{{"lat": {lat}, "lon": 0}}' for lat in lats))
        for lats in ((51, 52), (53, 54))
    )
    stops = ", ".join(
        f'{{"type": "node", "role": "stop", "ref": {i}, "lat": {51 + i}, "lon": 0}}'
        for i in range(2)
    )
    names = ", ".join(
        f'{{"type": "node", "id": {i}, "tags": {{"name": "{name}"}}}}'
        for i, name in enumerate(("West Ruislip", "Epping"))
    )
    relation = f'{{"type": "relation", "members": [{ways}, {stops}]}}'
    with pytest.raises(ValueError, match="hole"):
        cut(f'{{"elements": [{relation}, {names}]}}')


def test_the_band_is_as_wide_as_the_army_on_minards_scale() -> None:
    """The band's width at three places, against the numbers that Minard wrote there."""
    march = load_march(ROOT)
    (advance,), (retreat, *_) = march.advance, march.retreat
    # The ends of the band at the river, its sides in Moscow, and the last black line.
    crossing = math.dist(advance[2], advance[1])
    in_moscow = math.dist((1727, 232), (1731, 276))
    back = math.dist(*(p for p in retreat if p[0] == 137.5))
    for width, men in ((crossing, 422), (in_moscow, 100), (back, 10)):
        assert width == pytest.approx(men * crossing / 422, rel=0.15)


def test_mendeleevs_table_has_every_element_once_and_three_empty_squares() -> None:
    squares = load_squares(ROOT)
    assert len({(s.row, s.column) for s in squares}) == len(squares) == 118
    described = {s.symbol: s.found for s in squares if s.kind == "described"}
    assert described == {"Sc": 1879, "Ga": 1875, "Ge": 1886}


def test_the_solid_squares_are_the_elements_in_the_table_of_1869() -> None:
    """The symbols of https://web.lemoyne.edu/GIUNTA/EA/MENDELEEVann.HTML, without didymium."""
    his = re.findall(
        r"\w+",
        "Ti Zr V Nb Ta Cr Mo W Mn Rh Pt Fe Ru Ir Ni Co Pd Os H Cu Ag Hg Be Mg Zn Cd B Al U Au C "
        "Si Sn N P As Sb Bi O S Se Te F Cl Br I Li Na K Rb Cs Tl Ca Sr Ba Pb Ce Er La Y In Th",
    )
    assert len(his) == 62
    assert {s.symbol for s in load_squares(ROOT) if s.kind == "known"} == set(his)


def test_the_elements_fill_from_light_to_heavy_and_then_his_gaps(tab: Page) -> None:
    turns = """kind => [...document.querySelectorAll(`#table .mendeleev .${kind}`)]
      .map(e => [Number(e.style.getPropertyValue("--turn")), e.textContent])
      .sort((a, b) => a[0] - b[0])
      .map(([, symbol]) => symbol)"""
    known = tab.evaluate(turns, "known")
    assert (known[:4], known[-1]) == (["H", "Li", "Be", "B"], "U")
    assert tab.evaluate(turns, "described") == ["Ga", "Sc", "Ge"]


def test_on_a_phone_the_march_has_its_numbers_and_towns(tab: Page) -> None:
    tab.set_viewport_size({"width": 390, "height": 844})
    notes = tab.locator("#march .turned")
    expect(notes).to_have_count(13)
    texts = " ".join(notes.all_inner_texts())
    assert all(part in texts for part in ("422,000", "Berezina", "Smolensk", "10,000"))
    boxes = notes.evaluate_all(
        "all => all.map(n => { const r = document.createRange(); r.selectNodeContents(n);"
        " const b = r.getBoundingClientRect(); return [b.x, b.y, b.right, b.bottom]; })"
    )
    assert all(b[0] >= 0 and b[2] <= 390 for b in boxes)
    assert not [
        (a, b)
        for a, b in combinations(boxes, 2)
        if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    ]


def test_the_drawn_and_the_old_pictures_are_there(tab: Page) -> None:
    # The picture of the poster is a stand-in here.
    pictures = tab.locator(".hero img, .room img")
    # A picture further along in the row loads when a visitor gets there.
    pictures.evaluate_all("all => all.forEach(i => { i.loading = 'eager'; })")
    pictures.evaluate_all("all => Promise.all(all.map(i => i.decode()))")
    # The map in three layers, the old picture, and what an AI made.
    assert pictures.count() == 9
    expect(tab.locator(".room img[src='pictures/kepler-1597.webp']")).to_have_count(1)


def test_the_map_data_has_its_credit_at_the_map_and_in_the_list(tab: Page) -> None:
    expect(tab.locator(".map-data .cite")).to_be_visible()
    expect(tab.locator(".refs summary")).to_contain_text("map credits")
    tab.locator(".map-data .cite").click()
    entry = tab.locator(".references li").first
    expect(entry).to_contain_text("© OpenStreetMap contributors")
    expect(entry.locator("a[href='https://www.openstreetmap.org/copyright']")).to_be_visible()


def test_every_design_has_its_source_over_the_title(tab: Page) -> None:
    plates = tab.locator(".room .plate")
    expect(plates).to_have_count(6)
    assert all(plate.locator(".cite").count() == 1 for plate in plates.all())


def test_the_book_opens_as_a_pdf(tab: Page) -> None:
    link = tab.locator("#ai figure").get_by_role("link", name="Read the book (PDF)")
    expect(link).to_have_attribute("href", "print/the-faithful-map.pdf")


def test_each_site_links_to_the_other_once(built: Path) -> None:
    for folder, other in (
        ("site-elegance", "../site-communication/index.html"),
        ("site-communication", "../site-elegance/index.html"),
    ):
        text = (built / folder / "index.html").read_text(encoding="utf-8")
        assert text.count(f'href="{other}"') == 1


@pytest.mark.parametrize(("motion", "running"), [("no-preference", 1), ("reduce", 0)])
def test_the_streets_fade_once_and_only_with_motion(
    site: Path, browser: Browser, motion: Literal["no-preference", "reduce"], running: int
) -> None:
    tab = browser.new_page(reduced_motion=motion)
    tab.goto((site / "index.html").as_uri())
    fades = "document.getAnimations().filter(a => a.animationName === 'clear')"
    assert tab.evaluate(f"{fades}.length") == running
    tab.evaluate(f"{fades}.forEach(a => a.finish())")
    expect(tab.locator(".clearing")).to_have_css("opacity", "0")
    tab.close()


def test_the_page_opens_on_napoleon_and_ends_on_ai(tab: Page) -> None:
    rooms = tab.locator(".room").evaluate_all("all => all.map(r => r.id)")
    assert rooms == ["lego", "recipe", "march", "tube", "kepler", "table", "ai"]
    named = tab.locator("[data-slides-bar] a").evaluate_all("all => all.map(a => a.hash.slice(1))")
    assert [*named, "ai"] == rooms


def test_an_ingredient_shows_only_the_boxes_that_it_goes_through(tab: Page) -> None:
    recipe = tab.locator("#recipe .recipe")
    # What was pressed before doesn't stay lit.
    recipe.locator(".thing", has_text="chocolate").click()
    recipe.locator(".thing", has_text="flour").hover()
    lit = (
        "[...document.querySelectorAll('#recipe .step')].filter("
        "s => getComputedStyle(s).backgroundColor !== 'rgb(255, 255, 255)').map(s => s.textContent)"
    )
    tab.wait_for_function(f"() => {lit}.length === 5")
    assert tab.evaluate(lit) == [
        "mix",
        "slowly beat in the flour",
        "stir",
        "form into balls",
        "bake at 190\N{NO-BREAK SPACE}°C, 10\N{NO-BREAK SPACE}min",
    ]


def test_the_recipe_is_a_whole_rectangle(tab: Page) -> None:
    """Every cell of the table belongs to an ingredient or to a box."""
    areas = tab.locator("#recipe .recipe > *").evaluate_all(
        "all => all.map(e => { const s = getComputedStyle(e);"
        " return [s.gridRowStart, s.gridRowEnd, s.gridColumnStart, s.gridColumnEnd]; })"
    )
    cells = [
        (row, column)
        for top, foot, left, right in areas
        for row in range(int(top), int(foot) if foot != "auto" else int(top) + 1)
        for column in range(int(left), int(right) if right != "auto" else int(left) + 1)
    ]
    assert sorted(cells) == [(row, column) for row in range(1, 10) for column in range(1, 9)]


def test_a_download_has_the_name_of_the_poster_or_the_book(site: Path) -> None:
    names = {p.name for p in (site / "print").iterdir()}
    assert names == {
        "the-faithful-map-poster-a2.pdf",
        "the-faithful-map-poster-letter.pdf",
        "the-faithful-map.pdf",
    }


# The elements.


def test_the_shares_and_the_rebuilt_densities_of_the_elements() -> None:
    found = rebuild(load(ROOT))
    assert found.shares == (0.0, 0.596, 0.818, 0.912, 0.958, 0.985, 0.996, 1.0)
    sodium, gold = found.densities["Na"], found.densities["Au"]
    assert (round(sodium[2], 2), round(sodium[7], 2)) == (0.97, 0.97)
    assert (round(gold[2], 1), round(gold[7], 1)) == (4.8, 19.3)
    # One byte for each of 7 x 85 cells, and the last frame is the measured table.
    assert {len(f) for f in found.frames} == {2 * 7 * 85}


def test_the_two_numbers_know_the_columns_better_than_chance() -> None:
    elements = load(ROOT)
    found = columns_found(rebuild(elements), elements)
    assert (found.elements, found.neighbors) == (67, 24)
    assert round(found.neighbors_by_chance, 1) == 3.0
    assert [round(e, 2) for e in (*found.explained, found.explained_by_chance)] == [
        0.56,
        0.81,
        0.26,
    ]


def test_each_chain_climbs_the_map_in_the_order_of_its_column() -> None:
    found = rebuild(load(ROOT))
    place = dict(zip(found.symbols, found.places, strict=True))
    alkali, earths, halogens = (f.symbols for f in load_families(ROOT) if f.drawn is Drawn.CHAIN)
    for chain in (alkali, earths):
        assert all(place[b][1] > place[a][1] for a, b in pairwise(chain))
    assert all(place[b][0] > place[a][0] for a, b in pairwise(halogens))


def test_a_family_needs_measured_elements() -> None:
    family = Family(name="Noble gases", color="#ccc", drawn=Drawn.CHAIN, symbols=("He", "Kr"))
    with pytest.raises(ValueError, match="He"):
        map_svg(rebuild(load(ROOT)), (family,))


def test_the_gallium_example_uses_the_method_of_the_test() -> None:
    data = gallium(ROOT)
    assert [t.symbol for t in data.tiles] == ["Al", "Zn", "Ge", "In"]
    assert (round(data.density.from_table, 1), round(data.density.measured, 1)) == (5.2, 5.9)
    assert (round(data.melting.from_table - KELVIN), round(data.melting.measured - KELVIN)) == (
        489,
        30,
    )


def test_no_two_names_overlap_on_the_map_of_the_elements(maths: Page) -> None:
    boxes = maths.locator("#map .elements text").evaluate_all(
        "nodes => nodes.map(n => n.getBoundingClientRect()).map(b => [b.x, b.y, b.right, b.bottom])"
    )
    assert len(boxes) == 85
    assert not [
        (a, b)
        for a, b in combinations(boxes, 2)
        if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    ]


def test_seven_directions_give_back_the_measured_table(maths: Page) -> None:
    pixels = "c => [...c.getContext('2d').getImageData(0, 0, c.width, c.height).data].join()"
    measured = maths.locator("[data-measured]").evaluate(pixels)
    assert maths.locator("[data-rebuilt]").evaluate(pixels) != measured
    maths.locator("[data-directions]").fill("2")
    expect(maths.locator("[data-share]")).to_have_text("82%")
    expect(maths.locator("[data-density=Au]")).to_have_text("4.8")
    maths.locator("[data-directions]").fill("7")
    maths.wait_for_function(
        f"() => ({pixels})(document.querySelector('[data-rebuilt]'))"
        f" === ({pixels})(document.querySelector('[data-measured]'))"
    )


def test_the_table_beats_the_list_in_the_test(maths: Page) -> None:
    assert maths.locator(".scores b").all_inner_texts() == ["70%", "54%"]
    expect(maths.locator(".tile.gap strong")).to_have_text("5.2")


# What an AI drew: a film, a design with the visitor's own screen in it, and cards.


def test_the_film_plays_in_view_until_a_visitor_stops_it(tab: Page) -> None:
    film = tab.locator("#ai video")
    tab.locator("#ai h2").first.scroll_into_view_if_needed()
    tab.get_by_role("button", name="Next one").click()
    tab.evaluate("scrollTo(0, 0)")
    tab.wait_for_function("() => document.querySelector('#ai video').paused")
    assert film.evaluate("f => f.paused && f.muted && f.controls")
    film.scroll_into_view_if_needed()
    tab.wait_for_function("() => !document.querySelector('#ai video').paused")
    film.evaluate("f => f.pause()")
    tab.wait_for_function("() => document.querySelector('#ai video').dataset.stopped")
    tab.evaluate("scrollTo(0, 0)")
    film.scroll_into_view_if_needed()
    # The observer has run once the next frame is on the screen.
    tab.evaluate("() => new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)))")
    assert film.evaluate("f => f.paused")


def test_the_film_plays_again_after_a_visitor_went_past_it(tab: Page) -> None:
    film = tab.locator("#ai video")
    plays = "() => !document.querySelector('#ai video').paused"
    tab.locator("#ai .strip").first.evaluate("s => s.scrollIntoView({behavior: 'instant'})")
    on, back = (tab.get_by_role("button", name=name) for name in ("Next one", "Previous one"))
    on.click()
    tab.wait_for_function(plays)
    on.click()
    tab.wait_for_function("() => document.querySelector('#ai video').paused")
    assert film.get_attribute("data-stopped") is None
    back.click()
    tab.wait_for_function(plays)


# Where the heading stands in the window, and where its first copy stands in the small screen,
# both as parts of the window's width.
HEADINGS = """() => {
  const place = document.querySelector("[data-mirror]").getBoundingClientRect();
  const real = document.querySelector("#ai h2").getBoundingClientRect();
  const copy = document.querySelector(".glass .room.copied h2").getBoundingClientRect();
  return [real.left / innerWidth, real.top / innerWidth,
    (copy.left - place.left) / place.width, (copy.top - place.top) / place.width];
}"""


@pytest.mark.parametrize("size", [(1440, 860), (390, 844)])
def test_the_design_shows_the_screen_that_the_visitor_sees(
    tab: Page, size: tuple[int, int]
) -> None:
    tab.set_viewport_size({"width": size[0], "height": size[1]})
    tab.locator("#ai h2").first.scroll_into_view_if_needed()
    expect(tab.locator(".glass").first).to_be_attached()
    for by in (0, 120, -200):
        tab.evaluate("by => scrollBy(0, by)", by)
        tab.evaluate(
            "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"
        )
        x, y, small_x, small_y = tab.evaluate(HEADINGS)
        assert (small_x, small_y) == pytest.approx((x, y), abs=0.004)
    shape = tab.locator("[data-mirror]").first.evaluate("e => e.offsetWidth / e.offsetHeight")
    assert shape == pytest.approx(size[0] / size[1], rel=0.03)
    # A screen in the screen, until it is too small to see.
    if size[0] > 1000:
        tab.wait_for_function("document.querySelectorAll('.glass').length === 3")
    levels = tab.locator(".glass").count()
    assert levels >= (3 if size[0] > 1000 else 1)
    ids = tab.evaluate("[...document.querySelectorAll('[id]')].map(e => e.id)")
    assert len(ids) == len(set(ids))


def test_the_mouse_moves_nothing_in_the_copies_but_the_pointer(tab: Page) -> None:
    """A value that every copy inherits made each move of the mouse cost a tenth of a second."""
    tab.set_viewport_size({"width": 1440, "height": 860})
    tab.locator("#ai h2").first.scroll_into_view_if_needed()
    tab.wait_for_function("document.querySelectorAll('.glass').length === 3")
    tab.evaluate(
        """() => {
          window.changed = new Set();
          new MutationObserver(all => all.forEach(one => changed.add(one.target)))
            .observe(document.querySelector("[data-mirror]"), {attributes: true, subtree: true});
        }"""
    )
    tab.mouse.move(300, 300)
    tab.mouse.move(340, 320)
    tab.wait_for_function(
        "[...document.querySelectorAll('.pointer')].every(p => p.style.translate === '340px 320px')"
    )
    assert tab.evaluate("[...changed].every(e => !e.matches('.glass, [data-mirror]'))")
    # Another size of the window takes new copies, and not one more.
    tab.set_viewport_size({"width": 1400, "height": 840})
    tab.wait_for_function(
        "document.querySelector('[data-mirror]').style.getPropertyValue('--window-width')"
        " === '1400px'"
    )
    tab.wait_for_timeout(600)
    assert tab.locator(".glass").count() == 3
    # Away from the design, the mouse costs nothing.
    tab.evaluate("scrollTo(0, 0)")
    tab.wait_for_timeout(200)
    tab.evaluate("changed.clear()")
    tab.mouse.move(500, 500)
    tab.wait_for_timeout(100)
    assert tab.evaluate("changed.size") == 0


def test_the_copies_of_the_screen_cannot_be_reached(tab: Page) -> None:
    tab.locator("#ai h2").first.scroll_into_view_if_needed()
    expect(tab.locator(".glass").first).to_be_attached()
    place = tab.locator("[data-mirror]").first
    assert place.evaluate("e => e.inert && e.getAttribute('aria-hidden')") == "true"


def test_each_step_of_the_duck_adds_one_brick_and_only_that_one_has_a_colour(tab: Page) -> None:
    steps = tab.locator("#lego .bricks li").all()
    assert [s.locator("b").inner_text() for s in steps] == ["1", "2", "3", "4", "5", "6"]
    grey, colours = "#c9d3dc", ("#ffd95a", "#ff9166")
    for n, step in enumerate(steps, start=1):
        # The top of a brick is the only path with this fill.
        tops = [step.locator(f"path[fill='{fill}']").count() for fill in (grey, *colours)]
        assert tops[0] == n - 1
        assert tops[1] + tops[2] == 1


@pytest.mark.parametrize("size", [(1280, 720), (1440, 900), (1920, 1080)])
@pytest.mark.parametrize("name", ["lego", "recipe", "march", "tube", "kepler", "table"])
def test_an_example_fits_the_window_from_its_title_to_its_last_line(
    built: Path, browser: Browser, name: str, size: tuple[int, int]
) -> None:
    tab = browser.new_page(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
    tab.goto(f"{(built / ELEGANCE.folder / 'index.html').as_uri()}#{name}")
    room = tab.locator(f"#{name}")
    expect(room.locator(".plate")).to_be_in_viewport(ratio=1)
    last = "figure" if name == "kepler" else ".under"
    expect(room.locator(last).first).to_be_in_viewport(ratio=1)
    # The plate isn't under the names of the examples.
    top = tab.locator(".tabs").first.bounding_box()
    plate = room.locator(".plate").bounding_box()
    assert top is not None and plate is not None
    assert plate["y"] >= top["y"] + top["height"]
    tab.close()


@pytest.mark.parametrize("size", [(1280, 720), (1920, 1080)])
def test_the_examples_have_one_height_and_hide_what_comes_after(
    built: Path, browser: Browser, size: tuple[int, int]
) -> None:
    tab = browser.new_page(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
    page = (built / ELEGANCE.folder / "index.html").as_uri()
    heights = set()
    for name in ("lego", "recipe", "march", "tube", "kepler", "table .screen"):
        tab.goto("about:blank")
        tab.goto(f"{page}#{name.split()[0]}")
        heights.add(tab.locator(f"#{name}").evaluate("e => e.offsetHeight"))
        expect(tab.locator("#ai h2").first).not_to_be_in_viewport()
        expect(tab.locator("#table .way-in").first).not_to_be_in_viewport()
    assert max(heights) - min(heights) <= 1
    tab.close()
