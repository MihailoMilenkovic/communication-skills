# Agent Guide

This repository is a typed graph of entries. Each entry is a
Markdown file. Its folder gives its kind, and its YAML frontmatter gives its
typed links. `src/kbcheck/models.py` defines each kind's fields.

Two folders hold no entries: `skills/` has the skills that people install, which
are also one plugin (`skills/.claude-plugin/plugin.json`, listed in
`.claude-plugin/marketplace.json`), and
[`media/`](media/README.md) has the websites, books, posters, cards and the film.

## Commands

| Command | What it does |
|---|---|
| `task check` | The gate of every PR: `entries`, `lint`, and `test` |
| `task entries` | Checks each entry's frontmatter, each reference, each relative link, the gap table, and each card's minimal form |
| `task lint` | `ruff check`, `ruff format --check`, and `mypy` |
| `task test` | The checker's tests |
| `task gaps` | Rewrites the gap table in `tactics/README.md`; run it after you change a tactic's `principles` |
| `task intent` | Rewrites the minimal form in each intent card; run it after you change a card |

## Kinds

| Folder | Kind | Required links |
|---|---|---|
| `theory/` | `theory` | a source (`links`, `notes`, or `experiments`), and `predictions` |
| `principles/` | `principle` | `derives_from`: theory |
| `patterns/` | `pattern` | `examples`: catalogue. Optional `realizes`: principle |
| `tactics/` | `tactic` | a source, `evidence`, and `patterns`. Optional `principles`. Evidence `B` needs `experiments` |
| `forms/` | `form` | `derives_from`: theory or principle |
| `catalogue/` | `catalogue` | a source. Optional `patterns` |
| `counterexamples/` | `counterexample` | a source. Optional `violates`: pattern or principle |
| `sources/` | `source` | `url`, `author`, `year` |
| `experiments/` | `experiment` | `status`, `question` |
| `audiences/` | `reader-card` | `who`, `knows`, `decides`, `time`, `medium` |
| `intent/` | `intent-card` | `purpose`, `end_state`, `constraints`, `priorities` (ranked), `taste`, `asks`. Optional `non_goals` |

A reference is the entry's path without `.md`, such as
`theory/01-structure-preserving-maps`. A `README.md` in a folder is its index,
not an entry, and a `data/` folder holds raw material, such as an
experiment's answers, not entries.

A tactic with no `principles` is a gap in the theory. Keep it: the gap is
information.

## What each body holds

| Kind | Body |
|---|---|
| Theory | The claim, why, examples, the counterexamples it explains, and what it does not say |
| Principle | The rule, **Why** (from the theory), and **Check** (how to test a draft) |
| Pattern | **Shape**, **Why it works**, **When it fails**, and the examples |
| Tactic | The rule and the evidence for it, in two or three sentences |
| Catalogue, counterexample | What it is, its structure or what went wrong, and why it works or its lesson |

Add each new entry to its folder's `README.md`.

## Evidence levels

| Level | Meaning |
|---|---|
| `E0` | Our own opinion |
| `E1` | One expert practitioner's rule |
| `E2` | A widely praised exemplar, or a consensus of experts |
| `E3` | A controlled study |
| `E4` | Replicated studies, or a meta-analysis |
| `B` | One of our own backtests, in `experiments/` |

Give `E3` or `E4` only when `links` holds the study itself, not a report
about it. Give `B` only when the cited experiment tested the tactic.

## Rules

- **Sources.** Keep our notes, short quotes, and links. Do not commit copies
  of third-party decks, papers, or figures.
- **A claim from memory** gets a checked source before it goes in.
- **Writing.** Use plain technical English: short sentences, active voice, one
  term for one concept. Text for people is minimal and states only what a
  reasonable reader would get wrong. Text for agents is explicit.
- **Skills.** When a change to a skill makes an AI work differently, add a line to `CHANGELOG.md`.
  Skills have no version number.
- Commits use conventional commits with a scope, such as `docs(theory): ...`.
