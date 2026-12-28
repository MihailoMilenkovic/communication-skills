---
kind: catalogue
title: "Cooking for Engineers recipe tables"
links:
  - https://web.archive.org/web/20261223052313/https://www.cookingforengineers.com/
patterns:
  - patterns/01-structure-copies-the-domain
---

# Cooking for Engineers recipe tables

**What it is.** The recipe format of Michael Chu's site Cooking for Engineers.

**Structure.** The ingredients are rows on the left. Each operation spans the
rows that it combines, and its result feeds the next operation to its right.

**Why it works.** A recipe is an in-tree: inputs combine into steps, and steps
into one result. A tree drawn as this table has no crossing lines, and
reading left to right is reading in time.
