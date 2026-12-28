"""What each example in the skill for words is: a message, an email, a page or a note.

`EXAMPLES` finds them by the heading in the text, as `skill_drawings.PAIRS` does for the other
skill.
"""

from ecmedia.site.skill_drawings import Form, Pair

MESSAGE, EMAIL = Pair(form=Form.MESSAGE), Pair(form=Form.EMAIL)
PAGE, NOTE = Pair(form=Form.PAGE), Pair(form=Form.NOTE)

EXAMPLES = {
    "Do the work for the reader": MESSAGE,
    "Let curious readers go deeper": PAGE,
    "Put the most important thing first": EMAIL,
    "Leave out what they don't need": MESSAGE,
    "Use words that they know": PAGE,
    "Use one name for one thing": PAGE,
    "Show an example before the rule": PAGE,
    "Give every number something to compare it with": MESSAGE,
    "Line things up": PAGE,
    "Leave a place for what's missing": NOTE,
    "Say what it's for before the steps": NOTE,
    "Tell everyone which part is theirs": EMAIL,
    "Ask for the decision that you need": MESSAGE,
    "Say what changed": EMAIL,
    "Put it where people already look": MESSAGE,
    "Write down what you'd say out loud": MESSAGE,
    "Sound like a person": EMAIL,
    "Stay with what you know": MESSAGE,
    "Write it to last": PAGE,
    "When an AI agent will read it": MESSAGE,
    "When you review somebody else's text": MESSAGE,
}
