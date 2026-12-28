# Audiences

The reader's prior is a parameter of the theory
([compression given the prior](../theory/02-compression-given-the-prior.md)).
A **reader card** makes it explicit.

## The reader model

| Field | Question |
|---|---|
| `who` | Who reads it? |
| `knows` | What do they already know? This is their prior. |
| `decides` | What will they decide or do with it? This sets their needs: the concepts that the decision requires. |
| `time` | How long will they spend? |
| `medium` | Where and how do they read it? |
| `price` | What does one more idea cost them? |
| `at_gap` | What do they do where the text is silent: `stops`, `asks`, or `guesses`? |

`knows`, `decides`, `time`, `price` and `at_gap` place the reader on the
rate-distortion curve of [compression given the prior](../theory/02-compression-given-the-prior.md):
`knows` is the prior, `decides` sets the questions that the error is
measured on, `time` is the budget, and `price` and `at_gap` set where the
knee is.

The body of each card says what the reader needs, and what is noise for them.

## Cards

| Reader | Card |
|---|---|
| Reviewer of a pull request | [reviewer](reviewer.md) |
| Implementer of a slice | [implementer](implementer.md) |
| Decider of a design | [decider](decider.md) |
| New member of a team | [new-team-member](new-team-member.md) |
| An AI agent | [agent](agent.md) |
| Poster, website, book, video, cards | [poster-reader](poster-reader.md), [website-reader](website-reader.md), [book-reader](book-reader.md), [video-viewer](video-viewer.md), [card-reader](card-reader.md) |

## People and agents

A person stops when the text is too long. An agent guesses where the text is
silent. So the same idea gets a minimal view for a person and an explicit
view for an agent. The [agent card](agent.md) lists how an
agent differs as a reader.

## Other people's preferences

A card for one real person is a record of their preferences. It follows
stricter rules than a persona:

- It holds only what the person **stated**, or **showed more than once**, for
  example the same comment in several reviews. Each item names its source
  and date.
- It holds no guesses about the person.
- It never lives in this repository, which holds personas only.
- It is kept current: an item that the person later contradicts is deleted.
