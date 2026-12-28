---
kind: principle
title: "Write what lasts so that it stays true"
derives_from: [theory/02-compression-given-the-prior, theory/04-closure-graph]
---

# Write what lasts so that it stays true

A text that is read for months describes how things are, and not how they came to be. It has no "now", "new", "no longer" or "for now", and no ticket, phase or person that will be gone.

**Why.** A word about a change leans on a prior that only the people of that week share. For a later reader it points at a state that they never saw, which is a concept that is neither shown nor known.

**The story of a change has its own places:** a pull request, a commit message, a changelog.

**Mechanism.** M1 fidelity and M3 rate.

**Examples.** "All settings are in config.yaml", and not "We moved the settings to config.yaml, so you no longer need the .env file".

**Check.** Read it as somebody who arrives in a year. Is each sentence still true, and does each make sense without knowing what was there before?
