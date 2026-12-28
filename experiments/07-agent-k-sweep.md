---
kind: experiment
title: Where is an agent's knee on one design's rate-distortion curve?
status: planned
question: When one design is written at 1 to 8 main ideas, how does a fresh agent's error on held-out questions fall with the number of ideas and with the tokens it reads?
---

# Agent k-Sweep

## Method

From [verification](../theory/05-verification.md), "To find a reader's knee":

1. Write the plan of one app at k = 1 to 8 main ideas. Each version
   extends the one before; the exceptions and decisions come last.
2. Write 10 held-out questions from the plan's recorded decisions, which no
   version answers word for word.
3. Give each version to a fresh agent with the questions; a blind judge
   grades the answers.
4. Plot the error against k and against the tokens read.

The model predicts a knee at a larger k than a person's
([human k-sweep](08-human-k-sweep.md)). Paid: one run for each k. It waits
for the owner's approval.
