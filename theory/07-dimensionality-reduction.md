---
kind: theory
title: An explanation keeps the few directions of the idea that predict the rest
links:
  - https://doi.org/10.1007/BF02288367
  - https://papers.nips.cc/paper_files/paper/2000/hash/7503cfacd12053d309b6bed5c89de212-Abstract.html
  - https://doi.org/10.1007/3-540-44668-0_68
  - https://doi.org/10.1109/18.75242
  - https://doi.org/10.1007/s10648-014-9249-3
  - https://en.wikipedia.org/wiki/History_of_the_periodic_table
  - https://en.wikipedia.org/wiki/Mendeleev%27s_predicted_elements
  - https://en.wikipedia.org/wiki/Gallium
predictions:
  - Readers who get the few main ideas of a design answer held-out questions about its details better than readers who get the same number of details.
  - An explanation in the basis where the idea is sparse is shorter, at the same error, than one in the idea's original terms.
  - A view that drops a dimension without a mark makes readers infer the dropped dimension, as even spacing on a schematic map reads as distance.
  - A longer medium that extends a shorter one is understood better than a longer medium that starts over in new terms.
---

# Explanation as Dimensionality Reduction

## The claim

Treat the idea as a table: its things are the rows, and every fact about them
is a column. A real idea has many columns. Most of them are not independent:
a few hidden directions explain most of the table. An explanation is a
**projection onto those few directions**. It is good when the reader can
rebuild the rest of the table from them.

This is the geometry of [compression given the prior](02-compression-given-the-prior.md):
rate is how many directions the reader gets, and distortion is how much of
the table they cannot rebuild.

## The results that carry over

| Result | In linear algebra and statistics | For an explanation |
|---|---|---|
| **Keep the top directions** | The best rank-k approximation of a matrix keeps its top k singular vectors, and its error is exactly the singular values that it drops (Eckart and Young, 1936) | The main ideas are the directions that explain the most detail. The error of a summary is the detail that its dropped ideas carried. |
| **Stop at the knee** | Choose k where the next singular value is small. Minka (2000) chose the dimension of a PCA by its evidence, a form of MDL | Stop adding ideas when the next one explains little. That point is the knee of the reader's curve. |
| **Change the basis** | A signal that is dense in one basis can be sparse in another, as a pure tone is in the Fourier basis | Find the terms in which the idea has a few large parts. 3Blue1Brown's videos often do this: a change of view makes a hard idea simple. |
| **Test by prediction** | A good low-rank model predicts the cells of a matrix that it did not see | Ask the reader a held-out question that the explanation did not state. Mendeleev's table predicted the properties of gallium, scandium and germanium before they were found. |
| **Preserve and reflect** | Trustworthiness penalizes neighbors that a projection creates; continuity penalizes neighbors that it loses (Venna and Kaski, 2001) | These are measures of [reflects and preserves](01-structure-preserving-maps.md): nothing false, nothing hidden |
| **Refine without a restart** | A source is successively refinable when the best code at a low rate extends to the best code at a higher rate (Equitz and Cover, 1991) | A card, a poster, a website and a book on one idea should nest: each longer form adds directions to the shorter one and does not start over |
| **The prior is a subspace** | Project out the directions that are known, then compress the residual | Explain only what is outside the reader's prior. An expert's residual has a lower rank than a novice's. |

## Show what was dropped

A projection loses the dropped directions, but the reader does not know that
unless the view says so. They fill the gap with the default reading of the
form: equal spacing reads as equal distance, and a missing error bar reads
as certainty. So a lossy view marks its loss: a legend that says "not to
scale", a line that says what the summary leaves out, an error bar.

## Show the data before the direction

A reader with no prior cannot see a direction from its name: a direction is
a pattern in many cases. So a concrete case comes first, then the general
form, then its name. Fyfe, McNeil, Son and Goldstone (2014) reviewed this
order as *concreteness fading*. The example must have the property that it
explains: boxes split across pages do not show compression, because nothing
in them is compressed.

## A worked example

The periodic table is the classic case. Each element has dozens of measured
properties. Two coordinates, the period and the group, place each element so
that its neighbors share its chemistry. The table is not a list of the
properties: it is the low-dimensional map from which a chemist predicts them.
Mendeleev left gaps in his 1871 table and predicted the properties of the
missing elements. For "eka-aluminium" he predicted a density of about 6
g/cm³. Paul-Émile Lecoq de Boisbaudran found gallium in 1875 and first
measured 4.7. Mendeleev wrote to him and suggested that he measure again; the
new value was 5.9. The low-dimensional model was more accurate than the
first measurement.

Mendeleev filled a gap from the elements around it. The same test on real
data hides each of 85 elements and guesses its seven properties as the mean of
its neighbors. The table's neighbors recover 70% of the variation, and the
neighbors in a list sorted by atomic number recover 54%. The list is a fair
rival because it already holds the rows; the columns add the rest. Gallium's
neighbors give a density of 5.2, near the measured 5.9, and a melting point
near 490 °C, where gallium melts at 30 °C. The table keeps most of the idea,
and gallium's melting point is an exception to learn by itself.

## Where the analogy stops

- **An idea is not always linear.** A schematic transit map keeps the order
  and the connections of the stations and drops the geography. That is a
  map of the topology, not a linear projection. The rule is the same: keep
  what the reader's questions need.
- **The table is a model.** We rarely write the idea's table down. Its use is
  to decide what to measure: the knee, the held-out error, and the false and
  lost relations.
