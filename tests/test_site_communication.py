"""The website on communication: the email, the pictures, and the live plan of the site."""

from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Page, expect

from ecmedia.cards import Card, cards
from ecmedia.site.build import build
from ecmedia.site.cards import SITE, described, examples, slug, split
from ecmedia.site.communication import COMMUNICATION
from ecmedia.site.email import Filler, Texts, cut_order, load_texts

ROOT = Path(__file__).resolve().parents[1]
DESK, PHONE = (1280, 800), (390, 844)
SIZES = (DESK, PHONE)


@pytest.fixture
def site(built: Path) -> Path:
    return built / COMMUNICATION.folder


@pytest.fixture(scope="module")
def deck() -> tuple[Card, ...]:
    return cards(ROOT)


@pytest.fixture
def tab(site: Path, browser: Browser) -> Iterator[Page]:
    """The page at desktop size, which must run without a script error."""
    found = browser.new_page(viewport={"width": DESK[0], "height": DESK[1]})
    errors: list[str] = []
    found.on("pageerror", lambda error: errors.append(str(error)))
    found.goto((site / "index.html").as_uri())
    yield found
    found.close()
    assert errors == []


def test_a_build_without_the_cards_names_the_tasks(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="`task book`, `task cards`, `task poster`"):
        build(COMMUNICATION, ROOT, tmp_path / "out", tmp_path)


# What to take away.


def test_the_book_opens_as_a_pdf(tab: Page, built: Path) -> None:
    link = tab.locator("#made figure").get_by_role("link", name="Read the book (PDF)")
    expect(link).to_have_attribute("href", "print/do-you-copy.pdf")
    assert (built / "site-communication/print/do-you-copy.pdf").is_file()


# The email.


SET = "(e, at) => { e.value = at; e.dispatchEvent(new Event('input')); }"
# What each row of the email shows at the moment: its text, and how much of its height is left.
ROWS = (
    "() => [...document.querySelectorAll('#email [data-turn]')].map(p => ({turn: +p.dataset.turn,"
    " text: p.innerText.replace(/\\s+/g, ' ').trim(), height: p.offsetHeight,"
    " size: parseFloat(getComputedStyle(p).fontSize),"
    " right: Math.max(0, ...[...p.querySelectorAll('mark')].map("
    "m => m.getBoundingClientRect().right))}))"
)


def _settle(tab: Page, at: float) -> None:
    """Put the handle at `at`, and wait until the text has followed it."""
    tab.locator("[data-cutter]").evaluate(SET, at)
    tab.wait_for_function(
        "() => new Promise(done => { const s = document.querySelector('#email [data-sheet]');"
        " const was = s.innerHTML; setTimeout(() => done(was === s.innerHTML), 80); })"
    )


def test_the_email_loses_no_answer_until_only_the_yellow_is_left(tab: Page) -> None:
    order = cut_order(load_texts(ROOT))
    handle, lost = tab.locator("[data-cutter]"), tab.locator(".team li.lost")
    filler = sum(isinstance(s, Filler) for s in order)
    for cuts in range(1, len(order)):
        handle.press("ArrowRight")
        left = sum(len(s.text.split()) for s in order[cuts:])
        expect(tab.locator("#email [data-status] b")).to_have_text(f"{left} words")
        expect(lost).to_have_count(max(0, cuts - filler))
    assert lost.locator(".reply").all_inner_texts() == [
        "So what do you need from me?",
        "Wait, why did it move?",
        "Is there more on this?",
    ]
    for _ in order[1:]:
        handle.press("ArrowLeft")
    expect(tab.locator("#email [data-status] b")).to_have_text("142 words")


@pytest.mark.parametrize("size", SIZES)
def test_no_place_of_the_handle_shows_a_part_of_a_sentence(
    tab: Page, size: tuple[int, int]
) -> None:
    tab.set_viewport_size({"width": size[0], "height": size[1]})
    whole = {i: s.text for i, s in enumerate(cut_order(load_texts(ROOT)))}
    most = float(tab.locator("[data-cutter]").get_attribute("max") or 0)
    sheet = tab.locator("#email [data-sheet]").bounding_box()
    assert sheet is not None
    sizes = []
    for step in range(25):
        _settle(tab, most * step / 24)
        rows = tab.evaluate(ROWS)
        assert all(r["text"] in ("", whole[r["turn"]]) for r in rows)
        assert sum(r["height"] for r in rows) <= sheet["height"] + len(rows)
        assert all(r["right"] <= sheet["x"] + sheet["width"] + 1 for r in rows)
        sizes.append(next(r["size"] for r in rows if r["turn"] == len(whole) - 1))
    # The type grows as the text goes, and never jumps back.
    assert all(b >= a - 0.1 for a, b in pairwise(sizes))
    assert sizes[-1] > 1.6 * sizes[0]


def test_half_way_a_sentence_is_a_faded_row_that_closes(tab: Page) -> None:
    first = tab.locator("#email [data-turn='0']")
    full = first.evaluate("p => p.offsetHeight")
    _settle(tab, 0.4)
    assert 0 < first.evaluate("p => p.offsetHeight") < full
    assert 0 < float(first.evaluate("p => getComputedStyle(p.firstElementChild).opacity")) < 0.5


def test_without_motion_a_sentence_is_there_or_gone(site: Path, browser: Browser) -> None:
    tab = browser.new_page(reduced_motion="reduce")
    tab.goto((site / "index.html").as_uri())
    first = tab.locator("#email [data-turn='0']")
    full = first.evaluate("p => p.offsetHeight")
    for at, height in ((0.4, full), (0.6, 0)):
        tab.locator("[data-cutter]").evaluate(SET, at)
        assert first.evaluate("p => p.offsetHeight") == height
    tab.close()


@pytest.mark.parametrize("size", SIZES)
def test_the_first_screen_shows_the_whole_email(tab: Page, size: tuple[int, int]) -> None:
    tab.set_viewport_size({"width": size[0], "height": size[1]})
    for part in ("h1", ".opener header", ".message", "[data-cutter]", ".opener [data-status]"):
        expect(tab.locator(part)).to_be_in_viewport(ratio=1)


def test_the_needed_sentences_must_be_in_order() -> None:
    data = load_texts(ROOT).model_dump()
    data["sentences"][4]["last"] = 2
    with pytest.raises(ValueError, match="must count 1, 2, 3"):
        Texts.model_validate(data)


def test_a_sentence_must_go_before_the_one_that_it_needs() -> None:
    data = load_texts(ROOT).model_dump()
    data["sentences"][5]["needs"] = 3
    with pytest.raises(ValueError, match="must go before"):
        Texts.model_validate(data)


def test_the_link_must_be_in_the_sentence() -> None:
    data = load_texts(ROOT).model_dump()
    data["sentences"][5]["link"] = "the wiki"
    with pytest.raises(ValueError, match="no line has the link"):
        Texts.model_validate(data)


# The email and its questions.


def test_the_email_asks_and_answers_in_one_order(tab: Page) -> None:
    asks = tab.locator(".team .ask").all_inner_texts()
    assert asks == [
        "What's going on?",
        "What do I have to do?",
        "Why?",
        "Where can I read more?",
    ]
    needed = tab.locator("#email .needed").evaluate_all("all => all.map(p => p.dataset.ask)")
    assert needed == ["1", "2", "3", "4"]


def test_the_keys_cut_the_email_one_sentence_at_a_time(tab: Page) -> None:
    order = cut_order(load_texts(ROOT))
    slider, says = tab.locator("[data-cutter]"), tab.locator("#email [data-status] b")
    for cuts in range(1, len(order)):
        slider.press("ArrowRight")
        left = sum(len(s.text.split()) for s in order[cuts:])
        expect(says).to_have_text(f"{left} words")


def test_only_the_email_at_the_top_is_dragged(tab: Page) -> None:
    expect(tab.locator("input[type=range]")).to_have_count(1)


# The examples and the deck.


def test_the_row_of_pictures_holds_the_whole_deck(tab: Page, deck: tuple[Card, ...]) -> None:
    ids = tab.locator("[data-example]").evaluate_all("nodes => nodes.map(n => n.id)")
    assert len(ids) == len(set(ids))
    assert set(ids) == {slug(c.face.problem) for c in deck}


def test_each_button_fixes_only_its_own_example(tab: Page) -> None:
    fixed = tab.locator("[data-example] .scene.fixed:visible")
    # By their addresses, because the row turns.
    for card in tab.locator("[data-example]").evaluate_all("all => all.map(e => e.id)"):
        example = tab.locator(f"#{card}")
        button = example.locator("[data-fix]")
        button.press("Enter")
        expect(fixed).to_have_count(1)
        expect(example.locator(".scene:visible")).to_have_class("scene fixed")
        expect(example.locator(".do")).to_be_visible()
        button.press("Enter")
        expect(fixed).to_have_count(0)


def test_a_fix_moves_nothing_below_it(tab: Page) -> None:
    height = "document.querySelector('.strip').offsetHeight"
    before = tab.evaluate(height)
    for button in tab.locator(".strip [data-fix]").all():
        button.press("Enter")
    assert tab.evaluate(height) == before


def test_a_card_on_the_page_says_what_the_printed_card_says(
    tab: Page, deck: tuple[Card, ...]
) -> None:
    case = next(c for c in deck if c.face.problem == "It keeps getting longer")
    card = tab.locator("#it-keeps-getting-longer")
    card.locator("[data-fix]").press("Enter")
    expect(card.locator("h3")).to_have_text(case.face.problem)
    expect(card.locator(".do")).to_have_text(case.action)


def test_a_card_can_say_it_in_plainer_words_on_the_page(tab: Page) -> None:
    card = tab.locator("#it-only-makes-sense-if-i-explain-it")
    card.locator("[data-fix]").press("Enter")
    expect(card.locator(".do")).to_have_text("Write down everything that you'd say out loud.")


def test_the_reader_of_the_email_is_only_happy_at_the_right_length(tab: Page) -> None:
    faces = tab.locator(".face g[class]:visible")
    for cuts, mood in ((0, "flat"), (8, "smile"), (1, "frown")):
        for _ in range(cuts):
            tab.locator("[data-cutter]").press("ArrowRight")
        expect(faces).to_have_count(1)
        expect(faces).to_have_class(mood)


def test_the_way_back_covers_no_picture(tab: Page) -> None:
    # Both places at one moment, because the page may still scroll.
    under = """e => e.querySelector("[data-fix]").getBoundingClientRect().top
      - [...e.querySelectorAll(".scene")].find(s => s.offsetHeight)
        .getBoundingClientRect().bottom"""
    for width, height in SIZES:
        tab.set_viewport_size({"width": width, "height": height})
        for example in tab.locator(".strip [data-example]").all():
            button = example.locator("[data-fix]")
            button.press("Enter")
            assert example.evaluate(under) >= 0
            button.press("Enter")


def test_the_two_grids_of_songs_start_at_one_height(tab: Page) -> None:
    for width, height in SIZES:
        tab.set_viewport_size({"width": width, "height": height})
        tops = tab.locator("#readers .count").evaluate_all(
            "all => all.map(n => Math.round(n.getBoundingClientRect().top))"
        )
        assert len(set(tops)) == 1


def test_the_address_of_a_card_brings_it_into_the_row(site: Path, browser: Browser) -> None:
    tab = browser.new_page()
    tab.goto((site / "index.html").as_uri() + "#it-keeps-getting-longer")
    expect(tab.locator("#it-keeps-getting-longer")).to_be_in_viewport()
    tab.close()


def test_a_button_names_its_example_to_a_screen_reader(tab: Page) -> None:
    expect(tab.get_by_role("button", name="Fix it Which knob is it?")).to_have_count(1)


def test_the_examples_must_cover_every_kind_of_problem(
    tmp_path: Path, deck: tuple[Card, ...]
) -> None:
    path = tmp_path / SITE / "examples.yaml"
    path.parent.mkdir(parents=True)
    path.write_text('- {question: "Which?", do: "Show it.", card: "04"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="M0 to M5"):
        examples(tmp_path, deck, described(ROOT, deck))


def test_each_half_of_a_picture_keeps_its_own_drawing(deck: tuple[Card, ...]) -> None:
    sign = split(next(c.glyph for c in deck if c.pattern == "14"))
    assert "Please keep tidy" in sign.before and "BRIDGE" in sign.after
    assert "BRIDGE" not in sign.before and "Please keep tidy" not in sign.after


def test_a_glyph_of_another_shape_is_refused() -> None:
    with pytest.raises(ValueError, match="two halves"):
        split('<svg xmlns="http://www.w3.org/2000/svg"><g/></svg>')


def test_every_card_has_words_for_its_picture(deck: tuple[Card, ...]) -> None:
    assert set(described(ROOT, deck)) == {c.pattern for c in deck}
    with pytest.raises(ValueError, match="check 14"):
        described(ROOT, tuple(c for c in deck if c.pattern != "14"))


@pytest.mark.parametrize("width", [320, 390, 1280])
def test_the_texts_of_the_examples_stay_in_their_frames(tab: Page, width: int) -> None:
    tab.set_viewport_size({"width": width, "height": 800})
    out = tab.locator("#ai .scene").evaluate_all(
        """scenes => scenes.flatMap(scene => {
          const frame = scene.getBoundingClientRect();
          return [...scene.querySelectorAll("*")].filter(e => {
            const box = e.getBoundingClientRect();
            return box.right > frame.right || box.left < frame.left;
          }).map(e => e.outerHTML.slice(0, 80));
        })"""
    )
    assert out == []


# The other readers, and the page without scripts.


def test_three_of_a_hundred_and_twenty_songs_were_named(tab: Page) -> None:
    expected, named = tab.locator("#readers .count").all()
    assert [c.locator("i").count() for c in (expected, named)] == [120, 120]
    assert [c.locator(".yes").count() for c in (expected, named)] == [60, 3]


def test_the_ai_gets_the_note_short_and_long(tab: Page) -> None:
    note = load_texts(ROOT).note
    short, long = tab.locator("#ai article").all()
    assert short.locator("p").all_inner_texts() == [note.lines[0], note.reply_to_first]
    assert long.locator("p").all_inner_texts() == [*note.lines, note.reply_to_all]


def test_without_scripts_both_halves_show(site: Path, browser: Browser) -> None:
    context = browser.new_context(java_script_enabled=False)
    tab = context.new_page()
    tab.goto((site / "index.html").as_uri())
    expect(tab.locator("#it-keeps-getting-longer .scene:visible")).to_have_count(2)
    expect(tab.locator("#it-keeps-getting-longer .do")).to_be_visible()
    context.close()


def test_the_published_site_sends_visitors_on_to_the_other_one(built: Path) -> None:
    moves = (built / "site-communication/_redirects").read_text(encoding="utf-8")
    assert moves == "/site-elegance/* https://clean-data-visualization.pages.dev/:splat 302\n"


# Where the heading stands in the window, and where its first copy stands in the small screen,
# both as parts of the window's width.
HEADINGS = """() => {
  const place = document.querySelector("[data-mirror]").getBoundingClientRect();
  const real = document.querySelector("#made h2").getBoundingClientRect();
  const copy = [...document.querySelectorAll(".glass .copied h2")]
    .find(h => h.textContent === "Made with this skill").getBoundingClientRect();
  return [real.left / innerWidth, real.top / innerWidth,
    (copy.left - place.left) / place.width, (copy.top - place.top) / place.width];
}"""


@pytest.mark.parametrize("size", [(1440, 860), (390, 844)])
def test_the_design_shows_the_screen_that_the_visitor_sees(
    tab: Page, size: tuple[int, int]
) -> None:
    tab.set_viewport_size({"width": size[0], "height": size[1]})
    tab.locator("#made h2").first.scroll_into_view_if_needed()
    levels = 3 if size[0] > 1000 else 1
    tab.wait_for_function("n => document.querySelectorAll('.glass').length >= n", arg=levels)
    for by in (0, 120, -200):
        tab.evaluate("by => scrollBy(0, by)", by)
        tab.evaluate(
            "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"
        )
        x, y, small_x, small_y = tab.evaluate(HEADINGS)
        assert (small_x, small_y) == pytest.approx((x, y), abs=0.004)
    ids = tab.evaluate("[...document.querySelectorAll('[id]')].map(e => e.id)")
    assert len(ids) == len(set(ids))


def test_a_row_above_the_design_keeps_its_height_in_the_small_screen(tab: Page) -> None:
    tab.set_viewport_size({"width": 1440, "height": 860})
    tab.locator("#made h2").first.scroll_into_view_if_needed()
    tab.wait_for_function("document.querySelectorAll('.glass').length === 3")
    real, copy = tab.evaluate(
        """() => [document.querySelector("#ai"),
          [...document.querySelectorAll(".glass .copied")].find(c => c.querySelector(".twice"))]
          .map(e => e.offsetHeight)"""
    )
    assert copy == pytest.approx(real, abs=2)


def test_the_screen_in_the_design_is_copied_only_once(tab: Page) -> None:
    """The page has no example above the design, which must not start the copying again."""
    tab.set_viewport_size({"width": 1440, "height": 860})
    tab.locator("#made h2").first.scroll_into_view_if_needed()
    tab.wait_for_function("document.querySelectorAll('.glass').length === 3")
    tab.evaluate("document.querySelector('.glass').dataset.first = 'yes'")
    tab.evaluate("scrollTo(0, 0)")
    tab.wait_for_timeout(200)
    tab.locator("#made h2").first.scroll_into_view_if_needed()
    tab.wait_for_timeout(600)
    assert tab.locator(".glass").first.get_attribute("data-first") == "yes"
