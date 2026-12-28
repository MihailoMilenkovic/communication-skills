"""The words of the video are timed in one table, and its numbers and data add up."""

from collections.abc import Mapping
from itertools import pairwise
from pathlib import Path

import pytest

from ecmedia.film_elements import (
    CALCIUM_SAID,
    FURNACE,
    MELTS,
    ZERO_CELSIUS,
    bits_at,
    level_for,
    load_facts,
)
from ecmedia.film_lunch import (
    DISHES,
    EITHER_DAY,
    FRIDAY,
    FRIDAY_NAMES,
    MONDAY,
    MONDAY_NAMES,
    WEEK,
    Dish,
    average,
    can_be_cut,
    divergence,
    entropy,
    lengths_of,
    read,
    surprises,
    write,
)
from ecmedia.film_minds import load_minds, load_news
from ecmedia.film_rule import ALPHA, MEANINGS, MINE, bits_needed, heard, shows_the_rule
from ecmedia.film_script import WORDS_PER_SECOND, Script, Timetable, load_script, srt

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "media/video/communication"
SCRIPT = FOLDER / "script.yaml"


def _script(*sentences: Mapping[str, object]) -> Script:
    return Script.model_validate(
        {"title": "t", "sections": [{"name": "s", "paragraphs": [list(sentences)]}]}
    )


def test_the_bills_that_the_film_shows() -> None:
    assert entropy(MONDAY) == entropy(FRIDAY) == 1.75
    assert round(entropy(EITHER_DAY), 2) == 1.95
    assert average(MONDAY, lengths_of(FRIDAY_NAMES)) == 2.625
    assert divergence(MONDAY, FRIDAY) == 0.875
    assert divergence(MONDAY, MONDAY) == 0


def test_a_name_is_as_long_as_its_dish_is_surprising() -> None:
    for menu, names in ((MONDAY, MONDAY_NAMES), (FRIDAY, FRIDAY_NAMES)):
        assert surprises(menu) == lengths_of(names)
        assert can_be_cut(lengths_of(names))
    assert not can_be_cut((1, 1, 2))


def test_a_week_without_commas_is_cut_apart_again() -> None:
    assert write(WEEK, MONDAY_NAMES) == "01001100"
    assert read("01001100", MONDAY_NAMES) == list(WEEK)
    assert read(write([Dish.PIZZA], FRIDAY_NAMES), FRIDAY_NAMES) == [Dish.PIZZA]
    with pytest.raises(ValueError, match="left over"):
        read("11", MONDAY_NAMES)
    assert len(DISHES) == 4


def test_a_sentence_lasts_as_long_as_its_words_or_as_the_voice() -> None:
    words = {"id": "a", "say": "Pizza is zero."}
    table = Timetable(_script(words, {"id": "b", "say": "Next.", "seconds": 4}))
    assert table.end("a") - table.at("a") == pytest.approx(3 / WORDS_PER_SECOND)
    assert table.at("a", "zero") - table.at("a") == pytest.approx(2 / WORDS_PER_SECOND)
    assert table.end("b") - table.at("b") == pytest.approx(4)
    voiced = Timetable(_script({**words, "seconds": 3}))
    assert voiced.at("a", "zero") - voiced.at("a") == pytest.approx(2)


def test_a_cue_on_a_missing_word_is_an_error() -> None:
    table = Timetable(_script({"id": "a", "say": "Pizza is zero."}))
    with pytest.raises(ValueError, match="'soup'"):
        table.at("a", "soup")
    with pytest.raises(ValueError, match="two sentences"):
        Timetable(_script({"id": "a", "say": "One."}, {"id": "a", "say": "Two."}))


def test_the_captions_say_every_word_in_order() -> None:
    script = load_script(SCRIPT)
    captions = Timetable(script).captions()
    spoken = [
        sentence.say for section in script.sections for p in section.paragraphs for sentence in p
    ]
    assert " ".join(c.words for c in captions).split() == " ".join(spoken).split()
    assert all(a.end <= b.start + 1e-9 for a, b in pairwise(captions))
    assert srt(captions).startswith("1\n00:00:01,000 --> ")


def test_the_rule_is_right_where_stopping_early_is_wrong() -> None:
    assert shows_the_rule(MEANINGS)
    assert all(1 / ALPHA < m.listener / m.sender < ALPHA for m in MEANINGS)
    for i in range(len(MEANINGS)):
        assert heard(MEANINGS, i, bits_needed(MEANINGS, i, ALPHA**2)) == i
    assert MEANINGS[heard(MEANINGS, MINE, 2)].words == "Buy some milk"


def test_the_model_data_gives_the_numbers_that_the_voice_says() -> None:
    minds = load_minds(FOLDER / "minds.json")
    assert [sum(minds.arrives(alpha)) for alpha in (1, 2, 4, 8)] == [2, 6, 10, 13]
    assert [round(minds.mean_bits(alpha)) for alpha in (1, 2, 4, 8)] == [78, 100, 138, 162]
    assert round(max(f.largest for f in minds.factors), 1) == 3.2
    assert (len(minds.new_york_again), len(minds.volvo)) == (28, 59)
    assert "".join(s.token for s in minds.sender).strip() == minds.messages[12].sent
    assert "".join(s.token for s in minds.listener).strip() == minds.messages[12].read
    for step in (*minds.sender, *minds.listener, *minds.coin_path):
        assert step.low <= step.needle < step.high


def test_the_news_data_gives_the_shares_that_the_voice_says() -> None:
    news = load_news(FOLDER / "news.json")
    assert (len(news.whole), sum(news.whole)) == (126, 103)


def test_the_sheet_of_elements_gives_the_numbers_that_the_voice_says() -> None:
    facts = load_facts(ROOT)
    assert facts.sheet.shape == (85, 7)
    assert [round(100 * float(facts.shares[:k].sum())) for k in (1, 2, 3)] == [60, 82, 91]
    assert [round(float(s), 1) for s in facts.sizes] == [18.8, 11.5, 7.5, 5.2, 4.0, 2.6, 1.5]
    assert facts.nearest_to(CALCIUM_SAID[0], -CALCIUM_SAID[1]) == "Ir"
    furnace = [facts.answers(a, FURNACE) for a in (facts.arrows[0], facts.furnace_arrow)]
    assert [round(100 * share) for share in furnace] == [78, 92]
    scores = (facts.share_from_table, facts.share_from_list)
    assert [round(100 * score) for score in scores] == [70, 54]
    assert round(facts.guess("Ga", MELTS) - ZERO_CELSIUS, -1) == 490


def test_a_listener_who_knows_the_neighbors_needs_fewer_bits_for_the_same_error() -> None:
    facts = load_facts(ROOT)
    bills = []
    for spreads in (facts.spreads, facts.spreads_from_neighbors):
        level = level_for(spreads, 0.18 * 7)
        bills.append((round(level, 2), round(bits_at(spreads, level), 2)))
    assert bills == [(0.24, 4.33), (0.37, 0.95)]


def test_the_small_model_and_the_last_run_give_what_the_voice_says() -> None:
    minds = load_minds(FOLDER / "minds.json")
    chances = {word.strip(): round(100 * chance) for word, chance in minds.meeting}
    assert [chances[day] for day in ("Tuesday", "Monday", "Friday")] == [12, 10, 10]
    assert (minds.messages[12].bits, minds.messages[12].bits_no_story) == (56, 59)
    assert "".join(step.token for step in minds.chess).strip() == minds.messages[12].sent


def test_a_quicker_voice_quickens_the_drawings() -> None:
    words = "one two three four five six seven eight nine ten eleven twelve thirteen"
    assert Timetable(_script({"id": "a", "say": words})).pace == 1.0
    assert Timetable(_script({"id": "a", "say": words, "seconds": 2.5})).pace == pytest.approx(0.5)
    assert Timetable(_script({"id": "a", "say": words, "seconds": 9.0})).pace == 1.0
