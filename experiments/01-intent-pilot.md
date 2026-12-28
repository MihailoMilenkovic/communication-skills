---
kind: experiment
title: Does an intent card help an agent decide as the owner did?
status: done
question: Does an agent with a plan and an intent card match the owner's recorded decisions on at least 2 more of 10 items than an agent with the plan alone?
---

# The Intent Pilot

## Verdict

**Fail by the pass rule, and not a clean test.** The agent with the plan and the
card did not beat the one with the plan alone (7 and 7 of 10). The one with only
the card scored 9. But the agents were not blind (see "Contamination").

## Method

The plan and the decisions are those of a private app, so the data is not here.

- **Test set.** Ten situations where the owner made a recorded decision after
  the plan's first version: decisions that were reversed or replaced, new
  decisions, and choices between features. Each has fixed options.
- **The card.** A fresh agent wrote the intent card from the first version of
  the plan, and was told to read nothing else.
- **Pass rule**, written before any run: the plan and the card match the owner on
  at least 2 more items than the plan alone.
- **Arms.** Plan only; plan and card; card only. One fresh Claude Sonnet agent
  for each, one run each. Scoring compared the chosen options with the owner's.

## Results

| | Plan only | Plan and card | Card only |
|---|---|---|---|
| Decisions like the owner's, of 10 | 7 | 7 | 9 |

The first two arms differ on two items, one each way. Sign test p = 1.0.

## What the results suggest

These are suggestions, not findings, because of the contamination below.

- **The plan's stale decisions misled both plan arms.** Three items were decisions
  that the owner later reversed, and the plan-only arm followed the original on
  all three. When a decision changes, its old text pulls an agent the wrong way.
  This is the staleness measure of the [closure graph](../theory/04-closure-graph.md).
- **The card carried one stale rule too.** It copied a specific decision
  ("anything unfinished needs an explicit choice") as a constraint, so every arm
  missed that item. The card should hold values ("the list stays honest, with no
  daily chore"), not a specific rule that the owner may change.
- **The card alone did best.** With fewer specifics, the agent decided from
  priorities and taste, which held when the specifics changed. This supports
  [intent as a generator](../theory/06-intent-as-a-generator.md), but one run
  cannot show it.

## Contamination

The agents also received the owner's standing instructions, and those of a tool
that describes the finished app. So some answers were in their context, although
all three arms still missed one of those items.
