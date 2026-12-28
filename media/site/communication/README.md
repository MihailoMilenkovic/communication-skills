# The Communication Website

| Section | What it has | Its files |
|---|---|---|
| Email | The title, and a handle that shortens an email. Whole sentences go, and the yellow ones grow. Past the yellow, a question comes back | `email.yaml`, `email.js` |
| Pictures | Six pictures, each with a button that fixes it. One more button opens the rest of the [cards](../../cards/README.md) | `examples.yaml`, `fix.js` |
| Readers | The tapping study of 1990 as squares, and one note to an old friend and to somebody new | `page.html`, `ecmedia.site.tapping` |
| AI | The same task for another AI, short and long, and the way to the skill | `email.yaml` |
| Skill | The skill for an AI agent, with a robot from `ecmedia.site.robot` | `takeaways.yaml` |
| Made with it | A plan of the site with the visitor's own screen in it, the cards, the poster and the book *Do You Copy?* | `page.html`, `takeaways.yaml`, `mirror.js` in `shared/` |
| References | The numbered references, closed, at the end of the page. | `page.html`, `references.yaml` |

## Where the words come from

The words are in `page.html` and the YAML files, except these:

| Words | Source |
|---|---|
| A card's problem | `media/cards/faces.yaml` |
| A card's advice, in the folded part | The **Do** line of its pattern, or the plainer `do` of `pictures.yaml`, for the page only |
| The skill's text and page | `skills/clear-explanations/SKILL.md` |
| A card's picture | `media/cards/glyphs/`, cut into its two halves by `ecmedia.site.cards.split` |
| What a screen reader says about a card's picture | `pictures.yaml` |

So a change to a card changes the site at the next build. The build stops when
the six examples miss a kind of problem, when a card has no words for its
picture, or when a picture does not split.

## Rules for this site

- A button changes only its own example.
- The email never shows a part of a sentence, and looks finished at every place of the handle.
- A sentence of the email goes before the one that it `needs`, so no stop leaves one that makes no sense by itself.
- An Undo button stands under its picture, and never on it.
- The six questions use words that their pictures don't have.
- The people are those of the cards, from `ecmedia.card_kit` through `ecmedia.site.people`.
- In every text, yellow is what the reader needs.

The [quiz](quiz.md) tests a visitor.
