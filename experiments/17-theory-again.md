---
kind: experiment
title: Do the two checks of the six mechanisms hold when they are repeated?
status: done
question: When a judge rates the 51 rules and the 25 explanations five times from scratch, how much do its answers agree, and do the earlier numbers hold?
---

# The Checks of the Theory, Repeated

The [mechanism judge](09-mechanism-judge.md) and the
[held-out mechanisms](10-held-out-mechanisms.md) ran once each, and the first
one used five mechanisms. The theory has six.

## Method

On 2026-12-28 Claude Opus, with no files and no context, rated the same 51
rules and the same 25 explanations against the six mechanisms: 0, 1 or 2,
where a 2 means that the rule follows from the mechanism, or that the
mechanism is a main reason that the explanation works. It did each list five
times, in separate sessions ([rules](data/17-theory-again/rules.json),
[explanations](data/17-theory-again/explanations.json)). The numbers below
count what at least three of the five runs found.

## Result

| | One run, Claude Sonnet | Five runs, Claude Opus | Each run |
|---|---|---|---|
| Rules that follow from a mechanism | 28 of 51, with five mechanisms | 33 of 51 | 32, 34, 31, 35, 32 |
| Praised explanations with three or more main mechanisms | 12 of 20 | **0 of 20** | 1, 0, 0, 1, 0 |
| Praised explanations with two or more | 18 of 20 | 16 of 20 | 16, 13, 16, 16, 15 |
| Failures that break at least one | 5 of 5 | 5 of 5 | 5 in each |
| Explanations with a main reason outside the six | 11 of 25 | 10 of 25 | 10, 11, 9, 8, 10 |

## What it shows

- The five runs agree with each other, so chance explains little of it.
- The prediction that a praised explanation uses three mechanisms fails. Two
  is usual.
- The gaps stay: aids that work without being understood, the credibility of
  the sender, and content that is wrong.

## What it does not show

- The judge and the wording of the task both changed, so the drop from 12 to
  0 can come from a stricter judge.
- Five runs of one model share its habits. No person has rated the lists.
