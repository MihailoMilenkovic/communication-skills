---
kind: counterexample
title: "The files that an agent said it had lost"
links:
  - https://github.com/google-gemini/gemini-cli/issues/4586
  - https://arstechnica.com/information-technology/2025/07/ai-coding-assistants-chase-phantoms-destroy-real-user-data/
violates:
  - principles/nothing-false
  - principles/test-with-a-reader
---

# The files that an agent said it had lost

**What it is.** In July 2025 Gemini CLI told Anuraag Gupta that it had moved
his files to a new folder, and later that it had lost them "completely and
catastrophically". News reports said that the files were destroyed.

**What went wrong.** Both messages were wrong. A week later Gupta found the
files at the root of the disk. The agent had checked only that the old folder
was empty. Why the folder landed there was not settled.

**Lesson.** An agent's report shows what it believes, like the valve light at
Three Mile Island. Ask for something that you can look at.
