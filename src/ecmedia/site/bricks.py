"""The six steps of a toy duck, as LEGO would draw them.

The duck and its bricks are the ones of the book (`ecmedia.bookfigs.making`). Every picture is taken
from the same place, so the next one only differs by the new brick.
For example, the fourth step shows three grey bricks and a yellow one.
"""

from ecmedia.bookfigs.making import DUCK, duck_step, whole_duck

ALT = (
    "A toy duck, built in six steps. In each picture the new brick has its colour and the others "
    "are grey. Next to them stands the finished duck."
)


def words() -> dict[str, str]:
    steps = "".join(
        f'<li style="--step: {n}"><b>{n}</b>{duck_step(n)}</li>' for n in range(1, len(DUCK) + 1)
    )
    return {
        "bricks": (
            f'<figure class="bricks" data-once role="img" aria-label="{ALT}">'
            f'<ol>{steps}</ol><div class="built">{whole_duck()}</div></figure>'
        )
    }
