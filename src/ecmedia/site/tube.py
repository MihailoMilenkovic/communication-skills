"""A small network twice, as it would run and as Harry Beck would draw it, and two true distances.

The network is the invented one of the poster (`ecmedia.poster_place`), so the site and the poster
show the same city. `gaps` measures how far apart the stops of the real Central line are. Its track,
from West Ruislip to Epping, comes from OpenStreetMap.
For example, it is 0.5 km from Holborn to Chancery Lane, and more than 2 km between some stops at
the ends of the line.
"""

import json
import math
import sys
from itertools import pairwise
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ecmedia.poster_place import LINES, STATIONS, curve
from ecmedia.site.data_files import csv_text

DATA = Path("media/site/elegance/data/central-line.json")
# The relation of the line from West Ruislip to Epping, and the query for it.
RELATION = 7667070
QUERY = f"[out:json];relation({RELATION});out geom;node(r);out body;"
ENDS = ("West Ruislip", "Epping")
EARTH_KM = 6371.0
# A stop's own platform can lie this far from the drawn track, in km.
NEAR_KM = 0.1

type Point = tuple[float, float]


class Track(BaseModel):
    """The line in km, east and south of its north-west corner."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    credit: str
    track: tuple[Point, ...]
    names: tuple[str, ...]
    # For each stop, its corner of the track.
    stops: tuple[int, ...]


def load_track(root: Path) -> Track:
    return Track.model_validate_json((root / DATA).read_text(encoding="utf-8"))


def gaps(line: Track) -> tuple[float, ...]:
    """The km of track from each stop to the next."""
    steps = [math.dist(a, b) for a, b in pairwise(line.track)]
    return tuple(sum(steps[a:b]) for a, b in pairwise(line.stops))


def line_csv(root: Path) -> str:
    """How far it is from each stop of the Central line to the next."""
    line = load_track(root)
    steps = zip(line.names, line.names[1:], gaps(line), strict=False)
    return csv_text(
        ("from", "to", "km_of_track"), ((a, b, round(km, 2)) for a, b, km in steps), line.credit
    )


# The colors of the poster's three lines, dark enough for a light wall.
COLORS = ("#e4572e", "#17757a", "#dfa100")
# The pictures: how far the city and the diagram are stretched, and the edge around them.
CITY_SCALE, STEP, EDGE = 2.5, 40.0, 16.0


def _svg(places: dict[str, Point], paths: list[str], width: float, stop: float, says: str) -> str:
    """The three lines and their stops; a stop where two lines meet is larger."""
    across, down = (max(p[i] for p in places.values()) + EDGE for i in (0, 1))
    lines = "".join(
        f'<path d="{path}" stroke="{color}" stroke-width="{width:g}"/>'
        for path, color in zip(paths, COLORS, strict=True)
    )
    dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:g}" stroke-width="{size * 0.45:.1f}"/>'
        for key, (x, y) in places.items()
        for size in (stop * (1.5 if sum(key in line.stops for line in LINES) > 1 else 1),)
    )
    return (
        f'<svg viewBox="0 0 {across:.0f} {down:.0f}" role="img" aria-label="{says}">'
        f"{lines}{dots}</svg>"
    )


def city_svg() -> str:
    """The lines as tunnels would run: crowded in the middle, and bent."""
    places = {
        key: (s.city[0] * CITY_SCALE + EDGE, s.city[1] * CITY_SCALE + EDGE)
        for key, s in STATIONS.items()
    }
    paths = [curve([places[s] for s in line.stops]) for line in LINES]
    return _svg(places, paths, 9, 8, "Three lines that wind through a city and cross.")


def _straight(points: list[Point]) -> str:
    """Straight lines through the points, written as `curve` writes its bends."""
    path = f"M{points[0][0]:g} {points[0][1]:g}"
    for (x, y), (to_x, to_y) in pairwise(points):
        thirds = [(x + (to_x - x) * k, y + (to_y - y) * k) for k in (1 / 3, 2 / 3, 1)]
        path += " C" + " ".join(f"{a:.1f} {b:.1f}" for a, b in thirds)
    return path


def diagram_svg() -> str:
    """The same stops in even steps, on lines that are level, upright or at 45 degrees.

    Each path has the same letters as the one of the city, so a script can turn one into the other,
    number by number (tube.js).
    """
    places = {
        key: (s.diagram[0] * STEP + EDGE, s.diagram[1] * STEP + EDGE) for key, s in STATIONS.items()
    }
    paths = [_straight([places[s] for s in line.stops]) for line in LINES]
    return _svg(places, paths, 15, 10, "The same lines, drawn straight, with even steps.")


def words(root: Path) -> dict[str, str]:
    """What the exhibit prints, by placeholder."""
    line = load_track(root)
    between = gaps(line)
    near, far = (between.index(pick(between)) for pick in (min, max))
    return {
        "city": city_svg(),
        "diagram": diagram_svg(),
        "nearest_km": f"{between[near]:.1f}",
        "farthest_km": f"{between[far]:.1f}",
    }


# Making the data file.


def _join(ways: list[list[Point]]) -> list[Point]:
    """The ways end to end; a way can be drawn in either direction."""
    first, second = ways[0], ways[1]
    path = list(first if first[-1] in (second[0], second[-1]) else reversed(first))
    for way in ways[1:]:
        if path[-1] not in (way[0], way[-1]):
            raise ValueError(f"the track has a hole at {path[-1]}")
        path += way[1:] if way[0] == path[-1] else way[-2::-1]
    return path


def cut(answer: str) -> Track:
    """The track from the answer of the Overpass API to `QUERY`."""
    elements = json.loads(answer)["elements"]
    relation = next(e for e in elements if e["type"] == "relation")
    known = {e["id"]: e["tags"].get("name") for e in elements if e["type"] == "node"}
    halts = [
        (known[m["ref"]], (m["lat"], m["lon"]))
        for m in relation["members"]
        if m["type"] == "node" and m["role"].startswith("stop")
    ]
    ways = [
        [(p["lat"], p["lon"]) for p in m["geometry"]]
        for m in relation["members"]
        if m["type"] == "way" and m["role"] == ""
    ]
    if (halts[0][0], halts[-1][0]) != ENDS:
        raise ValueError(f"the stops do not run from {ENDS[0]} to {ENDS[1]}")
    path = _join(ways)
    north, west = max(p[0] for p in path), min(p[1] for p in path)
    east = math.cos(math.radians(sum(p[0] for p in path) / len(path)))

    def km(place: Point) -> Point:
        lat, lon = place
        x, y = math.radians(lon - west) * east * EARTH_KM, math.radians(north - lat) * EARTH_KM
        return round(x, 3), round(y, 3)

    track = [km(p) for p in path]
    stops = []
    for name, place in halts:
        at = min(range(len(track)), key=lambda i: math.dist(track[i], km(place)))
        if math.dist(track[at], km(place)) > NEAR_KM:
            raise ValueError(f"{name} is not on the track")
        stops.append(at)
    # The track starts and ends at a platform, not in the sidings after it.
    first, last = stops[0], stops[-1]
    return Track(
        credit="(c) OpenStreetMap contributors, under the Open Database License: "
        "https://www.openstreetmap.org/copyright",
        track=tuple(track[first : last + 1]),
        names=tuple(name for name, _ in halts),
        stops=tuple(s - first for s in stops),
    )


def main() -> int:
    """Usage: `python -m ecmedia.site.tube FILE`, with the API's answer to `QUERY` in FILE."""
    line = cut(Path(sys.argv[1]).read_text(encoding="utf-8"))
    DATA.write_text(line.model_dump_json() + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
