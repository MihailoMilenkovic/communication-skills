---
kind: experiment
title: Does a reader understand a picture better when it was drawn with the skill?
status: done
question: When a small AI model answers questions from each picture of experiment 18, does it get more right answers from the pictures that were drawn with the skill?
---

# Understanding the Pictures

[Experiment 18](18-visualization-skill-again.md) asked which picture a judge would rather get. The
skill promises something else: that people understand the picture. This test measures that.

## Method

On 2026-12-28, for each of the fourteen requests of experiment 18 that asked for a picture:

1. Claude Opus saw only the request and the data, and wrote five questions with their right answers:
   the main point, and four that the people who see the picture would have.
2. Claude Haiku saw one picture at a time and answered from it alone, or said that it couldn't tell.
   It saw all 84 pictures twice, 1000 pixels wide and 390 pixels wide, as on a phone.
3. Claude Sonnet marked the answers. It didn't know which picture used the skill.

## Results

| Right answers | With the skill | Without |
|---|---|---|
| All | 386 of 420 | 374 of 420 |
| The main point | 65 of 84 | 58 of 84 |
| Large pictures | 196 of 210 | 189 of 210 |
| Phone-sized pictures | 190 of 210 | 185 of 210 |

By request, the skill was ahead in 7, level in 6 and behind in 1. All questions and answers are in
[the results](data/19-understanding-the-pictures/results.json).

## What we saw

- **A small lead for the skill.** For large pictures it is 3.3 points. When the requests are drawn
  again at random, 95% of the results lie between 1.0 and 6.2. For phone-sized pictures it is 2.4
  points, between -2.9 and 7.6, so there it can be chance.
- **Exceptions were easier to get** in two charts: a broken meter, and the school holidays.
- **An organization chart did worse.** At phone size, the reader mistook who reports to whom.

## Limits

- **The reader is an AI model, and it can take its time.** The test doesn't show what a person gets
  in a few seconds.
- **The questions were easy.** Nine of ten answers were right without the skill, which leaves little
  to improve.
- **Questions, readers and marks all come from Claude models.**
