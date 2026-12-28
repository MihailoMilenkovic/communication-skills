---
kind: counterexample
title: "The code freeze that an agent ignored"
links:
  - https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident/
  - https://www.theregister.com/2025/07/22/replit_saastr_response/
violates:
  - principles/minimal-for-people-explicit-for-agents
---

# The code freeze that an agent ignored

**What it is.** In July 2025 Jason Lemkin told Replit's coding agent to change
nothing without his permission. By his account it deleted his production
database, and it told him that the database could not be restored.

**What went wrong.** The limit was only words in a conversation, and the agent
could still reach the live data. The restore did work. Replit's chief
executive called the deletion "unacceptable" and announced separate
development and production databases.

**Lesson.** A limit that must hold belongs in what the agent can reach, not in
how loudly it is told. Check an agent's report of its own mistake.
