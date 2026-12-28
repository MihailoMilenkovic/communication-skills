"""Each test writes a small repository and runs the check on it."""

from pathlib import Path

import pytest

from kbcheck.check import check, ref_kinds
from kbcheck.models import MODELS, TheoryRef

THEORY = """---
kind: theory
title: Structure-preserving maps
links: [https://example.org/paper]
predictions: [A diagram that implies a false relation misleads.]
---

See [the principle](../principles/nothing-hidden.md).
"""

PRINCIPLE = """---
kind: principle
title: Nothing the reader needs is hidden
derives_from: [theory/maps]
---
"""


def write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def messages(root: Path) -> list[str]:
    return [str(p) for p in check(root)]


def test_valid_repository_has_no_problems(tmp_path: Path) -> None:
    write(tmp_path, {"theory/maps.md": THEORY, "principles/nothing-hidden.md": PRINCIPLE})
    assert messages(tmp_path) == []


def test_broken_link_names_the_file(tmp_path: Path) -> None:
    write(tmp_path, {"README.md": "See [the map](theory/missing.md).\n"})
    assert messages(tmp_path) == ["README.md: link target does not exist: theory/missing.md"]


def test_link_inside_code_is_not_checked(tmp_path: Path) -> None:
    write(tmp_path, {"README.md": "Write `[text](missing.md)` for a link.\n"})
    assert messages(tmp_path) == []


def test_tactic_without_evidence_level_fails(tmp_path: Path) -> None:
    tactic = """---
kind: tactic
title: Lines never cross
links: [https://example.org/deck]
patterns: [patterns/structure]
---
"""
    write(tmp_path, {"tactics/lines.md": tactic})
    assert "tactics/lines.md: evidence: Field required" in messages(tmp_path)


def test_reference_to_a_missing_entry_fails(tmp_path: Path) -> None:
    write(tmp_path, {"principles/nothing-hidden.md": PRINCIPLE})
    assert messages(tmp_path) == [
        "principles/nothing-hidden.md: derives_from: no entry `theory/maps`"
    ]


def test_reference_to_the_wrong_kind_fails(tmp_path: Path) -> None:
    wrong = PRINCIPLE.replace("theory/maps", "principles/other")
    other = PRINCIPLE.replace("title: Nothing the reader needs is hidden", "title: Other")
    write(
        tmp_path,
        {
            "theory/maps.md": THEORY,
            "principles/nothing-hidden.md": wrong,
            "principles/other.md": other,
        },
    )
    expected = "derives_from: `principles/other` is a principle, not a theory"
    assert f"principles/nothing-hidden.md: {expected}" in messages(tmp_path)


def test_wrong_kind_for_the_folder_fails(tmp_path: Path) -> None:
    write(tmp_path, {"tactics/maps.md": THEORY})
    assert "tactics/maps.md: `kind` must be `tactic` in this folder" in messages(tmp_path)


def test_entry_without_frontmatter_fails(tmp_path: Path) -> None:
    write(tmp_path, {"theory/maps.md": "# Maps\n"})
    assert messages(tmp_path) == [
        "theory/maps.md: no frontmatter: start the file with a `---` block"
    ]


def test_reader_card_with_an_empty_field_fails(tmp_path: Path) -> None:
    card = """---
kind: reader-card
title: Reviewer
who: A reviewer of a pull request
knows: The codebase
decides: ""
time: Ten minutes
medium: The GitHub diff view
price: "Medium: minutes of a busy person"
at_gap: asks
---
"""
    write(tmp_path, {"audiences/reviewer.md": card})
    assert messages(tmp_path) == [
        "audiences/reviewer.md: decides: String should have at least 1 character"
    ]


def test_folder_index_is_not_an_entry(tmp_path: Path) -> None:
    write(tmp_path, {"theory/README.md": "# Theory\n\nThe index of the theory.\n"})
    assert messages(tmp_path) == []


def test_invalid_yaml_names_the_file(tmp_path: Path) -> None:
    write(tmp_path, {"theory/maps.md": "---\ntitle: [\n---\n"})
    (problem,) = messages(tmp_path)
    assert problem.startswith("theory/maps.md: the frontmatter is not valid YAML")


def test_file_that_is_not_utf8_names_the_file(tmp_path: Path) -> None:
    (tmp_path / "notes.md").write_bytes(b"caf\xe9\n")
    assert messages(tmp_path) == ["notes.md: the file is not UTF-8"]


def test_link_forms_that_a_regex_misses_are_checked(tmp_path: Path) -> None:
    text = (
        '[titled](missing-a.md "a title")\n\n'
        "[angled](<missing b.md>)\n\n"
        "[ref][r]\n\n[r]: missing-c.md\n\n"
        "![image](missing-d.png)\n"
    )
    write(tmp_path, {"README.md": text})
    assert messages(tmp_path) == [
        "README.md: link target does not exist: missing b.md",
        "README.md: link target does not exist: missing-a.md",
        "README.md: link target does not exist: missing-c.md",
        "README.md: link target does not exist: missing-d.png",
    ]


def test_link_in_html_comment_is_not_checked(tmp_path: Path) -> None:
    write(tmp_path, {"README.md": "<!-- [old](missing.md) -->\n"})
    assert messages(tmp_path) == []


def test_link_outside_the_repository_fails(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    write(root, {"README.md": "[up](../outside.md)\n"})
    (tmp_path / "outside.md").write_text("x\n", encoding="utf-8")
    assert messages(root) == ["README.md: link leaves the repository: ../outside.md"]


def test_percent_encoded_link_and_fragment_resolve(tmp_path: Path) -> None:
    write(tmp_path, {"a b.md": "x\n", "README.md": "[a](a%20b.md#part) [web](https://x.org)\n"})
    assert messages(tmp_path) == []


def test_reference_to_a_broken_entry_is_reported_once(tmp_path: Path) -> None:
    broken = THEORY.replace(
        "predictions: [A diagram that implies a false relation misleads.]\n", ""
    )
    write(tmp_path, {"theory/maps.md": broken, "principles/nothing-hidden.md": PRINCIPLE})
    assert messages(tmp_path) == ["theory/maps.md: predictions: Field required"]


def test_every_model_reference_field_has_a_readable_shape() -> None:
    for model in MODELS.values():
        for field in model.model_fields.values():
            ref_kinds(field.annotation)  # raises TypeError on an unreadable shape


def test_reference_in_an_unreadable_shape_is_refused() -> None:
    with pytest.raises(TypeError, match="must be `list"):
        ref_kinds(TheoryRef | None)


INTENT = """---
kind: intent-card
title: Intent of a test plan
purpose: Show that the check reads an intent card
end_state: The test passes
constraints: [Change nothing outside the test]
priorities: [Correctness, Speed]
non_goals: [Speed tests]
taste:
  - taste: good
    example: A short, exact test
asks: [Any change to the schema]
---
"""


def test_valid_intent_card_has_no_problems(tmp_path: Path) -> None:
    write(tmp_path, {"intent/test.md": INTENT})
    assert messages(tmp_path) == []


def test_intent_card_without_asks_fails(tmp_path: Path) -> None:
    write(tmp_path, {"intent/test.md": INTENT.replace("asks: [Any change to the schema]\n", "")})
    assert messages(tmp_path) == ["intent/test.md: asks: Field required"]


def test_intent_card_with_one_priority_fails(tmp_path: Path) -> None:
    write(tmp_path, {"intent/test.md": INTENT.replace("[Correctness, Speed]", "[Correctness]")})
    assert messages(tmp_path) == [
        "intent/test.md: priorities: List should have at least 2 items after validation, not 1"
    ]


BACKTEST_TACTIC = """---
kind: tactic
title: Ask transfer questions
evidence: B
links: [https://example.org/note]
patterns: [patterns/measure]
---
"""


def test_backtest_tactic_without_its_experiment_fails(tmp_path: Path) -> None:
    write(tmp_path, {"tactics/transfer.md": BACKTEST_TACTIC})
    assert "tactics/transfer.md: Value error, evidence `B` needs the backtest in `experiments`" in (
        messages(tmp_path)
    )


def test_data_folder_holds_no_entries(tmp_path: Path) -> None:
    write(tmp_path, {"experiments/data/01-pilot/answers.md": "# Answers\n\n1. A\n"})
    assert messages(tmp_path) == []
