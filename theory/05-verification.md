---
kind: theory
title: A message worked only when the reader can rebuild the idea, and a test shows it
links:
  - https://www.usenix.org/conference/atc14/technical-sessions/presentation/ongaro
  - https://thejournal.com/articles/2015/05/05/watching-videos-does-not-necessarily-lead-to-learning.aspx
  - https://en.wikipedia.org/wiki/Teach-back_method
predictions:
  - A writer's own rating of a document's clarity predicts readers' comprehension poorly.
  - An explanation that states a common misconception and then refutes it teaches more than a clear explanation that ignores it.
  - A design made for understandability, and tested with readers, beats an equivalent design that was not, on a comprehension quiz.
---

# Verification

## The claim

The sender cannot see the reader's model. A message worked only when the
reader can show that they rebuilt the idea:

| Test | The reader | Good for |
|---|---|---|
| Quiz | answers questions | Facts and relations |
| Teach-back | explains it in their own words | Whether the structure arrived |
| Decision reproduction | makes the decision that the sender would make | Intent, and agents |

Health care uses the teach-back method for the same reason: a patient who
says "yes, I understand" often does not.

## The evidence

- **Clear is not enough.** Derek Muller's PhD research found that students
  who watched a clear expository physics video kept their misconceptions and
  became more confident in them. Students learned more from videos that
  stated the misconception and then refuted it.
- **Understandability can be designed and measured.** Diego Ongaro and John
  Ousterhout designed Raft with understandability as its main goal, then
  tested it: in a user study, students learned Raft more easily than Paxos.

## What follows

- Write the test with the message, not after it.
- Give the test to a reader who did not write the message: the writer's
  prior is not the reader's ([compression given the prior](02-compression-given-the-prior.md)).
- Do not ask "is that clear?". A reader who took the most likely reading, and is
  wrong, finds it at least as likely as the truth ([three priors](08-three-priors.md)).
- A test that only repeats the message's wording tests recall. A good test
  asks the reader to apply the idea to a case that the message does not
  mention.

## The test measures distortion

In the model of [compression given the prior](02-compression-given-the-prior.md),
the error on the reader's questions is the distortion. A held-out question,
one that the message does not answer word for word, is the test of a good
compression: a good low-rank model predicts what it did not show
([explanation as dimensionality reduction](07-dimensionality-reduction.md)).

To find a reader's knee, sweep the size:

1. Write the same design at k = 1, 2, ... 8 main ideas, each version an
   extension of the one before.
2. Give each version to a fresh reader of one kind, with the same held-out
   questions.
3. Plot the error against k, and against the words or tokens read. The knee
   is where the curve flattens; the reader's budget may cut it off before.

The model predicts that an agent's knee comes at a larger k than a person's,
and an expert's at a smaller k than a novice's.
