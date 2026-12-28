"""Chocolate chip cookies as one table, redrawn from *Cooking for Engineers*.

The ingredients are on the left. Each box is something that is done to all of the ingredients beside
it, and stretches to the box before it, so the table is a full rectangle. Whoever points at an
ingredient sees only the boxes that it goes through.
For example, the flour is mixed with the soda and the salt, and then beaten into the rest.
"""

import html
from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class Part(StrEnum):
    """Which half of the dough a box belongs to."""

    WET = "wet"
    DRY = "dry"
    BOTH = "both"
    NOTHING = "nothing"


class Box(BaseModel):
    """The rows and the columns that a box covers, both counted from 1 and with the last one."""

    model_config = ConfigDict(frozen=True)

    words: str
    rows: tuple[int, int]
    columns: tuple[int, int]
    part: Part


INGREDIENTS = (
    "220 g butter",
    "150 g sugar",
    "165 g brown sugar",
    "1 tsp vanilla",
    "2 eggs",
    "360 g flour",
    "1 tsp baking soda",
    "1 tsp salt",
    "340 g chocolate chips",
)
BOXES = (
    Box(words="soften", rows=(1, 1), columns=(1, 1), part=Part.WET),
    Box(words="", rows=(2, 4), columns=(1, 1), part=Part.NOTHING),
    Box(words="beat", rows=(1, 4), columns=(2, 2), part=Part.WET),
    Box(words="", rows=(5, 5), columns=(1, 2), part=Part.NOTHING),
    Box(words="beat in the eggs", rows=(1, 5), columns=(3, 3), part=Part.WET),
    Box(words="mix", rows=(6, 8), columns=(1, 3), part=Part.DRY),
    Box(words="slowly beat in the flour", rows=(1, 8), columns=(4, 4), part=Part.BOTH),
    Box(words="", rows=(9, 9), columns=(1, 4), part=Part.NOTHING),
    Box(words="stir", rows=(1, 9), columns=(5, 5), part=Part.BOTH),
    Box(words="form into balls", rows=(1, 9), columns=(6, 6), part=Part.BOTH),
    Box(words="bake at 190\N{NO-BREAK SPACE}°C, 10\N{NO-BREAK SPACE}min", rows=(1, 9),
        columns=(7, 7), part=Part.BOTH),
)  # fmt: skip


def recipe_html() -> str:
    things = "".join(
        f'<b class="thing" tabindex="0" data-row="{n}" style="grid-area: {n} / 1">'
        f"{html.escape(name)}</b>"
        for n, name in enumerate(INGREDIENTS, start=1)
    )
    boxes = ""
    for box in BOXES:
        (top, foot), (left, right) = box.rows, box.columns
        rows = " ".join(str(row) for row in range(top, foot + 1))
        tall = " tall" if foot - top > 2 else ""
        boxes += (
            f'<span class="step {box.part}{tall}" data-rows="{rows}" style="--at: {right}; '
            f'grid-area: {top} / {left + 1} / {foot + 1} / {right + 2}">'
            f"<i>{html.escape(box.words)}</i></span>"
        )
    return (
        '<figure class="recipe" data-once aria-label="A recipe for chocolate chip cookies as one '
        f'table">{things}{boxes}</figure>'
    )


def words() -> dict[str, str]:
    return {"recipe": recipe_html()}
