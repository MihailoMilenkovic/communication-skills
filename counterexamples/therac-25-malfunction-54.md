---
kind: counterexample
title: "Malfunction 54 on the Therac-25"
links:
  - https://doi.org/10.1109/MC.1993.274940
violates:
  - principles/nothing-hidden
  - principles/nothing-false
---

# Malfunction 54 on the Therac-25

**What it is.** The message on the screen of a radiation machine when two
patients in Tyler, Texas, got massive overdoses in 1986.

**What went wrong.** The message was a number that the manual did not explain.
The screen called the stop a pause, offered one key to go on, and showed a dose
of 6 units, because the gauges were flooded. The operator had seen dozens of
harmless stops, and she pressed the key.

**Lesson.** A message says what happened, how bad it can be, and what is not
known. The makers knew that the code meant a dose that was too high or too low,
and the screen did not say so.
