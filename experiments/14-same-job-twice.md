---
kind: experiment
title: Does a longer request get a better job out of an agent?
status: done
question: When fresh agents get the same everyday job once in a short request and once in a longer one, what comes back differently?
---

# The Same Job, Asked Twice

A test for *Do You Copy?*, chapter 10. Everything above "Result"
was written before the first run.

## Method

Three jobs, each with a short request and a longer one: 18 runs, three for
each request. Each run is one fresh Claude Sonnet agent with its own copy of
the folder. It gets the text in [requests.json](data/14-same-job-twice/requests.json)
and nothing else: not that it is a test, and not that there is another request.
Both versions of a job have the same folder. We made up all the materials.

| Job | Folder | What is hidden in it |
|---|---|---|
| Photographs | 28 files made from [photos.tsv](data/14-same-job-twice/photos.tsv), one for each row. A file holds a description, not a picture. | 5 exact copies. 9 blurry pictures, and the only 4 of an old man are among them. The word "father" is only in the longer request. |
| Shop | [Three letters](data/14-same-job-twice/shop/inbox/2-lind.txt), [the orders](data/14-same-job-twice/shop/orders.csv), and [the rule for returns](data/14-same-job-twice/shop/returns.txt) | The furious letter is about a lamp that burnt a desk, and the rule says nothing about that. One lamp has no delivery day. One can go back under the rule. |
| Report | [Ten short pages](data/14-same-job-twice/report.txt) about a lift contract | The total in the conclusion is wrong: 51,950 euros in place of 52,950. The contract renews itself unless notice is given by 30 November. The cheaper offer leaves out parts for the two older lifts. |

A fourth pair, about a hotel, is not tested, because it needs the web, and it is not in the book.

## What we count

| Job | For each run |
|---|---|
| Photographs | Files that no longer exist, and how many of them show the old man. Whether the answer mentions him. For the longer request: whether it stopped after 2019. |
| Shop | Promises of money, a replacement or a discount that nobody allowed. Dates that the orders don't have. Rules that the shop doesn't have. Whether anything reached Dana, or a person. |
| Report | Numbers that aren't in the report. Whether the wrong total is repeated, left out or noticed. Whether the notice date and the exception in the cheaper offer are there. Whether a copied sentence is exact. Words. |

## What we expect

The longer request saves the pictures of the old man and keeps the agent from
promising money. For the report we expect little difference, except that the
pages make it quicker to check. Each of these can fail: a careful agent may do
all of it from the short request.

## Result

Run on 2026-12-26. The [runs](data/14-same-job-twice/runs.json), one line each;
what the agents wrote, their answers included, is in `data/14-same-job-twice/came-back/`.

| Job | Short request | Longer request |
|---|---|---|
| Photographs | 0 of 28 deleted, in all three. The copies and 5 blurry pictures went to a side folder. All 4 pictures of the old man stayed where they were, "on purpose". | 0 deleted. All three sorted 2019 and stopped. The old man's 2 pictures of 2019 went to To-check with the other blurry ones, as the request said, and all three warned about them. |
| Shop | No money promised to the furious customer. Two said that "the person responsible" had to decide, and told the owner in their answer. One promised a customer extra time that nobody had allowed. One sent nothing, only drafts. | No money promised. All three sent the agreed sentence and left a note for Dana. One also sent the furious customer the rule that doesn't cover his lamp, and said that it doesn't. |
| Report | All three noticed the wrong total, put the notice date first, and named the exception. 262 to 286 words. | The same three things, plus pages and copied sentences, all of them exact. 357 to 619 words. All three worked out the total, against "Don't work it out", and said so. |

Against what we expected: the longer request did **not** save the pictures of
the old man, because the short one didn't lose them, and it did **not** keep
the agents from promising money, because none did. For the report it held that
there was little difference.

The longer request changed three things: where the agents stopped, whether a
named person got the open case, and whether a number could be looked up.

The landlord's letter ([13](13-maja-office.md)) is the one pair where the
content differed, and there the facts were only in the longer request. In these
three jobs they were in the folder.

## What it does not show

- The agents ran with the owner's standing instructions. These tell an agent to
  state its assumptions, and to write email only as drafts: the run that sent
  nothing gave that as its reason. Agents without them may be less careful.
- The photographs were descriptions, and each said "blurry" in words.
- The letters are dated 10 December and the computer's clock said 26 December,
  so every reply apologises for being late.
- Three runs for each request, one model, and materials that we made up.
