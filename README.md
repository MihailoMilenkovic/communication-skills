# Communication skills

Four free skills that teach your AI to draw and write so that people understand it. The first two
each have a website with examples, a book and a poster.

| Skill | For | Website |
|---|---|---|
| [clean-data-visualization](skills/clean-data-visualization/SKILL.md) | charts, slides, dashboards, videos, diagrams | [clean-data-visualization.pages.dev](https://clean-data-visualization.pages.dev) |
| [clear-explanations](skills/clear-explanations/SKILL.md) | emails, messages, docs, tasks for another AI | [clear-explanations.pages.dev](https://clear-explanations.pages.dev) |
| [pr-description](skills/pr-description/SKILL.md) | titles and descriptions of pull requests | [an example](#pr-descriptions) |
| [code-docs](skills/code-docs/SKILL.md) | docstrings, comments, test names, error messages | [an example](#code-docs) |

## Install the skills

For Claude Code, Codex and many other AIs, with Node.js:

```bash
npx skills add MihailoMilenkovic/communication-skills --global
```

It asks which ones you want, and for which AI. This installs all four for Claude Code and Codex
without a question:

```bash
npx skills add MihailoMilenkovic/communication-skills --global --skill '*' --agent claude-code codex --yes
```

Or install all four as one plugin, in Claude Code:

```text
/plugin install communication-skills --marketplace MihailoMilenkovic/communication-skills
```

or in Codex, from a terminal:

```bash
codex plugin marketplace add MihailoMilenkovic/communication-skills
codex plugin add communication-skills@communication-skills
```

Install them only one way, or your AI sees each skill twice.

Or copy a folder from [`skills/`](skills/) yourself, to `~/.claude/skills/` for Claude Code or
`~/.agents/skills/` for Codex. For any other AI, paste the `SKILL.md` into its instructions.

To get new updates, run `npx skills update --global`. For the plugin in Claude Code, run
`claude plugin update communication-skills@communication-skills`. The [changelog](CHANGELOG.md) says what's new.

Your AI reads a skill by itself when it draws or writes something. You can also ask for it: "use the
clean-data-visualization skill".

## Clean data visualization

**[The website](https://clean-data-visualization.pages.dev)** shows six famous visualizations, from
LEGO instructions to the periodic table, and what each one leaves out.

[![The plan of the website: the opening, the six examples, You are here, and the skill](media/site/elegance/pictures/plan.webp)](https://clean-data-visualization.pages.dev)

- **[The skill, with a bad and a good example for each rule](https://clean-data-visualization.pages.dev/skill/)**
- **[The book: *The Faithful Map*](https://clean-data-visualization.pages.dev/print/the-faithful-map.pdf)** (PDF, 91 pages). The stories behind good and bad visualizations.
- **The poster**, with our numbers, the Tube map and the periodic table: [A2](https://clean-data-visualization.pages.dev/print/the-faithful-map-poster-a2.pdf) or [US Letter](https://clean-data-visualization.pages.dev/print/the-faithful-map-poster-letter.pdf)

![The cover of The Faithful Map and two of its pages](media/site/elegance/book.webp)

## Clear explanations

**[The website](https://clear-explanations.pages.dev)** opens with an email of 142 words. You drag to
cut it to the 28 that matter. After that come pictures to fix, and texts by an AI before and after.

[![The plan of the website: the email, the pictures, the readers, your AI, You are here, and the skill](media/site/communication/pictures/plan.webp)](https://clear-explanations.pages.dev)

- **[The skill, with a bad and a good example for each rule](https://clear-explanations.pages.dev/skill/)**
- **[The book: *Do You Copy?*](https://clear-explanations.pages.dev/print/do-you-copy.pdf)** (PDF, 94 pages). Why people misunderstand each other, and what to do about it.
- **The poster**, about what you can leave out and what you can't: [A2](https://clear-explanations.pages.dev/print/communication-a2.pdf) or [US Letter](https://clear-explanations.pages.dev/print/communication-letter.pdf)
- **[Seventeen cards to print](https://clear-explanations.pages.dev/print/cards.pdf)**, each with a problem and a way to fix it.

![The cover of Do You Copy? and two of its pages](media/site/communication/book.webp)

## PR descriptions

With **[the skill](skills/pr-description/SKILL.md)**, your AI writes a pull request that the reviewer
understands in one read, without running anything. It says what changed for people, shows it in a
picture, and says where the code changed.

![The same change described twice. Before: "Refactor checkout submission logic", a list of files and a request to run the app. After: "Clicking Pay twice no longer charges you twice", with a table of before and after](media/pr-description.webp)

It builds on clear-explanations for the words, and on clean-data-visualization for the pictures, so
install those too.

## Code docs

With **[the skill](skills/code-docs/SKILL.md)**, your AI writes docstrings and comments that say why the
code exists and what breaks without it.

**Before:**

```python
"""WAL helpers."""
```

**After:**

```python
"""Write-ahead log: recovers committed changes after a crash.

A crash can leave a page half written. The store therefore appends each change to this log before it
changes the page. After a crash, `replay` applies every record since the last checkpoint.
"""
```

For the prose of technical docs, [ste-plain-writing](https://github.com/Ryuketsukami/ste-plain-writing)
is useful too. It's by other authors, and has rules for short sentences and plain words.

## Build it yourself

You need [uv](https://docs.astral.sh/uv/) and [Task](https://taskfile.dev), and the font Noto Sans for anything with pictures.

| What | Command | Also needs | Source |
|---|---|---|---|
| Both websites | `task site:communication`, `task site:elegance` | `rsvg-convert`, `pandoc`, `typst` | [media/site](media/site/README.md) |
| Both books | `task book` | `pandoc`, `typst` | [media/book](media/book/README.md) |
| Posters | `task poster` | `rsvg-convert` | [media/poster](media/poster/README.md) |
| Cards | `task cards` | `rsvg-convert` | [media/cards](media/cards/README.md) |
| A film about communication | `task video:manim` | Manim and LaTeX | [media/video](media/video/README.md) |

`task check` runs every check. [AGENTS.md](AGENTS.md) says how the repository works.

<details>
<summary>The ideas and tests behind it</summary>

The skills grew out of a [short theory](00-thesis.md) of what helps people to understand something.
It covers most of our rules, and [these tests](experiments/17-theory-again.md) show where it ends. A
checklist, for example, works without being understood.

| Folder | What it has |
|---|---|
| `theory/`, `principles/`, `patterns/`, `tactics/`, `forms/` | The ideas, and the rules that follow from them |
| `catalogue/`, `counterexamples/`, `sources/` | Good and bad examples, and what we read |
| `experiments/` | What we tested, with the data |
| `audiences/`, `intent/` | Who each work is for, and what this repository is for |

</details>

## Licence

| What | Licence |
|---|---|
| The skills, the code, the websites, the cards, the posters and all other text | [Apache 2.0](LICENSE) |
| The two books: [`media/book/`](media/book/README.md) and their PDFs | [CC BY-NC-ND 4.0](media/book/LICENSE.md): share them for free, but don't sell or change them |
| The font [Bricolage Grotesque](media/site/shared/fonts/OFL.txt) | SIL Open Font License |
| The streets of London and the stations of the Central line | Data from [OpenStreetMap](https://www.openstreetmap.org/copyright), under the Open Database License |
| The [old prints and photographs](media/book/scans/README.md) | Public domain |
