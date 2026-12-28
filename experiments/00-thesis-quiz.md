---
kind: experiment
title: Can a fresh agent rebuild the thesis from the one-page thesis alone?
status: done
question: Does a fresh agent that reads only 00-thesis.md answer at least 4 of 5 questions on its two ideas correctly?
---

# Thesis Quiz

## Method

1. A fresh agent gets only the text of [the thesis](../00-thesis.md) and the
   five questions. It has no tools and no other context.
2. A second fresh agent, the judge, gets the questions, the key, and the
   answers. It does not know what the answers came from. It grades each answer
   as correct or not, with one line of reason.
3. Pass: at least 4 of 5 correct.

## Questions and key

| # | Question | Key: a correct answer says |
|---|---|---|
| 1 | Which two properties must an explanation have as a map of the idea? | It preserves (every relation that matters shows) and it reflects (it implies no relation that the idea lacks). |
| 2 | Why is a false relation in a diagram worse than a missing one? | The reader cannot tell the false relation from the true ones, so it enters their model as fact. |
| 3 | How does the thesis define the cost of a message? | Its length given what the reader already knows. |
| 4 | Why can you not judge an explanation without naming its reader? | The cost depends on the reader's knowledge: what a novice needs is noise to an expert. |
| 5 | How do people and agents differ as readers, and what follows? | A person stops when text is too long; an agent guesses where text is silent. So give a person less and an agent more. |

## Result

Run on 2026-12-25. The reader and the judge were fresh Claude Sonnet agents.

| # | Verdict | Judge's reason |
|---|---|---|
| 1 | Correct | States both properties, preserve and reflect |
| 2 | Correct | The reader cannot tell the false relation from the true ones |
| 3 | Correct | Length given what the reader already knows |
| 4 | Correct | The cost differs by reader, with the novice and expert contrast |
| 5 | Correct | A person stops, an agent guesses; less for a person, more for an agent |

**5 of 5: pass.**

**Limit.** The questions follow the thesis's own wording, so they test recall,
not understanding. A stronger quiz asks the reader to apply an idea to a case
that the thesis does not mention, such as "which property does a timeline
with evenly spaced but unevenly timed events break?".
