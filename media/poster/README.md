# The Two Posters

A pair for a person who passes them on a wall
([poster reader](../../audiences/poster-reader.md)). They share one page
layout, one palette and one date line, from `src/ecmedia/poster_kit.py`.

| Poster | File | What it says |
|---|---|---|
| Communication, "M_st p__pl_ c_n r__d th_s." | [communication.svg](communication.svg) | Leave out what they can fill in. Write down what they can't. |
| Elegance, "Everything in its place" | [elegance.svg](elegance.svg) | Where a thing sits tells you what it is, so nobody has to write it down. |

In the communication poster, teal is what a reader can work out and orange is
what they cannot.

## The Theory Behind Them

The posters carry no mechanism labels, so that a passer-by reads only plain
words.

| Part | [Mechanism](../../theory/00-six-mechanisms.md) |
|---|---|
| The gaps in the headline and in the phone number | Send only what they lack (M3) |
| One note for two readers | The same mechanism: what they lack depends on who reads |
| The heap and the table, with the same 28 tiles | Find the simple view (M2) |
| One 4 in three places | Send the rule, not the list (M4) |
| The three orange squares | Test it on a new case (M5) |

## Facts and Sources

| On the poster | Source |
|---|---|
| Eight letters and three digits are missing | Counted by `poster_gaps._count`; a test compares the headline with the full sentence |
| The phone number | Invented |
| 400, 40 and 4 are CD, XL and IV | Wikipedia, [Roman numerals](https://en.wikipedia.org/wiki/Roman_numerals). These are the standard forms; Romans also wrote CCCC, XXXX and IIII, which need different letters too |
| Harry Beck, 1931; the map leaves out true distance | Wikipedia, [Tube map](https://en.wikipedia.org/wiki/Tube_map) and [Harry Beck](https://en.wikipedia.org/wiki/Harry_Beck) |
| The network | Invented. One list of stations gives both drawings |
| Lithium fizzes, sodium fizzes harder, potassium catches fire | Wikipedia, [Alkali metal](https://en.wikipedia.org/wiki/Alkali_metal) (lithium "reacts steadily with effervescence", and the heavier metals react more vigorously) and [Potassium](https://en.wikipedia.org/wiki/Potassium) (the heat ignites the hydrogen). The flame is burning hydrogen; a viewer sees the metal catch fire |
| Mendeleev, 1869, with empty squares that he described | Wikipedia, [Mendeleev's predicted elements](https://en.wikipedia.org/wiki/Mendeleev%27s_predicted_elements). The table is from 1869, and the detailed predictions are from 1871 |
| Scandium 1879, gallium 1875, germanium 1886 | The same article, and the years in `data/elements.csv` |
| The elements, and which were known in 1869 | PubChem's [periodic table](https://pubchem.ncbi.nlm.nih.gov/periodic-table/), in `data/elements.csv` |

The table is three rows of today's layout, without the noble gases, which were
not in the table of 1869. Mendeleev's own table was laid out in another way.

Left out on purpose:

- **Rubidium "explodes".** Wikipedia says that it reacts explosively, but the
  Royal Society of Chemistry tells how a television crew
  [found the real reaction disappointing](https://edu.rsc.org/analysis/alkali-metals-the-camera-lies/2010008.article)
  and rigged the bath with explosives.
- **People ride where they could walk.** A search result for an
  [ITV report of 2019](https://itv.com/news/2019-10-26/hundreds-take-the-shortest-tube-trip-each-week)
  says that hundreds of people a week ride from Covent Garden to Leicester
  Square, about four minutes on foot. The page itself did not load, and
  nothing that we found says that the map is the reason.
- **The first printing.** Beck's map was tried in 1932 and printed for the
  public in 1933, after the Underground had first turned it down.

## Build

- `task poster:draw` writes both SVG files. A test fails when a committed file
  differs from what the code draws.
- `task poster` renders both to `build/poster/`, at A2 and at US Letter. It
  needs `rsvg-convert` (librsvg).

`data/elements.csv` also feeds the book, the website and
[experiment 05](../../experiments/05-periodic-table-compression.md).

The owner scores the posters with the [rubric](../rubric.md) and the
[quiz](quiz.md), in [the owner's judgment](../../experiments/02-owner-judgment.md).
