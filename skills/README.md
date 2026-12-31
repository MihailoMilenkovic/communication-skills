# Communication skills

Four skills that teach your AI to draw and write so that people understand it.

- **clean-data-visualization** makes and fixes charts, tables, diagrams, slides and dashboards, so
  that people see the point.
- **clear-explanations** makes and fixes emails, messages, docs, plans and prompts. It leaves out what
  the reader doesn't need.
- **pr-description** writes titles and descriptions of pull requests that a reviewer understands in
  one read.
- **code-docs** writes docstrings, comments, test names and error messages that say why the code
  exists.

Your AI uses a skill by itself when it draws or writes something. You can also ask for one by name.

## Try it

- "Use clean-data-visualization to draw these numbers, so that the biggest change stands out: January
  120, February 125, March 210, April 130."
- "Use clear-explanations to shorten this email, and put what I need from the reader first." Paste
  your email after it.
- "Use code-docs to review the docstrings and comments in this file."
- "Use pr-description to write the title and description for this branch."

The skills are instructions and example pictures, with no code of their own. When you ask for a pull
request, **pr-description** has your AI post the text and its screenshots to GitHub.

## Install

In Claude Code:

```text
/plugin install communication-skills --marketplace MihailoMilenkovic/communication-skills
```

See examples of [clear pictures](https://clean-data-visualization.pages.dev) and
[clear texts](https://clear-explanations.pages.dev).

## Help

For a question or a problem, [open an issue](https://github.com/MihailoMilenkovic/communication-skills/issues).
