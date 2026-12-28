"""Usage: `python -m ecmedia.site NAME`. Writes that website to build/site-NAME/."""

import sys
from pathlib import Path

from ecmedia.site.build import build
from ecmedia.site.communication import COMMUNICATION
from ecmedia.site.elegance import ELEGANCE

SITES = {site.name: site for site in (COMMUNICATION, ELEGANCE)}
# Where the other tasks leave the files to print.
BUILD = Path("build")


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] not in SITES:
        print(f"usage: python -m ecmedia.site {'|'.join(SITES)}", file=sys.stderr)
        return 2
    site, root = SITES[sys.argv[1]], Path(".").resolve()
    print(build(site, root, root / BUILD / site.folder, root / BUILD), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
