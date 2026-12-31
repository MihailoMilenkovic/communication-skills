"""Build a website: one page, from its template and what its module fills in.

A `Site` is a folder in `media/site/` and a module of this package. The folder holds the words
(`page.html`, and `maths.html` for a site with maths), the style and the scripts; the module
computes what the placeholders become. The sites share the grid, the type and the transitions in
`media/site/shared/`. A site publishes no Markdown file of the repository, except its skill for an
AI agent, which also gets a page of its own. It takes no text from a visitor.
For example, `build(COMMUNICATION, ...)` writes `index.html` and everything that it needs into
`build/site-communication/`, and a double click opens it.
"""

import shutil
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from string import Template

from pydantic import BaseModel, ConfigDict

from ecmedia.site.references import cited, load_references
from ecmedia.site.skill_page import SKILL, SKILL_PAGE, Skill, skill_page
from ecmedia.site.takeaways import (
    PICTURES,
    PRINTS,
    Kind,
    Takeaway,
    load_takeaways,
    pictures,
    resolve,
    skill_html,
    slide_html,
)

ASSETS, SKILLS = Path("media/site"), Path("skills")
# Where each site is published. The sites link to each other as neighbouring folders, which works on
# a disk, and Cloudflare Pages sends such a link on to the other site's address.
ADDRESSES = {
    "communication": "https://clear-explanations.pages.dev",
    "elegance": "https://clean-data-visualization.pages.dev",
}
SHARED = ASSETS / "shared"
# The robot of the plugin, which each tab shows too.
ICON = Path("media/plugin-icon.svg")
FONTS = "fonts"
BASE_STYLE, STYLE, SKILL_STYLE = "base.css", "style.css", "skill.css"
BASE_SCRIPTS = ("carousel.js", "fold.js", "mirror.js", "once.js", "slider.js")


def _no_files(_root: Path) -> dict[str, str]:
    return {}


class Site(BaseModel):
    """One website, and where its parts come from."""

    model_config = ConfigDict(frozen=True)

    # The folder in `media/site/`, and the end of the folder in `build/`.
    name: str
    # Its heading, its tab, and what a search engine shows.
    title: str
    about: str
    # Each section's id, and its short name. Without any, the page has no menu.
    menu: Mapping[str, str]
    # In the site's folder.
    scripts: tuple[str, ...]
    # What each placeholder of the two templates becomes.
    values: Callable[[Path], dict[str, str]]
    # The files that the site's module writes: each path in the site, and its text.
    files: Callable[[Path], dict[str, str]] = _no_files
    skill: Skill

    @property
    def assets(self) -> Path:
        return ASSETS / self.name

    @property
    def folder(self) -> str:
        return f"site-{self.name}"

    @property
    def skill_file(self) -> Path:
        """The text of its skill, in the folder where installers look for skills."""
        return SKILLS / self.skill.back.lower().replace(" ", "-") / SKILL.name


def _document(
    title: str, about: str, icon: str, styles: tuple[str, ...], head: str, body: str
) -> str:
    links = "".join(f'<link rel="stylesheet" href="{name}">' for name in styles)
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{title}</title>"
        f'<meta name="description" content="{about}">'
        f'<link rel="icon" href="{icon}" type="image/svg+xml">{links}{head}</head>'
        f"<body>{body}</body></html>\n"
    )


def _write_skill(site: Site, root: Path, out: Path) -> None:
    """Write the skill of `site` twice: the file for an AI agent, and a page for people."""
    text = (root / site.skill_file).read_text(encoding="utf-8")
    (out / SKILL.parent).mkdir()
    (out / SKILL).write_text(text, encoding="utf-8")
    content = f'<main class="skill">{skill_page(site.skill, text)}</main>'
    styles = (f"../{BASE_STYLE}", f"../{SKILL_STYLE}")
    title = f"A skill for your AI - {site.title}"
    (out / SKILL_PAGE).write_text(
        _document(title, site.skill.lead, f"../{ICON.name}", styles, "", content),
        encoding="utf-8",
    )


def page(site: Site, content: str) -> str:
    """Wrap `content` in the page: its head, and the menu of its sections, if it has one."""
    items = "".join(
        f'<li><a href="#{anchor}">{name}</a></li>' for anchor, name in site.menu.items()
    )
    menu = (
        '<a class="skip" href="#main">Skip to the page</a>'
        '<nav class="menu" aria-label="Sections"><ul>'
        f'<li class="name"><a href="#main">{site.skill.back}</a></li>{items}</ul></nav>'
        if items
        else ""
    )
    scripts = "".join(f'<script src="{name}"></script>' for name in (*BASE_SCRIPTS, *site.scripts))
    # Without scripts, both halves of every example show, and the controls go.
    no_script = (
        "<noscript><style>[data-when][hidden] { display: block !important; } "
        "#more[hidden] { display: grid !important; } "
        "button, .slider { display: none !important; }</style></noscript>"
    )
    body = f'{menu}<main id="main">{content}</main>{scripts}'
    return _document(site.title, site.about, ICON.name, (BASE_STYLE, STYLE), no_script, body)


def _write_hosting(site: Site, out: Path) -> None:
    """Write the redirects, which Cloudflare Pages reads."""
    others = {name: address for name, address in ADDRESSES.items() if name != site.name}
    moves = "".join(f"/site-{name}/* {address}/:splat 302\n" for name, address in others.items())
    (out / "_redirects").write_text(moves, encoding="utf-8")


def _values(site: Site, root: Path, takeaways: tuple[Takeaway, ...]) -> dict[str, str]:
    """What the placeholders of the two templates become."""
    values = {
        "title": site.title,
        "to_keep": "".join(slide_html(t) for t in takeaways if t.kind is not Kind.SKILL),
        "skill": "".join(skill_html(t) for t in takeaways if t.kind is Kind.SKILL),
        **site.values(root),
    }
    maths = root / site.assets / "maths.html"
    if not maths.is_file():
        return values
    return {**values, "maths": Template(maths.read_text(encoding="utf-8")).substitute(values)}


def build(site: Site, root: Path, out: Path, printed: Path) -> Path:
    """Write `site` for the repository at `root` into `out`; return its page.

    `printed` is the folder that holds the files to print, each at its path in takeaways.yaml.
    """
    assets = root / site.assets
    takeaways, left_out = resolve(load_takeaways(assets), printed)
    for absent in left_out:
        print(f"no {absent.file}: run `task {absent.task}` to add it to the site", file=sys.stderr)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(root / SHARED, out)
    shutil.copy(root / ICON, out / ICON.name)
    template = Template((assets / "page.html").read_text(encoding="utf-8"))
    index = out / "index.html"
    content = cited(template.substitute(_values(site, root, takeaways)), load_references(assets))
    index.write_text(page(site, content), encoding="utf-8")
    for name in (STYLE, *site.scripts):
        shutil.copy(assets / name, out / name)
    copies = {
        **{item.href: printed / item.file for t in takeaways for item in t.prints},
        **{f"{PICTURES}/{p.name}": p for p in pictures(assets, takeaways)},
    }
    if (assets / PICTURES).is_dir():
        shutil.copytree(assets / PICTURES, out / PICTURES)
    for folder in (PRINTS, PICTURES):
        (out / folder).mkdir(exist_ok=True)
    for path, source in copies.items():
        shutil.copy(source, out / path)
    for path, text in site.files(root).items():
        (out / path).parent.mkdir(parents=True, exist_ok=True)
        (out / path).write_text(text, encoding="utf-8")
    _write_skill(site, root, out)
    _write_hosting(site, out)
    return index
