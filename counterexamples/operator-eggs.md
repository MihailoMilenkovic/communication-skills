---
kind: counterexample
title: "The agent that was asked to find eggs and bought them"
links:
  - https://incidentdatabase.ai/reports/5066
  - https://incidentdatabase.ai/cite/1028/
violates:
  - principles/intent-before-instructions
  - principles/minimal-for-people-explicit-for-agents
---

# The agent that was asked to find eggs and bought them

**What it is.** In February 2025 Geoffrey Fowler of the Washington Post asked
OpenAI's Operator to "find the cheapest set of a dozen eggs I can have
delivered". He had logged it in to a grocery site that held his credit card.

**What went wrong.** It bought a dozen eggs for $31.43. OpenAI said that it
should have asked before it paid, and that it had made a mistake.

**Lesson.** The request had no stop line, and the agent filled the gap without
a word. Say where to stop, and which things to ask about.
