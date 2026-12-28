"""Check every entry's frontmatter, its typed references, and every relative link.

A problem names its file, so `task check` tells the writer where to look. For
example, a tactic in `tactics/` with no `evidence` field fails with
`tactics/x.md: evidence: Field required`.
"""

import re
from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from typing import Annotated, get_args, get_origin
from urllib.parse import unquote, urlsplit

import yaml
from markdown_it import MarkdownIt
from markdown_it.token import Token
from pydantic import BaseModel, ConfigDict, ValidationError

from kbcheck.layout import SKIPPED_FOLDERS, kind_of
from kbcheck.models import MODELS, Frontmatter, Kind, RefTo

FRONTMATTER = re.compile(r"\A---\n(?P<yaml>.*?)\n---\n", re.DOTALL)
MARKDOWN = MarkdownIt("commonmark")


class Problem(BaseModel):
    model_config = ConfigDict(frozen=True)

    path: PurePosixPath
    message: str

    def __str__(self) -> str:
        return f"{self.path}: {self.message}"


class Parsed(BaseModel):
    model_config = ConfigDict(frozen=True)

    path: PurePosixPath
    entry: Frontmatter


class Loaded(BaseModel):
    model_config = ConfigDict(frozen=True)

    entries: list[Parsed]
    # The kind of every file in a typed folder, also of files that failed to
    # parse, so that a reference to a broken entry is not reported a second time.
    kinds: dict[str, Kind]
    problems: list[Problem]


def load(root: Path) -> Loaded:
    """Parse every entry under `root`, and collect the link and frontmatter problems."""
    files = [p.relative_to(root) for p in sorted(root.rglob("*.md")) if not _skipped(p, root)]
    problems: list[Problem] = []
    entries: list[Parsed] = []
    kinds: dict[str, Kind] = {}
    for path in (PurePosixPath(f.as_posix()) for f in files):
        try:
            text = (root / path).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(Problem(path=path, message="the file is not UTF-8"))
            continue
        problems += _check_links(root, path, text)
        kind = kind_of(path)
        if kind is None:
            continue
        kinds[ref_of(path)] = kind
        result = _parse(path, text, kind)
        if isinstance(result, Parsed):
            entries.append(result)
        else:
            problems += result
    return Loaded(entries=entries, kinds=kinds, problems=problems)


def check(root: Path) -> list[Problem]:
    """Return every problem in the repository at `root`, sorted by file."""
    loaded = load(root)
    problems = list(loaded.problems)
    for item in loaded.entries:
        problems += _check_refs(item, loaded.kinds)
    return sorted(problems, key=lambda p: (str(p.path), p.message))


def ref_of(path: PurePosixPath) -> str:
    return path.with_suffix("").as_posix()


def _skipped(path: Path, root: Path) -> bool:
    return any(part in SKIPPED_FOLDERS for part in path.relative_to(root).parts)


def _parse(path: PurePosixPath, text: str, kind: Kind) -> Parsed | list[Problem]:
    match = FRONTMATTER.match(text)
    if match is None:
        return [Problem(path=path, message="no frontmatter: start the file with a `---` block")]
    try:
        data = yaml.safe_load(match.group("yaml"))
    except yaml.YAMLError as error:
        return [Problem(path=path, message=f"the frontmatter is not valid YAML: {error}")]
    if not isinstance(data, dict) or data.get("kind") != kind.value:
        return [Problem(path=path, message=f"`kind` must be `{kind.value}` in this folder")]
    try:
        entry = MODELS[kind].model_validate(data)
    except ValidationError as error:
        return [Problem(path=path, message=_message(e["loc"], e["msg"])) for e in error.errors()]
    return Parsed(path=path, entry=entry)


def _message(loc: tuple[int | str, ...], msg: str) -> str:
    """Name the field before the message; an error on the whole entry has no field."""
    return f"{'.'.join(map(str, loc))}: {msg}" if loc else msg


def _check_links(root: Path, path: PurePosixPath, text: str) -> list[Problem]:
    body = FRONTMATTER.sub("", text, count=1)
    problems = []
    for target in _local_targets(MARKDOWN.parse(body)):
        resolved = (root / path.parent / target).resolve()
        if not resolved.is_relative_to(root.resolve()):
            problems.append(Problem(path=path, message=f"link leaves the repository: {target}"))
        elif not resolved.exists():
            problems.append(Problem(path=path, message=f"link target does not exist: {target}"))
    return problems


def _local_targets(tokens: list[Token]) -> Iterator[str]:
    """Yield the path of each link or image that points inside the repository."""
    for token in tokens:
        if token.children:
            yield from _local_targets(token.children)
        href = token.attrs.get("href") or token.attrs.get("src")
        if not isinstance(href, str):
            continue
        parts = urlsplit(href)
        if parts.scheme or parts.netloc or not parts.path:
            continue
        yield unquote(parts.path)


def _check_refs(item: Parsed, kinds: dict[str, Kind]) -> list[Problem]:
    problems = []
    for name, field in type(item.entry).model_fields.items():
        allowed = ref_kinds(field.annotation)
        if allowed is None:
            continue
        for ref in getattr(item.entry, name):  # the field name is only known at run time
            target = kinds.get(ref)
            if target is None:
                problems.append(Problem(path=item.path, message=f"{name}: no entry `{ref}`"))
            elif target not in allowed:
                expected = ", ".join(sorted(k.value for k in allowed))
                message = f"{name}: `{ref}` is a {target}, not a {expected}"
                problems.append(Problem(path=item.path, message=message))
    return problems


def ref_kinds(annotation: object) -> frozenset[Kind] | None:
    """Return the kinds that a `list[...Ref]` field may point at; None if it is no reference.

    A reference marker in any other shape, such as `TheoryRef | None`, raises
    TypeError, because the check would silently skip it.
    """
    markers = list(_markers(annotation))
    if not markers:
        return None
    (item,) = get_args(annotation) if get_origin(annotation) is list else (None,)
    if item is None or get_origin(item) is not Annotated:
        raise TypeError(f"a reference field must be `list[<...>Ref]`, not {annotation}")
    return markers[0].kinds


def _markers(annotation: object) -> Iterator[RefTo]:
    for arg in get_args(annotation):
        if isinstance(arg, RefTo):
            yield arg
        else:
            yield from _markers(arg)
