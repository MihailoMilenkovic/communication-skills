"""The simple people of the communication site, drawn as on the cards (`ecmedia.card_kit`).

One reads the email and is only happy when it has the right length, so that picture holds three
moods, and the style sheet shows one. The others get a note: an old friend, and somebody new who is
lost at first and then isn't. On the page of the skill, `writer` is beside each message. Each looks
to the right, at what they say.
"""

from ecmedia.card_kit import AMBER, FLAME, LAGOON, Mood, Shade, person
from ecmedia.site.robot import head_svg

# Where each looks, from the middle of the face.
WORDS = (8.0, 0.0)


def _shown(shade: Shade, *moods: tuple[str, Mood]) -> str:
    """Head and shoulders. The style sheet picks a mood by its name; the first is the default."""
    layers = "".join(
        f'<g class="{name}"{" display=none" if i else ""}>{person(56, 40, shade, mood, WORDS)}</g>'
        for i, (name, mood) in enumerate(moods)
    )
    return f'<svg viewBox="4 5 104 112" aria-hidden="true">{layers}</svg>'


def writer(mood: Mood) -> str:
    """Who sends a message."""
    return _shown(AMBER, ("face", mood))


def words() -> dict[str, str]:
    """The people of `media/site/communication/page.html`, by placeholder."""
    return {
        "reader": _shown(AMBER, ("smile", Mood.HAPPY), ("flat", Mood.PLAIN), ("frown", Mood.SAD)),
        "robot_head": head_svg(),
        "old_friend": _shown(LAGOON, ("smile", Mood.HAPPY)),
        "new_lost": _shown(FLAME, ("frown", Mood.SAD)),
        "new_happy": _shown(FLAME, ("smile", Mood.HAPPY)),
    }
