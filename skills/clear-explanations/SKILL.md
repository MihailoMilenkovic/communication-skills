---
name: clear-explanations
description: Write or fix a text that somebody else has to understand. Use for emails, messages, docs, plans, PR descriptions, commit messages, error messages and talks, for anything that an AI agent will read, such as prompts, AGENTS.md and skills, and when a draft is unclear or too long. For charts and diagrams, use clean-data-visualization.
license: Apache-2.0
metadata:
  author: Mihailo Milenković
  version: "1.0"
---

# Clear explanations

# Do the work for the reader

The reader makes no effort. They read it once, quickly, and they won't look anything up or ask you what you meant. So do that work for them, and say only what helps them.

**Bad:** The log is in the build folder. Run the tests to see what fails.

**Good:** 2 of 180 tests fail, both because the test server was down. Nothing else is broken.

# Let curious readers go deeper

Nobody should have to dig, but everybody should be able to. The text makes sense without a single click, and everything behind it is one step away: the source, the data, the full log, the longer explanation.

- In a short text, use a link with a clear name: "all 180 test results", not "here".
- In a longer one, put a number such as [3] after the claim, and a list of references at the end.
- Put long details in a collapsed section or an appendix.

**Bad:** Most users liked it. Contact us for details.

**Good:** 41 of 52 users liked it [3]. And at the end: "[3] User survey, May 2026. All 52 answers (CSV), and the questions that we asked."

# The principles

## 1. Put the most important thing first

What they have to do, decide or know comes first. The background comes after it, if they need it at all.

**Bad:** Thanks for all your work on this! The slides look great, the venue is booked, and by the way we need your signature today.

**Good:** Please sign the venue contract today, or we lose the room. Everything else is ready.

## 2. Leave out what they don't need

Say each thing once. A text that is short and clear already is finished.

**Bad:** I looked at the logs, then I tried two older versions, and then I noticed that the certificate had expired.

**Good:** The site was down because a certificate had expired. It's renewed, and the site is back.

## 3. Use words that they know

Explain a new term where it first appears, or do without it.

**Bad:** The SLA for P1s is 4h TTR.

**Good:** If the whole site is down, we fix it within 4 hours.

## 4. Use one name for one thing

Don't switch words to sound less repetitive.

**Bad:** Restart the worker. If the job runner is still down, check the processor's log.

**Good:** Restart the worker. If the worker is still down, check the worker's log.

## 5. Show an example before the rule

People follow a real case easily. After that, the rule makes sense.

**Bad:** Discounts are applied in order of precedence, subject to category exclusions.

**Good:** You buy a coat for 100 euros with a 20% code and a 10 euro voucher. The code comes off first, so you pay 70. Percentages always come before vouchers.

## 6. Give every number something to compare it with

The usual value, the limit, or how it was before.

**Bad:** The page loads in 7 seconds.

**Good:** The page loads in 7 seconds. Last month it took 2.

## 7. Line things up

Three or more things with the same parts go in a table, or in a list with the same order. Two options, reasons and explanations stay in sentences.

**Bad:** Basic is 5 euros with 1 user. You get 10 users on Team, which costs 20, and there's support. Company has 100 for 90 euros, with support too.

**Good:**

| Plan | Price | Users | Support |
| --- | --- | --- | --- |
| Basic | 5 euros | 1 | no |
| Team | 20 euros | 10 | yes |
| Company | 90 euros | 100 | yes |

## 8. Leave a place for what's missing

Give every item its place, so that a gap shows.

**Bad:** Ben brings the drinks and Eva does the music.

**Good:** Drinks: Ben. Music: Eva. Food: nobody yet. Clean-up: nobody yet.

## 9. Say what it's for before the steps

Give the goal and what must not happen. Then they can deal with a surprise.

**Bad:** Go to the second door and ring the bell.

**Good:** Get this parcel to Ana today. Don't leave it outside. Go to the second door and ring the bell.

## 10. Tell everyone which part is theirs

Say it at the top, or write a separate message for each group.

**Bad:** One email of two pages about the office move, sent to everybody.

**Good:** Everybody: pack your desk by Thursday at 5 pm. Team leads: also send me your seating plan by Tuesday.

## 11. Ask for the decision that you need

Write down the question, which option you'd choose and why, the others, and who decides by when.

**Bad:** Let's discuss the database.

**Good:** Do we move the database this month or in March? I'd do it now, because it costs a weekend of work, and in March we'd pay 400 euros more. Ana decides by Friday.

## 12. Say what changed

Say what's new, and in one line what stays the same.

**Bad:** Attached is version 4 of the contract.

**Good:** Version 4 of the contract: the notice period in section 6 is now 3 months instead of 1. Nothing else changed.

## 13. Put it where people already look

Don't expect them to go and find it.

**Bad:** The new deploy steps are in the wiki, under Engineering / Processes / 2026.

**Good:** The deploy script prints the new steps when you run it.

## 14. Write down what you'd say out loud

Imagine that you're standing next to them. What would you point at and explain?

**Bad:** See the attached screenshot.

**Good:** In the screenshot, the total is 0 even though there are two items in the cart. It happens only with a voucher.

## 15. Sound like a person

Write it the way you'd say it to this reader. A chat message or a reply to one person has no headings or tables. But give each thing that they have to do or know its own short paragraph, so that they find it again at a glance. If different people have different tasks, use a list.

**Bad:** **Status:** Results are in. **Action required:** Continue medication. **Next step:** Book a retest.

**Good:** Good news, Biscuit's kidneys are fine.

Please keep giving him the tablets, and don't stop before the next test.

That test is in six weeks. Could you book it this week?

## 16. Stay with what you know

Don't fill a gap with a guess. Say what's missing, or ask.

**Bad:** The export failed, probably because of the update.

**Good:** The export failed at 9:40. We don't know why yet.

## 17. Write it to last

A guide, a README or a comment is read long after today. Describe how things are, and leave the story of the change to the commit or the pull request. If something is temporary, say what has to happen before it can go.

**Bad:** We recently moved the settings to config.yaml, so you no longer need the old .env file.

**Good:** All settings are in config.yaml.

# When an AI agent will read it

People ask when they aren't sure. Agents often guess and carry on. So give an agent the goal, the limits, and when to stop and ask.

**Bad:** Clean up the old test data.

**Good:** Delete the test users from the staging database, so that the signup tests can run again. Their addresses end in @test.example. Don't touch production. If you find more than 500, stop and ask me.

# When you review somebody else's text

List what you found, the worst first. For each one, quote the place, say what the reader would get wrong, and write the better version.

**Bad:** The second paragraph is a bit unclear.

**Good:** "Restart it after the update" could mean the server or the app. If they restart the server, everybody is logged out. Better: "Restart the app after the update. Leave the server running."

# Before you send it

Try it on a reader who hasn't seen this conversation:

1. Start a subagent, and give it the text and nothing else.
2. Tell it who it is: "You're a customer who ordered this morning. You have one minute."
3. Ask it: "What do you do next? What did you have to guess?"
4. Fix each place where it guessed or got it wrong, and try again with a new one. Stop when it gets everything right.

If you can't start a subagent, read the text yourself as that person, and answer the same two questions.
