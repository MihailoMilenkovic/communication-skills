"""The arrows of the two websites: a row of cards, and examples that show one at a time."""

import re
from collections.abc import Iterator, Sequence
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Page, expect

from ecmedia.site.communication import COMMUNICATION
from ecmedia.site.elegance import ELEGANCE

# Whether the example with this id fills the window from side to side.
STANDS = "id => Math.abs(document.getElementById(id).getBoundingClientRect().left) < 2"
# Whether the card with this id stands at the left margin of the row.
SETTLED = """id => {
  const pad = parseFloat(getComputedStyle(document.querySelector("#examples .strip")).paddingLeft);
  return Math.abs(document.getElementById(id).getBoundingClientRect().left - pad) < 2;
}"""
PLACES = {
    "LEGO": "lego",
    "Recipe": "recipe",
    "Napoleon": "march",
    "Tube map": "tube",
    "Planets": "kepler",
    "Elements": "table",
}
NAMES = list(PLACES)


@pytest.fixture
def maps(built: Path, browser: Browser) -> Iterator[Page]:
    tab = browser.new_page(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
    tab.goto((built / ELEGANCE.folder / "index.html").as_uri())
    yield tab
    tab.close()


@pytest.fixture
def row(built: Path, browser: Browser) -> Iterator[Page]:
    tab = browser.new_page(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
    tab.goto((built / COMMUNICATION.folder / "index.html").as_uri())
    yield tab
    tab.close()


def _shown(tab: Page) -> list[str]:
    """The examples that stand in the window from side to side."""
    return list(
        tab.locator("[data-slide]").evaluate_all(
            "all => all.filter(s => Math.abs(s.getBoundingClientRect().left) < 2).map(s => s.id)"
        )
    )


def test_the_arrows_go_round_through_the_six_examples(maps: Page) -> None:
    current = maps.locator("[data-slides-bar]:not(.glass *) [aria-current]")
    back = maps.get_by_role("button", name="Previous example")
    on = maps.get_by_role("button", name="Next example")
    for name in [*NAMES[1:], *NAMES[:2]]:
        on.click()
        expect(current).to_have_text(name)
        maps.wait_for_function(STANDS, arg=PLACES[name])
    for name in (NAMES[0], NAMES[-1], NAMES[-2]):
        back.click()
        expect(current).to_have_text(name)


def _drag(tab: Page, start: tuple[int, int], by: int) -> None:
    """Drag with the mouse in ten steps, stop, and let go."""
    x, y = start
    tab.mouse.move(x, y)
    tab.mouse.down()
    for i in range(1, 11):
        tab.mouse.move(x + by * i / 10, y)
    tab.wait_for_timeout(120)
    tab.mouse.up()


def test_a_mouse_can_drag_the_examples(maps: Page) -> None:
    maps.locator("#examples h2").first.evaluate("h => h.scrollIntoView()")
    box = maps.locator("#lego .bricks").bounding_box()
    assert box is not None
    _drag(maps, (900, round(box["y"]) + 60), -600)
    expect(maps.locator("[data-slides-bar]:not(.glass *) [aria-current]")).to_have_text("Recipe")
    maps.wait_for_url("**#recipe")


def test_the_page_keeps_the_address_that_it_was_opened_with(maps: Page) -> None:
    page = maps.url
    maps.goto("about:blank")
    maps.goto(f"{page}#take")
    maps.wait_for_timeout(400)
    assert maps.url.endswith("#take")


def _swipe(tab: Page, steps: Sequence[int]) -> None:
    """Send what a trackpad sends, all of it in one go, so that a busy machine puts no pauses in."""
    tab.locator("[data-reel]").first.evaluate(
        """(reel, steps) => steps.forEach(deltaX => reel.dispatchEvent(
          new WheelEvent('wheel', {deltaX, bubbles: true, cancelable: true})))""",
        list(steps),
    )


def test_a_swipe_to_the_right_names_the_example_in_the_address(maps: Page) -> None:
    _swipe(maps, [40] * 10)
    expect(maps.locator("[data-slides-bar]:not(.glass *) [aria-current]")).to_have_text("Recipe")
    maps.wait_for_url("**/index.html#recipe")
    assert _shown(maps) == ["recipe"]


def test_the_row_is_as_high_as_the_example_that_shows(maps: Page) -> None:
    height = "document.querySelector('[data-reel]').offsetHeight"
    for name, place in (("Tube map", "tube"), ("Elements", "table")):
        maps.locator("[data-slides-bar]").get_by_role("link", name=name).click()
        own = maps.locator(f"#{place}").evaluate("slide => slide.offsetHeight")
        maps.wait_for_function(f"{height} === {own}")


def test_a_name_opens_its_example(maps: Page) -> None:
    maps.locator("[data-slides-bar]").get_by_role("link", name="Planets").click()
    maps.wait_for_url("**/index.html#kepler")
    assert _shown(maps) == ["kepler"]


def test_an_address_opens_the_example_that_it_is_in(maps: Page) -> None:
    page = maps.url
    maps.goto("about:blank")
    maps.goto(f"{page}#recipe")
    assert _shown(maps) == ["recipe"]
    inside = maps.locator("#table [id^=cite]").first.get_attribute("id")
    maps.evaluate("place => { location.hash = place; }", inside)
    expect(maps.locator(f"#{inside}")).to_be_in_viewport()
    assert _shown(maps) == ["table"]


def test_the_two_buttons_under_the_title_lead_to_their_parts(maps: Page) -> None:
    maps.get_by_role("link", name="See the examples").click()
    expect(maps.locator("#examples h2").first).to_be_in_viewport()
    maps.evaluate("window.scrollTo(0, 0)")
    maps.locator("#top").get_by_role("link", name="Get the skill").click()
    expect(maps.locator("#take h2")).to_be_in_viewport()


def test_without_scripts_every_example_shows(built: Path, browser: Browser) -> None:
    context = browser.new_context(java_script_enabled=False)
    tab = context.new_page()
    tab.goto((built / ELEGANCE.folder / "index.html").as_uri())
    for name in ("lego", "recipe", "march", "tube", "kepler", "table"):
        expect(tab.locator(f"#{name} h2")).to_be_visible()
    context.close()


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_no_example_makes_the_page_wider(maps: Page, width: int) -> None:
    maps.set_viewport_size({"width": width, "height": 800})
    for link in maps.locator("[data-slides-bar] a").all():
        link.click()
        assert maps.evaluate("document.documentElement.scrollWidth") == width


def _whole(row: Page) -> list[str]:
    """The addresses of the cards that stand whole between the margins."""
    return list(
        row.locator("#examples [data-strip]").evaluate(
            """strip => {
              const pad = parseFloat(getComputedStyle(strip).paddingLeft);
              return [...strip.children].filter(card => {
                const { left, right } = card.getBoundingClientRect();
                return left > pad - 2 && right < strip.clientWidth - pad + 2;
              }).sort((a, b) => a.getBoundingClientRect().left - b.getBoundingClientRect().left)
                .map(card => card.id);
            }"""
        )
    )


@pytest.fixture
def cards_in_order(built: Path) -> list[str]:
    text = (built / COMMUNICATION.folder / "index.html").read_text(encoding="utf-8")
    return re.findall(r'<article class="card" id="([^"]+)" data-example', text)


def test_the_arrows_go_round_through_all_the_cards(row: Page, cards_in_order: list[str]) -> None:
    assert len(cards_in_order) == 17
    back, on = (row.locator("[data-sides] button").nth(i) for i in (0, 1))
    assert _whole(row) == cards_in_order[:4]
    twice = cards_in_order * 2
    for first in range(4, 24, 4):
        on.click()
        row.wait_for_function(SETTLED, arg=twice[first])
        assert _whole(row) == twice[first : first + 4]
    for first in (16, 12):
        back.click()
        row.wait_for_function(SETTLED, arg=twice[first])
        assert _whole(row) == twice[first : first + 4]


def test_a_mouse_can_drag_the_cards_and_still_press_their_buttons(row: Page) -> None:
    row.locator("#examples h2").evaluate("h => h.scrollIntoView()")
    before = _whole(row)
    _drag(row, (900, 300), -580)
    row.wait_for_function(SETTLED, arg=before[2])
    card = row.locator(f"#{before[2]}")
    card.locator("[data-fix]").click()
    expect(card.locator(".do")).to_be_visible()


@pytest.mark.parametrize(("width", "height"), [(1280, 720), (390, 760)])
def test_a_whole_card_fits_in_the_window(row: Page, width: int, height: int) -> None:
    row.set_viewport_size({"width": width, "height": height})
    row.locator("#examples h2").evaluate("h => h.scrollIntoView()")
    card = row.locator(f"#{_whole(row)[0]}")
    expect(card.locator("[data-fix]")).to_be_in_viewport(ratio=1)
    expect(card.locator("h3")).to_be_in_viewport(ratio=1)


def test_on_a_phone_the_email_and_its_four_questions_show_together(row: Page) -> None:
    row.set_viewport_size({"width": 390, "height": 760})
    for part in ("h1", ".message", "[data-cutter]", ".team ul"):
        expect(row.locator(part)).to_be_in_viewport(ratio=1)


def test_a_mouse_over_an_arrow_moves_nothing(maps: Page) -> None:
    left = "document.querySelector('[data-reel]').getBoundingClientRect().left"
    before = maps.evaluate(left)
    maps.get_by_role("button", name="Next example").hover()
    maps.wait_for_function("getComputedStyle(document.querySelector('.arrow:hover')).opacity > 0.9")
    assert maps.evaluate(left) == before == 0


@pytest.mark.parametrize("scrolled", [0, 60, 240])
def test_going_left_and_right_never_moves_the_page_up_or_down(maps: Page, scrolled: int) -> None:
    maps.locator("[data-slides]").evaluate("(s, by) => scrollTo(0, s.offsetTop + by)", scrolled)
    here = maps.evaluate("scrollY")
    bar = maps.locator("[data-slides-bar]:not(.glass *) [aria-current]")
    for button, name in (
        ("Next example", "Recipe"),
        ("Next example", "Napoleon"),
        ("Previous example", "Recipe"),
    ):
        maps.get_by_role("button", name=button).click()
        expect(bar).to_have_text(name)
        maps.wait_for_url(f"**#{PLACES[name]}")
        assert maps.evaluate("scrollY") == here
    # A click at the place of the link: `click` would first scroll to it.
    link = maps.locator("[data-slides-bar]:not(.glass *) a", has_text="Planets").bounding_box()
    assert link is not None
    maps.mouse.click(link["x"] + 10, link["y"] + 10)
    maps.wait_for_url("**#kepler")
    assert maps.evaluate("scrollY") == here


@pytest.fixture
def moving(built: Path, browser: Browser) -> Iterator[Page]:
    """The maps site for a visitor who hasn't asked for less motion."""
    tab = browser.new_page(viewport={"width": 1280, "height": 800})
    tab.goto((built / ELEGANCE.folder / "index.html").as_uri())
    tab.locator("[data-slides]").evaluate("s => s.scrollIntoView({behavior: 'instant'})")
    yield tab
    tab.close()


def test_quick_presses_on_an_arrow_all_count(moving: Page) -> None:
    moving.evaluate(
        """async () => {
          for (let i = 0; i < 3; i++) {
            document.querySelector('.stage [aria-label="Next example"]').click();
            await new Promise(then => setTimeout(then, 60));
          }
        }"""
    )
    moving.wait_for_url("**#tube")
    assert _shown(moving) == ["tube"]


@pytest.mark.parametrize(
    "steps",
    [
        pytest.param([40] * 20, id="even"),
        pytest.param([4, 30, 90, 120, 90, 60, 40, 25, 15, 9, 5, 3, 2, 1, 1], id="with a long tail"),
        pytest.param([15] * 6, id="short"),
    ],
)
def test_a_swipe_goes_on_by_one_example_and_never_snaps_back(
    moving: Page, steps: list[int]
) -> None:
    _swipe(moving, steps)
    moving.wait_for_url("**#recipe")
    assert _shown(moving) == ["recipe"]
    # What is left of the swipe comes late, when the page was busy.
    moving.wait_for_timeout(150)
    _swipe(moving, [1, 1])
    moving.wait_for_timeout(300)
    assert _shown(moving) == ["recipe"]


@pytest.mark.parametrize("width", [1023, 1163, 1365])
def test_every_example_ends_in_line_also_when_the_visitor_changes_course(
    moving: Page, width: int
) -> None:
    moving.set_viewport_size({"width": width, "height": 700})
    for first, then in (("Tube map", "Recipe"), ("Elements", "Planets"), ("LEGO", "Napoleon")):
        moving.evaluate(
            """async names => {
              for (const name of names) {
                [...document.querySelector("[data-slides-bar]").querySelectorAll("a")]
                  .find(a => a.textContent === name).click();
                await new Promise(then => setTimeout(then, 120));
              }
            }""",
            [first, then],
        )
        moving.wait_for_url(f"**#{PLACES[then]}")
        left = moving.locator(f"#{PLACES[then]}").evaluate("s => s.getBoundingClientRect().left")
        assert abs(left) < 0.5


def test_a_finger_swipes_to_the_next_example(built: Path, browser: Browser) -> None:
    context = browser.new_context(
        viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True
    )
    tab = context.new_page()
    tab.goto((built / ELEGANCE.folder / "index.html").as_uri())
    tab.locator("[data-slides]").evaluate("s => s.scrollIntoView({behavior: 'instant'})")
    touch = context.new_cdp_session(tab)

    def send(kind: str, x: int | None) -> None:
        points = [] if x is None else [{"x": x, "y": 500}]
        touch.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})

    send("touchStart", 330)
    for x in range(310, 90, -20):
        send("touchMove", x)
    send("touchEnd", None)
    tab.wait_for_url("**#recipe")
    assert _shown(tab) == ["recipe"]
    context.close()


# Where the map of the city has become Beck's: its first line, and the places of its stops.
BECKS = """() => {
  const map = document.querySelector("#tube .becks svg");
  return [map.querySelector("path").getAttribute("d").match(/[\\d.]+/g).map(Number),
    [...map.querySelectorAll("circle")].map(c => [c.cx.baseVal.value, c.cy.baseVal.value])];
}"""


def _open_at(tab: Page, built: Path, name: str) -> None:
    tab.goto((built / ELEGANCE.folder / "index.html").as_uri() + f"#{name}")


def test_the_city_straightens_into_becks_map(built: Path, browser: Browser) -> None:
    still = browser.new_page(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
    _open_at(still, built, "tube")
    path, stops = still.evaluate(BECKS)
    still.close()
    tab = browser.new_page(viewport={"width": 1280, "height": 800})
    _open_at(tab, built, "tube")
    tab.wait_for_function("document.querySelector('.network').classList.contains('seen')")
    # The copy sets off from the map of the city, stop for stop.
    apart = tab.evaluate(
        """() => {
          const [city, copy] = [...document.querySelectorAll("#tube [data-map] svg")]
            .map(map => [...map.querySelectorAll("circle")].map(c => c.getBoundingClientRect()));
          return Math.max(...city.map((c, i) => Math.hypot(c.x - copy[i].x, c.y - copy[i].y)));
        }"""
    )
    assert apart < 1
    tab.wait_for_timeout(3600)
    end_path, end_stops = tab.evaluate(BECKS)
    assert end_path == pytest.approx(path, abs=0.06)
    assert [x for stop in end_stops for x in stop] == pytest.approx(
        [x for stop in stops for x in stop], abs=0.06
    )
    tab.close()


@pytest.mark.parametrize(("name", "last"), [("march", "#march .retreat"), ("table", "#table .two")])
def test_a_drawing_that_builds_up_ends_complete(
    built: Path, browser: Browser, name: str, last: str
) -> None:
    tab = browser.new_page(viewport={"width": 1280, "height": 800})
    _open_at(tab, built, name)
    tab.wait_for_function(
        "name => document.querySelector(`#${name} [data-once]`).classList.contains('seen')",
        arg=name,
    )
    runs = "e => e.getAnimations().map(a => a.playState)"
    assert tab.locator(last).evaluate(runs) == ["running"]
    tab.wait_for_function(
        """name => document.querySelector(`#${name} [data-once]`)
          .getAnimations({subtree: true}).length === 0""",
        arg=name,
    )
    hidden = tab.locator(f"#{name} figure[data-once] *").evaluate_all(
        """all => all.filter(e => getComputedStyle(e).opacity !== '1'
          || !['none', 'inset(0px)'].includes(getComputedStyle(e).clipPath))
          .map(e => e.outerHTML)"""
    )
    assert hidden == []
    tab.close()
