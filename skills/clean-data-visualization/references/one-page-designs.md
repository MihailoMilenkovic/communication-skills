# How to draw a one-page design

A whole design, plan or change on one page. `SKILL.md` has the principles, and this file says what to draw and how it looks. If the project has a user interface, the design takes its style from the app.

Finished examples show the result. Copy their values, and not their layout:

- `one-page-system.svg` shows a whole system, or a large plan: the architecture of a shop, and what each pull request adds to it.
- `one-page-feature.svg` shows one change to a system. It shows how the parts of a shop work together, follows one order through them, and says what happens when something goes wrong.
- `one-page-refactor.svg` shows the folders before and after a change.
- `one-page-option-a.svg` and `one-page-option-b.svg` show two options of one decision, on the same page layout.

# Choose what to draw

Write down the one question that your reader has, and let it decide the form. No two designs need to look alike.

| The reader asks | Draw |
|---|---|
| How does the whole thing work? | the architecture: each part where it runs, and what travels between them |
| What happens when somebody does this? | one real case, from start to end |
| Where does the code go? | the folder trees, before and after |
| What happens when two things collide, or one fails? | a timeline, with one row for each thing that acts |
| What will it look like? | the screen, before and after |
| How much better is it? | bars, before and after |

Make one design for the whole change. It can combine several of these, one below the other, as `one-page-feature.svg` does with a map and a timeline.

If a feature does several separate things, consider splitting the feature itself. Then each part gets a design of its own.

Show the real thing: file names, code, screens and values that exist. A box with a name that you made up says little to somebody who knows the code.

**Bad:** Three boxes, "Input layer", "Processing" and "Output", with arrows between them.

**Good:** Order 1042, a lamp for 38 euros, on its way from `checkout.py` to Ana's inbox.

# Draw it, don't write it in boxes

If you took the lines and boxes away and the text still said everything, it's a list and not a picture. Let the place, the length and the shape of each thing carry the meaning:

- **Time** is a direction. Something that waits is a bar, as long as the wait. Something that happens once is a mark.
- **A condition,** such as an outage, is a band behind everything that it affects.
- **What people get** is drawn as they see it: the email, the screen, the file.
- **Today and with the change** share one scale, one above the other, so that the difference stands out. If the same thing happens in both, such as a failure, put it at the same place in both. Then people see that only the result differs.

- **"Before" and "after"** are only for two versions of the same thing. Don't use them for the steps of a story. A step says what happens in it, in the present tense.

**Bad:** Step 1 is called "Before: Ana paid". People think that it's the old version of the shop.

**Good:** Step 1 is called "Ana pays".

**Bad:** A box called "Send job" with the text "10:03 email is down, 10:04 email is down, 10:05 sent".

**Good:** Two crosses inside the grey band of the outage, and a tick right after it.

# Recipes

- **A feature.** Three parts, from top to bottom:
  1. **How it works:** a small map of the parts, for a reader who doesn't know the system. Mark what is new, and the path that goes away.
  2. **One real case:** follow one input or one request, with real names and values, and end with what the person gets. Show the same case without the feature, if that's what makes the point.
  3. **When something goes wrong:** the two or three cases that people will ask about, and what happens then.
- **A refactor that adds, moves, splits, merges or deletes files.** Draw the real folder tree before on the left, and after on the right. Mark each file: new (a blue box and "new"), moved (an arrow from its old place), deleted (grey, with a line through it), or changed (`+31 -2` in blue). Put `file:line` next to the few functions that matter.
- **A system, or a large plan with several pull requests.** Draw the architecture, as it is when everything is done:
  1. **The parts stand where they run:** the devices on the left, your own code in the middle, the database and other companies on the right.
  2. **Each part shows what's really in it.** If people see a screen, draw it as the app shows it, and name what's stored in plain words, such as "chat" or "orders". Show routes, files and table rows only if the change is about them, as in `one-page-system.svg`, where the pull requests add them. Use the same case everywhere, such as order 1042, so that people can follow the core workflow from part to part.
  3. **Each arrow says what travels.**
  4. **If it helps, tag what each pull request adds,** and list the tags under the title. Leave out the details that only matter inside one pull request. The order of the work belongs in the plan.
  5. **At the bottom,** say the main idea and the main risk, in one line each.
- **A migration or a sequence.** Draw time from left to right, with one row for each thing that acts or changes. Mark the point where the old way stops and the new one starts.
- **A change to a screen.** Draw the page as the app shows it, with its real labels and data, as "Use the app's own style" says. If the page exists today, show it before and after.
- **A measured improvement.** Draw the bars from zero, with the value on each bar and the unit in the label. Name the benchmark and the version that it ran on.

# Use the app's own style

If people use the project through a screen, such as a website or a phone app, the whole design looks like that app: the background, the fonts, the colours and the shapes. Then people recognise their app, and they can judge the new screen itself. For everything else, such as a library, a command line tool or a server, use the generic style in the next section.

1. **Find the style in the code:** the theme file, such as `styles.css` or the Tailwind config. Then look at a screenshot of the real app, because the theme doesn't show how the parts look together. If a theme can be light or dark, use the one that people see first.
2. **Give each colour of the generic table one from the app:**
   - the background: the page
   - the panels and boxes: the cards
   - the ink and the greys: the text, the second text and the lines
   - the blue: the accent, which is the colour of the main button
   - the orange: the warning colour
3. **Draw each screen as the app would show it,** with its own buttons, pins, avatars and corners. Copy their colours and shapes from the code.
4. **Mark what's new around the screen, and not inside it.** The accent already means something in the app, often "you can tap this". So put a ring in the accent around the new part, or put the heading above the screen in the accent. Don't recolour a button or a pin to say that it's new.
5. **Keep the sizes, the margins and the limits for text** from this guide. Check that people can read each text on its background: a contrast of at least 4.5 to 1.
6. **Name the app's fonts first, and a common one last,** as in `font-family="Inter, Noto Sans, sans-serif"`. Whoever opens the SVG may not have the app's fonts, so the text has to fit with both. Make the PNG with the real fonts, for example in a browser that loads them from the app's packages.

**Bad:** The app is dark with pink buttons, and its design is white with blue boxes.

**Bad:** Every pin on the app's map is pink, and the new pin is pink too, "because pink is new".

**Good:** The map and its pins look like they do in the app. A pink ring goes around the new panel under the map.

# The generic style

Grey is what's there already. Blue is what the design adds or changes. Orange is only for a draft: a question that nobody has answered yet.

| Part | Value |
|---|---|
| Canvas | an SVG with `viewBox="0 0 1000 H"`, and `width="1600"` with the height to match, so that it opens large, a white `<rect>` behind everything, and margins at x 30 and 970 |
| Font | `Noto Sans, DejaVu Sans, Helvetica, Arial, sans-serif`; code in `Noto Sans Mono, DejaVu Sans Mono, monospace` |
| Title | 28, bold, at y 52 |
| Subtitle | 18, grey, at y 88 |
| Text | 18; headings of boxes 19 bold; labels and captions 16; text inside a drawn screen, times on a scale, and code 15. Nothing is smaller than 15 |
| Ink and greys | text `#1b2530`; second text and arrows `#5b6773`; lines of boxes `#9aa5b1`; rules `#d5dbe1`; panels `#f4f6f8` |
| Blue | `#1f5fa8`, and `#eaf1f9` to fill a box |
| Orange | `#c2410c`, and `#fff7f2` to fill a box |
| Box | `rx="10"`, `stroke-width="2"` |
| Footer | 18, grey, the last line: the version or commit that the design describes, and the date |

Set colours and fonts as attributes, and not in a `<style>` block, because some pages remove it. Keep everything inside the file: no linked images, fonts or scripts.

# Keep the text short

- The title says one point in plain words. The subtitle adds one line at most.
- The whole page has about 200 words at most. Count everything that people read, with the title, the labels, the times and the last line. If there are more, take out what the reader doesn't need to say yes or no.
- A box holds at most three short lines. The rest goes in the document that the design belongs to.
- Show database keys, commands and error codes only if the change is about them. For a change that people see, show what they see.
- Name times and events as people see them, and not how the program does it: "within 10 seconds", and not "at the next poll".
- Call people by their name in the story, or say what they did, such as "the person who paid". Don't make up a noun for them, such as "the payer".
- Show at most three cases where something goes wrong, in one line each. A column of rules is a document.
- If it still doesn't fit, make the page longer before you make the text smaller. If it's still too much, the change may be doing several things at once.

# Propose one design

Decide how it works, and draw that. The reader says yes, or says what to change. Don't draw a list of options for them to pick from, because then they have to do the design.

- Drawing one real case from start to end shows you what nobody has thought of. Look for the answer in the code and the documents. If it isn't there, choose the answer that you'd recommend, and draw it like the rest.
- Say under the picture, or in the message that comes with it, which choices are yours, with the reason, in one line each. What you didn't choose goes in the document.
- Ask first only if nobody but the reader can know the answer, such as a budget. If the answer changes the whole design, draw a design for each option, as the next section says. If it changes one part and you have to show a draft before you get it, put a small orange circle with a number at the place, and the question in a dashed orange box.

**Bad:** "Owner picks: 1. Try for 20 minutes (recommended). 2. Try for a day. 3. Try only once."

**Good:** The picture shows a job that tries for 20 minutes. Under it: "Then it alerts the team, because Ana is waiting for her receipt."

Then check the answers themselves, because a clean picture makes a weak design look finished. How long does it keep trying? Can anybody be charged, or get something, twice? Who finds out when it gives up? And is the title still true in each of those cases?

# Compare designs for an open decision

Some choices change the core of the design, and the right answer depends on things outside the code, such as whether to pay for a second email service. The reader makes those choices. Draw a full design for each option, and let the reader compare.

- **Two or three options.** Leave out one that you wouldn't build.
- **The same page for each:** the same case, scale, layout and colours, so that only the difference stands out.
- **Your recommendation first,** with "recommended" in its title. Each title names the option and its main cost.
- **Each design is complete,** with its failure cases and its main risk. A design that you drew with less care loses for the wrong reason.
- **The reader can answer with a change,** such as a mix of two options. Redraw the options on the same layout, say what changed, and ask again.

`one-page-option-a.svg` and `one-page-option-b.svg` are a finished pair: only the path, the time of the receipt and the cost differ.

After the choice, the chosen design is the design, and the others stay with the decision. All other choices stay yours.

**Bad:** One design with an orange box: "Do we pay for a second email service? A or B?"

**Good:** Two pages of Ana's order in the same outage, one for each option.

# Show it large

People open a design on GitHub, where a column is about 900 px wide. A `viewBox` 1600 wide shrinks to half there, and nobody can read it.

- Keep the `viewBox` 1000 wide, and make it taller when you need room. `width="1600"` only sets how large the file opens, and doesn't make the text smaller.
- In a pull request, an issue or a README, show a PNG that is 2000 px wide, and not the SVG. A click on it then opens the large version.
- In a pull request or an issue, upload the PNG as an attachment: write `![What it shows](./design.png)` in the text, and pass `--attach ./design.png` to `gh` 2.99.0 or later. Don't link a file of a private repository with `?raw=true`: the GitHub app can't load it.
- In a README, commit the PNG and link it by its relative path.
- Link the SVG under it, for whoever wants to edit it.

# Look at it

1. Turn the SVG into a PNG, for example with `rsvg-convert -w 2000 design.svg -o design.png`, and open it.
2. Check that no text overlaps, touches an edge or runs out of its box.
3. Open it 390 px wide, like on a phone. People will zoom in for the small text, but the title and the order still have to make sense.
4. Ask somebody who hasn't read the plan what it shows, why it matters, and what they'd have to decide. The last answer should be: only yes or no. A subagent that gets only the picture works too.
