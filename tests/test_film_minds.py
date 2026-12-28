from ecmedia.film_minds import excerpt


def test_a_short_reading_stays_whole() -> None:
    assert excerpt("Stay and\nread it.") == "Stay and read it."


def test_a_long_reading_ends_at_its_first_stop() -> None:
    reading = "My time is approaching, and I don't want to live to regret it."
    assert excerpt(reading) == "My time is approaching..."


def test_a_long_reading_without_a_stop_ends_after_eight_words() -> None:
    assert excerpt("one two three four five six seven eight nine ten eleven") == (
        "one two three four five six seven eight..."
    )
