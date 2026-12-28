---
kind: experiment
title: How much of the elements do the periodic table's two coordinates carry?
status: done
question: For real element data, how many directions carry most of the property table, and how well does an element's place in the periodic table predict it when it is hidden, against its place in a sorted list?
---

# Periodic Table Compression

The measurement behind the poster, the website, the book and the video, and
the worked example of
[explanation as dimensionality reduction](../theory/07-dimensionality-reduction.md).

## Data

PubChem's periodic table: the 85 elements that have all 7 properties, which
are electronegativity, atomic radius, first ionization energy, highest
oxidation state, and the logarithm of the melting point, boiling point and
density. Each property is standardized.

## How many directions

| k directions | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Share of the variation carried | 60% | 82% | 91% | 96% | 99% |

The knee is at 2.

## Hide an element, and guess it from its neighbors

Each property of the hidden element is guessed as the mean of its neighbors.
In the table, these are the cells above, below, left and right. In the list,
they are the elements just before and after. A missing neighbor is not
replaced by a farther one. The share is 1 minus the squared error over the
total: 100% is exact, and 0% is no better than the average element.

| Layout | Share of the variation predicted |
|---|---|
| Periodic table | **70%** |
| List sorted by atomic number | **54%** |

The list is a fair rival: it holds the table's rows. The columns add 16
points.

| Gallium | Table's guess | List's guess | Measured |
|---|---|---|---|
| Density, g/cm³ | 5.2 | 6.2 | 5.9 |
| Melting point, K | 762 | 916 | 303 |

The table is closer on 4 of gallium's 7 properties, the list on 2, and they
tie on 1.

## The first version of this test was unfair

The first version fitted period and group by least squares, against a
straight line on atomic number. It gave 56% against 11%, and we wrote that the
table predicts "five times as much". Two faults:

- **A straw man.** Nobody uses a sorted list by drawing one straight line
  through it. With the same method as the table, the list predicts 54%.
- **Not Mendeleev's method.** The fit guesses gallium's density at 13.9, next
  to his famous 6.0. He worked from the neighboring elements.

It was found when a poster draft hid gallium itself: a general score had
covered a bad guess in the one case that the poster told a story about.

The choice of neighbors matters. If the list may skip over an element with
missing data, it falls to 43%, because fluorine is then guessed from oxygen and
sodium. The table never skips, so that version is unfair too.
