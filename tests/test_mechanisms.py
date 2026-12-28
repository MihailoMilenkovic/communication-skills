"""The mechanisms and each pattern's mechanisms are read from the repository's tables."""

from pathlib import Path

from ecmedia.mechanisms import MechanismId, mechanisms, pattern_refs

ROOT = Path(__file__).resolve().parents[1]


def test_six_mechanisms_in_order_with_their_names() -> None:
    names = [(m.id, m.name, m.plain) for m in mechanisms(ROOT)]
    assert names[3] == (MechanismId.M3, "Rate at the reader's knee", "Send only what they lack")
    assert [i for i, _, _ in names] == list(MechanismId)


def test_each_pattern_row_gives_its_mechanisms() -> None:
    refs = {r.number: r.mechanisms for r in pattern_refs(ROOT)}
    assert len(refs) == 25
    assert refs["04"] == (MechanismId.M3,)
    assert refs["09"] == (MechanismId.M3, MechanismId.M1)
