# Her Spare Room

Your aunt has locked herself out of her flat. You text your brother, who doesn't know about it yet: "Do we still have her spare?"

You mean her spare key. With your aunt standing outside her own door, what else could it be? But your brother hasn't heard about the door. He thinks of her spare room, tells you that it's free, and goes to make the bed.

We used this message in an experiment, to find out how much you need to say to somebody who doesn't know what you know. Often one more word was enough.

## The experiment

We wrote a set of everyday messages with the help of an AI. In each of them the writer knew something that the reader didn't. Then two copies of a small language model played the writer and the reader. It's the same kind of program as a chatbot, only much smaller.

The writer left out every word that it thought was fairly obvious. The reader filled each gap with its own best guess. Out of 126 messages, 103 came out right. The one about the aunt didn't. The writer had left out *key*, and the reader filled in *room*.

![Three messages from the test, with the word that was left out, and the word that the reader put there.[@our-words]](../figures/spare-key.svg){.here}

In another one, two people ran a bakery, and only one of them knew that the flour hadn't arrived. That one wanted to say: "Put up a sign that there's no sourdough today." But the message went out without the *no*, because it seemed too obvious to mention. The reader thought that there was some.

In both cases the reader got a normal sentence and had no reason to ask.

## One more word

Next we made the writer a bit more careful. It could only leave out a word if it was at least half sure that the reader would guess it. Now it wrote *key*, and it wrote *no*.

The number of wrong messages went from 23 down to 9. The messages got longer by less than two letters on average.[@our-words]

Think of asking your sister to bring the charger. Your phone is dead, so you're only thinking of one charger. She's been working on her laptop all morning, and she's thinking of another. "The charger for my phone" takes two seconds longer to type and saves her a trip.

The problem is that you stop as soon as the message is clear to *you*. You need to go a little further, until it's clear to somebody who isn't thinking what you're thinking. If you know the person well, one or two words are often enough. A stranger needs more. In 2011 four computer scientists proved something similar for machines. Two machines that expect different things can always make their messages safe by adding a bit more, and how much more depends on how different their expectations are.[@juba]

These were very small programs and invented messages, and we only counted whether the right words came out. Real people can also see your face, and they can ask. So we can't tell you how many words to add for your sister.

## Write to somebody who just walked in

You often don't know what the other person is thinking about. There's a trick for that, and we tested it too. It doesn't help if they have a completely different story in mind, but it helps if they've simply heard less than you.

One program played a man at a chess tournament, and another played his wife at home. He wrote: "I lost my queen, but I think I can still win." The program shortened this by leaving out what she could guess, partly because she knew English and partly because she knew about the tournament. That took 56 zeros and ones, instead of 360 for the full text. But when her program had the story slightly wrong, she read something completely different.

So we told both of them to forget the tournament. His program wrote as if to somebody who knew nothing about it, and hers read it that way. The message arrived correctly, and it had only grown from 56 to 59.[@our-costs] Nearly all of the saving had come from ordinary English. The tournament had saved three.

You can do the same. Before you send a message, imagine that somebody just walked into the room and reads it. Would they know which charger? If not, add the word. If your sister knew already, reading it costs her half a second.
