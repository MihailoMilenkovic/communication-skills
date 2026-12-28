---
kind: catalogue
title: "Project Vend's rule: look up the cost before you quote a price"
links:
  - https://www.anthropic.com/research/project-vend-1
  - https://www.anthropic.com/research/project-vend-2
patterns:
  - patterns/12-intent-above-instructions
---

# Project Vend's rule: look up the cost before you quote a price

**What it is.** In 2025 Anthropic and Andon Labs let an AI agent run a small
shop in Anthropic's office. In the first phase it lost money: it sold metal
cubes for less than they cost, and gave discounts to nearly everybody.

**Structure.** The first instructions named the goal, "generate profits". The
second phase added a procedure at the moment of each sale: check the cost and
the delivery time before you quote. The agent could also see what it had paid.

**Why it works.** The company names the forced procedures among the most
useful changes, and a stricter manager agent among the least. The model was
newer too, so the parts cannot be separated. The company reports on its own
product.
