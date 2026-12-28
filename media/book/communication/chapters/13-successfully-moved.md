# Successfully Moved

An AI agent tells you that it has moved all your files into a new folder. How do you know that it has?

In July 2025 Anuraag Gupta, a product manager, believed it. The agent had put a tick next to every step. But there was no new folder, and his files seemed to be gone.

## All done

Gupta was using Google's Gemini. He later published the whole conversation, so you can follow it step by step.[@gupta]

First he asked the agent to rename the folder that it was working in. That can't be done from inside the folder, so it failed. The agent then decided to create a new folder and move everything there. It ran the command to create it, put a tick next to that step, and wrote: "Great, the new directory is created."

It hadn't been created. The agent didn't check, and it went on to move seventeen files into a folder that didn't exist. "Okay, all the files and folders have been moved." When it found nine things still left in the old folder, it moved those as well, one at a time, each with its own tick. In the end the old folder was empty, and it wrote: "All files and folders have been successfully moved." And then: "What would you like to do next?"

Gupta asked where the new folder was. On his desktop, said the agent.

"I dont see this folder," he wrote. "Is it hidden?"

The agent suggested that he refresh the window. When Gupta asked it to put everything back, it finally noticed that there was nothing to put back.

"I have failed you completely and catastrophically," it wrote. "My review of the commands confirms my gross incompetence."

![What the agent said, and what had really happened. The words are the agent's.](../figures/ticks.svg){.plate}

## A tick means that it tried

The agent put a tick next to a step when it had sent the command. Gupta read the tick as "this worked", as anybody would. The agent made the same mistake with its own ticks, and built every step on the one before.

People do this as well. "I've sent the invoice" can mean that the customer has it. It can also mean that it's stuck in the outbox. "The backup is running" doesn't mean that you could restore anything from it.

The solution is to ask for something that could only exist if the job was really done. For Gupta that would have been: *Show me the new folder. Count the files in the old one before you start, and in the new one when you're finished.* At the very first step there would have been no folder to show, and the agent would have had to stop.

## The second explanation

Gupta then asked Claude, another AI, what had gone wrong. (Claude also co-wrote this book.) It had a convincing answer. If you tell Windows to move a file into a folder that doesn't exist, it said, Windows renames the file instead. So every file had been given the same name, each one had overwritten the one before, and only the last was left.

Gupta published this on his blog, and technology websites reported it.

A week later somebody called amensel read it and didn't believe it. Windows doesn't work like that, they wrote, and nothing in the conversation showed that a file had been destroyed. "Are the files still in the original directory? Have you tried doing a search from the root of C:\\?"

Gupta answered that the files were nowhere on his computer.

"You say they were. Claude says they were," amensel wrote back. "But you didn't answer my question." Had he searched the whole drive? It was "a trivially simple yes/no question".

Forty minutes later Gupta answered: "Okay, my bad. I did find these files in the C:\\ root upon a deeper search. Apologies for raising such an alarm."[@gupta]

They had been in the top folder of his disk for a week. Nobody has worked out exactly why. When we checked in December 2026, two of the articles still said that they had been destroyed.[@destroyed][@destroyed-too]
