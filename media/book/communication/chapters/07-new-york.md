# I'm Leaving for New York City

In 2022 a team of psychologists did an experiment with Chinese phrases that can mean four different things. One of them was "What have you been up to?" It can be friendly, or it can come from somebody who has been waiting for you for half an hour. One person said the phrase and tried to get one of the four meanings across. Another person, who also spoke Chinese, picked a meaning from a list.

The listeners were right 44 times out of 100. Guessing would have given them 25. They thought that they had been right 85 times out of 100.[@keysar]

So they were wrong more than half the time, and usually they didn't notice. How is that possible? You'd think that a misunderstood message would sound strange. We wanted to see what happens to it on the way. You can't look inside people's heads, so we used computer programs.

## A message about a chess game

We took a small language model. It's the same kind of program as the AI in a chatbot, but much smaller. It has read a huge amount of text, and it has learned to guess which word comes next.

We ran two copies of it. The first played a man in the final of a chess tournament, and the second played his wife, who was waiting at home for news. Both of them knew this story.

He wanted to tell her: "I lost my queen, but I think I can still win." The program made the message as short as it could, by leaving out whatever she would guess anyway. After "I think I can still", a chess player will probably say *win*, so that word cost almost nothing. *Queen* cost much more, because he could have lost many other things. In the end the message was a row of 56 zeros and ones. As ordinary text it would have needed 360.

Her program filled in the rest with its own guesses. Since both programs were the same and knew the same story, the guesses were the same too, and she read exactly what he had written.

Then we changed one word. We told her program that he was in the *semifinal*. His program sent the same 56 zeros and ones as before. This time she read:

"I'm leaving for New York City tomorrow."[@our-chess]

![What was sent and what was read. Each strip is the real message, all 56 of its zeros and ones.](../figures/one-word.svg){.plate}

Nobody had mentioned New York to either of them.

## Where New York came from

Imagine that you and a colleague tell each other every day what you had for lunch, and you want to save time. So you agree on a code: *left* means the most likely lunch of the day. On Mondays that's pizza, and on Fridays it's fish.

It's Monday, you had pizza, and you write *left*. But your colleague thinks that it's Friday, and reads *fish*.

![The same code on two days, drawn as maps. *Left* is always the most likely lunch. The canteen is invented.](../figures/canteen.svg){.here}

Your colleague doesn't see an error. In this code every message stands for some lunch, so whatever arrives, it looks fine. And it's always something that they were expecting that day.

The chess message works in the same way. For her program, which had a slightly different story in mind, the same zeros and ones stood for another sentence, one that people often write.

You can even leave out the sender. We had the computer flip a coin sixty times and gave the result to the program as if it were a message. We had told it a story about Ana, who works at a bank counter. One of eight tries came out as a mess of letters. These are the two clearest.

![Sixty tosses of a coin, twice, and what the program unpacked from them. The second message goes on for one more sentence.[@our-coins]](../figures/coin-tosses.svg){.here}

Nobody had written these messages. Everything in them came from the reader.

## How often does it happen?

We had written thirteen messages before we started. When both programs knew the same story, all thirteen arrived. When the stories were different, none of them did. Some turned into nonsense, which at least you would notice. Others looked perfectly normal.[@our-chess]

In one, the reader's mother was in hospital, and the message said: "It's not the heart, so she can come home tomorrow." The reader's program had been told a story about buying a used car. It read: "You might call me, I know somebody with a Volvo."

Later we made 168 more wrong messages with another small program and showed them to a much larger AI. We told it what the reader was expecting, and asked whether a person could really have sent them. It said yes to more than half.[@our-judge]

People aren't computer programs, and they don't talk in zeros and ones. But the Chinese speakers had the same problem. "It makes sense to me" is a weak test, because you've already filled in the gaps with things that make sense to you. If it matters, tell the other person what you think they said, and let them correct you.
