"""The tapping study of 1990, as squares: how many songs the tappers expected people to name.

Elizabeth Newton had people tap well-known songs on a table while somebody listened. They tapped
120 songs, and expected about half of them to be recognized. Three were.
"""

SONGS, EXPECTED, NAMED = 120, 60, 3


def _squares(count: int, label: str) -> str:
    filled = "".join(f"<i{' class=yes' if i < count else ''}></i>" for i in range(SONGS))
    return f'<div class="count" role="img" aria-label="{label}">{filled}</div>'


def words() -> dict[str, str]:
    """What the study prints in `media/site/communication/page.html`, by placeholder."""
    return {
        "songs": str(SONGS),
        "songs_named": str(NAMED),
        "songs_expected": str(EXPECTED),
        "squares_expected": _squares(EXPECTED, f"{EXPECTED} of {SONGS} squares are filled."),
        "squares_named": _squares(NAMED, f"{NAMED} of {SONGS} squares are filled."),
    }
