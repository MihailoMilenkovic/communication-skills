---
kind: theory
title: An explanation is a structure-preserving map of the idea
links:
  - https://doi.org/10.1145/22949.22950
  - https://doi.org/10.1007/3-540-44668-0_68
  - https://doi.org/10.1207/s15516709cog0702_3
  - https://doi.org/10.1111/j.1551-6708.1987.tb00863.x
  - https://en.wikipedia.org/wiki/Jacques_Bertin
  - https://stonetronix.com/gdc-2010/
  - https://en.wikipedia.org/wiki/Edward_Tufte
  - http://web.archive.org/web/20260916220545/https://www.edwardtufte.com/notebook/the-columbia-evidence/
predictions:
  - A reader infers a relation from a visual relation that the domain does not have, such as a cycle from a ring layout.
  - Readers answer a relational question faster from a layout that preserves the relation than from text that states it.
  - An analogy transfers when its relations map onto the target's relations, even when its objects look nothing like the target's.
---

# Structure-Preserving Maps

## The claim

An idea is a set of things and the relations between them. An artifact is a
set of marks and the visual or verbal relations between them. An explanation
is a map *f* from the idea to the artifact. It is good when:

| Property | Formal | Plain |
|---|---|---|
| **Preserves** | If *a R b* in the idea, then *f(a) R' f(b)* in the artifact | Every relation that matters shows |
| **Reflects** | If *f(a) R' f(b)* in the artifact, then *a R b* in the idea | Nothing false is implied |

Here *R'* is the visual or verbal relation chosen to carry *R*: nearer, above,
thicker, connected by a line, in the same row.

Jock Mackinlay (1986) called the pair **expressiveness**: a graphical
language expresses a set of facts when it encodes all of them and only them.
Jacques Bertin's *Semiology of Graphics* (1967) is the earlier catalogue of the
visual variables that can carry a relation. Dedre Gentner's structure-mapping
theory (1983) says the same about analogy: an analogy works when the
*relations* map, not the surface features.

## Why both properties

- A map that fails to **preserve** leaves the reader without a relation. The
  reader can ask, look it up, or guess.
- A map that fails to **reflect** adds a false relation. The reader cannot
  tell it from the true ones, so the error enters the reader's model with the
  same weight as the truth.

So a false relation costs more than a missing one.

## How to measure both

For a map into a space, two measures from the study of projections count
the two failures. Venna and Kaski (2001) defined **trustworthiness**, which
drops when the view puts things next to each other that are not near in the
idea, and **continuity**, which drops when the view separates things that
are near. Trustworthiness measures *reflects*, and continuity measures
*preserves*. [Explanation as dimensionality reduction](07-dimensionality-reduction.md)
uses them.

## Why a good map is fast

Larkin and Simon (1987) showed why a diagram can be "worth ten thousand
words". A diagram puts related facts next to each other, so the reader finds
them by location instead of by search, and sees many relations at once. This
works only when the layout's relations are the idea's relations. Then reading
the layout *is* reasoning about the idea.

## Examples

- **Minard's map of Napoleon's march.** Width maps to army size, position to
  geography, and the lower chart to temperature on the retreat. All three
  relations hold, and none is added.
- **Beck's London Tube map.** It keeps the order of the stations and the
  interchanges, and drops the geography. But even spacing still reads as
  distance: some riders take a train between stations that are a short walk
  apart. A dropped relation is still implied unless the form shows that it
  was dropped. The map accepts this cost for a rider who needs the order and
  the changes.
- **The periodic table.** Position reflects chemical properties so faithfully
  that its gaps predicted elements that nobody had found yet.

## Counterexamples that the claim explains

- **The Spore archetype ring.** Stone Librande's first diagram of Spore's
  archetypes put them on a ring. The data was a spectrum, with the two
  extremes at opposite ends. The ring told readers that the ends met, which
  is false. A 180° fan, and then vector coordinates, fixed it (GDC 2010).
- **The Columbia shuttle slide.** A NASA briefing slide on the foam strike
  had six levels of hierarchy, and a key engineering detail sat in small type,
  deep in that hierarchy. Edward Tufte's analysis, which the Columbia Accident
  Investigation Board included in its report, shows the problem: the slide's
  hierarchy told readers that the detail was minor. The layout reflected a
  relation that was false.

## What it does not say

The claim does not say which relations matter. That depends on the reader
and on what they will decide. [Compression given the prior](02-compression-given-the-prior.md)
covers that half: the relations that matter are the ones that the reader's
questions need.
