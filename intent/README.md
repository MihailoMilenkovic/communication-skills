# Intent

An **intent card** is the short description from which a receiver, most
often an agent, can regenerate a person's decisions, also where the plan is
silent ([intent as a generator](../theory/06-intent-as-a-generator.md)).

## The schema

| Field | Holds | Why the receiver needs it |
|---|---|---|
| `purpose` | Why the work exists | To decide where the plan is silent |
| `end_state` | What done looks like, from the person's view | To know when to stop |
| `constraints` | Hard limits | To never cross them |
| `priorities` | A ranked list: the first wins a trade-off against the second | Most real decisions are trade-offs |
| `non_goals` | What the work will not do (at least one) | To keep the scope; an agent fills a silence with a guess |
| `taste` | Good and bad examples from past work | Preferences that rules cannot state |
| `asks` | The decisions that go back to the person | To know when to stop and ask |

`src/kbcheck/models.py` (`IntentCard`) enforces the fields: a card with no
`asks`, no `non_goals`, or fewer than two ranked priorities fails `task check`.

## Two forms from one card

People and agents fail differently, so one card renders twice:

| Form | For | Holds |
|---|---|---|
| **Minimal** | A person | `purpose`, `end_state`, and the first two `priorities`. `task intent` writes it into the card's body, and `task check` fails when it is stale. |
| **Full** | An agent's brief | Every field, with `purpose` first and `asks` last, so that both sit at the edges of the context |

## Cards

- [communication-skills](communication-skills.md): the intent of this
  repository.
