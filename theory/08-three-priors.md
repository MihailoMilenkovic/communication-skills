---
kind: theory
title: A writer works from a guess at the reader's prior, and the guess has a price
links:
  - https://dspace.mit.edu/handle/1721.1/62817
  - https://arxiv.org/abs/1811.08976
  - https://doi.org/10.1109/TIT.1973.1055037
  - https://doi.org/10.1037/10096-006
  - https://doi.org/10.1086/261651
  - https://gwern.net/doc/psychology/cognitive-bias/illusion-of-depth/1990-newton.pdf
  - https://doi.org/10.1037/xge0001213
experiments:
  - experiments/11-mismatched-models
predictions:
  - A writer who is told that the reader may lack a fact writes a longer message, and the extra length grows with the number of readings that the fact excludes, not with the length of the fact.
  - Readers who misread a short message rate their confidence as high as readers who read it right.
  - One question back that makes the reader say what they understood removes more errors than the same number of words added to the message, when the writer does not know the reader.
  - The same question back is wasted effort when the writer and the reader share nearly everything, and adding a few words does better.
  - Writers who are asked to write for the reader who knows least make fewer errors with a mixed audience, at a small cost in length, than writers who are asked to write for the typical reader.
---

# Three Priors

## The claim

[Compression given the prior](02-compression-given-the-prior.md) says: send
what the reader lacks. That sentence treats the reader's prior as known. It is
not. Three priors are at work, and the writer can see two of them:

| | Whose prior | Can the writer see it? |
|---|---|---|
| **Mine** | what I know | Yes, and I cannot switch it off |
| **Yours** | what you know | No |
| **My guess at yours** | what I think you know | Yes, and it is easily mistaken for yours |

The message is made short for the guess and is read with the real thing. The
two errors in the guess do not cost the same:

| The guess | The message is | What happens | Who notices |
|---|---|---|---|
| I think that you know more than you do | too short | You fill the gap with what is most likely *to you* | Often nobody |
| I think that you know less than you do | too long | You read what you know already | You do |

## What is proved

These hold for one message out of a list, two probability distributions over
the list, and a shared "dictionary" in which each phrase fits several
messages. The [survey](../sources/mismatched-priors/README.md) has the exact
statements.

- **The price is a logarithm.** If no message is more than alpha times as
  likely to one side as to the other, about 2 log2(alpha) extra bits remove
  every error (Juba, Kalai, Khanna and Sudan, 2011), and that cannot be much
  improved. If an error of e is acceptable, log2(alpha) + log2(1/e) + 1 is
  enough (Braverman and Juba, 2019).
- **Only one direction needs the margin.** The second proof asks only that the
  message is not much *less* likely to the reader than to the writer.
- **A misreading looks right to the reader.** A reader who takes the most likely
  message that fits the words, and is wrong, has chosen one that is at least as
  likely to them as the truth. This follows from the definition. The reader
  cannot find the error by asking "is this likely?".
- **Not seeing the reader's knowledge can be free**, in long messages, when both
  sides know how the two kinds of knowledge are related (Slepian and Wolf,
  1973). What the writer needs is not the reader's knowledge but its *distance*.

## What our experiment shows

[Mismatched models](../experiments/11-mismatched-models.md) used a small
language model at both ends, with different contexts and 126 everyday
messages.

| Finding | Numbers (two models) |
|---|---|
| A message coded for one mind and read by another was never exact, even when the only difference was the wording of one fact | 0 of 126, for each of four receivers, in both models |
| That total failure belongs to a code with no spare bits and exact numbers. A robust code of nearly the same length mostly arrives | With 7 spare bits on 45: 95% and 96% arrive when the reader lacks the fact (at least 77% and 78% guaranteed) |
| The extra bits grow with the distance between the two minds for that message | Slope 0.95 and 0.94 bits for each bit of distance |
| Words left out are filled from the reader's own context, and the result can read well | "Do we still have her spare [key]?" became "her spare room?" |
| Wrong readings often pass | A blind judge accepted 97 of 168 wrong readings, and all 42 real messages |
| Writing for the reader who lacks the fact is the cheapest repair | 3 bits more, and nearly no errors for the readers who know more |

Three results went against us, and the theory follows them:

- **A check back is not always worth it.** With a small distance, a few spare
  words were cheaper. The check came out about even or ahead only when we let
  the receiver be very far away, and we looked at that case after the fact.
- **Stating the missing fact first is dear.** It paid only after 15 to 18
  messages about that fact. This counts bits, not whether the reader can act.
- **An old belief about the right subject is nearer than no belief.** The
  message cost less for the reader with the old fact than for the one with
  none, for about 7 of 10 messages. This is about getting the words across. It
  does not say that the reader gives up the old belief, so the advice to name a
  misconception stands on its own [evidence](05-verification.md).

## What follows for a writer

| Situation | Do this | Rests on |
|---|---|---|
| Always | Keep "what I think they know" apart from "what I know", and write the guess down, for example in a reader card | The curse of knowledge (Camerer and others, 1989; Newton, 1990) |
| Several readers, or you are not sure | Write for the one who knows least among those you must reach. It costs the others a little, and saves the first from guessing | Theorem and experiment |
| You could leave out a word because it is obvious | Ask to whom. Leave it out only if the reader would fill the gap with the same word | Experiment |
| You know the reader well | A few spare words are enough. Do not ask for a check | Experiment |
| You do not know how far away the reader is | Ask them to say back what they understood. "Is that clear?" does not test it, because a misreading feels clear | The first half is a hypothesis; the second follows from the definition of the reader above |
| You will write about one fact many times | State the fact once, first. For one short message, put what is needed in the message | Experiment, for cost only |

Where this meets the [six mechanisms](00-six-mechanisms.md):

| Mechanism | What changes |
|---|---|
| M3, send only what they lack | "What they lack" is a guess. Add a margin that grows with your doubt |
| M2, the simple view | The terms are a code. They work only if both sides have them, and a near match can fail like no match when the code has no slack |
| M5, test it on a new case | The test is also a repair: it is the only step that brings the reader's real prior back to the writer |

M0, M1 and M4 are not touched by this evidence.

## Where the analogy stops

- **People are not arithmetic coders.** Their messages are words, and words
  arrive. Language has a great deal of slack: our messages were 316 bits as
  text and about 45 to a model. So "one different word and nothing arrives" is
  true of the code and false of people. What carries over is the gradual kind:
  a gap filled with the reader's own guess.
- **Nobody has measured the distance between two people** in bits, and the
  theorem's assumption, one factor for every message, did not describe even two
  contexts of one model: the largest distance was far above the typical one.
- **The dictionary is assumed.** The theorems give both sides one shared list of
  what each phrase can mean. Two people's dictionaries also differ.
- **A person can notice more.** They see a face, know the writer, and ask.
  Studies still find that listeners overrate their understanding: with a shared
  language they were right 44% of the time and believed 85% (Lau, Geipel, Wu and
  Keysar, 2022).
