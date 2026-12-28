---
kind: form
title: Choose a communication flow by the relationship
derives_from: [theory/04-closure-graph, theory/05-verification, theory/06-intent-as-a-generator]
notes: [sources/librande/2019-paper-simulations, sources/librande/2015-game-less-than-design]
---

# Flow Chooser

Each relationship has a sender, a receiver, a channel, and a way to find out
whether it worked. MDA describes the first one: the designer works from the
mechanics outward, and the player meets the game from the aesthetics inward.

| Sender → receiver | What travels | Channel | Feedback |
|---|---|---|---|
| Designer → player or user | The experience | The product itself | Playtests, telemetry |
| Author → reviewer | The change and its reason | The PR: one idea, reading order, picture | Review comments |
| Planner → agent | Intent and context | The brief: full intent card, then the closure | Decision reproduction; deviations |
| Lead → stakeholder | Outcomes and trade-offs | A one-page design; cuts marked on paper | The decision they make |
| Designer → team | The shared model | Posters in a shared space, a design gallery | Notes written on the printouts |
| Now → later (the same person) | Decisions and their reasons | Decision records | Whether the record answers the later question |

Every flow needs its feedback edge: without it, the sender cannot know
whether the receiver rebuilt the idea ([verification](../theory/05-verification.md)).
A sender who is in every flow is a bottleneck
([closure graph](../theory/04-closure-graph.md)): a broadcast artifact turns
many conversations into one.
