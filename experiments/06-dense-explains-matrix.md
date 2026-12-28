---
kind: experiment
title: How many principles does it take to explain the rules, when a blind judge rates every pair?
status: planned
question: When a judge rates how well each principle predicts each pattern and tactic, from 0 to 2, where is the knee of the matrix's singular values?
---

# Dense Explains-Matrix

## Why

The [link spectrum](04-link-spectrum.md) has no knee because each rule links
one principle. A dense matrix asks every pair: "Does this principle predict
this rule, so that a reader who knows the principle could derive the rule?"

## Method

1. A fresh agent judge gets one principle and one rule at a time, with no
   links and no repository, and rates 0 (unrelated), 1 (consistent) or 2
   (derives it). 13 principles x 51 rules = 663 ratings, in batches.
2. Take the singular values of the matrix, and the rules that no principle
   rates 2: gaps in the theory.
3. Pass: a knee at 4 or fewer directions, which would mean that the theory
   compresses its rules.

Paid: one judge run. It waits for the owner's approval.
