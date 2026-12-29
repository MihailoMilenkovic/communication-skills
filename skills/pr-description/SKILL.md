---
name: pr-description
description: "Write or update a pull request title and description. Use when creating a PR, when a PR's scope changes, or when the user asks to rewrite a PR description."
license: Apache-2.0
metadata:
  author: Mihailo Milenković
  version: "1.0"
---

# PR Description

Write the description for the reviewer, from the first line. `$clear-explanations`
has the rules for the text, and `$clean-data-visualization` has the rules for
each picture, chart, and table. This skill adds what is special about a PR.

## Lay it out clearly for the reviewer

Assume that the reviewer reads once and runs nothing.

- **Never ask the reviewer to run, open, or check something.** Do it yourself,
  and show what you saw: a short table of the checks and their results.
- **Show what can be seen.** For a change to a UI, a page, or a picture, take
  the screenshots yourself: before and after, on a computer and on a phone. If
  it moves, add a short recording.
  - **Opt-out:** skip pictures when the repository's `AGENTS.md` or the
    author's own instructions say so, such as `PR pictures: off`. Then say in
    one line what the reviewer would see.
  - **Never** show a credential, customer data, or an internal host or path in
    a picture. Use synthetic data, or describe the change in text.
- **Lead with a one-page design** when the PR changes how something works: a
  feature, a refactor that moves files, a change across several parts, or a
  choice the reviewer has to make. One picture of the whole change, with a
  short note next to each part, tells the reviewer more than paragraphs of
  text. Mark what the PR adds, changes, or removes. For a choice, draw a
  design of each option, the recommended one first.
  - **Screens**, such as a website or an app flow: one image with the
    screenshots, in the order that people meet them.
  - **Code or a system**: a Mermaid or plain-text diagram with the real names
    of the files, modules, or services.

  Skip it for a change to one screen or one part, a small fix, or a large
  mechanical change, such as a rename. "One-page designs" and "Diagrams
  of code" in `$clean-data-visualization` have the rules.
- **Show where the code changes.** Put a small folder tree in the picture or right
  below it: each changed file in its folder, with its line counts and a few words
  on what changes there. With more than about ten files, show the folders with a
  file count. A link on a function name doesn't replace the tree, because nobody
  sees the folder without a click.

  ```text
  shop/
    checkout/
      SubmitButton.tsx    +34 -16   locks after the first click
      PaymentClient.ts     +2  -6   sends one key for each order
    tests/
      checkout.test.ts    +39       clicks twice
  ```

- **Give a measured change in percent,** such as a time or a size, next to its
  before and after numbers, with the number of runs and their range. A count of
  cases needs no percent: "3 of 3 cases failed before, and none fails now".
  When the runs vary a lot, lead with the part that the change affects, such as
  "loading the photos: 20 to 90 s before, 5 s now", and not with one run against
  a median.
- **Say it once.** Leave out of the text what the picture already shows. A set
  of numbers goes in the picture or in a table, and not in both. The first lines
  can repeat the one result that matters most.
- **Keep links out of the sentences,** except the one or two that prove the main
  claim. The folder tree says where the code is. Put links to logs, runs and
  single lines of code in `<details>`.
- **About 250 words** before the first collapsed section: what changed and why,
  the one-page design or one table, and any decision that you need. When a
  picture can say it, draw it instead of writing it. The rest goes in
  `<details>`, or out.

## Content

- **Closing issues.** When a PR closes an issue, the first line is
  `Closes <issue link>`, one line per issue. The issue is a link, never raw
  text: `#123` in the same repository, or a Markdown link such as
  `Closes [ENG-123](https://linear.app/<workspace>/issue/ENG-123)` for Linear.
  In a stack, the PR that completes the fix closes the issue; earlier PRs link
  it without `Closes`.
- **What changed and why, then what you checked.** Do not retell how the work
  happened; the commits hold the chronology. Fold design decisions into one
  "what changed" section, with no per-commit bullets.
- **What to know before you approve.** When the change has a catch, give it a block
  of its own, with three points at most: a private function that it depends on, a
  case that it doesn't cover, or something that gets worse.
- **Action-required items stand out.** Put migrations, deploys, and
  operational work in their own prominent block.
- **The checks are results, not tasks:** what ran, pass or fail. Leave out
  verbatim output unless a specific number matters.
- **No stack links.** In a native GitHub PR stack, do not write "Based on" or
  "Next" links: GitHub shows the order, and the links go stale when the stack
  is reordered.
- **No agent branding** such as `[codex]` in the title.
- **No plan codes.** Describe the work, and link related PRs with their
  titles. A code goes in the title only when the repository's merge gate
  needs it.
- **Short sections.** Break dense rationale into bullets, ASCII diagrams, or
  `Included` / `Deferred` lists. A table is for values, such as measurements
  and test results, and not for the rationale.

## Pictures

Upload each picture as a GitHub attachment. Commit no picture only for the
description. In the body, write the picture's local path where the picture
goes, and pass the same path to `--attach`:

```markdown
![What the picture shows](./after.png)
```

```bash
gh pr edit <number> --body-file body.md --attach ./after.png
```

`gh` uploads the file and puts the attachment's address in place of the path.
`gh pr create` and `gh pr comment` take the same flag, once for each file. It
needs `gh` 2.99.0 or later, and write access to the repository.

- **Use no `blob/...?raw=true` address in a private repository.** It loads only
  in a browser that is signed in to GitHub, so the GitHub app shows no picture.
- **Keep the attachment addresses when you edit a description.** Start from the
  current body: `gh pr view <number> --json body --jq .body`.
- **On GitHub Enterprise Server**, which `--attach` does not support, push the
  picture to a branch that nobody deletes, and link it at its commit:
  `https://<host>/<owner>/<repo>/blob/<commit sha>/<path>?raw=true`.

Check that the picture is readable on a light and on a dark page.

## Mechanics

Pass the body through a single-quoted heredoc:

```bash
gh pr create --title "<title>" --body "$(cat <<'BODY'
...
BODY
)"
```

The quotes on the heredoc tag stop all shell interpolation. Write plain
backticks for inline code and fences, as in a Markdown file. Do not escape
them as `` \` ``: the backslash reaches GitHub and breaks the code formatting.
