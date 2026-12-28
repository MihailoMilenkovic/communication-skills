"""The link spectrum counts how much a few principles carry."""

from kbcheck.spectrum import spectrum


def test_two_rules_on_one_principle_and_one_on_another() -> None:
    # Rows [1, 0], [1, 0], [0, 1]: squared singular values 2 and 1.
    result = spectrum([frozenset({"a"}), frozenset({"a"}), frozenset({"b"})], ["a", "b", "c"])
    assert result.cumulative == (0.667, 1.0, 1.0)
    assert result.effective_rank == 1.89
    assert result.unused == ("c",)
    assert result.links_per_row == 1.0
