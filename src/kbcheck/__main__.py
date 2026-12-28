"""Run the check: `python -m kbcheck [root]`. Exit 1 when it finds a problem."""

import sys
from pathlib import Path

from kbcheck.check import check
from kbcheck.intent import stale


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    problems = check(root) + stale(root)
    for problem in problems:
        print(problem, file=sys.stderr)
    print(f"{len(problems)} problems", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
