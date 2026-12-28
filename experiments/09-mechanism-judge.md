---
kind: experiment
title: Do five mechanisms explain the patterns and tactics, by a blind judge?
status: done
question: When a blind judge rates every pattern and tactic against five mechanisms, how many rules does a mechanism derive, and what explains the rest?
---

# Mechanism Judge

## Method

On 2026-12-25 a fresh Claude Sonnet agent got only
[the input](data/09-mechanism-judge/input.txt): one line for each of five
mechanisms (fidelity, basis, rate, generator, held-out test), and the shape
of each of the 25 patterns and the text of each of the 26 tactics. It did not
see the repository or the intended mapping. For each rule and mechanism it
rated 0 (unrelated), 1 (consistent) or 2 (the rule follows from it). For each
rule with no 2 it named the reason that lies outside the five.
[Its ratings](data/09-mechanism-judge/ratings.json). One run, no repeat.

## Result

| | Rules |
|---|---|
| Derived by at least one mechanism | 28 of 51 (55%) |
| Derived by M1 / M2 / M3 / M4 / M5 | 6 / 12 / 8 / 2 / 3 |
| Outside all five | 23 |

The judge's reasons for the 23, grouped:

| Group | Rules | Example reason |
|---|---|---|
| Reach and engagement | 8 | "distribution: the design must be seen"; "motivation and ownership"; "vivid names aid recall" |
| A wrong prior | 2 | "prior wrong beliefs must be confronted to change" |
| The writer's own compression | 3 | "focus forces the author to know the purpose" |
| An object kept across time; contrast | 4 | "perceptual object tracking"; "extremes let readers interpolate a range" |
| Other | 6 | "learners need instances to ground abstractions"; "version tracking of traveling copies" |

## What changed

The theory now has six mechanisms: M0 reach is new, M1 covers relations
across time, M3 covers a prior that is wrong, and the writer's own
compression is a section of its own. A new principle, "reach the reader",
explains the tactics that had none.

## Limits

The revision was fit to these 23 reasons, so this judge's ratings cannot
test it. The test is a new judge on rules and examples that the revision did
not see.
