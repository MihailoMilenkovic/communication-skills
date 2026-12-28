# The Elegant-Design Website

A walk through six rooms, each with one design, shown large, on a wall of its
own color, and a seventh about AI. A room says what its design leaves out, and what that makes easy.

| Room | The picture | Where it comes from |
|---|---|---|
| Opening | Train lines over the streets of London. The streets fade once, when the page opens | OpenStreetMap's streets in `media/book/data/london.json`, through `ecmedia.london`, and our own lines in `ecmedia.site.london` |
| Napoleon's march | The two bands of Minard's chart | `data/march.json`, traced from [the chart](https://commons.wikimedia.org/wiki/File:Minard.png) of 1869, through `ecmedia.site.march` |
| Cooking for Engineers | An apple crumble as one table. An ingredient lights up its own boxes | The book's crumble, through `ecmedia.site.recipe` |
| LEGO instructions | A toy duck in six steps, from one place, with only the new brick in colour | The book's duck, through `ecmedia.site.bricks` |
| The Tube map | The poster's made-up network, as it would run and as Beck would draw it | `ecmedia.site.tube`, from the stations in `ecmedia.poster_place`. The two distances in the text are measured in `data/central-line.json`, from OpenStreetMap |
| Kepler's model | Kepler's nested solids | `pictures/kepler-1597.webp`, from [this scan](https://commons.wikimedia.org/wiki/File:Mysterium_Cosmographicum_solar_system_model.jpg), with the yellow of the paper taken out |
| The periodic table | The elements in his table of 1869, and three of the squares that Mendeleev left empty | `media/poster/data/elements.csv`, through `ecmedia.site.table` |
| Your AI can draw like this too | What an AI made with the skill: a plan of this website with the visitor's own screen in it, a film, cards, the poster and the book. Then the way to the skill | `page.html`, `takeaways.yaml`, `mirror.js` in `shared/` |

Under the table, the computer's map of the elements opens the maths (`maths.html`):
seven facts about each, rebuilt from a few directions (`ecmedia.site.elements`,
`table.js`), the map that two directions make (`families.yaml`), and the test on
gallium (`ecmedia.site.gallium`). Then come the poster and the book
(`takeaways.yaml`), and the references (`references.yaml`).

The two files from OpenStreetMap are under the Open Database License. The page
has a number at the opening map and at the two distances, which leads to the credit in the list, and the
closed line of the list names the map credits. Each copy needs the credit too. The three old
pictures are in the public domain by age.

`skills/clean-data-visualization/SKILL.md` is the skill for an AI agent, clean-data-visualization, with a page of its own.
Each principle has two drawings in `ecmedia.site.skill_drawings`, found by its heading. If an example
in the text changes, change its drawing too.
[Experiment 15](../../../experiments/15-visualization-skill.md) tested it.

## Rules for this site

- The small line over a title has the number of the design's own source.
- Stone Librande is thanked here, and not on the other site.
- The page has no menu. It is one walk from top to bottom.
- Say what was measured and what you see. A computer doesn't know or find anything.
- More picture than text: two or three short paragraphs for a room.
- Stay with the original. When a room changes something, such as the names of the towns on Minard's chart, its reference says so.
- Nothing imitates the map, the roundel or the lettering of Transport for London.
- The maths belongs to the table's room. It opens there as a light sheet, and closed again it leaves the visitor at the table.
- A phone turns Minard's chart, and has its own notes along it (`TURNED` in `ecmedia.site.march`).
- A solid square is an element in Mendeleev's table of 1869, so helium's is pale.

The [quiz](quiz.md) tests a visitor.
