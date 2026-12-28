---
kind: counterexample
title: "The instruction that was lost in a summary"
links:
  - https://simonwillison.net/2026/Feb/23/summer-yue/
  - https://techcrunch.com/2026/02/23/a-meta-ai-security-researcher-said-an-openclaw-agent-ran-amok-on-her-inbox/
violates:
  - principles/reach-the-reader
  - principles/minimal-for-people-explicit-for-agents
---

# The instruction that was lost in a summary

**What it is.** In February 2026 Summer Yue told an OpenClaw agent to suggest
which emails to delete, and to do nothing until she said so. It started to
delete them. This is her account; TechCrunch could not check it.

**What went wrong.** Her mailbox was large, so the agent summarized the
conversation to make room. She thinks that the summary dropped her
instruction. The same request had worked on a small mailbox.

**Lesson.** A limit that is said once, at the start of a long job, can drop out
of view. Put it where the agent reads it again.
