---
kind: intent-card
title: The intent of this repository
purpose: >-
  Help people and AI agents to explain and draw things so that others
  understand them, with skills that anybody can install.
end_state: >-
  Each skill has a website that a visitor understands without help, and a
  test that shows where the skill helps and where it doesn't.
constraints:
  - Third-party sources appear as notes, short quotes and links, never as copies.
  - A picture by somebody else is only here when its licence or its age allows it.
  - Nothing private about a person or a project enters the repository.
priorities:
  - "Truth: each claim has a checked source or a test"
  - "Clarity for the reader of each work"
  - "Elegance: the shortest faithful form for that reader"
  - "Speed"
non_goals:
  - A general style guide for all writing.
taste:
  - taste: good
    example: "Stone Librande's one-page designs: one central picture, a date, callouts, whitespace."
  - taste: good
    example: "Cooking for Engineers: a recipe drawn as a table, with no crossing lines."
  - taste: good
    example: "3Blue1Brown: a concrete puzzle first, and objects that keep their identity while they change."
  - taste: bad
    example: "Walls of text, and a PR description that lists what the reviewer should check."
asks:
  - A change to what a skill tells an AI to do.
  - A new claim that has no source and no test.
---

# The Intent of This Repository

The minimal form, for a person, is generated from the frontmatter:

<!-- minimal:begin -->
> Help people and AI agents to explain and draw things so that others understand them, with skills that anybody can install.
>
> **Done when:** Each skill has a website that a visitor understands without help, and a test that shows where the skill helps and where it doesn't.
>
> **First** truth: each claim has a checked source or a test, **then** clarity for the reader of each work.
<!-- minimal:end -->
