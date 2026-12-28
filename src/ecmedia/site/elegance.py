"""The website on elegant design: great designs, one after another, each shown large.

A visitor walks through six rooms. Every picture is the original, where its age puts it in the
public domain, or is drawn here: Minard's march (`march`), a small
network as Beck would draw it (`tube`) and the periodic table of 1869 (`table`). Behind one
button is the maths of the same elements: what a computer makes of them (`elements`), and a test of
the table (`gallium`).
"""

from pathlib import Path

from ecmedia.site import bricks, elements, gallium, london, march, recipe, table, tube
from ecmedia.site.build import Site
from ecmedia.site.robot import Held
from ecmedia.site.skill_drawings import PAIRS
from ecmedia.site.skill_media import MEDIA
from ecmedia.site.skill_page import Skill
from ecmedia.site.takeaways import PICTURES

LONDON_STREETS, LONDON_LINES = f"{PICTURES}/london-streets.svg", f"{PICTURES}/london-lines.svg"


# What a visitor can take along, for the references.
ELEMENTS_CSV, LINE_CSV, MEN_CSV = (
    f"data/{name}.csv" for name in ("elements", "central-line", "minard-men")
)


def _values(root: Path) -> dict[str, str]:
    return {
        "london_streets": LONDON_STREETS,
        "london_lines": LONDON_LINES,
        **bricks.words(),
        **recipe.words(),
        **tube.words(root),
        **march.words(root),
        **table.words(root),
        **elements.words(root),
        **gallium.words(root),
    }


def _files(root: Path) -> dict[str, str]:
    return {
        ELEMENTS_CSV: elements.elements_csv(root),
        LINE_CSV: tube.line_csv(root),
        MEN_CSV: march.men_csv(),
        LONDON_STREETS: london.streets_svg(root),
        LONDON_LINES: london.lines_svg(),
    }


ELEGANCE = Site(
    name="elegance",
    title="Why are some visualizations so good?",
    about=(
        "Six famous ones, what each one leaves out, and how to make charts, slides, dashboards, "
        "videos and more like that."
    ),
    menu={
        "examples": "Examples",
        "ai": "For your AI",
        "sources": "References",
        "take": "Get the skill",
    },
    scripts=("table.js", "tube.js", "film.js"),
    values=_values,
    files=_files,
    skill=Skill(
        held=Held.CHART,
        lead="Teach your AI to show only what matters.",
        back="Clean data visualization",
        examples=PAIRS,
        media=MEDIA,
    ),
)
