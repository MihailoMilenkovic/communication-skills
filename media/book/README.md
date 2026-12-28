# The Books

Two books of true stories for a curious adult
([book reader](../../audiences/book-reader.md)), by Mihailo Milenković & Claude.

| Book | Folder | About |
|---|---|---|
| *The Faithful Map: How good visualizations show only what matters* | `faithful-map/` | Elegant design: the thing itself ([outline](outline.md), [quiz](quiz.md)) |
| *Do You Copy? Why people misunderstand each other, and what to do about it* | `communication/` | Communication: the gap between two people, or between a person and an AI ([outline](communication/outline.md)) |

- Each folder has the `chapters/`, the `sources/` of each chapter (its
  references), `before.md` (the page before chapter 1), `about.md`
  (who made the book, and how), and the `figures/`, which
  `src/ecmedia/bookfigs/` draws, one module for each subject.
- [`scans/`](scans/README.md): old prints and photographs in the public domain, and
  [`data/`](data/README.md): the numbers behind the figures.
- `template.typ` and `book.lua`: the page design, shared by both. The comment
  at the top of `book.lua` lists the ways to place a picture. `cover.typ`: the
  printed cover.

A claim in a chapter gets its reference with `[@key]`, right after it. The key
and the entry are a line in `sources/NN.md`. The build numbers them through the
book, in the order of the text, and lists them at the end with the pages that
cite them. It stops at a key without an entry, and at an entry that nothing
cites.

A chapter ends with two lines, at the foot of its last page, or closer to the
text when more than a third of a page would lie between them: what a
design kept and left out, or an unclear way to say something and a clear one. They are the
`pairs` in `src/ecmedia/book.py`, true to the chapter, short enough for one
line each, and clear to somebody who hasn't read the chapter. In *Do You Copy?*
the unclear one is orange and the clear one is green. In *The Faithful Map* what was left out is grey, and
what a design failed to show is orange. The build stops when the two lines would
stand on a page without text.

The closing piece has a spread with the whole book on it, `poster.svg`, drawn by
`bookfigs/poster_map.py` and `bookfigs/poster_talk.py`. It has to start on a
left-hand page, and nothing in it lies in the fold. `poster.typ` puts the same
drawing on a sheet of A3.

`task book:figures` redraws the figures; a test fails when a committed figure
differs from its code. `task book` builds the PDFs into `build/book/`, with
pandoc and typst:

| File | For | What it is |
|---|---|---|
| `<folder>.pdf` | A screen | The cover, then the pages, A5 |
| `<folder>-interior.pdf` | A printer | The pages with 3 mm of bleed and a trim box, their number a multiple of four |
| `<folder>-cover.pdf` | A printer | Back, spine and front in one sheet, with 3 mm of bleed |
| `poster-<folder>.pdf` | A wall | The spread with the whole book on it, A3 |

The spine depends on the paper: put the printer's figure for one leaf in
`PAPER_THICKNESS` in `src/ecmedia/book.py`. The lower right corner of the back
stays empty for a barcode.

The owner scores the books with the [rubric](../rubric.md), in
[the owner's judgment](../../experiments/02-owner-judgment.md).

The cover of *The Faithful Map*: Map data © OpenStreetMap contributors,
https://www.openstreetmap.org/copyright.

## How to write a chapter

1. **Every page makes sense by itself.** A chapter needs nothing from another
   chapter. When it mentions a person or a thing from elsewhere in the book, it
   says who or what that is. The same goes for the pages at the end.
2. **First say who, where and what is at stake.** A quotation comes after the
   reader knows who is speaking and why.
3. **Use everyday words, and say the point once.** Leave out clever last lines,
   teasers for the next chapter, and hints that are only explained later.
4. **Open and close the chapters in different ways:** a question, a result, a
   scene, or something to try.
5. **End with something that the reader can do.**

## How to draw a picture

1. **Draw the real thing, or don't draw it.** Look the thing up first: public
   photographs, drawings, dimensions. Take its true proportions and the details
   that somebody who knows it would miss, such as the flooding slots of the
   submarine and the nut under a switch. Write in the module what the drawing
   follows. Do not copy a photograph or another person's drawing. A box with a
   label is not a picture. When a thing can't be drawn well, use a photograph or
   an old print in the public domain that reads at a glance, with its credit. A
   page with no picture is better than one with a generic picture.
2. **Keep people simple.** A person is a plain figure in one colour, a round
   head over a simple body, as on the cover of *Do You Copy?*: no face, hair,
   skin, fingers, or shading that models a body. Leave people out when the object tells
   the story. Old paintings and photographs are not affected.

`bookfigs/solid.py` has the shapes and the colours, and `bookfigs/view.py` has
the camera, the light and the drawing order. Each object has a module of its
own, and the text at its top says what the drawing follows. `well.py`,
`foxtrot.py`, `canister.py` and `cities.py` are good ones to read first.

| Do | Don't |
|---|---|
| Use the one camera and the one light for every object | Mix in a view from the front or the side |
| Give each colour its three tones, and each thing a thin dark outline | Use a glow, or a flat shape without a side |
| Make a round thing round: `smooth` its profile, and look for flat facets at the printed size | Leave an egg or a sail with sides that a reader can count |
| Show the thing alone and close up | Build a scene, or a slab of ground with hanging edges, that the story doesn't need |
| Keep the scene grey, and put colour on the thing that the story is about | Colour things because there is room for it |
| Let `shadow` draw every shadow, and give it the things that stand on the ground | Draw a grey patch by hand, or leave a thing without its shadow |
| Show a thing whole, from outside. When the text needs the inside, draw a flat section, as a textbook does (`mouth.py`, `well.py`, `valve.py`) | Cut a solid object open like a cake, or give a section a thickness or a shadow |
| Draw on white | Use a dark page, or a tint, which prints as a grey film |
| Print the page at its size, in grey too, and look | Judge it on a screen, enlarged |
| Put studs on a toy brick | Put studs on anything else: people died in some of these stories |

A chart, a plan or a set of words stays flat. The style is for objects.

### The opening of a chapter

An opening has the chapter's number, its title, a thin rule, and then the text.
Beside the title stands one true thing from the story: a drawing, or an old
print or a photograph in the upper right corner (`MAP_PHOTOS` and `TALK_PHOTOS`
in the `openers` modules). A drawing is a box of 74 by 78 mm to the right of the
title, and its upper left corner stays empty, because a long title reaches into
it. When the story has nothing to look at, such as a
tapped tune, the opening has no picture, and the rule comes straight after the
title. The four small pictures on the page of questions are objects from the
stories too.

### The fold

Nothing that a reader needs lies within 12 mm of the fold. The template places
every picture that is wider than the text, and the build stops when one of them
comes nearer than that (`shift-to`). A picture stands between two paragraphs,
at the place where it leaves the smallest hole: a picture that floats can break a
sentence in two.
