---
kind: theory
title: Intent is the shortest description from which a receiver regenerates the sender's decisions
links:
  - https://en.wikipedia.org/wiki/Mission-type_tactics
  - https://en.wikipedia.org/wiki/Minimum_description_length
predictions:
  - An agent given a short statement of purpose, priorities and limits reproduces more of a person's decisions in situations that the plan does not cover than an agent given only the plan.
  - Adding more instructions without the purpose improves decisions in covered situations and not in new ones.
  - A ranked list of priorities predicts trade-off decisions better than an unranked list of goals.
---

# Intent as a Generator

## The claim

A plan lists decisions. It cannot list every one, because the situations are
too many and many cannot be foreseen. **Intent** is the short description
from which the receiver can *generate* the right decision, including where
the plan is silent. A plan is an expansion of the intent.

In the terms of [compression given the prior](02-compression-given-the-prior.md),
intent is the compressed form of the sender's decision policy: a few lines
that let the receiver rebuild many decisions.

## The precedent

Armies faced this problem first. Mission-type tactics (*Auftragstaktik*)
tell a subordinate the purpose of an order and the end state, and leave the
method to them. When the situation changes, the subordinate acts on the
purpose instead of the obsolete instruction. *Commander's intent* is the
standard name for this short statement.

## What an intent must hold

To regenerate decisions, the receiver needs:

| Part | Why |
|---|---|
| Purpose | To decide where the plan is silent |
| End state | To know when to stop |
| Constraints | To never cross them |
| Priority order | Most real decisions are trade-offs, and a ranked list settles them |
| Non-goals | To keep the scope |
| Taste examples | Preferences that rules cannot state |
| Decisions that go back | To know what to ask |

## People and agents

A person who shares the sender's context needs little of this, and much of
it would be noise. An agent shares almost none of it, and fills each gap with
a guess. So the full intent goes to agents, and a short form goes to people.

## The open problem

How to compress one person's intent well is not solved. The test is
decision reproduction ([verification](05-verification.md)): give a receiver
only the intent and situations that the person already decided, and count
how many decisions match.
