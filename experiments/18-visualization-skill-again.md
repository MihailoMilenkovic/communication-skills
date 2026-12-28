---
kind: experiment
title: Does the skill for visualizations help when the same model draws without it too?
status: done
question: When Claude Opus draws sixteen requests three times with the skill and three times without it, which picture would a judge rather get, and where does the skill lose?
---

# The Skill for Visualizations, Tested Again

[Experiment 15](15-visualization-skill.md) had one drawing for each request, by a small
model. This one repeats each drawing, uses a large model, and lets the judge say that there is no
real difference.

## Method

On 2026-12-28 Claude Opus 5.6 drew sixteen requests, three times with
[the skill](../skills/clean-data-visualization/SKILL.md) and three times without it. Fourteen asked for a
picture, and two for an animation. The skill had never been improved on three of the requests.
Another session of the same model compared each pair twice, with the order swapped, and didn't know
which picture used the skill. It could answer "same".

The pictures without the skill come from an earlier round, except for the three new requests.

## Results

| Votes | With the skill | Without | Same |
|---|---|---|---|
| Ten requests that the skill was improved on | 22 | 17 | 21 |
| Three that were new one round earlier | 6 | 4 | 8 |
| Three new ones | 10 | 6 | 2 |
| All 96 | 38 | 27 | 31 |

[All votes](data/18-visualization-skill-again/votes.json), and
[the first drawing of each picture](data/18-visualization-skill-again/pairs.json).

| Pairs, by more votes | With the skill | Without | No clear winner |
|---|---|---|---|
| 42 pairs of pictures | 14 | 14 | 14 |
| 6 pairs of animations | 4 | 1 | 1 |

## What we saw

- **For pictures it's a draw.** The lead of the skill in the votes comes from the animations.
- **The main point is easier to see** in its pictures: 46 votes to 7. Its titles help more: 25 to 3.
  Where the point was clearer, the judge preferred its picture 29 to 8. Everywhere else it never won,
  and lost 16 times.
- **It loses on the floor plan,** where its dimension lines cross the room, and on a chart for
  people who walk past, where it adds more than they can read.
- **It isn't cleaner:** 30 votes to 27.
- **The model already draws well.** It does most of what the skill asks for without reading it.

## Limits

- The judge and the drawer are the same model, so the skill may teach what that model likes.
- The judge preferred the picture that it saw second more often, 41 to 24. Each pair was shown in
  both orders, so this doesn't favour a side.
- No person has judged the pictures.
- The judge said which picture it would rather get. That isn't the same as understanding it faster,
  which is what the skill is for.
