---
kind: catalogue
title: "Raft: a consensus algorithm designed for understandability"
links:
  - https://www.usenix.org/conference/atc14/technical-sessions/presentation/ongaro
patterns:
  - patterns/24-test-understanding-by-measurement
---

# Raft: a consensus algorithm designed for understandability

**What it is.** Diego Ongaro and John Ousterhout's consensus algorithm, USENIX
ATC 2014.

**Structure.** The problem is split into leader election, log replication and
safety, and the design reduces the number of states that a reader must
consider.

**Why it works.** Understandability was the main design goal, and it was
tested: "Results from a user study demonstrate that Raft is easier for
students to learn than Paxos." It is a measured example, not only a praised
one.
