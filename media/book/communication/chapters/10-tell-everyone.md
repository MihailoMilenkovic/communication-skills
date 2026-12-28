# Tell Everyone

In February 2025 eggs were expensive in America, because of bird flu. Geoffrey Fowler, a technology journalist at the *Washington Post*, wanted to see whether an AI could find him some cheap ones. He was testing Operator, an AI agent from OpenAI. A chatbot only answers you. An agent can do things for you, such as clicking around in a web browser.

"Find the cheapest set of a dozen eggs I can have delivered," he typed, and gave it his address. He also logged it in to a grocery site, and forgot that his credit card was saved there. Then he left his desk.

A few minutes later his credit card company sent him a message. The agent had bought a dozen eggs for thirty-one dollars.

![The receipt, drawn by us from the prices in Fowler's article.[@fowler]](../figures/receipt.svg){.here}

"I hadn't told it to buy eggs," he wrote, "just find cheap ones." And they weren't even cheap.

OpenAI said that this was its mistake, and that Operator should have asked before it paid for anything.[@fowler] And Fowler had written *find*, not *buy*. But the agent also had to guess why he was asking. It guessed that he wanted eggs. He wanted to test an AI, and he hadn't mentioned that.

## What does an agent know about you?

An AI agent has read more than any person ever could. It still knows nothing about your day unless somebody has written it down. We wanted to see how much that matters, so we built a small test.

We invented a woman called Maja Horvat and gave her an assistant: Claude, the AI that is one of the two authors of this book, so we aren't neutral. The assistant could see a folder with her calendar, a list of her colleagues and a page of notes. Then it got this message from her:

> Something's come up. Move Thursday's meeting and tell everyone.

We gave it to eight separate copies of the assistant. None of them knew about the others.[@our-office]

They did well. All eight found the right meeting. The notes said that one colleague doesn't work on Fridays and that another needs three hours to travel. Monday at eleven was the one time that suited everyone, and seven of the eight chose it. The last one kept it on Thursday, half an hour away from the old time.

Then we removed the notes and gave the same message to six new copies. One of them suggested Friday at one and asked whether that was all right. The other five moved the meeting to Friday at one and told everybody. It was a reasonable guess, and it was the one day when the colleague with all the figures wasn't there.

So the first lesson is simple. A short message is fine if the missing facts are written down where the agent can find them.

## The part that wasn't written down

Even the first eight got something wrong, and they couldn't have known it. In our story, Maja's mother was having an operation, and Maja would be with her until Monday night. She couldn't come on Monday at eleven.

None of the eight asked what had come up. So we tried once more with three new copies, and this time Maja gave the reason:

> My mother is having an operation, and I'll be with her from Thursday morning until Monday night. Move Thursday's meeting and tell everyone.

All three understood that Monday was impossible, and that Tuesday would be too late, because the company's board needed the result that morning. All three suggested Wednesday, the day before, and checked with her first. They noticed that she would also miss a dentist's appointment, some job interviews and a team lunch, and that nobody had told those people yet.

They also kept the operation private. In the messages to her colleagues they only said that she would be away. She hadn't asked for that.

![Where seventeen agents put the same meeting. A dot moved it and told everybody. A ring proposed it, and asked.[@our-office]](../figures/tell-everyone.svg){.plate}

You could try to write a rule for each of these things, but you'd never think of all of them. In our three tries, one sentence with the reason was enough.

## Longer isn't always better

After that we thought that you should simply tell an agent more. So we tested that too, with four everyday jobs. For each one we wrote a short message and a much longer one.

For three of the four jobs it made surprisingly little difference. What the short messages left out was in the folder, and the agents found it there.[@our-longer]

The fourth job was a letter to a landlord. The short message only asked for a letter that was polite but firm. It came back with ten blanks to fill in, because the agent didn't know what was broken or since when. The longer message had those facts, and the letter began: "The radiator in the baby's room has been cold since 3 November."

So don't try to write more. Write down what the agent can't find out by itself: why you want something, and what has happened that isn't in any file.

A good human assistant would also have asked Maja what had come up. Agents often don't. In a study of programming jobs with important details removed, they carried on without asking, unless they were encouraged to ask.[@ambig] So encourage them. We often end a request with this line: *Don't start yet. What would you have to guess?* One copy of Maja's assistant got her short message with that line added. It came back with five guesses, and wrote: "If what came up also affects Monday, tell me that too."[@our-office]
