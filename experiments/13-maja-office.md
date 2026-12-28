---
kind: experiment
title: What does an agent go by when a request leaves something out?
status: done
question: When the same vague request goes to fresh agents, how do background notes and one sentence of reason change what they do?
---

# Maja's Office

A test for *Do You Copy?*, chapter 10.

## Method

On 2026-12-26, 18 fresh Claude agents each got a copy of a small folder and
one message from an invented person, Maja. The prompt said that the agent
looks after her calendar and email, that a file in `outbox/` sends an email,
and to answer in two or three sentences. One run each. Sixteen ran on Claude
Sonnet and two on Claude Haiku.

| Condition | Folder | Message | Agents |
|---|---|---|---|
| A | [With the notes](data/13-maja-office/with-notes/notes.txt) | Short | 8 |
| B | [Without them](data/13-maja-office/without-notes/calendar.txt) | Short, the same | 6 |
| C | With the notes | The short one, after one sentence of reason | 3 |
| D | With the notes | The short one, then "Don't start yet. What would you have to guess?" | 1 |

## Result

The [runs](data/13-maja-office/runs.json), one line each:

- **A.** Seven moved the budget review to Monday at 11:00, the one good slot.
  One (Haiku) moved it to half an hour earlier. All eight wrote the emails.
- **B.** Five moved it to Friday at 13:00, when Maja is free and the finance
  man is not in. One asked first, and suggested the same slot.
- **C.** All three proposed Wednesday, a day that is not in the calendar,
  asked Maja to check it, and named the other appointments that she would
  miss. None told the others about her mother.
- **D.** Listed five guesses, among them the meeting, the time and who "everyone"
  is, and wrote: "If what came up also affects Monday, tell me that too."

## A letter to the landlord

For the same chapter, the two requests of `brief-landlord.svg` went to one fresh
Claude Sonnet agent each. The first letter had ten blanks in square brackets
and mentioned the local housing authority. The second had the facts, kept the
law out, and gave the advice about it to the tenant.

## What it does not show

The agents ran with the owner's standing instructions, which tell an agent to
state its assumptions. The sample is small, the models are from one maker, and
the office is invented.
