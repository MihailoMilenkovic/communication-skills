# Reference Cards

A deck of 17 cards and a picker, for a person who wants a quick rule while
they work ([card reader](../../audiences/card-reader.md)). That person has a
problem, not the name of a pattern. So a card shows, from top to bottom:

1. what is wrong with the draft, as a coloured band, and the card's number
2. the problem, in the reader's words
3. a before and an after of one familiar thing, in more than half of the card
4. one line of advice: the Y of the pattern's **Do** line ("When X, do Y")

The picker lists every problem with the number of its card. Its back is a
20-second test: a reader's answers show which cards the draft needs.

**What the deck leaves out.** 8 of the [25 patterns](../../patterns/README.md)
have no card; the second table names them.

| Card | Problem | Pattern |
|---|---|---|
| 1 | I wrote it down. Nobody read it | [11](../../patterns/11-broadcast-in-a-shared-space.md) |
| 2 | The picture led them wrong | [01](../../patterns/01-structure-copies-the-domain.md) |
| 3 | Is 7 a lot? Nobody can tell | [07](../../patterns/07-extremes-as-bookends.md) |
| 4 | They can't find where it went | [05](../../patterns/05-identity-stays-while-it-changes.md) |
| 5 | Their eyes glaze over | [06](../../patterns/06-concrete-before-abstract.md) |
| 6 | The pattern is there. Nobody sees it | [18](../../patterns/18-change-the-layout-to-show-structure.md) |
| 7 | They have to learn my symbols first | [23](../../patterns/23-reuse-a-notation-before-inventing-one.md) |
| 8 | Everyone needs a different part of it | [03](../../patterns/03-one-plan-many-views.md) |
| 9 | They can't spot what I changed | [04](../../patterns/04-show-only-what-changed.md) |
| 10 | Too much detail to see the point | [09](../../patterns/09-drop-dimensions.md) |
| 11 | They missed the one thing that matters | [14](../../patterns/14-size-and-position-mean-importance.md) |
| 12 | It keeps getting longer | [17](../../patterns/17-the-forms-size-enforces-simplicity.md) |
| 13 | We talked for an hour, decided nothing | [21](../../patterns/21-the-question-first.md) |
| 14 | They followed the steps and got stuck | [12](../../patterns/12-intent-above-instructions.md) |
| 15 | Something is missing. Nobody noticed | [13](../../patterns/13-complete-by-construction.md) |
| 16 | It only makes sense if I explain it | [25](../../patterns/25-the-work-stands-without-its-author.md) |
| 17 | It was clear to me, but not to them | [24](../../patterns/24-test-understanding-by-measurement.md) |

| Pattern without a card | Closest card |
|---|---|
| [02](../../patterns/02-vocabulary-first.md) Vocabulary first, then combine | 7 |
| [08](../../patterns/08-a-notation-you-can-calculate-with.md) A notation you can calculate with | 7 |
| [10](../../patterns/10-the-reader-operates-the-model.md) The reader operates the model | none |
| [15](../../patterns/15-each-audience-gets-its-own-form.md) Each audience gets its own form | 8 |
| [16](../../patterns/16-a-shared-spine-with-local-rules.md) A shared spine with local rules | none |
| [19](../../patterns/19-name-it-to-make-it-memorable.md) Name it to make it memorable | none |
| [20](../../patterns/20-misconception-or-prediction-first.md) Misconception or prediction first | 17 |
| [22](../../patterns/22-reader-participation-with-credit.md) Reader participation, with credit | none |

`task cards` draws the deck into `build/cards/`, with `cards.pdf`: two US
Letter sheets, nine cards each. Print it two-sided: page 2 is the back of
page 1, with the test behind the picker.

| Source | Gives |
|---|---|
| `patterns/*.md` and the pattern index | Advice and colour |
| `faces.yaml` | Which patterns have a card, and each card's problem |
| `groups.yaml` | The words on each colour's band |
| `glyphs/NN.svg` | Picture, 610 x 500, by pattern number: two halves of 301 with a gap of 8. 15 has no card and is 574 x 340 |
| `src/ecmedia/card_scenes.py` | Draws every card's picture: `task cards:draw`. `card_kit.py` holds the style: things are true to life, and people are simple and show from the chest up |

The build stops when an entry is missing or a text does not fit. The
[quiz](quiz.md) tests a reader.

The owner scores the cards with the [rubric](../rubric.md), in
[the owner's judgment](../../experiments/02-owner-judgment.md).
