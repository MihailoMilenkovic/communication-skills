---
kind: catalogue
title: "Harry Beck's London Tube map"
links:
  - https://en.wikipedia.org/wiki/Tube_map
  - https://en.wikipedia.org/wiki/Harry_Beck
patterns:
  - patterns/01-structure-copies-the-domain
  - patterns/09-drop-dimensions
---

# Harry Beck's London Tube map

**What it is.** The 1933 diagram of the London Underground, and its
descendants.

**Structure.** Lines at fixed angles, stations at even spacing, and
interchanges as marked joins. It drops the true geography.

**Why it works.** It keeps the relations that a rider needs (which line,
which order, where to change) and drops the ones that a rider does not
(distance and direction). But even spacing still suggests distance, a false
relation that the map accepts for a rider who needs the order and the
changes.
