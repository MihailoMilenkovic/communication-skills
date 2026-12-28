---
kind: reader-card
title: "An AI agent as a reader"
who: "A language model agent that reads a brief or a document and then acts"
knows: "What its training holds, and only what is in its context of this project"
decides: "Many small decisions, often where the brief is silent"
time: "One pass over its context; it reads everything that is there"
medium: "Text in its context window; files only through tool calls"
price: "Low for each token; context space is the limit"
at_gap: guesses
---

# An AI agent as a reader

**What they need.** The intent first, then the full closure of its work in topological order. It differs from a person in five ways:

- **It has a context budget.** Each line costs space that later work needs.
- **It cannot read a link in its prompt without a tool call**, and each call costs context. A path or URL in a prompt is a pointer, not content.
- **It reads text better than dense images.** A diagram for an agent should also exist as text, such as an ASCII drawing or a table.
- **It gives less weight to the middle of a long context.** Put what matters at the start and the end.
- **It fills gaps with plausible guesses**, where a person would stop and ask. So state the non-goals and the decisions that go back to the person.
