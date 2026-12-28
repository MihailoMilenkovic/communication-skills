"""The things to take away from a website, such as the cards, a poster, or a skill for an AI.

`takeaways.yaml` in the site's folder lists them, so a new one, such as a video, is one entry there.
A file to print comes from another task. `resolve` stops the build for a file that must be there
("run `task cards`"), and leaves out one that this checkout cannot build yet.
"""

import html
from enum import StrEnum
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, TypeAdapter

from ecmedia.site.robot import Held, robot_svg

TAKEAWAYS = "takeaways.yaml"
# The folder of the site that holds the files to print.
PRINTS = "print"
PICTURES = "pictures"


class IfMissing(StrEnum):
    """What the build does when a file to print is not there."""

    STOP = "stop"
    SKIP = "skip"


class Kind(StrEnum):
    """What a takeaway is, as its label says it to a visitor who only looks at the pictures."""

    CARDS = "Cards"
    POSTER = "Poster"
    BOOK = "Book"
    SKILL = "Skill for your AI"


class Print(BaseModel):
    """A file that `task TASK` leaves at `file`, under build/."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    label: str
    file: Path
    task: str
    if_missing: IfMissing

    # The name of the download, for a file that has another name in the repository.
    save_as: str = ""

    @property
    def href(self) -> str:
        return f"{PRINTS}/{self.save_as or self.file.name}"


class Link(BaseModel):
    """An address on the web, or a file that the site itself holds."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    label: str
    href: str


class Robot(BaseModel):
    """The robot, for a skill that an AI agent loads."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    robot: Held


class Image(BaseModel):
    """A picture file in the site's folder."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    image: Path
    alt: str


class Takeaway(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: Kind
    title: str
    text: str
    picture: Robot | Image
    links: tuple[Print | Link, ...]

    @property
    def prints(self) -> tuple[Print, ...]:
        return tuple(link for link in self.links if isinstance(link, Print))


def load_takeaways(assets: Path) -> tuple[Takeaway, ...]:
    return TypeAdapter(tuple[Takeaway, ...]).validate_python(
        yaml.safe_load((assets / TAKEAWAYS).read_text(encoding="utf-8"))
    )


def resolve(
    takeaways: tuple[Takeaway, ...], printed: Path
) -> tuple[tuple[Takeaway, ...], tuple[Print, ...]]:
    """Return the entries to show, and the files that were left out.

    An entry that loses its last link goes; one that never had any stays.
    """
    absent = [p for t in takeaways for p in t.prints if not (printed / p.file).is_file()]
    if needed := [p for p in absent if p.if_missing is IfMissing.STOP]:
        tasks = ", ".join(sorted({f"`task {p.task}`" for p in needed}))
        raise FileNotFoundError(f"run {tasks} first: no {[str(p.file) for p in needed]}")
    kept = (
        t.model_copy(update={"links": tuple(link for link in t.links if link not in absent)})
        for t in takeaways
    )
    return tuple(t for t in kept if t.links or t in takeaways), tuple(absent)


def pictures(assets: Path, takeaways: tuple[Takeaway, ...]) -> tuple[Path, ...]:
    """Return the picture files that the page needs next to it, in the folder `PICTURES`."""
    return tuple(assets / t.picture.image for t in takeaways if not isinstance(t.picture, Robot))


def _picture_html(picture: Robot | Image) -> str:
    if isinstance(picture, Robot):
        return robot_svg(picture.robot)
    name = picture.image.name
    return f'<img src="{PICTURES}/{name}" alt="{html.escape(picture.alt)}">'


def _links_html(takeaway: Takeaway) -> str:
    return " &middot; ".join(
        f'<a href="{html.escape(link.href)}">{html.escape(link.label)}</a>'
        for link in takeaway.links
    )


def slide_html(takeaway: Takeaway) -> str:
    """One part of the row of what an AI made: a large picture, what it is, and its links."""
    title = html.escape(takeaway.title)
    stop = "" if title.endswith("?") else "."
    what = f"<b>{title}{stop}</b> {html.escape(takeaway.text)}"
    return (
        f"<figure>{_picture_html(takeaway.picture)}"
        f"<figcaption>{what} {_links_html(takeaway)}</figcaption></figure>"
    )


def skill_html(takeaway: Takeaway) -> str:
    """The end of the page: the robot, and the way to the skill."""
    (link,) = takeaway.links
    name = html.escape(takeaway.title.lower())
    return (
        f'<h2>Get the {name} skill</h2><div class="get">{_picture_html(takeaway.picture)}<div>'
        f"<p>{html.escape(takeaway.text)}</p>"
        f'<a class="go" href="{html.escape(link.href)}">{html.escape(link.label)}</a></div></div>'
    )
