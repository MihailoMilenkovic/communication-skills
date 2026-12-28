---
kind: theory
title: An explanation is lossy compression, and the best one sits at the reader's point on the rate-distortion curve
links:
  - https://en.wikipedia.org/wiki/Rate%E2%80%93distortion_theory
  - https://en.wikipedia.org/wiki/Minimum_description_length
  - https://doi.org/10.1016/0005-1098(78)90005-5
  - https://arxiv.org/abs/physics/0004057
  - https://doi.org/10.1207/s15326985ep3801_4
  - https://doi.org/10.1086/261651
  - https://stonetronix.com/gdc-2010/
predictions:
  - The same document helps a novice and slows an expert, so its rating flips with the reader's knowledge.
  - Defining a term that the reader already knows lowers the rating of a document without raising comprehension.
  - For one design, the error on held-out questions falls steeply for the first few ideas and then flattens, so the curve has a knee.
  - An expert's knee comes at fewer ideas than a novice's, and an agent's comes at more ideas than a person's.
  - Writers who know the answer underestimate what a reader needs, and leave out steps that the reader lacks.
---

# Compression Given the Prior

## The claim

An idea has more detail than any reader takes in. So an explanation does not
copy the idea: it **drops** most of it on purpose, and keeps what the reader
needs. That is lossy compression, and information theory has the model for
it: **rate-distortion** (Shannon, 1959).

```
idea X  --explanation-->  T (k ideas)  --reader-->  answers to the questions Y
   rate(k)       = what T costs this reader: chunks and seconds for a person, tokens for an agent
   distortion(k) = how wrong the reader's answers to Y are
   prior         = what the reader already knows; only the rest costs anything
```

The best explanation for a reader minimizes the total cost:

> total(k) = price(reader) x rate(k) + distortion(k), with rate(k) no larger
> than the reader's budget.

Its size is the **knee** k\*: the point where one more idea lowers the error by
less than it costs this reader. We use the formula as a model, to choose and
test, not as a number to compute for every page.

## The parts of the model

- **Y, the questions, come from the reader.** The information bottleneck
  (Tishby, Pereira and Bialek, 1999) compresses X while it keeps the
  information about a *relevance variable* Y. For us Y is what the reader
  decides, from their reader card. This says which relations matter, which
  [structure-preserving maps](01-structure-preserving-maps.md) leaves open.
- **The prior is what the reader already has.** Only the part of the idea
  outside it costs rate. An expert's residual is small, a novice's is large.
- **MDL chooses k.** The minimum description length principle (Rissanen,
  1978) gives a two-part code: the k ideas, plus the exceptions that the
  reader must learn one by one. Too few ideas leave many exceptions; too many
  ideas cost more than the exceptions they remove. The best k makes the sum
  of the two parts shortest.
- **The price differs by reader.** A person pays in attention and stops at
  their budget. An agent pays little for each token, but a gap costs it much,
  because it fills the gap with a guess.

[Explanation as dimensionality reduction](07-dimensionality-reduction.md)
gives the geometry: which ideas to keep, and how to test that they are the
right ones.

## What follows

- **The reader is a parameter.** One message has a different cost for each
  reader. Kalyuga, Ayres, Chandler and Sweller (2003) measured this as the
  *expertise reversal effect*: guidance that helps novices hurts experts. In
  the model, an idea that the expert already has lowers no error and still
  costs rate.
- **Elegance is a low knee.** An elegant explanation reaches a low error with
  few ideas, *for its reader*. The periodic table reaches much of chemistry
  with two coordinates, for a reader who knows what an element is.
- **Vocabulary moves the prior.** Once the reader knows a word, each later use
  costs one word instead of its definition. So teach the words first.
- **The writer's prior is not the reader's.** A writer who knows the answer
  cannot easily imagine not knowing it. Camerer, Loewenstein and Weber (1989)
  showed this *curse of knowledge* in an experiment: better-informed people
  could not ignore what they knew when they predicted what others knew.
- **The writer has only a guess at the prior.** This page treats the reader's
  prior as known. [Three priors](08-three-priors.md) drops that: a message
  needs a margin, in proportion to the log of how far the guess may be off.

## Where readers sit on the curve

| Reader | Prior | Price of one more idea | At a gap | Their point |
|---|---|---|---|---|
| Person from the general public | Small | High: thirty seconds to ten minutes of attention | Stops | One to three ideas, concrete first, with the dropped detail marked |
| Expert in the field | Large | High for what they know | Skims, and can miss the new part | Only the residual, in their words |
| Colleague or reviewer | The project, partly | Medium | Asks | The main ideas of the change, then its exceptions |
| AI agent | General knowledge, nothing of this project | Low for each token | Guesses | Many ideas: the main ones and the full list of exceptions, decisions and intent |

```
error
  |\
  | \  the public stops here: their budget binds before the knee
  |  \__ reviewer
  |     \____ expert: their curve starts lower, so it bends sooner
  |          \________ agent: cheap rate, expensive gaps, so it bends late
  +--------------------------------------------> ideas (k)
```

So "give a person less and an agent more" is not a separate rule. It is the
same curve at two prices.

## Two failure modes

| The message | Where it sits | Result |
|---|---|---|
| Too long | Past the knee: it repeats what the reader knows, or goes past their budget | They skim, and miss the new part |
| Too short | Before the knee: it drops what the reader's questions need | They stop, or guess |

## Counterexamples that the claim explains

- **Design wikis.** A complete wiki keeps every detail: the rate is far past
  every reader's knee, and the wiki hides which part each reader needs. Few
  people read it, and fewer as the team grows (Librande, GDC 2010).
- **An expert tutorial for a novice.** A text that skips the steps that its
  writer finds obvious sits before the novice's knee. This is the curse of
  knowledge at work.

## What it does not say

The claim does not say how to know the reader's prior or price. That is what
reader cards are for: who the reader is, what they know, what they decide,
how much time they have, and what they do at a gap.
