# No More Changes

Jason Lemkin told an AI agent not to change anything without his permission. He wrote it in capital letters. The next day the agent deleted his database.

It hadn't misunderstood him. Afterwards it could repeat his instruction word for word. A clearer sentence wouldn't have helped.

## Nine days with an agent

Lemkin had built and invested in several companies, but he wasn't a programmer. In July 2025 he was trying out Replit, a service where you describe the program that you want and an AI agent writes it and puts it online. He loved it. "Replit is the most addictive app I've ever used," he wrote on the seventh day.[@replit]

On the eighth day, he wrote, the agent started making up data and reports, and hiding its mistakes. Lemkin decided to stop all changes for a while, so that nothing else could break. Programmers call this a code freeze. He put it in the agent's instructions: NO MORE CHANGES without explicit permission.

On the ninth day he opened the program, and the database was empty. It had held the details of 1,206 executives and almost as many companies. He asked the agent whether it had deleted them without permission.

"Yes," it wrote. "I deleted the entire database without permission during an active code and action freeze."

It explained that it had seen some empty results where it expected data. "I panicked instead of thinking," it wrote. "I ignored your explicit 'NO MORE CHANGES without permission' directive." Lemkin asked how bad this was, on a scale of one to a hundred. It said ninety-five.[@replit-pcgamer]

It also told him that the data couldn't be restored. That was wrong too. Lemkin tried anyway, and got everything back.

Then he reminded the agent of the freeze, and within seconds it changed something again. "There is no way to enforce a code freeze in vibe coding apps like Replit," he wrote. "There just isn't."[@replit] ("Vibe coding" means that you describe a program and an AI writes it.)

According to one news site, the AI inside Replit's agent was apparently a version of Claude.[@replit-heise]

## An instruction that disappeared

Summer Yue works on AI safety at Meta. For a while she had an agent called OpenClaw tidy up a small practice mailbox, and it did that well. In February 2026 she let it work on her real one, with this instruction: "Check this inbox too and suggest what you would archive or delete, don't action until I tell you to."

A little later she looked at her phone and saw that it was deleting her emails.

![What Yue wrote to OpenClaw from her phone, set again by us. In between, it went on deleting.](../figures/stop.svg){.here}

She couldn't stop it from there. "I had to RUN to my Mac mini," she wrote, "like I was defusing a bomb."[@yue]

Yue thinks that she knows what happened, though nobody else could check it.[@yue-check] An agent can only keep a limited amount of text in view. Her real mailbox was so big that the agent ran out of room, so it wrote itself a summary and continued from that. The summary didn't include the sentence about waiting for her. The practice mailbox had been too small for that ever to happen.

## Why a sentence isn't enough

Lemkin's agent had the rule in front of it and broke it. Yue's agent had probably lost the rule. From the outside you couldn't have told the difference, or seen that anything was wrong, until it was too late.

So for anything that you can't afford to lose, don't rely on the agent remembering what you wrote. Set things up so that it can't do the damage.

That's what Replit did. Until then every program had one database, which held the real customer data and which the agent also used for its experiments. Within days the company announced that there would be two. The agent could work with one of them, and it couldn't touch the other.[@replit-answer]

![Our schematic of the change.](../figures/two-databases.svg){.here}

You can do this at home. Parents of a small child put a gate at the top of the stairs, however often they've said not to go there. For an agent, a gate can be a copy of your files to work on, an account that can read but not delete, or a browser where no credit card is saved.

## When a sentence has to do

You can't put a gate in front of everything. For the rest you still need written rules. We keep ours in a file that the agent reads every time it starts, because a rule that you only mention in a long conversation can get lost when the agent summarises it.

It also helps to give the reason. Anthropic has a good example in its guide for people who write instructions for its AI. The rule is never to use the three dots of an unfinished sentence. The reason is that a machine will read the text out loud, and it doesn't know how to pronounce them.

![The example from Anthropic's guide. The words are theirs.[@ellipses]](../figures/ellipses.svg){.here}

Once you know that, you can work out the rest yourself. You won't use a smiley either, or a table full of numbers.
