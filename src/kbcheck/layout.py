"""Where each kind of entry lives in the repository.

The folder decides the kind, so an entry's path alone says what it is. A
`README.md` in a folder is that folder's index, not an entry.
"""

from pathlib import PurePosixPath

from kbcheck.models import Kind

FOLDER_KINDS: dict[str, Kind] = {
    "theory": Kind.THEORY,
    "principles": Kind.PRINCIPLE,
    "patterns": Kind.PATTERN,
    "tactics": Kind.TACTIC,
    "forms": Kind.FORM,
    "catalogue": Kind.CATALOGUE,
    "counterexamples": Kind.COUNTEREXAMPLE,
    "sources": Kind.SOURCE,
    "experiments": Kind.EXPERIMENT,
    "audiences": Kind.READER_CARD,
    "intent": Kind.INTENT_CARD,
}

INDEX_NAME = "README.md"

# A `data/` folder inside a typed folder holds the raw material of its entries,
# such as an experiment's answers. Its files are not entries.
DATA_FOLDER = "data"

SKIPPED_FOLDERS = frozenset({".git", ".github", ".venv", "build", "node_modules"})


def kind_of(path: PurePosixPath) -> Kind | None:
    """Return the kind that the entry at `path` must have, or None if it is untyped."""
    if path.name == INDEX_NAME or DATA_FOLDER in path.parts[1:-1]:
        return None
    return FOLDER_KINDS.get(path.parts[0]) if len(path.parts) > 1 else None
