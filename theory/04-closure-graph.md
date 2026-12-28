---
kind: theory
title: A design is a graph of concepts, and each document is a view of part of it
links:
  - https://doi.org/10.1016/s0020-7373(85)80031-6
  - https://doi.org/10.1037/0033-295x.106.4.643
  - https://doi.org/10.1006/jvlc.1996.0009
  - https://doi.org/10.1007/3-540-63938-1_67
  - https://en.wikipedia.org/wiki/The_Mythical_Man-Month
  - https://en.wikipedia.org/wiki/Conway%27s_law
predictions:
  - A reader who meets a concept whose prerequisites are neither on the page nor in their prior misreads it or stops.
  - Documents ordered so that each concept comes after its prerequisites are understood faster than the same documents in another order.
  - Flow diagrams with fewer edge crossings are understood better than the same graph drawn with more.
  - An agent that is missing a needed concept from its brief makes decisions that are locally plausible and globally wrong.
---

# The Closure Graph

## The model

```
Concept   a node: a term, system, decision, contract, flow, or invariant
requires  an edge A -> B: A cannot be understood without B
affects   an edge A -> B: A changes B at run time
Reader    prior P (what they know), needs N (what they must understand)
View      a document: the concepts it shows, its layout, its reader, its date
```

The **closure** of a set of concepts is the set plus everything that it
`requires`, directly or through other concepts. A reader needs the closure of
their needs. Doignon and Falmagne's knowledge spaces (1985) model a learner's
knowledge in the same way: what a learner can learn next depends on what
they already know.

## The measures

| Measure | Definition | Means |
|---|---|---|
| **hidden** | closure(N) − P − shown | Concepts the reader needs but neither knows nor sees. Each one is a scroll, a click, or a guess. |
| **noise** | (shown − closure(N)) ∪ (explained ∩ P) | Concepts that do not serve this reader, and concepts explained again although the reader knows them |
| **load** | top-level chunks, and the most concepts that must be held at once | The [budget](03-budget.md) |
| **cut** | `requires` edges between pages | Like coupling between modules: each one sends the reader to another page |
| **staleness** | concepts changed after the view's date | The view no longer maps the design |

Green and Petre's Cognitive Dimensions of Notations (1996) name the same
problems in other words: *hidden dependencies*, *visibility*, and
*juxtaposability*. Pirolli and Card's information foraging (1999) gives the
cost of each cut: a reader follows a link only when its *scent* promises
enough.

## Results

- **Reading order is a topological order.** Put concepts that require each
  other on one page, then order the pages so that each comes after what it
  requires. "Vocabulary first" is this rule.
- **Hubs go on a layer that is always visible.** A concept that many pages
  require is vocabulary: a wall poster for people, a glossary that is always
  in context for agents.
- **Pages are a partition with a small cut.** Splitting a design into pages
  is the problem of splitting code into modules: much cohesion inside, few
  edges between, and a size limit for each.
- **Levels are quotients.** Each level contracts clusters into nodes, and
  each level should fit on one page. A plan needs two: by system (what) and
  by dependency (when).
- **Fewer crossings, better reading.** Helen Purchase (1997) found that edge
  crossings had the greatest effect of the drawing properties she tested.
- **Bottlenecks.** In the graph of people and agents, a person through whom
  every decision passes limits the work. Fred Brooks counted n(n−1)/2
  channels for n people; Conway's law says a system's structure copies the
  structure of the team that builds it. A document that many people read
  turns many one-to-one explanations into one.

## What it does not say

The measures are proxies. They help rank problems, but a reader test decides
whether a view works ([verification](05-verification.md)).
