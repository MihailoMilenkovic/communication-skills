"""Measure how much the principles compress the patterns and tactics, from their links.

A theory compresses its rules when a few principles explain many of them.
Build the matrix of rules against principles, one row for each pattern or
tactic and a 1 where it links a principle, then take its singular values.
A few large ones would mean a few principles carry most of the links. For
example, the 26 tactics of 2026-12-25 link 1.7 principles each, and their
first 4 of 13 directions carry 72% of the matrix: no knee, because the links
are close to a tree. `task measure` prints this report.
"""

import sys
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from pydantic import BaseModel, ConfigDict

from kbcheck.check import load, ref_of
from kbcheck.models import Pattern, Principle, Tactic


class Spectrum(BaseModel):
    """The link matrix of one kind of rule, summarized."""

    model_config = ConfigDict(frozen=True)

    rows: int
    principles: int
    links_per_row: float
    # cumulative[k - 1] is the share of the matrix that the first k directions carry.
    cumulative: tuple[float, ...]
    # The exponential of the entropy of the normalized singular values (Roy and Vetterli, 2007):
    # 1 when one direction carries everything, the number of principles when all carry the same.
    effective_rank: float
    # Principles that no row of this kind links: rules that the theory predicts and nobody wrote.
    unused: tuple[str, ...]


class Report(BaseModel):
    model_config = ConfigDict(frozen=True)

    patterns: Spectrum
    tactics: Spectrum


def spectrum(links: Sequence[frozenset[str]], principles: Sequence[str]) -> Spectrum:
    matrix = np.array([[1.0 if p in row else 0.0 for p in principles] for row in links])
    singular = np.linalg.svd(matrix, compute_uv=False)
    energy = singular**2 / float((singular**2).sum())
    positive = energy[energy > 0]
    used = matrix.sum(0)
    return Spectrum(
        rows=len(links),
        principles=len(principles),
        links_per_row=round(float(matrix.sum(1).mean()), 2),
        cumulative=tuple(round(float(c), 3) for c in np.cumsum(energy)),
        effective_rank=round(float(np.exp(-(positive * np.log(positive)).sum())), 2),
        unused=tuple(p for p, n in zip(principles, used, strict=True) if n == 0),
    )


def report(root: Path) -> Report:
    entries = load(root).entries
    principles = sorted(ref_of(e.path) for e in entries if isinstance(e.entry, Principle))
    patterns = {ref_of(e.path): e.entry for e in entries if isinstance(e.entry, Pattern)}
    tactics = [e.entry for e in entries if isinstance(e.entry, Tactic)]
    return Report(
        patterns=spectrum([frozenset(p.realizes) for p in patterns.values()], principles),
        tactics=spectrum([_tactic_links(t, patterns) for t in tactics], principles),
    )


def _tactic_links(tactic: Tactic, patterns: dict[str, Pattern]) -> frozenset[str]:
    """A tactic's principles: the ones it names, and the ones its patterns realize."""
    through_patterns = (r for p in tactic.patterns for r in patterns[p].realizes)
    return frozenset([*tactic.principles, *through_patterns])


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    print(report(root).model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
