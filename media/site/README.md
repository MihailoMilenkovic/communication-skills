# The Websites

Two websites for a person who arrives from a link
([website reader](../../audiences/website-reader.md)). Each is one page, opens
from disk with a double click, and ends with a banner that leads to the other.

| Site | Asks | Build it | Open it |
|---|---|---|---|
| [Communication](communication/README.md) | How do I get this across to somebody? | `task site:communication` | `build/site-communication/index.html` |
| [Elegant design](elegance/README.md) | Why are some visualizations so good? | `task site:elegance` | `build/site-elegance/index.html` |

A build also makes the files that a visitor can print, and needs
`rsvg-convert`. `ecmedia.site.build` puts a page together from the templates in
the site's folder (`page.html`, and `maths.html` where a site has maths), the values that the site's
module computes, and `shared/`.

`shared/` holds what the sites have in common: the grid, the type, the handle,
the panels of the maths, and these scripts: `carousel.js` moves the rows, `mirror.js`
puts the visitor's screen into the plan of a site, `fold.js` opens and closes the maths,
`once.js` lets a picture build up when it first comes into view, and `slider.js`
moves the handle of the one slider that both sites use. The
typeface is Bricolage Grotesque ([license](shared/fonts/OFL.txt)).

## Rules for a change

- The first screen says what the page is about, in a title and one or two short sentences.
- Few things to operate. No quiz, no guess to make, and no place to type or paste.
- Every section is balanced around the middle: the title and a few sentences are centred over a wide picture, or stand beside a narrow one. Rows of cards share one grid. A line of text is at most 44rem wide.
- A change fades in under half a second, and not at all for a visitor who asks for less motion. A picture may build up once, in a few seconds, when it comes into view, and it stands complete without motion or scripts. No text beside it waits.
- The maths stays closed until somebody asks. The way in is one wide picture of what is behind it, with a line that says what is there and an orange button. It stands beside the thing that it is about, and it can be scrolled past like any other picture. Each formula has a sentence that says it in words.
- A number on a page comes from the repository's data at build time, or has a reference.
- A caveat stands next to its claim. An invented example says at the end of the page that it is invented.
- An object is the real thing, or drawn true to it, or it isn't there: no icons. Only the skills have a robot, which stands for the AI that uses them. People are simple and flat, and never realistic. The [cards](../cards/README.md) set the style.
- A picture by somebody else is only here when its age puts it in the public domain. The page credits it.
- A skill for an AI agent is `SKILL.md` in its folder in [`skills/`](../../skills/). `ecmedia.site.skill_page`
  lays the same text out as a page for people, and its shared style is `shared/skill.css`. The page installs the
  whole folder. Its download is only `SKILL.md`, so that file has to be useful by itself. It names other files of its
  own folder, and never sends an AI to instructions on the web, which can change without a review.
- A link says in a few words what you get. No page has the same link twice, except the way to its skill: the part about AI and the downloads both have it.
- A claim that rests on a source, or on our own data, has a number in brackets right after it: write `[@name]`, and give the name an entry in the site's `references.yaml`. The build numbers the entries in the order of the page (`ecmedia.site.references`). They stand in one list at the end, closed until somebody asks. An entry has the source, our data as a CSV file, our longer page, and at most one short note. The page works without any of it.
- Before a file of data goes online, check its licence. Its last column says where it comes from.
- Read each new line aloud. Cut it if you would not say it to a colleague.

The tests drive both pages in Chromium: run
`uv run playwright install chromium` once.
