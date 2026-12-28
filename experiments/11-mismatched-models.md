---
kind: experiment
title: What does a message cost, and what goes wrong, when the reader's context is not the one the writer assumed?
status: done
question: With one language model at both ends and a different context at each end, how many bits does a message need, how often is it read wrong, can the receiver tell, and which repair is cheapest?
---

# Mismatched Models

[Compression given the prior](../theory/02-compression-given-the-prior.md)
treats the reader's prior as known to the writer. This experiment measures
what happens when it is not. The design below was written and committed before
the first run. A trial on two other scenes then fixed two settings, before any
scene below was run: the example messages in the prompt, because without them
the model wrote fragments, and 100 drawn messages in place of 200, for time.

**Added after the first commit, before any scene ran.** A smaller
demonstration for our video (13 messages, SmolLM2-360M) gave its result first:
13 of 13 messages arrived with the same context and 0 of 13 with another, even
when one word differed. That raises two questions that the first design did not
answer. Is this about communication, or only about a code with no redundancy?
And how often is a wrong reading one that a receiver would accept? The code
with gaps, the ladder of spare bits, the stricter rule and the judge below, and
predictions 10 to 12, were added for them. The arithmetic decoder also reads
coin tosses after the last bit, as in the demonstration, in place of zeros.

## Setup

One small language model plays both people, so the only difference between
them is the text that each has read. It runs on the CPU with fixed seeds. The
main model is Qwen2.5-0.5B, and SmolLM2-360M repeats everything. Both people also
share three example messages, so that the model knows what a message looks like.

**Messages.** 42 everyday [scenes](data/11-mismatched-models/items.json), 14
each from work, family and instructions, each with 3 messages: 126 in all. We
wrote them by a rule before any model saw them: a sentence that both people
know, one fact that the sender knows, and three messages of at most a dozen or
so words that follow from the fact and do not repeat it.

**Receivers.** The sender always knows the scene and the fact.

| Receiver | What they have in mind |
|---|---|
| same | the scene and the fact |
| reworded | the scene and the same fact in other words |
| lacks | the scene only |
| stale | the scene and an old or wrong version of the fact |
| other | the next scene of the same kind, with its fact |

**Codes.**

- *Arithmetic coding*, the best code when both ends agree. The sender codes
  with their own context, and the receiver decodes with theirs, for real.
- *The robust code* of Braverman and Juba (2019, Theorem 7): both ends share a
  dictionary of random bit strings, the sender says the first b bits of the
  message's string, and the receiver takes the message most probable to them
  that fits. It fails when a *rival*, a message at least as probable to the
  receiver, starts with the same bits. We do not search for rivals. We
  estimate their number from 100 messages drawn from the receiver, and compute
  the chance of failure from that number.

- *Plain text with gaps*, the nearest to how people save words. The sender
  leaves out each word that is their own first guess and that they are sure
  enough of. The receiver fills each gap with their own first guess. Every word
  that is sent arrives, as in speech.
- *Plain text*, 8 bits for each letter. The words always arrive, whatever the
  receiver has in mind.

**The rule for "fluent and plausible"**, for a wrong reading of the arithmetic
code. It must have an end and at least two words. Its surprise for each token
must be no higher than for 95% of the real messages, with no context (fluent)
and with the receiver's own context, against real messages in the sender's
context (plausible). Because a low surprise is not the same as good sense, a
blind judge also reads them. The judge is one fresh Claude Sonnet agent, and it
gets the first message of each scene as each of the four mismatched receivers
read it, mixed with the 42 real messages, in random order. It sees what the
receiver has in mind and the text, and answers for each: could somebody really
have sent this in this situation?

**Uncertainty.** Every interval is a 95% bootstrap interval that resamples
whole scenes, 10,000 times, because the messages of one scene are not
independent.

## Predictions

Each can fail. "Gap" is log2 of the sender's probability for the message over
the receiver's.

| # | Prediction |
|---|---|
| 1 | The missing fact makes a message cheaper: with the fact shared, it costs at least 20% fewer bits than for the receiver who lacks it. |
| 2 | Arithmetic coding is exact for the same context, at most 20% exact for the reworded fact, and at most 5% exact for the other three. |
| 3 | At least 80% of the wrong readings are fluent: the message ends, and its surprise for each token, with no context, is within the range of 95% of the real messages. |
| 4 | The receiver cannot tell: a wrong reading looks as probable to its receiver as a right one looks to its own (area under the curve between 0.35 and 0.65). |
| 5 | The extra bits that the robust code needs grow one for one with the gap (slope 0.8 to 1.2), and never exceed the theorem's gap + log2(1/error) + 1. |
| 6 | A wrong belief is worse than none: the message costs the stale receiver more than the one who lacks the fact, for at least 60% of the messages. |
| 7 | When the sender does not know whether the receiver lacks the fact or has the old one, a check back is the cheapest way to at most 1% unnoticed errors. It beats a fixed margin, and it beats stating the fact first. |
| 8 | Stating the fact first costs more than coding for the receiver who lacks it when one message follows, and less when three follow. |
| 9 | "Within a factor alpha for every message", the theorem's assumption, does not describe two real contexts: in most scenes the largest gap in 50 messages is more than twice the mean gap. |

| 10 | The total failure belongs to arithmetic coding. With the fact only reworded, the robust code with 7 spare bits arrives for at least 80% of the messages, where arithmetic coding is at most 20% exact. |
| 11 | A code with gaps fails gradually. When the sender leaves out what they are at least 50% sure of, the receiver who lacks the fact still gets at least 90% of the tokens right. |
| 12 | At least half of the wrong readings are fluent and plausible by the rule, and the judge accepts at least half. |

A mixture of four receivers (same, lacks, stale, other) costs at most 2 bits
more than the code for the right one. That is a theorem, so we report the
number and count it as no prediction.

## The repairs, compared

All aim at 1% unnoticed errors, and count the bits in both directions.

| Repair | What the sender does |
|---|---|
| Margin | Codes for their own context and adds the same number of bits to each message |
| Write for the one who lacks it | Codes for the scene only, and adds a margin |
| Cover all | Codes for the hardest of the receivers they can imagine, and adds a margin |
| State the fact first | Sends the fact, coded for the scene only, then the message |
| Check back | Codes for their own context with a margin of 7 bits. The receiver answers with 8 bits about what they read. If it does not match, the sender adds 8 bits, and so on |

## Results

`task mismatch:run` makes the raw numbers, and `task mismatch:report` computes
these. Intervals are 95%.

| # | Prediction | Qwen2.5-0.5B | SmolLM2-360M | Verdict |
|---|---|---|---|---|
| 1 | The shared fact saves at least 20% | 6.2% [4.3, 8.1] | 7.5% [6.3, 8.8] | **Failed** |
| 2 | Arithmetic coding: exact with the same context, almost never with another | 100% and 0% | 100% and 0% | Held |
| 3 | At least 80% of wrong readings are fluent | 90% [88, 93] | 93% [91, 95] | Held |
| 4 | A wrong reading looks as probable as a right one (area 0.35 to 0.65) | 0.36 [0.32, 0.41] | 0.44 [0.39, 0.48] | Held, barely in the first model. Wrong readings look slightly *more* ordinary than right ones |
| 5 | Extra bits grow one for one with the gap, under the bound | slope 0.95 [0.92, 0.97], never above | 0.94 [0.90, 0.98], never above | Held, but see the limits |
| 6 | The stale receiver costs more than the one who lacks the fact, for 60% or more | 34% [25, 44] | 29% [21, 37] | **Failed**, and the reverse holds |
| 7 | A check back is the cheapest repair | 61.4 bits; the best is 52.0 | 59.9; the best is 50.1 | **Failed** |
| 8 | Stating the fact first pays when three messages follow | 16 bits dearer for each message | 16 bits dearer | **Failed**. It pays after 18 and 15 messages |
| 9 | The largest gap is over twice the mean gap in most scenes | 98% or more | 100% | Held |
| 10 | Reworded fact, 7 spare bits: at least 80% arrive | 99.9%; 95.8% guaranteed | 100%; 98.4% guaranteed | Held |
| 11 | Text with gaps: at least 90% of the tokens right without the fact | 99.2% [98.6, 99.6] | 99.1% [98.5, 99.7] | Held |
| 12 | At least half of the wrong readings are plausible | rule 88% [85, 91]; judge 58% [51, 65] | rule 87% [84, 89]; not judged | Held |

### What a message costs

Bits for each message; the mean message has 39.5 characters, 316 bits as plain
text.

| | same | reworded | stale | lacks | other | no scene |
|---|---|---|---|---|---|---|
| Qwen2.5-0.5B | 45.5 | 45.8 | 46.8 | 48.5 | 56.3 | 55.4 |
| SmolLM2-360M | 44.0 | 44.1 | 45.5 | 47.6 | 53.6 | 53.2 |

The missing fact is worth about 3 bits out of 48. Most of the saving over plain
text is the language that both sides share, not the situation. A few messages
carry the effect: "The examiner said my parking was perfect" costs 20 bits less
once you know that Mila took a driving test. For a quarter of the messages in the
first model the fact did not help at all.

A mixture of four receivers came within 0.3 and 0.8 bits of the code for the
sender's own context, where the theorem allows 2. It needs both sides to know
the mixture.

### Is the failure about communication, or about the code?

Mostly about the code. This is the share of the messages that arrive with the
robust code, when the sender uses the bits of their own context plus some spare
bits (Qwen2.5-0.5B). The first number is our estimate, and the second is what the
theorem guarantees.

| Spare bits | same | reworded | stale | lacks | other |
|---|---|---|---|---|---|
| 0 | 98% / 49% | 93% / 45% | 88% / 33% | 70% / 27% | 29% / 8% |
| 3 | 100% / 91% | 99% / 79% | 97% / 67% | 85% / 50% | 42% / 18% |
| 7 | 100% / 99% | 100% / 96% | 100% / 93% | 95% / 77% | 60% / 34% |
| 15 | 100% / 100% | 100% / 100% | 100% / 100% | 100% / 98% | 91% / 66% |
| 30 | 100% / 100% | 100% / 100% | 100% / 100% | 100% / 100% | 100% / 99% |
| *Arithmetic coding* | *100%* | *0%* | *0%* | *0%* | *0%* |

Arithmetic coding fails as completely for a reworded fact as for another story,
because it needs identical numbers, not similar beliefs. A robust code of nearly
the same length fails in proportion to the real distance. Plain text has 270 spare
bits, and its words always arrive.

Text with gaps fails in another way: one word at a time. When the sender leaves
out what they are at least 30% sure of (15% of the letters), the receiver who lacks
the fact restores 82% of the messages exactly, and 97% of the tokens. The errors
look like the ones that people make:

| Sent, with the gap in brackets | Read |
|---|---|
| Do we still have her spare [key]? | Do we still have her spare room? |
| Set it twenty [degrees] lower than the recipe. | Set it twenty minutes lower than the recipe. |
| Let's call the second person on the [list]. | Let's call the second person on the phone. |
| How much does he [weigh] now? (SmolLM2) | How much does he cost now? |

### Can the receiver tell?

- **Not from how likely it looks.** See prediction 4.
- **From the length of the code, almost always.** When the receiver packs what
  they read and compares it with the bits that arrived, 99% of the wrong readings
  do not match. This check needs a whole message with known ends and a code with
  some slack. A code with no waste would not have it.
- **A person sees less than the rule but more than nothing.** The blind judge
  accepted all 42 real messages and 97 of the 168 wrong ones: 45% for the reworded
  receiver, 60% stale, 71% lacks, 55% other. The rule accepted 88%, so a low
  surprise is a poor test of good sense. ([input](data/11-mismatched-models/judge-input.txt),
  [answers](data/11-mismatched-models/judge-answers.json))

### Which repair is cheapest

Bits for each message at 1% errors or fewer, when the receiver lacks the fact or
has the old one.

| Repair | Qwen2.5-0.5B | SmolLM2-360M |
|---|---|---|
| Write for the one who lacks it | **52.0** | **50.1** |
| Margin (10 and 9 bits) | 56.0 | 53.5 |
| Cover all four receivers | 57.5 | 54.5 |
| Check back | 61.4 (0.01% errors) | 59.9 (0.01%) |
| State the fact, shared by 3 messages | 68.0 | 66.0 |
| State the fact, 1 message | 106.1 | 103.0 |

These use the estimated number of rivals. With the guaranteed numbers the margin
needs 16 and 15 bits, writing for the one who lacks it 9 and 7, and the order of
the first two and the check does not change.

**Not planned.** The gap in this comparison is small, 1 to 3 bits, so a fixed 15
bits for the check is dear. We looked again with a receiver who may be any of
same, lacks, stale and other. The margin then needs 66.0 and 60.5 bits, and the
check 63.2 and 61.2, or 60.4 and 58.6 with no margin before it. So the check
about breaks even or wins once the sender does not know how far away the
receiver is, with about a sixth of the errors or less. We chose this comparison after
we saw the result, so it is a hypothesis.

What the sender believes against what is true, with a margin of 7 bits
(Qwen2.5-0.5B):

| Written for | Bits | Errors if the receiver is same | lacks | stale | other |
|---|---|---|---|---|---|
| same | 53.0 | 0.0% | 4.9% | 0.2% | 40.1% |
| lacks | 56.0 | 0.2% | 0.0% | 0.1% | 20.6% |
| stale | 54.3 | 0.0% | 1.7% | 0.0% | 32.9% |
| other | 63.9 | 0.0% | 0.0% | 0.0% | 0.0% |

Writing for the one who lacks the fact costs 3 bits more. It removes nearly all
of the errors for the first three receivers, and half for the last.

## Limits

- **The robust code is computed, not run.** The number of rivals is an estimate.
  We checked it with 1,000 fresh draws for 18 messages: 15 were within 1 bit, all were
  within 2, and the run's count was on average 0.3 bits too low. The guaranteed
  numbers do not use the estimate.
- **Prediction 5 is partly built in.** The bits needed and the gap both use the
  receiver's probability of the message, so a slope near 1 was likely.
- **Bits are not understanding.** The fact costs 60 bits to send and saves 3 for
  each message. A person states a fact so that the other can act on the
  message, and no number here measures that.
- **We wrote the scenes**, and an AI model wrote their words. They were fixed
  before any run, but another writer could make facts that matter more.
- **Two very small models.** They use context weakly. A better model would save
  more from the fact, so predictions 1 and 8 may come out differently.
- **One judge, one run**, on one model's readings.
- **A repair of the data.** SmolLM2 showed its own end mark in the stored
  texts. We removed it from the texts and from the count of letters. No
  probability changed.
- **A person is not a probability distribution over messages.** Nobody has
  measured these gaps between two people.
