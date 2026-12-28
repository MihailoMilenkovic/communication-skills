"""Build the film from its Manim scenes, one file for each scene, and join them.

A scene is drawn again only when something that it depends on has changed: its own code,
the code and the data that it uses, or the times of its words. So a new length for one
sentence draws one scene again, and the ones after it only move. Run it in the
environment of `media/video/manim.yml`:

    python -m ecmedia.manim_film --quality preview --only Lunch
    python -m ecmedia.manim_film --part 2 --name part-2
    python -m ecmedia.manim_film
"""

import argparse
import shutil
import subprocess
import sys
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from enum import StrEnum
from pathlib import Path

from manim import tempconfig
from PIL import Image, ImageDraw, ImageFont

from ecmedia.film_parts import RATE, fingerprint, span
from ecmedia.film_references import description, load_references
from ecmedia.film_script import Caption, Timetable, load_script, srt
from ecmedia.manim_again import HowLittle, LastRun
from ecmedia.manim_alone import Alone
from ecmedia.manim_alpha import Alpha, Margin
from ecmedia.manim_answer import BiggestK, Large, Meeting
from ecmedia.manim_bill import BiggerTest, Bill
from ecmedia.manim_bits import Bottleneck, Furnace, Whose
from ecmedia.manim_cloud import Point, RightTriangle, Widest
from ecmedia.manim_coins import Coins
from ecmedia.manim_cube import Cube, Disagree
from ecmedia.manim_cuts import Apart, Cuts
from ecmedia.manim_days import Days
from ecmedia.manim_gaps import Gaps
from ecmedia.manim_kit import SOURCE, FilmScene
from ecmedia.manim_lunch import Lunch
from ecmedia.manim_map import Map, TwoPages
from ecmedia.manim_one_word import OneWord
from ecmedia.manim_picture import Opening
from ecmedia.manim_price import Price
from ecmedia.manim_sheet import FewNumbers, SheetScene
from ecmedia.manim_sums import Best, Sums
from ecmedia.manim_tapping import Tapping
from ecmedia.manim_thirteen import Thirteen, Twins
from ecmedia.manim_thumbnail import SIZE as THUMBNAIL_SIZE
from ecmedia.manim_thumbnail import Thumbnail
from ecmedia.manim_trial import Trial
from ecmedia.manim_wrong_day import WrongDay
from ecmedia.poster import DATA

OUT, WORK = Path("build/video"), Path("build/manim/film")
# The parts of the film, each of which can also be joined alone.
PARTS: tuple[tuple[type[FilmScene], ...], ...] = (
    (Opening, OneWord, Lunch, Days, WrongDay),
    (Alone, Cuts, Apart, Coins, Thirteen, Twins, Tapping),
    (Cube, Disagree, Alpha, Margin, Price, Trial, Bill, BiggerTest, Gaps),
    (SheetScene, FewNumbers, Point, RightTriangle, Widest, Sums, Best, Map, TwoPages),
    (Whose, Furnace, Bottleneck, BiggestK, Meeting, Large),
    (HowLittle, LastRun),
)
SCENES = tuple(scene for part in PARTS for scene in part)
WIDTH, HEIGHT = 1920, 1080
# With captions, the picture is a little smaller, and the words have a strip of their own below it.
SMALL_WIDTH, SMALL_HEIGHT, STRIP = 1680, 944, 136
CAPTION_SIZE, CAPTION_LINE = 40, 52
PAPER, INK = "#000000", "#f3f3f3"
CODEC = ("-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p")


class Quality(StrEnum):
    PREVIEW = "preview"
    FULL = "full"


SIZES = {Quality.PREVIEW: (854, 480, 15), Quality.FULL: (WIDTH, HEIGHT, RATE)}


def print_of(scene: type[FilmScene], table: Timetable, quality: Quality) -> str:
    part = span(table, scene.begins, scene.ends)
    data = [DATA, *(path for path in SOURCE.glob("*") if path.name != "script.yaml")]
    return fingerprint(scene.__module__, part, table, data, SIZES[quality])


def draw(scene: type[FilmScene], table: Timetable, quality: Quality) -> Path:
    """Draw one scene, unless its picture is still right."""
    done = WORK / f"{scene.__name__}-{print_of(scene, table, quality)}.mp4"
    if done.exists():
        return done
    width, height, rate = SIZES[quality]
    folder = WORK / "parts" / quality / scene.__name__
    settings = {
        "pixel_width": width, "pixel_height": height, "frame_rate": rate, "media_dir": str(folder),
        "output_file": scene.__name__, "progress_bar": "none", "verbosity": "WARNING",
    }  # fmt: skip
    with tempconfig(settings):
        film = scene()
        film.render()
        made = Path(film.renderer.file_writer.movie_file_path)
    for old in WORK.glob(f"{scene.__name__}-*.mp4"):
        if quality is Quality.FULL:
            old.unlink()
    shutil.copy(made, done)
    return done


def _ffmpeg(*options: str | Path) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, options)], check=True)


def _strips(captions: Sequence[Caption], length: float, folder: Path) -> Path:
    """The words under the picture: one image for each caption, and a list with their times."""
    folder.mkdir(parents=True, exist_ok=True)
    found = subprocess.run(
        ["fc-match", "-f", "%{file}", "Noto Sans:style=Regular"],
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    font = ImageFont.truetype(found.stdout, CAPTION_SIZE)
    lines, clock = [], 0.0
    blank = folder / "blank.png"
    Image.new("RGB", (WIDTH, STRIP), PAPER).save(blank)
    for i, caption in enumerate(captions):
        if caption.start > clock:
            lines += [f"file {blank.name}", f"duration {caption.start - clock:.4f}"]
        picture = Image.new("RGB", (WIDTH, STRIP), PAPER)
        pen = ImageDraw.Draw(picture)
        rows = _wrapped(caption.words, font)
        top = STRIP / 2 - CAPTION_LINE * (len(rows) - 1) / 2
        for k, row in enumerate(rows):
            pen.text((WIDTH / 2, top + CAPTION_LINE * k), row, INK, font, "mm")
        path = folder / f"{i:04}.png"
        picture.save(path)
        lines += [f"file {path.name}", f"duration {caption.end - caption.start:.4f}"]
        clock = caption.end
    lines += [f"file {blank.name}", f"duration {max(0.04, length - clock):.4f}"]
    lines.append(f"file {blank.name}")
    listed = folder / "list.txt"
    listed.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return listed


def _wrapped(words: str, font: ImageFont.FreeTypeFont) -> list[str]:
    """One line, or two of about equal length."""
    if font.getlength(words) < WIDTH - 160:
        return [words]
    parts = words.split()
    cut = min(
        range(1, len(parts)),
        key=lambda k: abs(
            font.getlength(" ".join(parts[:k])) - font.getlength(" ".join(parts[k:]))
        ),
    )
    return [" ".join(parts[:cut]), " ".join(parts[cut:])]


def join(files: Sequence[Path], captions: Sequence[Caption], name: str) -> Path:
    """The film without captions, and the subtitles as a file."""
    OUT.mkdir(parents=True, exist_ok=True)
    listed = WORK / f"{name}.txt"
    listed.write_text("".join(f"file '{f.resolve()}'\n" for f in files), encoding="utf-8")
    draft, done = OUT / f"{name}.part.mp4", OUT / f"{name}.mp4"
    _ffmpeg("-f", "concat", "-safe", "0", "-i", listed, "-c", "copy", "-movflags", "+faststart",
            draft)  # fmt: skip
    draft.replace(done)
    (OUT / f"{name}.srt").write_text(srt(list(captions)), encoding="utf-8")
    return done


def add_captions(film: Path, captions: Sequence[Caption]) -> None:
    """The same film above a strip with the spoken words, in a picture of the same size."""
    length = _seconds(film)
    strips = _strips(captions, length, WORK / "strips")
    draft = film.with_name(f"{film.stem}-captions.part.mp4")
    stack = (
        f"[1:v]fps={RATE},scale={WIDTH}:{STRIP}[s];"
        f"[0:v]scale={SMALL_WIDTH}:{SMALL_HEIGHT}:flags=lanczos,pad={WIDTH}:{SMALL_HEIGHT}:(ow-iw)/2:0[f];"
        "[f][s]vstack"
    )
    _ffmpeg("-i", film, "-f", "concat", "-i", strips, "-filter_complex", stack, *CODEC,
            "-t", f"{length:.3f}", "-movflags", "+faststart", draft)  # fmt: skip
    draft.replace(film.with_name(f"{film.stem}-captions.mp4"))


def captions_of(scenes: Sequence[type[FilmScene]], table: Timetable) -> list[Caption]:
    """The captions of these scenes, on the clock of a film that starts with the first one."""
    start = span(table, scenes[0].begins, scenes[0].ends).start
    end = span(table, scenes[-1].begins, scenes[-1].ends).end
    return [
        Caption(c.words, c.start - start, min(c.end, end) - start)
        for c in table.captions()
        if start <= c.start < end
    ]


def thumbnail(path: Path) -> None:
    """The still picture that stands for the video in a list."""
    width, height = THUMBNAIL_SIZE
    settings = {
        "pixel_width": width, "pixel_height": height, "media_dir": str(WORK / "thumbnail"),
        "save_last_frame": True, "verbosity": "WARNING",
    }  # fmt: skip
    with tempconfig(settings):
        picture = Thumbnail()
        picture.render()
        shutil.copy(picture.renderer.file_writer.image_file_path, path)


def _seconds(file: Path) -> float:
    shown = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(file)],
        capture_output=True, text=True, check=True,
    )  # fmt: skip
    return float(shown.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quality", type=Quality, choices=list(Quality), default=Quality.FULL)
    parser.add_argument("--only", nargs="*", default=[], help="draw these scenes, and do not join")
    parser.add_argument("--jobs", type=int, default=2, help="how many scenes at the same time")
    parser.add_argument("--part", type=int, choices=range(1, len(PARTS) + 1))
    parser.add_argument("--name", default="communication-film")
    options = parser.parse_args()
    table = Timetable(load_script(SOURCE / "script.yaml"))
    WORK.mkdir(parents=True, exist_ok=True)
    if options.only:
        for scene in SCENES:
            if scene.__name__ in options.only:
                print(draw(scene, table, options.quality))
        return

    scenes = SCENES if options.part is None else PARTS[options.part - 1]

    def alone(scene: type[FilmScene]) -> None:
        # Manim keeps its settings in one place, so each scene gets a process of its own.
        command = [sys.executable, "-m", "ecmedia.manim_film", "--quality", options.quality]
        subprocess.run([*command, "--only", scene.__name__], check=True)

    with ThreadPoolExecutor(options.jobs) as pool:
        list(pool.map(alone, scenes))
    files = [draw(scene, table, options.quality) for scene in scenes]
    captions = captions_of(scenes, table)
    film = join(files, captions, options.name)
    if options.quality is Quality.FULL:
        add_captions(film, captions)
    thumbnail(OUT / f"{options.name}-thumbnail.png")
    references = load_references(SOURCE / "references.yaml")
    listed = OUT / f"{options.name}-references.txt"
    listed.write_text(description(references, table), encoding="utf-8")


if __name__ == "__main__":
    main()
