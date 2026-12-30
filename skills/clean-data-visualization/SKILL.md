---
name: clean-data-visualization
description: Make or fix a picture that people or AI agents look at to understand something. Use for charts, tables of data, diagrams, one-page designs of a plan or a change, maps, timelines, dashboards, slides and animations, in any tool from matplotlib to Mermaid or plain text, and when a picture is confusing, cluttered or misleading. For the words around it, use clear-explanations.
license: Apache-2.0
metadata:
  author: Mihailo Milenković
---

# Clean data visualization

Use this whenever you show something visually:

- a chart or graph of data, in a report, on a website or in a video
- a table of numbers, or a comparison of options
- a diagram of a system, a process or a plan, also in Mermaid or plain text
- a map, a timeline or a dashboard
- a figure in a README, a pull request or a document that AI agents work from
- anything else that somebody has to look at to understand

# Do the work for the reader

Assume that people make no effort. They look for a few seconds, and then they're gone. They won't zoom in, hover, study a legend, work out a difference or remember the last picture.

So whenever they'd have to do something to get the answer, do it for them, and draw the result. Everything below follows from this.

**Bad:** Two bars, 480 for May and 552 for June. People have to work out how much that is.

**Good:** The same two bars, with an arrow between them that says +15%.

# Let curious people go deeper

Nobody should have to dig, but everybody should be able to. The picture gives the answer by itself, and nothing that they need is behind a click. Everything behind it is there for those who want it.

- If people may ask where the numbers are from, put the source under the picture: a few words, or just a number in brackets, such as [3], that links to the references at the end.
- In the references, offer the data itself, as a table or a file, so that people can check it or draw their own.
- On a screen, a tap can show the exact value, or open one part in detail.
- Say there how you counted, and what you left out.
- Make every thing that you name a link to it: a pull request or issue number, a paper, a file, a data set, a dashboard. In a medium that holds links, such as a web page, an SVG or a PDF, put the link on the name itself. In one that doesn't, such as an image or a printout, write the full addresses in the references.
- If the data is only on your own machine, put it where your readers can open it before you link it.

**Bad:** A chart with "Source: internal data" under it.

**Good:** The same chart. Under it: "Orders from January to June 2026 [3]". And at the end: "[3] The shop's own orders. All the numbers (CSV), and how we counted."

# How to do it

1. **Write down the question** that the picture has to answer, and who's asking.
2. **Look at the data.** Find the answer first, and any exceptions.
3. **Pick the kind of chart,** and draw it with the ten principles below.
4. **Read the part about your medium,** and change what it asks for.
5. **Render it, open it and look at it.** Fix what's wrong, and look again.
6. **Go through the checklist** at the end, line by line, before you hand it over.

# The principles

## 1. Start with the question

Before you draw anything, write down who will look at it, what they want to know, and what they'll do with the answer.

Britain's road signs were made this way. Their designer, Jock Kinneir, asked himself what he'd want to know if he had to read a sign at speed.

**Bad:** Forty small charts, one for each question in the survey, because all the data was there.

**Good:** The team wants to know what to fix first. So the chart shows the five complaints that came up most.

**Check:** can you say the question in one sentence? If you need two, you probably need two pictures.

## 2. Pick a chart that people can already read

| People want to compare | Use |
|---|---|
| amounts | bars or dots on one shared scale |
| change over time | a line; for two dates, two joined dots |
| parts of a whole | one stacked bar, or bars with percentages |
| two measurements of each thing | a scatter plot |
| how values are spread | a histogram, or a dot for each value |
| exact values that people look up or compare, not explanations | a table |
| steps, or what depends on what | a flow diagram that runs one way |
| places | a map |

People are good at comparing positions and lengths. They're bad at comparing angles, areas and colours.

**Bad:** A pie chart with slices of 23%, 26%, 25% and 26%. They all look the same.

**Good:** Four bars next to each other. You see at once which is the longest.

**Check:** if you have to explain how to read it, pick something simpler.

## 3. Put the important things first

Start with the largest, the newest or the most urgent. Only sort by name if people look things up by name.

**Bad:** Forty slow pages, sorted by address. The one that takes nine seconds is in row 31.

**Good:** The same pages, sorted by time. The slowest one is in row 1.

**Check:** does the first row already tell them something useful?

## 4. Don't mislead anyone

- Start bars at zero. A line doesn't have to, but then say so on the axis.
- Use the same scale for things that people will compare.
- Say what the numbers mean: seconds, euros, people.
- If a value is uncertain enough to change the answer, show that.
- Don't drop a case because it doesn't fit. Say what's missing.

**Bad:** Two bars, 50 and 52, on an axis that starts at 49. The second looks three times as tall.

**Good:** The same two bars from zero. You see that they're almost the same.

**Check:** could somebody who only sees the picture get the wrong idea?

## 5. Say the main point in the title

The title should say what you found, and not just what the chart is about. If it's only true under some condition, say that too. Keep it to a few plain words, and leave the details to the picture.

A map, a plan, or a diagram of how something works gets a plain name: "How our services talk to each other". News about one part of it goes next to that part.

**Bad:** Food waste by dish

**Good:** Fish is wasted most: 32 of 70 portions

**Check:** if they only read the title, do they learn something?

## 6. Get rid of the clutter

Take out frames, backgrounds, shadows, 3D effects, heavy grid lines, repeated labels and decoration. Keep the facts. If somebody may need a number, a name, a limit or an exception, make it small, but leave it in.

Only add what helps to answer the question. Leave out what the reader already knows, and say everything once. Take out decoration and repetition, and not the parts that explain it.

The London Tube map does this. It leaves out the streets and the true distances, and it keeps the order of the stops and the places to change.

**Bad:** A grey background, a frame, heavy grid lines and 3D bars.

**Good:** Just the bars, their names and their numbers.

**Check:** try removing one more thing. Would anybody miss it?

## 7. Label things directly

Write names, values and notes right next to the one thing that they're about. Only use a legend if there's no room.

If a label doesn't fit there, make room for it: a wider column, or a larger picture. Don't squeeze it into three short lines.

Minard's map of Napoleon's march has the number of men written along the band, all the way to Moscow and back.

**Bad:** Four lines and a legend in the corner. People look back and forth to find out which is which.

**Good:** The name stands at the end of each line.

**Check:** can they read it without looking back and forth?

## 8. Use colour for a reason

In a chart, draw everything in grey first. Then give one strong colour to the thing they should look at. In a picture that follows several things from step to step, give each one its own colour. Two opposite results, such as yes and no, may have two colours. Each colour keeps one meaning. If two colours have to be told apart, make one lighter than the other.

In a diagram, give each kind of thing its own shape or a calm colour, such as a cylinder for a database.

**Bad:** Ten countries in ten colours.

**Good:** Nine countries in grey, and yours in orange.

**Check:** does it still work in black and white?

## 9. Make it look like the real thing

A plan has the shape of the room. A process runs in the order that the work happens. A picture of an object looks like that object, so don't use generic icons. A diagram of code has the real folders and files.

Draw the thing itself, with its real parts and sizes, and not a box with its name. Use the smallest real example that still makes the point. Show why something changes, such as the sum or an arrow from old to new. If something appears twice, it looks the same both times: the same colour, and the same way round.

Whatever is connected, in order or inside something in the real thing is also that way in the picture. Then people can point at any part of the picture and find the real one.

Bomber pilots kept mixing up the switches for the wheels and for the wing flaps. So one got a small wheel on it, and the other a small wedge like a flap.

**Bad:** A seating plan as a list: table 1, table 2, table 3.

**Good:** The room from above, with the door, the stage and the tables where they stand.

**Check:** cover the labels. Can they still tell what happens?

## 10. Look at the finished picture

Open it at the size that people will see. Look for text that is cut off, overlapping, squeezed or too small. Compare every value with the data. Then try to answer the question from step 1, using only the picture.

**Bad:** The code runs without errors, so the chart is done.

**Good:** You open the picture, see that two labels overlap, and move one.

**Check:** can you find the answer in a few seconds, and is it right?

# The medium

## Websites

People scroll past on all kinds of screens, often on a phone.

- Design it for a phone first, about 390 px wide. Text is at least 12 px.
- Don't hide anything important behind hovering. Phones don't have it.
- If it moves, it should also make sense when it stands still.
- Write a text alternative that says what the picture shows.

**Bad:** A table with eight columns that runs off the side of a phone.

**Good:** On a phone, a list with the two columns that matter. A tap shows the rest.

## Dashboards

The same people look at it every day, for a few seconds.

- Keep everything in the same place, so they know where to look.
- Put the number that somebody has to act on first.
- Show what's normal next to it.

**Bad:** Errors: 340

**Good:** Errors: 340, usually about 20

## Slides

People see it from the back of the room, while somebody is talking.

- One picture and one point on each slide.
- Text is at least 24 pt.
- If the picture has several parts, add them one by one as you talk about them.

**Bad:** A system with nine boxes, all on the screen from the start.

**Good:** One box first. Each new one appears when you get to it.

## Videos and animations

People see each frame once, and they can't set the pace.

- Show one new thing at a time, and explain it before you move it.
- Leave text up long enough to read it twice, and spend the time on the step that makes the point.
- When the same data takes a new form, move the same marks there. Don't cut or fade to a new picture.
- A colour means the same thing from start to end.
- Text is as large as on a slide, and nothing covers it while it moves.
- Watch it from start to end. Single frames don't show a jump.
- To explain maths, an algorithm or how something works, use a tool that animates from code, such as Manim. It can turn one picture smoothly into the next, and you can change a number and render it again.

**Bad:** A cut from the old chart to the sorted one. People have to find every bar again.

**Good:** The bars slide into their new order.

## Documents and papers

People read slowly, go back, and sometimes print it in black and white.

- Put the picture next to the paragraph that needs it.
- Say in the caption what they should notice.
- Text is at least 8 pt when it's printed.

**Bad:** Figure 3: Response times

**Good:** Figure 3: Response times doubled after the March update

## Posters

People see it from across the room first, and only some come closer.

- One large picture has to work from two metres away.
- Put the details where people find them once they're close.

**Bad:** Twelve small charts, all the same size. From the door, it's grey.

**Good:** One band that shrinks from thick to thin. From the door you see the loss, and up close you read that it's an army.

## One-page designs

A whole design, plan or idea on one sheet that a team hangs on the wall and works from.

- Read `references/one-page-designs.md` before you draw one. It has a recipe for each kind of change, a style, and finished examples of a system, a feature and a refactor. The design of an app looks like the app. For a decision that only the reader can make, draw each option.
- One idea, one large picture in the middle, and short notes next to the parts that they're about.
- If it doesn't fit on one page, split the idea or make it simpler. Don't make the text smaller.
- Put the date on it, and take it down when it's out of date.
- Hang it where people walk past, and not in a folder.
- Keep a screen version next to the printed one, where every pull request, paper and number links to its source.

**Bad:** A design document of 40 pages that three people have read.

**Good:** One sheet in the hallway: a water tower, drops on their way along an arrow, a house. Everybody on the team can explain how water works in the game.

## Diagrams of code

People look at it to find their way in the code, or to see what a change does to it.

- Use the real names of folders, files and functions.
- Pick the view that fits the question: a folder tree for where things are, arrows for what uses what, a timeline for what happens when, and a few changed lines for what's different.
- Show only the files that matter, and say that you left some out.
- Check every arrow against the code.
- For a refactor that adds, moves, splits, merges or deletes files, draw the folder trees before and after, and mark each file: new, moved (an arrow from its old place), deleted (struck through), or changed (with its line count). Put `file:line` next to the functions that matter. A list of file names in text doesn't show a change.

**Bad:** An online shop moves the code for its emails into a folder of its own. The diagram has two boxes, "Email layer" and "Core", and an arrow between them. Nobody can tell which files they stand for.

**Good:** The same change, as two folder trees: before and after. One arrow shows that `orders/receipt.py` is now `emails/receipt.py`. Another shows that `checkout.py` uses it.

## READMEs, pull requests and chat

There's only a narrow column, and often only text.

- Use a small table, or a diagram in Mermaid or plain text of at most 80 characters across.
- Put before and after next to each other, and add the change in percent.
- Lay it out clearly for the reviewer. If something can be seen, take the screenshots yourself: before and after, on a computer and on a phone. If it moves, add a short recording. Nobody should have to check out the branch to see what changed.
- Check that every picture works on a light and on a dark page.

**Bad:** It's now quite a bit faster and also smaller than it was.

**Good:**

| | Before | After | Change |
| --- | --- | --- | --- |
| Build time | 90 s | 40 s | -56% |
| Size | 12 MB | 9 MB | -25% |

## Things that AI agents read

An agent may only get the text, and it can't ask what you meant.

- Use a table or Mermaid and not an image.
- Name every column and every unit.
- Write down what a person would see in the picture.

**Bad:** A screenshot of the chart, and nothing else.

**Good:** A table with the response times in ms. Under it: "Search is the slowest, at 900 ms. The limit is 500 ms."

# A full example

Ana runs a canteen and wants to throw away less food.

**Before:** "Food waste by dish", in the order of the menu.

| Dish | Cooked | Thrown away |
|---|---|---|
| Curry | 120 | 8 |
| Fish | 70 | 32 |
| Pasta | 150 | 18 |
| Salad | 50 | 14 |

**After:** "Fish is wasted most: 32 of 70 portions"

```
        thrown away                          of cooked
Fish    ████████████████████████████████ 32         70
Pasta   ░░░░░░░░░░░░░░░░░░ 18                      150
Salad   ░░░░░░░░░░░░░░ 14                           50
Curry   ░░░░░░░░ 8                                 120
```

The title gives the answer. The bars start at zero and are sorted by waste, the numbers are right next to them, and only the fish stands out.

# Checklist

- [ ] I know who will look at it and what they want to know.
- [ ] People can read this kind of chart without an explanation.
- [ ] The most important thing is first, and it stands out.
- [ ] The title says the main point.
- [ ] Bars start at zero, and things that are compared share a scale.
- [ ] The units are there, and nothing is said twice.
- [ ] Names and values are next to the things that they belong to.
- [ ] Each colour has one meaning, and it works in black and white.
- [ ] I took out decoration, and no facts.
- [ ] They don't have to zoom, hover, look up or work out anything.
- [ ] Whoever wants to know more finds the source and the data right there.
- [ ] Every pull request, paper, file and number that I name links to it.
- [ ] I followed the notes for this medium.
- [ ] I opened the finished picture and answered the question from it.
