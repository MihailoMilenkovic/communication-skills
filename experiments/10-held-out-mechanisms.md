---
kind: experiment
title: Do the six mechanisms explain praised examples that the theory was not built from?
status: done
question: For 20 praised and 5 failed explanations outside the catalogue, how many does a blind judge find the six mechanisms explain, and what is left over?
---

# Held-Out Mechanisms

The test that the [mechanism judge](09-mechanism-judge.md) could not be: the
six mechanisms were revised after that run, so they need examples they were
not revised to fit.

## Method

On 2026-12-25:

1. A fresh Claude Sonnet agent, with no files and no theory, listed 20 widely
   praised and 5 widely cited failed explanations from many domains, with
   everything in the catalogue excluded, and said in plain words why each
   works or fails ([the list](data/10-held-out-mechanisms/items.json)).
2. A second fresh agent got the six mechanisms and the list
   ([its input](data/10-held-out-mechanisms/judge-input.txt)) and rated each
   mechanism 0, 1 or 2 (a main reason it works, or the one it breaks), and
   named any main reason that none captures
   ([its ratings](data/10-held-out-mechanisms/ratings.json)). One run each.

## Result

| Prediction of the [six mechanisms](../theory/00-six-mechanisms.md) | Result |
|---|---|
| Each praised example uses at least three mechanisms as a main reason | **12 of 20.** Every one uses at least one; 6 use two, 2 use one. |
| Each failure breaks at least one | **5 of 5** |

Main reasons by mechanism, praised examples: M0 reach 5, M1 fidelity 9,
M2 basis 16, M3 rate 11, M4 generator 3, M5 held-out test 8.

The judge named a main reason outside the six for 11 of the 25:

| Leftover | Examples |
|---|---|
| The artifact acts for the reader: it replaces understanding with a lookup, a forced order or a runnable sample | WHO surgical checklist, Broselow tape, airline QRH, Stripe docs |
| The sender's credibility | Feynman's O-ring demonstration, K&R |
| The content is wrong, however well shown | USDA food pyramid |
| Timeliness; intrinsic motivation; tested recipes; indexing by the reader's goal | Outbreak simulation, Super Mario World 1-1, Mastering the Art of French Cooking, Git man pages |

## What it shows

- Basis (M2) is the mechanism that most praised examples share; generator
  (M4) is the rarest.
- The largest gap is a kind of artifact that the theory does not model: a
  **performance aid** that lets the reader act correctly without rebuilding
  the idea. The theory assumes that the goal is the reader's model. For a
  checklist or a dosing tape, the goal is the reader's action.
- Credibility and truth of content are outside an explanation's form. A
  faithful map of a wrong idea is still wrong.

These stay open in the theory; adding a mechanism to fit them would repeat
the fitting that made the first judge's run unusable as a test.
