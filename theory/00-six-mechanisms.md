---
kind: theory
title: Six mechanisms generate the principles, the patterns and the examples
links:
  - https://doi.org/10.1145/22949.22950
  - https://doi.org/10.1007/BF02288367
  - https://doi.org/10.1016/0005-1098(78)90005-5
  - https://doi.org/10.1109/TIT.1976.1055508
  - https://doi.org/10.1109/18.75242
  - https://doi.org/10.1007/3-540-44668-0_68
  - https://doi.org/10.1007/BF02409636
predictions:
  - A widely praised explanation rests on one or two main mechanisms, and a failed one breaks at least one.
  - A blind judge who rates every rule against the six mechanisms rates most rules as derived from one or two of them.
  - Fixing the one broken mechanism of a failed explanation raises a reader's held-out score more than polishing the mechanisms that already work.
---

# The Six Mechanisms

## The claim

An explanation sends an idea through an artifact to a reader who already
knows something and must answer some questions. Most rules in this
repository are one of six mechanisms at work. Each is a known result of
mathematics or information theory, applied to a reader.

The claim is about explanations, whose goal is that the reader understands.
Things that work without being understood, such as a checklist, are outside it.

| # | Mechanism | Plain name | In one line | The formal result |
|---|---|---|---|---|
| M0 | **Reach** | Get it read and recalled | The artifact gets to the reader, holds them long enough, and leaves a cue that brings the idea back | Attention is the scarce input: no channel, no message. Distinctive cues aid recall (von Restorff); participation makes the reader an owner |
| M1 | **Fidelity** | Nothing false, nothing hidden | The artifact's relations are the idea's relations: all that matter, and no others, also across time | A structure-preserving map: preserves and reflects (Mackinlay, 1986); trustworthiness and continuity (Venna and Kaski, 2001) |
| M2 | **Basis** | Pick the right coordinates | Choose the coordinates in which the idea has a few large parts, for this reader | Change of basis; a codebook that both sides share; the best rank-k approximation (Eckart and Young, 1936) |
| M3 | **Rate at the reader's knee** | Send only what they lack | Send only what the reader lacks or has wrong, as much as their price allows, most where it matters most | Rate-distortion with side information at the decoder (Wyner and Ziv, 1976); delta coding; successive refinement (Equitz and Cover, 1991) |
| M4 | **Generator** | Send the rule, not the list | Send the rule that produces the cases, plus the exceptions, not the list of cases | The two-part code of minimum description length (Rissanen, 1978) |
| M5 | **Held-out test** | Test by prediction | The explanation worked if the reader predicts what it did not say | Cross-validation: a model is judged on data it was not fit to |

```
         idea ──M2 basis──> few large parts ──M4 generator──> rule + exceptions
                                                                 │
   reader's prior ──M3 send only the residual, at the knee───────┤
                                                                 v
                                     artifact, whose relations are M1-faithful
                                                                 │
                                     reader rebuilds ──M5──> predicts the held-out case?
```

The formal names are for this repository. A work for a general reader uses
the plain names and no codes: blind readers of the website, the cards and the
poster called "basis", "generator" and "M3" jargon in every round.

The two ideas of the [thesis](../00-thesis.md) are M1 (a faithful map) and
M3 (short for this reader). M2 and M4 are how an explanation gets short
without losing fidelity, and M5 is how you know. M0 comes before all of
them: a faithful, short explanation that nobody reads, or that nobody
remembers, sends nothing. The rubric's Motivation, Memorable and Pin it up
items measure M0.

## Each mechanism, across domains

### M0 Reach

The reader must arrive, stay, and later find the idea again. Placement,
motivation, participation and memorable names are all reach.

| Example | How it reaches the reader |
|---|---|
| The SimCity design gallery | Hung in the hall that the team walked through; the cork board behind two desks failed |
| Starblo's blank weapon cards | Artists took cards, added art, and got their credit on the reprint, so they competed to contribute |
| SimCity's region timeline | Two named extremes give the reader a handle to recall the range by |

### M1 Fidelity

The layout carries the idea's relations, so reading the layout is reasoning
about the idea ([structure-preserving maps](01-structure-preserving-maps.md)).

| Example | The relation it preserves | What it refuses to imply |
|---|---|---|
| Minard's march to Moscow | Army size as width, place as place, cold as the lower line | No decoration that means nothing |
| Cooking for Engineers recipe tables | Each operation spans the rows that it combines, so the table is the recipe's tree | No crossing lines |
| 3Blue1Brown, frame to frame | An object keeps its place and color while it changes, so it stays the same object | No new object where only the state changed |
| The Spore archetype ring (counterexample) | — | It implied that the two extremes meet |
| The Columbia shuttle slide (counterexample) | — | Its hierarchy implied that the key finding was minor |

### M2 Basis

The same idea is long in one set of terms and short in another. Words,
notations, chunks, coordinates and layouts are all choices of basis
([dimensionality reduction](07-dimensionality-reduction.md)).

| Example | The basis | What it makes short |
|---|---|---|
| The periodic table | Period and group | An element's chemistry, from its place |
| Feynman diagrams | Lines and vertices that stand for terms of an integral | A calculation that pages of algebra would hide |
| 3Blue1Brown | A change of view, such as a matrix as a motion of the plane | A rule that the symbols make look arbitrary |
| Backgammon's board, straightened | One track from start to home | The flow of play that the folded board hides |
| A vocabulary taught first | Each word, once learned | Every later use costs one word |

### M3 Rate at the reader's knee

The reader decodes with what they know. Send the residual, at the size that
their price and budget allow, and give the most space to what matters most
([compression given the prior](02-compression-given-the-prior.md), [budget](03-budget.md)).

| Example | The reader's side information | What is sent |
|---|---|---|
| LEGO instructions | The model as it stands after the last step | Only the new pieces, highlighted |
| A diff in code review | The code before | Only the changed lines |
| Simon Boehm's CUDA matmul worklog | The last kernel | One change per step, with its measured speedup |
| The Design Jam documents | Each boss's own concerns | A different document for each boss |
| One-page designs | Nothing beyond the project | What fits one page; the size limit forces the cut |
| Derek Muller's videos | A misconception: side information that is wrong | The wrong idea, stated, then corrected |

Space follows weight, as rate follows variance in the best code for a set of
components: the bigger the part, the bigger it is drawn (Librande, GDC 2010).

A prior can be wrong as well as incomplete. A decoder with wrong side
information decodes with confidence to the wrong answer, so a misconception
must be named and corrected: silence leaves it in place.

The writer works from a guess at the reader's side information, and a message
that is too short for the real reader is filled in with the reader's own
expectations. So the residual needs a margin that grows with the writer's doubt
([three priors](08-three-priors.md)).

### M4 Generator

A rule that produces the cases is shorter than the cases, and it covers the
cases that nobody listed ([intent as a generator](06-intent-as-a-generator.md)).

| Example | The rule | The cases it covers |
|---|---|---|
| Commander's intent | Purpose, end state, limits | Decisions that the orders did not foresee |
| World of Rulecraft's turn order | One shared spine of phases | Each card's local rule slots into a phase |
| The periodic table, again | Period and group predict properties | Elements that had not been found |
| The Spore cell-part interaction matrix | Every part against every part | Each pair has a square, so none is forgotten; QA tested from it |
| Parable of the Polygons | A runnable model of segregation | Every setting that the reader tries |

### M5 Held-out test

The reader's model is invisible; only a prediction shows it
([verification](05-verification.md)). The test also repairs: it is the step that
brings the reader's real prior back to the writer ([three priors](08-three-priors.md)).

| Example | The held-out case |
|---|---|
| Mendeleev's gaps | Gallium's density, before gallium was measured well |
| Derek Muller's videos | The viewer's prediction, stated before the answer |
| Raft's user study | Quiz questions that students had not seen |
| Teach-back in health care | The patient's own words |

## The writer compresses first

The writer must find the basis and the generator before the reader can get
them. That is why a hard size limit, a question written down first, and a
drawing that will not simplify all improve the design, not only the page:
they force the writer to find the few directions. Librande: a design that
does not fit on one page "is probably too complicated".

## Why six, and not twelve

The twelve [principles](../principles/README.md) are these mechanisms
seen from the writer's side. "Nothing false" and "the layout is the model"
are M1. "Teach the words first" and "start with a concrete case" are M2.
"Name the reader", "fit the budget" and "give a person less and an agent
more" are M3. "Give the intent before the instructions" is M4. "Test with a
reader" is M5. "Reach the reader" is M0.

## How well it fits

An AI rated all 51 patterns and tactics, and 25 famous explanations from
outside the catalogue, five times each ([repeated checks](../experiments/17-theory-again.md)).

| Question | Result |
|---|---|
| Rules that follow from a mechanism | 33 of 51 |
| Praised explanations that rest on one main mechanism or more | 20 of 20 |
| On two or more | 16 of 20 |
| On three or more | 0 of 20 |
| Failed explanations that break a mechanism | 5 of 5 |

An earlier version of this theory said that a praised explanation uses three
mechanisms. That is wrong: a great explanation does one or two things very
well. The prediction above comes from the same 25 explanations, so it needs a
new set of examples before it counts as tested.

## What it leaves out

For 10 of the 25, the AI named a main reason that is none of the six:

- **Aids for acting.** A surgical checklist or a pediatric dosing tape lets
  the reader act correctly without rebuilding the idea. The goal is the
  reader's action, and not the reader's model.
- **Credibility and truth.** Who sends it, and whether the idea is right,
  are outside the artifact's form.

18 of the 51 rules follow from no mechanism, such as "a concrete case before
the rule". A rule like that is a sign that the theory is missing a part, or
that the rule is wrong.

## What it does not say

The mechanisms say what makes an explanation work. They do not say how much
of each a given reader needs: the reader card and a held-out test decide
that.
