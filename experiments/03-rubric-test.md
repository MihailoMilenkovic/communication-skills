---
kind: experiment
title: Is the rubric usable on a known good work?
status: done
question: Can a fresh reader score a known good explanation with the rubric, and which items are ambiguous?
---

# Rubric Test

## Method

On 2026-12-25 a fresh Claude agent read the text version of 3Blue1Brown's
"But what is a Neural Network?" (https://www.3blue1brown.com/lessons/neural-networks)
and scored it with the first version of the rubric, with one line of
evidence for each item. Then it said which items were hard or ambiguous.

## Scores

| Item | Score | Evidence |
|---|---|---|
| Clarity | 4 | Terms such as "activation" are defined in place; some, such as "linearly separable", are sent elsewhere |
| Motivation | 5 | It opens with the puzzle: recognizing digits is easy for a brain and hard to describe |
| Novelty | 3 | The interactive parts did not come through in text; many introductions exist |
| Memorable | 4 | "13,002 knobs and dials", and the "game of hot and cold" image |
| Pin it up | 4 | The single matrix expression for a whole layer |

Average 4.0, no item below 3: it reaches the pass score.

## What the test found

- **Novelty** did not say what to compare against, or whether it meant the
  content or the form.
- **Memorable** and **Pin it up** overlapped: a memorable line is also what
  someone pins up.
- **Pin it up** did not say what it judges: the graphics, the equations, or
  the wish to share.

The rubric now compares novelty with the best other explanation that the
reader would find, ties "memorable" to the idea, and ties "pin it up" to the
artifact itself. A text-only reader also cannot judge a work's interactive
parts, so the owner judges the works in their real medium.
