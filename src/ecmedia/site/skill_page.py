"""Lay out the SKILL.md of a site as a page that a person can read.

The text stays in one file, which an AI agent loads and a visitor downloads. This module parses it
as Markdown and gives each part the form that suits it: the uses become tiles, the steps get large
numbers, "Bad:" and "Good:" become two cards side by side, and the checklist gets boxes. An example
that is a message or an email looks like one.
For example, `skill_page(SKILL, text)` for the skill about pictures starts with the robot, the name
and the button to download the file.
"""

import html
from base64 import b64encode
from collections.abc import Mapping, Sequence
from enum import StrEnum
from pathlib import Path
from typing import Any

import yaml
from markdown_it import MarkdownIt
from markdown_it.token import Token
from pydantic import BaseModel, ConfigDict

from ecmedia.card_kit import Mood
from ecmedia.site.people import writer
from ecmedia.site.robot import Held, opening_svg
from ecmedia.site.skill_drawings import Drawing, Form, Pair

SKILL, SKILL_PAGE = Path("skill/SKILL.md"), Path("skill/index.html")
# The folder of the skills in the public repository.
SOURCE = "https://github.com/MihailoMilenkovic/communication-skills/tree/main/skills"
# Where each AI looks for the skills of a person.
FOLDERS = {"Claude Code": ".claude/skills", "Codex": ".agents/skills"}
STEPS, CHECKLIST, BOX = "How to do it", "Checklist", "[ ] "

_MARKDOWN = MarkdownIt("commonmark").enable("table")


class Skill(BaseModel):
    """What a site says about its skill, beside the text of SKILL.md."""

    model_config = ConfigDict(frozen=True)

    held: Held
    # One sentence under the name.
    lead: str
    # The name of the skill and of its site, which leads back to the site.
    back: str
    # How each example looks, by the heading that it belongs to.
    examples: Mapping[str, Pair]
    # A picture for each medium, by its heading.
    media: Mapping[str, str]


class Mark(StrEnum):
    """The bold word that starts a part of an example in the text."""

    FIXES = "Fixes:"
    BAD = "Bad:"
    GOOD = "Good:"
    BEFORE = "Before:"
    AFTER = "After:"
    CHECK = "Check:"


# The side of the pair, for each mark that has one.
SIDES = {Mark.BAD: "bad", Mark.BEFORE: "bad", Mark.GOOD: "good", Mark.AFTER: "good"}

# A paragraph, a list, a table or a code block, as the tokens of the parser.
Block = tuple[Token, ...]


class Part(BaseModel):
    """A heading, the blocks under it, and the parts below it."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    title: str
    level: int
    blocks: list[Block] = []
    parts: list["Part"] = []


def _blocks(tokens: Sequence[Token]) -> list[Block]:
    """Split the tokens of a document at its outermost level."""
    blocks: list[Block] = []
    start = 0
    for i, token in enumerate(tokens):
        if token.level == 0 and token.nesting <= 0:
            blocks.append(tuple(tokens[start : i + 1]))
            start = i + 1
    return blocks


def outline(body: str) -> list[Part]:
    """Return the parts of the Markdown text `body` that have a heading of level one."""
    root = Part(title="", level=0)
    path = [root]
    for block in _blocks(_MARKDOWN.parse(body)):
        if block[0].type != "heading_open":
            path[-1].blocks.append(block)
            continue
        part = Part(title=block[1].content, level=int(block[0].tag[1:]))
        while path[-1].level >= part.level:
            path.pop()
        path[-1].parts.append(part)
        path.append(part)
    return root.parts


def front_matter(text: str) -> tuple[dict[str, Any], str]:
    """Split a SKILL.md into its frontmatter and its body."""
    _, head, body = text.split("---\n", 2)
    return yaml.safe_load(head), body


def _render(blocks: Sequence[Block]) -> str:
    return _html([token for block in blocks for token in block])


def _html(tokens: Sequence[Token]) -> str:
    return str(_MARKDOWN.renderer.render(tokens, _MARKDOWN.options, {}))


def _items(block: Block) -> list[str]:
    """The text of each item of a list, as HTML."""
    return [_html([token]) for token in block if token.type == "inline"]


def _capital(words: str) -> str:
    return words[:1].upper() + words[1:]


def _mark(block: Block) -> Mark | None:
    """The mark that a paragraph starts with, if it has one."""
    if block[0].type != "paragraph_open":
        return None
    children = block[1].children or []
    if len(children) < 3 or children[1].type != "strong_open":
        return None
    return next((mark for mark in Mark if mark == children[2].content), None)


def _without_mark(block: Block) -> list[Block]:
    """The paragraph after its mark; nothing, if the mark stands alone."""
    opening, inline, closing = block
    # An empty text, the bold on, the mark, the bold off.
    rest = (inline.children or [])[4:]
    if not rest:
        return []
    first = rest[0].copy(content=_capital(rest[0].content.lstrip()))
    return [(opening, inline.copy(children=[first, *rest[1:]]), closing)]


def _split(blocks: Sequence[Block]) -> tuple[list[Block], dict[Mark, list[Block]]]:
    """Return the blocks before the first mark, and those of each mark."""
    before: list[Block] = []
    marked: dict[Mark, list[Block]] = {}
    current = before
    for block in blocks:
        if mark := _mark(block):
            current = marked[mark] = _without_mark(block)
        else:
            current.append(block)
    return before, marked


def _formed(form: Form, mark: Mark, words: str) -> str:
    """The words of an example as the thing that they are."""
    sender = writer(Mood.HAPPY if SIDES[mark] == "good" else Mood.PLAIN)
    head = {Form.MESSAGE: sender, Form.EMAIL: "<i></i>"}.get(form, "")
    return f'<div class="{form}">{head}<div>{words}</div></div>'


def _side(mark: Mark, blocks: Sequence[Block], drawing: Drawing | None, form: Form | None) -> str:
    if drawing:
        inside = f'<div class="drawn">{drawing.svg}</div>{_render(blocks[drawing.shows :])}'
    elif form:
        inside = _formed(form, mark, _render(blocks))
    else:
        inside = _render(blocks)
    return (
        f'<div class="side {SIDES[mark]}"><strong>{mark.removesuffix(":")}</strong>{inside}</div>'
    )


def _example(heading: str, blocks: Sequence[Block], looks: Pair) -> str:
    """The words of a part with its `heading` and its check, and beside them its example."""
    before, marked = _split(blocks)
    drawings = {"bad": looks.bad, "good": looks.good}
    sides = "".join(
        _side(mark, side, drawings[SIDES[mark]], looks.form)
        for mark, side in marked.items()
        if mark in SIDES
    )
    pair = f'<div class="pair">{sides}</div>' if sides else ""
    check = (
        f'<div class="ask"><b>Check:</b> {_render(marked[Mark.CHECK])}</div>'
        if Mark.CHECK in marked
        else ""
    )
    # The complaint stands right under the title, and what follows it is the text.
    complaint, *text = marked.get(Mark.FIXES, [()])
    fixes = f'<div class="fixes"><b>Fixes:</b> {_render([complaint])}</div>' if complaint else ""
    words = f"{heading}{fixes}{_render([*before, *text])}{check}"
    return f'<div class="words">{words}</div>{pair}'


def _item(part: Part, skill: Skill) -> str:
    """A principle, with its number before its name."""
    number, name = part.title.split(". ", 1)
    heading = f"<h3><b>{number}</b>{html.escape(name)}</h3>"
    return f'<section class="item">{_example(heading, part.blocks, skill.examples[name])}</section>'


def _medium(part: Part, skill: Skill) -> str:
    heading = f"<h3>{html.escape(part.title)}</h3>"
    picture = f'<div class="sketch">{skill.media[part.title]}</div>'
    words = _example(heading, part.blocks, Pair())
    return f'<section class="medium">{picture}{words}</section>'


def _steps(blocks: Sequence[Block]) -> str:
    steps, *notes = blocks
    items = "".join(f"<li>{item}</li>" for item in _items(steps))
    note = f'<div class="note">{_render(notes)}</div>' if notes else ""
    return f'<ol class="steps">{items}</ol>{note}'


def _checklist(blocks: Sequence[Block]) -> str:
    (block,) = blocks
    items = "".join(f"<li>{item.removeprefix(BOX)}</li>" for item in _items(block))
    return f'<ul class="check">{items}</ul>'


def _part(part: Part, skill: Skill) -> str:
    """A part under a heading of level one, in the form that its content asks for."""
    if part.title == STEPS:
        inside = _steps(part.blocks)
    elif part.title == CHECKLIST:
        inside = _checklist(part.blocks)
    elif not part.parts:
        looks = skill.examples.get(part.title, Pair())
        inside = f'<div class="item">{_example("", part.blocks, looks)}</div>'
    elif part.parts[0].title[0].isdigit():
        inside = "".join(_item(item, skill) for item in part.parts)
    else:
        media = "".join(_medium(medium, skill) for medium in part.parts)
        inside = f'<div class="media">{media}</div>'
    return _band(part.title, inside)


def _band(title: str, inside: str) -> str:
    """A part of the page under its heading. Every second one has a tint."""
    return f'<section class="band"><h2>{html.escape(title)}</h2>{inside}</section>'


def _saves(text: str, name: str, kind: str, label: str, look: str) -> str:
    """A link that saves the file `name`, whose `text` it holds.

    A page that is opened from a folder may not save the file beside it: the browser would show it.
    """
    held = b64encode(text.encode()).decode()
    return (
        f'<a class="{look}" href="data:{kind};base64,{held}" download="{name}">'
        f"{html.escape(label)}</a>"
    )


def _hero(skill: Skill, title: str, ways: str) -> str:
    return (
        f'<a class="home" href="../index.html#take">{html.escape(skill.back)}</a>'
        f'<header class="hero">{opening_svg(skill.held)}<h1>{html.escape(title)}</h1>'
        f"<p>{html.escape(skill.lead)}</p>{ways}</header>"
    )


def _uses(blocks: Sequence[Block]) -> str:
    """The list of what the skill is for, if the text has one under its title."""
    if not blocks:
        return ""
    _, uses = blocks
    tiles = "".join(f"<li>{_capital(use)}</li>" for use in _items(uses))
    return _band("When an AI uses it", f'<ul class="uses">{tiles}</ul>')


def _install(name: str, address: str) -> str:
    """One line to type for each AI, which puts the skill where it looks for skills."""
    lines = "".join(
        f"<div><h3>{ai}</h3><pre><code>curl -fsSL --create-dirs \\\n"
        f"  -o ~/{folder}/{name}/{SKILL.name} \\\n  {address}/{SKILL}</code></pre></div>"
        for ai, folder in FOLDERS.items()
    )
    note = (
        "Type one of these in a terminal, and start your AI again. "
        "For any other AI, download the skill and paste it into its instructions."
    )
    return _band("Install it", f'<div class="install">{lines}</div><p class="note">{note}</p>')


def skill_page(skill: Skill, text: str, address: str) -> str:
    """Return what stands in the page of the skill whose SKILL.md is `text`.

    `address` is where its site is published.
    """
    head, body = front_matter(text)
    intro, *parts = outline(body)
    download = _saves(text, SKILL.name, "text/markdown", "Download the skill", "go")
    source = f'<a class="go plain" href="{SOURCE}/{head["name"]}">See the source on GitHub</a>'
    ways = f'<div class="ways">{download}{source}</div>'
    return (
        f"{_hero(skill, intro.title, ways)}"
        f"{_install(head['name'], address)}"
        f"{_uses(intro.blocks)}"
        f"{''.join(_part(part, skill) for part in parts)}"
        f'<div class="end">{ways}</div>'
    )
