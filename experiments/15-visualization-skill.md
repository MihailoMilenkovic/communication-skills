---
kind: experiment
title: Does an agent draw better charts, diagrams, plans and maps with a skill for visualizations?
status: done
question: On short everyday requests, does the picture that an agent makes with the skill answer more questions, and does a blind judge prefer it to the one made without?
---

# A Skill for Visualizations

**Judges preferred the pictures made with the skill in 7 of 8 requests. They didn't answer
more questions.** Readers got 39 of 40 answers right with the skill, and 40 of 40 without
it. We had asked for more right answers too, so by our own rule the skill didn't pass.

The skill is [the one that the website offers](../skills/clean-data-visualization/SKILL.md). Earlier drafts
of it didn't beat having no skill: they won 0 of 8 pairs in the first two rounds, then 2 of 8, and
then 3 of 8.

## The test

**Eight requests, as people type them,** such as "which pages are slow? chart for the team",
with a few lines of data. They ask for charts, two diagrams, a table, a floor plan, a timeline and
a slide. All the facts are made up. Here are
[the requests, the questions and every prompt](data/15-visualization-skill/round/requests.json).

**Two pictures for each.** Fresh agents, Claude Haiku, made them. **With** the skill, one line
says to read it and follow it. **Without**, that line is missing. Each agent was told to ignore
personal instructions, so that it works like one that nobody has set up.

**Readers.** For each request we wrote five questions with their answers before the first run. One
asks for the main thing, and one for an exception. A fresh agent, Claude Sonnet, saw only the
picture and answered them.

**Judges.** Two fresh agents, Claude Opus 5.6, saw the request and both pictures, in opposite orders,
and said which they would rather get. A pair is won when both prefer the same side.

**To pass:** more right answers in total, and at least as many pairs won as lost.

## Results

| | With the skill | Without |
|---|---|---|
| Right answers of 40 | 39 | 40 |
| Pairs won | 7 | 1 |
| Judges' votes | 14 | 2 |

Here are [the readers' answers](data/15-visualization-skill/round/answers.json) and
[the judges' votes and reasons](data/15-visualization-skill/round/verdicts.json). The sixteen pictures
are beside them, and [this list](data/15-visualization-skill/round/assignment.json) says which is which.

## What we saw

- **Why judges preferred it:** a title that gives the answer, one strong colour on what
  matters, bars or rows in a useful order, and a warning next to the number that it's about. The
  skill asks for all of these.
- **Where it lost:** a diagram of services for a README. The skill says to put the finding in
  the title, so the title was about the one service that goes away in June. Both judges preferred a
  plain title there, and a reader took the removal for the main thing. That's the one wrong answer.
  After the test the skill got a line for such diagrams, one about screenshots in pull requests,
  and its first two sections, "Do the work for the reader" and "Let curious people go deeper".
  None of them was tested.
- **The questions were too easy.** The small model got all 40 without help, so no skill could have
  scored higher.

## Limits

- **Few pictures.** There is one for each side and request, so luck counts for a lot.
- **The judges and readers are AI models,** of the same family as the ones that drew. The skill may
  teach what such a judge likes.
- **We wrote the skill, the requests and the questions,** after we had seen what earlier drafts got
  wrong. We scored the answers ourselves.

## When an agent would use each skill

The website for writing offers a second skill, clear-explanations, and both must not claim the
same work. A fresh agent saw only the two names and descriptions, and said for each of
[twenty requests](data/15-visualization-skill/triggers.json) which skill it would load. Another
agent did the same for twenty with other wording. All forty were as we expected.

| Expected | For example | Requests in each set |
|---|---|---|
| clean-data-visualization | "plot this csv", "make a mermaid diagram for the design doc" | 7 |
| clear-explanations | "write the PR description", "write an AGENTS.md for this repo" | 7 |
| both | "add a table to CLAUDE.md that compares the options" | 3 |
| neither | "fix the failing test in auth.py" | 3 |
