---
kind: experiment
title: Do a few principles carry most of the links from the rules?
status: done
question: Does the matrix of patterns and tactics against principles have a knee, so that a few principles explain most of the rules?
---

# Link Spectrum

## Method

`task measure` builds one matrix for the patterns and one for the tactics:
a row for each rule, a column for each principle, and a 1 where the rule
links the principle. A tactic also counts the principles that its patterns
realize. It reports the singular values as a cumulative share, and the
effective rank (Roy and Vetterli, 2007). Free: it reads only the repository.

## Result

Two runs on 2026-12-25: before the [six mechanisms](../theory/00-six-mechanisms.md),
with 12 principles, and after them, with 13 principles and more links.

| Matrix | Run | Links per row | First 2 / 4 directions carry | Effective rank | Principles no row links |
|---|---|---|---|---|---|
| 25 patterns | before | 1.04 | 40% / 69% | 7.9 of 12 | concrete first; design at the head |
| 25 patterns | after | 1.32 | 34% / 61% | 9.5 of 13 | design at the head |
| 26 tactics | before | 1.31 | 48% / 74% | 7.2 of 12 | give a person less and an agent more; name the reader |
| 26 tactics | after | 1.65 | 43% / 72% | 7.8 of 13 | the same two |

## What it shows

- **No knee, before or after.** Each rule links one or two principles, so the
  matrix is close to a tree: its singular values mostly count how many
  children each principle has. The links cannot show whether one principle
  *explains* many rules, because the writer of each rule picked its parents.
- **The six mechanisms did not compress the links.** They closed gaps, and
  the links spread over more directions. By this measure, the principles are
  no more shared than before.
- **Gaps.** Three principles still have no pattern or no tactic.
- **The next measure** needs a judge and not the writer's links. One judge
  has rated every rule against the mechanisms
  ([mechanism judge](09-mechanism-judge.md)). Rating every rule against
  every principle is planned ([dense explains-matrix](06-dense-explains-matrix.md)).
